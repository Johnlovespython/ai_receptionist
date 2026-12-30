import pytest

from app.config import Settings


@pytest.mark.parametrize(("given", "expected"), [
    ("postgresql://u:p@host/db?sslmode=require", "postgresql+psycopg://u:p@host/db?sslmode=require"),
    ("postgres://u:p@host/db", "postgresql+psycopg://u:p@host/db"),
    ("postgresql://u:p@ep-a-1-pooler.eu.neon.tech/db", "postgresql+psycopg://u:p@ep-a-1.eu.neon.tech/db"),
    ("postgresql+psycopg://u:p@localhost/db", "postgresql+psycopg://u:p@localhost/db"),
])
def test_hosted_database_urls_are_accepted(given, expected):
    settings = Settings(openai_api_key="x", openai_model="x", database_url=given)
    assert settings.database_url == expected
