import re
from collections import defaultdict
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy import Connection, text
from sqlalchemy.exc import IntegrityError

from app.config import settings

STATUS_BOOKED = "დაჯავშნილი"
STATUS_CONFIRMED = "დადასტურებული"
STATUS_CANCELLED = "გაუქმებული"
CHANNEL = "AI რეცეპციონისტი"
PATIENT_LANGUAGES = {"ka": "ქართული", "en": "ინგლისური", "ru": "რუსული"}
ACTIVE_STATUSES = {"booked": STATUS_BOOKED, "confirmed": STATUS_CONFIRMED}
PHONE_KEY_SQL = r"right(regexp_replace(p.phone, '\D', '', 'g'), 9)"
MAX_SLOTS = 40
MAX_DAYS_AHEAD = 90


class BookingError(Exception):
    pass


def clinic_now() -> datetime:
    return datetime.now(ZoneInfo(settings.clinic_timezone)).replace(tzinfo=None)


def normalize_phone(phone: str) -> str:
    digits = re.sub(r"\D", "", phone)
    if digits.startswith("00"):
        digits = digits[2:]
    if not 9 <= len(digits) <= 15:
        raise BookingError("The phone number must contain at least 9 digits")
    return f"+995{digits}" if len(digits) == 9 else f"+{digits}"


def _clean_name(value: str, label: str) -> str:
    name = " ".join(value.split())
    if not 2 <= len(name) <= 60 or any(char.isdigit() for char in name):
        raise BookingError(f"The {label} is not valid")
    return name


def list_doctors(conn: Connection) -> list[dict]:
    rows = conn.execute(text("""
        SELECT d.id, d.first_name || ' ' || d.last_name AS name, d.specialty,
               d.languages, d.consultation_fee, dep.name AS department,
               s.id AS service_id, s.name AS service, s.duration_minutes,
               s.price, s.currency, s.requires_referral, s.preparation
        FROM doctors d
        JOIN departments dep ON dep.id = d.department_id
        LEFT JOIN doctor_services ds ON ds.doctor_id = d.id
        LEFT JOIN services s ON s.id = ds.service_id AND s.is_active
        WHERE d.is_active
        ORDER BY d.id, s.id
    """)).mappings()
    doctors: dict[int, dict] = {}
    for row in rows:
        doctor = doctors.setdefault(row["id"], {
            "doctor_id": row["id"],
            "name": row["name"],
            "specialty": row["specialty"],
            "department": row["department"],
            "languages": row["languages"],
            "consultation_fee": str(row["consultation_fee"]),
            "services": [],
        })
        if row["service_id"]:
            doctor["services"].append({
                "service_id": row["service_id"],
                "name": row["service"],
                "minutes": row["duration_minutes"],
                "price": f"{row['price']} {row['currency']}",
                "requires_referral": row["requires_referral"],
                "preparation": row["preparation"],
            })
    return list(doctors.values())


def _get_offer(conn: Connection, doctor_id: int, service_id: int) -> dict:
    row = conn.execute(text("""
        SELECT d.first_name || ' ' || d.last_name AS doctor, s.name AS service,
               s.duration_minutes AS minutes, s.price, s.currency,
               s.preparation, s.requires_referral
        FROM doctors d
        JOIN doctor_services ds ON ds.doctor_id = d.id
        JOIN services s ON s.id = ds.service_id
        WHERE d.id = :doctor_id AND s.id = :service_id AND d.is_active AND s.is_active
    """), {"doctor_id": doctor_id, "service_id": service_id}).mappings().first()
    if row is None:
        raise BookingError("This doctor does not provide this service")
    return dict(row)


