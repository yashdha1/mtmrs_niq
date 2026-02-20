import pytest
from src.lib.SessionManager import SessionManager


@pytest.fixture(autouse=True)
def clear_session():
    SessionManager.clear()
    yield
    SessionManager.clear()


def test_set_and_get_stored_session():
    SessionManager.set_stored_session("sid-123")
    assert SessionManager.get_stored_session() == "sid-123"


def test_set_and_get_stored_id():
    SessionManager.set_stored_id(42)
    assert SessionManager.get_stored_id() == 42


def test_clear_resets_both():
    SessionManager.set_stored_session("sid")
    SessionManager.set_stored_id(1)
    SessionManager.clear()
    assert SessionManager.get_stored_session() is None
    assert SessionManager.get_stored_id() is None


def test_default_none():
    assert SessionManager.get_stored_session() is None
    assert SessionManager.get_stored_id() is None


def test_set_overwrites_previous():
    SessionManager.set_stored_session("first")
    SessionManager.set_stored_session("second")
    assert SessionManager.get_stored_session() == "second"
    SessionManager.set_stored_id(10)
    SessionManager.set_stored_id(20)
    assert SessionManager.get_stored_id() == 20
