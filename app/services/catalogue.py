import logging

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.database import get_engine

logger = logging.getLogger(__name__)


def catalogue() -> str:
    """List every active service and doctor, one per line.

    Search can miss a record. This list keeps the model from denying that a service exists.
    """
    try:
        with get_engine().connect() as conn:
            services = conn.execute(text("""
                SELECT name, price, currency, requires_referral
                FROM services WHERE is_active ORDER BY id
            """)).all()
            doctors = conn.execute(text("""
                SELECT first_name || ' ' || last_name AS name, specialty
                FROM doctors WHERE is_active ORDER BY id
            """)).all()
    except SQLAlchemyError as error:
        logger.error("Could not load the catalogue: %s", type(error).__name__)
        return ""
    lines = ["All services and prices:"]
    for service in services:
        referral = ", referral required" if service.requires_referral else ""
        lines.append(f"- {service.name}: {service.price} {service.currency}{referral}")
    lines.append("All doctors:")
    lines += [f"- {doctor.name}: {doctor.specialty}" for doctor in doctors]
    return "\n".join(lines)