def _free_starts(
    conn: Connection,
    doctor_id: int,
    minutes: int,
    first_day: date,
    days: int,
    ignore_appointment: int | None = None,
) -> list[datetime]:
    schedules = defaultdict(list)
    for row in conn.execute(text("""
        SELECT day_of_week, start_time, end_time, slot_minutes
        FROM doctor_schedules
        WHERE doctor_id = :doctor_id
        ORDER BY start_time
    """), {"doctor_id": doctor_id}).mappings():
        schedules[row["day_of_week"]].append(row)

    window_start = datetime.combine(first_day, datetime.min.time())
    busy = conn.execute(text("""
        SELECT CAST(starts_at AS timestamp), CAST(ends_at AS timestamp)
        FROM appointments
        WHERE doctor_id = :doctor_id
          AND status IN (:booked, :confirmed)
          AND starts_at < :window_end AND ends_at > :window_start
          AND id <> :ignored
    """), {
        **ACTIVE_STATUSES,
        "doctor_id": doctor_id,
        "window_start": window_start,
        "window_end": window_start + timedelta(days=days),
        "ignored": ignore_appointment or 0,
    }).all()

    now = clinic_now()
    duration = timedelta(minutes=minutes)
    starts = []
    for offset in range(days):
        day = first_day + timedelta(days=offset)
        for schedule in schedules[day.isoweekday()]:
            start = datetime.combine(day, schedule["start_time"])
            closing = datetime.combine(day, schedule["end_time"])
            while start + duration <= closing:
                overlaps = any(start < ends and start + duration > begins for begins, ends in busy)
                if start > now and not overlaps:
                    starts.append(start)
                start += timedelta(minutes=schedule["slot_minutes"])
    return starts


def find_free_slots(
    conn: Connection, doctor_id: int, service_id: int, date_from: date, days: int = 7
) -> dict:
    offer = _get_offer(conn, doctor_id, service_id)
    today = clinic_now().date()
    first_day = max(date_from, today)
    if first_day > today + timedelta(days=MAX_DAYS_AHEAD):
        raise BookingError(f"Appointments open at most {MAX_DAYS_AHEAD} days ahead")
    days = min(max(days, 1), 14)
    starts = _free_starts(conn, doctor_id, offer["minutes"], first_day, days)
    slots = defaultdict(list)
    for start in starts[:MAX_SLOTS]:
        slots[start.strftime("%Y-%m-%d %A")].append(start.strftime("%H:%M"))
    return {
        "doctor": offer["doctor"],
        "service": offer["service"],
        "minutes": offer["minutes"],
        "free_slots": dict(slots),
        "more_available": len(starts) > MAX_SLOTS,
    }


def _claim_slot(
    conn: Connection,
    doctor_id: int,
    minutes: int,
    starts_at: datetime,
    ignore_appointment: int | None = None,
) -> datetime:
    if starts_at.tzinfo is not None:
        starts_at = starts_at.astimezone(ZoneInfo(settings.clinic_timezone)).replace(tzinfo=None)
    if starts_at.date() > clinic_now().date() + timedelta(days=MAX_DAYS_AHEAD):
        raise BookingError(f"Appointments open at most {MAX_DAYS_AHEAD} days ahead")
    conn.execute(text("SELECT id FROM doctors WHERE id = :id FOR UPDATE"), {"id": doctor_id})
    free = _free_starts(conn, doctor_id, minutes, starts_at.date(), 1, ignore_appointment)
    if starts_at not in free:
        raise BookingError("This time is not available. Check the free slots again")
    return starts_at


def _get_or_create_patient(
    conn: Connection, first_name: str, last_name: str, phone: str, language: str
) -> int:
    patient_id = conn.execute(text(f"""
        SELECT p.id FROM patients p
        WHERE {PHONE_KEY_SQL} = :phone_key
          AND lower(p.first_name) = lower(:first_name)
          AND lower(p.last_name) = lower(:last_name)
        ORDER BY p.id LIMIT 1
    """), {"phone_key": phone[-9:], "first_name": first_name, "last_name": last_name}).scalar()
    if patient_id:
        return patient_id
    return conn.execute(text("""
        INSERT INTO patients (first_name, last_name, phone, preferred_language)
        VALUES (:first_name, :last_name, :phone, :language)
        RETURNING id
    """), {
        "first_name": first_name,
        "last_name": last_name,
        "phone": phone,
        "language": PATIENT_LANGUAGES.get(language, PATIENT_LANGUAGES["ka"]),
    }).scalar_one()


