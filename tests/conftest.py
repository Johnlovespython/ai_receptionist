from contextlib import contextmanager

import pytest

from app.database import get_engine


@pytest.fixture
def conn():
    with get_engine().connect() as connection:
        transaction = connection.begin()
        try:
            yield connection
        finally:
            transaction.rollback()


@pytest.fixture
def isolated_tools(conn, monkeypatch):
    class Engine:
        @contextmanager
        def begin(self):
            with conn.begin_nested():
                yield conn

    monkeypatch.setattr("app.graph.tools.get_engine", lambda: Engine())
    return conn
