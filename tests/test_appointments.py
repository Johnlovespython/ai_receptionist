from datetime import datetime, timedelta

import pytest
from sqlalchemy import text

from app.services import appointments as service

PHONE = "+995 599 00 11 22"
LAST_NAME = "ტესტაძე"


def pick_offer(conn):
    doctor = next(d for d in service.list_doctors(conn) if d["services"])
    return doctor["doctor_id"], doctor["services"][0]["service_id"]


def free_times(conn, doctor_id, service_id):
    start = service.clinic_now().date() + timedelta(days=30)
    slots = service.find_free_slots(conn, doctor_id, service_id, start, 14)["free_slots"]
    return [
        datetime.strptime(f"{day.split()[0]} {time}", "%Y-%m-%d %H:%M")
        for day, times in slots.items()
        for time in times
    ]


def book(conn, starts_at, offer, last_name=LAST_NAME):
    return service.book_appointment(conn, *offer, starts_at, "ანა", last_name, PHONE, "en")


def test_booking_removes_slot_and_blocks_double_booking(conn):
    offer = pick_offer(conn)
    start = free_times(conn, *offer)[0]
    assert book(conn, start, offer)["appointment_id"]
    assert start not in free_times(conn, *offer)
    with pytest.raises(service.BookingError):
        book(conn, start, offer)


def test_rejects_past_and_unscheduled_times(conn):
    offer = pick_offer(conn)
    start = free_times(conn, *offer)[0]
    with pytest.raises(service.BookingError):
        book(conn, start - timedelta(days=364), offer)
    with pytest.raises(service.BookingError):
        book(conn, start.replace(hour=3), offer)
    with pytest.raises(service.BookingError):
        book(conn, start + timedelta(minutes=7), offer)


def test_long_service_does_not_overlap(conn):
    doctors = service.list_doctors(conn)
    doctor, long_service = next(
        (d, s) for d in doctors for s in d["services"] if s["minutes"] > 30
    )
    offer = (doctor["doctor_id"], long_service["service_id"])
    start = free_times(conn, *offer)[0]
    book(conn, start, offer)
    assert start + timedelta(minutes=30) not in free_times(conn, *offer)


def test_only_owner_can_find_cancel_and_move(conn):
    offer = pick_offer(conn)
    first, second = free_times(conn, *offer)[:2]
    booked = book(conn, first, offer)["appointment_id"]
    assert [a["appointment_id"] for a in service.find_appointments(conn, "599001122", LAST_NAME)] == [booked]
    assert service.find_appointments(conn, PHONE, "სხვაძე") == []
    with pytest.raises(service.BookingError):
        service.cancel_appointment(conn, booked, PHONE, "სხვაძე")
    moved = service.reschedule_appointment(conn, booked, PHONE, LAST_NAME, second)
    assert moved["starts_at"] == second.strftime("%Y-%m-%d %H:%M")
    assert first in free_times(conn, *offer)
    service.cancel_appointment(conn, booked, PHONE, LAST_NAME)
    assert second in free_times(conn, *offer)
    assert service.find_appointments(conn, PHONE, LAST_NAME) == []


def test_returning_patient_is_reused(conn):
    offer = pick_offer(conn)
    first, second = free_times(conn, *offer)[:2]
    book(conn, first, offer)
    book(conn, second, offer)
    assert len(service.find_appointments(conn, PHONE, LAST_NAME)) == 2


def test_rejects_invalid_contact_details(conn):
    with pytest.raises(service.BookingError):
        service.normalize_phone("12345")
    assert service.normalize_phone("599 00 11 22") == "+995599001122"


def test_times_are_stored_in_clinic_timezone(conn):
    offer = pick_offer(conn)
    start = free_times(conn, *offer)[0]
    booked = book(conn, start, offer)["appointment_id"]
    stored = conn.execute(
        text("SELECT starts_at AT TIME ZONE 'Asia/Tbilisi' FROM appointments WHERE id = :id"),
        {"id": booked},
    ).scalar_one()
    assert stored == start