def book_appointment(
    conn: Connection,
    doctor_id: int,
    service_id: int,
    starts_at: datetime,
    first_name: str,
    last_name: str,
    phone: str,
    language: str = "ka",
) -> dict:
    first_name = _clean_name(first_name, "first name")
    last_name = _clean_name(last_name, "last name")
    phone = normalize_phone(phone)
    offer = _get_offer(conn, doctor_id, service_id)
    starts_at = _claim_slot(conn, doctor_id, offer["minutes"], starts_at)
    patient_id = _get_or_create_patient(conn, first_name, last_name, phone, language)
    try:
        appointment_id = conn.execute(text("""
            INSERT INTO appointments
                (patient_id, doctor_id, service_id, starts_at, ends_at, status, channel)
            VALUES
                (:patient_id, :doctor_id, :service_id, :starts_at, :ends_at, :status, :channel)
            RETURNING id
        """), {
            "patient_id": patient_id,
            "doctor_id": doctor_id,
            "service_id": service_id,
            "starts_at": starts_at,
            "ends_at": starts_at + timedelta(minutes=offer["minutes"]),
            "status": STATUS_BOOKED,
            "channel": CHANNEL,
        }).scalar_one()
    except IntegrityError as error:
        raise BookingError("This time was just taken. Check the free slots again") from error
    return {
        "appointment_id": appointment_id,
        "doctor": offer["doctor"],
        "service": offer["service"],
        "starts_at": starts_at.strftime("%Y-%m-%d %H:%M"),
        "price": f"{offer['price']} {offer['currency']}",
        "preparation": offer["preparation"],
        "requires_referral": offer["requires_referral"],
        "patient": f"{first_name} {last_name}",
        "phone": phone,
    }


def find_appointments(conn: Connection, phone: str, last_name: str) -> list[dict]:
    rows = conn.execute(text(f"""
        SELECT a.id, a.doctor_id, a.service_id, a.status,
               CAST(a.starts_at AS timestamp) AS starts_at,
               CAST(a.ends_at AS timestamp) AS ends_at,
               d.first_name || ' ' || d.last_name AS doctor, s.name AS service
        FROM appointments a
        JOIN patients p ON p.id = a.patient_id
        JOIN doctors d ON d.id = a.doctor_id
        LEFT JOIN services s ON s.id = a.service_id
        WHERE {PHONE_KEY_SQL} = :phone_key
          AND lower(p.last_name) = lower(:last_name)
          AND a.status IN (:booked, :confirmed)
          AND a.starts_at > :now
        ORDER BY a.starts_at
    """), {
        **ACTIVE_STATUSES,
        "phone_key": normalize_phone(phone)[-9:],
        "last_name": _clean_name(last_name, "last name"),
        "now": clinic_now(),
    }).mappings()
    return [
        {
            "appointment_id": row["id"],
            "doctor_id": row["doctor_id"],
            "service_id": row["service_id"],
            "doctor": row["doctor"],
            "service": row["service"],
            "starts_at": row["starts_at"].strftime("%Y-%m-%d %H:%M"),
            "minutes": int((row["ends_at"] - row["starts_at"]).total_seconds() // 60),
        }
        for row in rows
    ]


def _get_owned(conn: Connection, appointment_id: int, phone: str, last_name: str) -> dict:
    for appointment in find_appointments(conn, phone, last_name):
        if appointment["appointment_id"] == appointment_id:
            return appointment
    raise BookingError("No upcoming appointment matches these details")


def cancel_appointment(
    conn: Connection, appointment_id: int, phone: str, last_name: str
) -> dict:
    appointment = _get_owned(conn, appointment_id, phone, last_name)
    conn.execute(
        text("UPDATE appointments SET status = :status WHERE id = :id"),
        {"status": STATUS_CANCELLED, "id": appointment_id},
    )
    starts_at = datetime.strptime(appointment["starts_at"], "%Y-%m-%d %H:%M")
    return {
        "cancelled": appointment,
        "less_than_24_hours_notice": starts_at - clinic_now() < timedelta(hours=24),
    }


def reschedule_appointment(
    conn: Connection, appointment_id: int, phone: str, last_name: str, starts_at: datetime
) -> dict:
    appointment = _get_owned(conn, appointment_id, phone, last_name)
    minutes = appointment["minutes"]
    starts_at = _claim_slot(conn, appointment["doctor_id"], minutes, starts_at, appointment_id)
    try:
        conn.execute(text("""
            UPDATE appointments
            SET starts_at = :starts_at, ends_at = :ends_at, status = :status
            WHERE id = :id
        """), {
            "starts_at": starts_at,
            "ends_at": starts_at + timedelta(minutes=minutes),
            "status": STATUS_BOOKED,
            "id": appointment_id,
        })
    except IntegrityError as error:
        raise BookingError("This time was just taken. Check the free slots again") from error
    return {
        **appointment,
        "previous_start": appointment["starts_at"],
        "starts_at": starts_at.strftime("%Y-%m-%d %H:%M"),
    }
