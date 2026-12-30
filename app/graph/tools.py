import json
import logging
from collections.abc import Callable
from datetime import date, datetime
from typing import Annotated

from langchain_core.tools import tool
from langgraph.prebuilt import InjectedState
from sqlalchemy.exc import SQLAlchemyError

from app.database import get_engine
from app.services import appointments

logger = logging.getLogger(__name__)


def _run(action: Callable, *args) -> str:
    try:
        with get_engine().begin() as conn:
            payload = {"success": True, "result": action(conn, *args)}
    except appointments.BookingError as error:
        payload = {"success": False, "error": str(error)}
    except SQLAlchemyError as error:
        logger.error("Database error in %s: %s", action.__name__, type(error).__name__)
        payload = {"success": False, "error": "The booking system is unavailable"}
    return json.dumps(payload, ensure_ascii=False)


@tool(
    description="List active doctors with their ids, specialties, languages and services."
)
def list_doctors() -> str:
    return _run(appointments.list_doctors)


@tool(
    description=(
        "Find real free appointment times for a doctor and service, "
        "starting at date_from, for 1 to 14 days."
    )
)
def find_free_slots(doctor_id: int, service_id: int, date_from: date, days: int = 7) -> str:
    return _run(appointments.find_free_slots, doctor_id, service_id, date_from, days)


@tool(
    description=(
        "Book an appointment after the patient confirmed every detail. "
        "starts_at is clinic local time."
    )
)
def book_appointment(
    doctor_id: int,
    service_id: int,
    starts_at: datetime,
    first_name: str,
    last_name: str,
    phone: str,
    state: Annotated[dict, InjectedState],
) -> str:
    return _run(
        appointments.book_appointment,
        doctor_id,
        service_id,
        starts_at,
        first_name,
        last_name,
        phone,
        state.get("language", "ka"),
    )


@tool(
    description="Find a patient's upcoming appointments by the phone number and last name on the booking."
)
def find_appointments(phone: str, last_name: str) -> str:
    return _run(appointments.find_appointments, phone, last_name)


@tool(
    description="Cancel an upcoming appointment after the patient confirmed the cancellation."
)
def cancel_appointment(appointment_id: int, phone: str, last_name: str) -> str:
    return _run(appointments.cancel_appointment, appointment_id, phone, last_name)


@tool(
    description="Move an upcoming appointment to a new free time after the patient confirmed it."
)
def reschedule_appointment(
    appointment_id: int, phone: str, last_name: str, starts_at: datetime
) -> str:
    return _run(
        appointments.reschedule_appointment, appointment_id, phone, last_name, starts_at
    )


TOOLS = [
    list_doctors,
    find_free_slots,
    book_appointment,
    find_appointments,
    cancel_appointment,
    reschedule_appointment,
]
