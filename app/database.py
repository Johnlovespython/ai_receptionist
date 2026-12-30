from functools import lru_cache

from sqlalchemy import Engine, create_engine, inspect

from app.config import BASE_DIR, settings


@lru_cache(maxsize=1)
def get_engine() -> Engine:
    return create_engine(
        settings.database_url,
        pool_pre_ping=True,
        connect_args={"options": f"-c timezone={settings.clinic_timezone}"},
    )


def load_demo_data() -> None:
    """Create the demo clinic in an empty database. Does nothing if tables exist."""
    with get_engine().begin() as conn:
        if inspect(conn).has_table("doctors"):
            return
        for path in sorted((BASE_DIR / "db").glob("*.sql")):
            # The raw cursor runs whole scripts and leaves "%" in the text alone.
            conn.connection.cursor().execute(path.read_text(encoding="utf-8"))
