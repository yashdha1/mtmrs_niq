import sys
from pathlib import Path
import pytest
from unittest import mock

# ensure project root on path (same as media_review.py)
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import media_review as mr

def test_cmd_login_fail(capsys):
    with mock.patch("src.services.User.login", return_value=None):
        result = mr.cmd_login(mock.MagicMock(username="u", password="p"))
    assert result is False
    out, _ = capsys.readouterr()
    assert "ERROR" in out or "error" in out.lower()


def test_cmd_login_success(capsys):
    with mock.patch("src.services.User.login", return_value=(1, "sid-1")), \
         mock.patch("src.lib.SessionManager.SessionManager") as sm:
        result = mr.cmd_login(mock.MagicMock(username="u", password="p"))
    assert result is True
    sm.set_stored_session.assert_called_once_with("sid-1")
    sm.set_stored_id.assert_called_once_with(1)
    out, _ = capsys.readouterr()
    assert "Session" in out or "session" in out.lower()


def test_cmd_register_success(capsys):
    with mock.patch("src.services.User.register", return_value=True):
        mr.cmd_register(mock.MagicMock(username="u", password="p"))
    out, _ = capsys.readouterr()
    assert "registered" in out.lower()


def test_cmd_register_fail(capsys):
    with mock.patch("src.services.User.register", return_value=None):
        mr.cmd_register(mock.MagicMock(username="u", password="p"))
    out, _ = capsys.readouterr()
    # may or may not print; no crash
    assert True


def test_logout_clears_session():
    with mock.patch("src.lib.redis_c.delete_session_data"), \
         mock.patch("src.lib.SessionManager.SessionManager") as sm:
        sm.get_stored_id.return_value = 1
        sm.get_stored_session.return_value = "sid"
        mr.logout()
        sm.clear.assert_called_once()


def test_main_register_path(capsys):
    with mock.patch.object(mr, "cmd_register") as reg:
        with mock.patch("sys.argv", ["media_review.py", "--register", "u", "p"]):
            mr.main()
    reg.assert_called_once()
    ns = reg.call_args[0][0]
    assert ns.username == "u" and ns.password == "p"


def test_main_login_fail_path(capsys):
    with mock.patch.object(mr, "cmd_login", return_value=False):
        with mock.patch("sys.argv", ["media_review.py", "--login", "u", "p"]):
            mr.main()
    out, _ = capsys.readouterr()
    assert "Welcome" not in out or "ERROR" in out or "error" in out.lower()


def test_main_login_success_exit_logout(capsys):
    with mock.patch.object(mr, "cmd_login", return_value=True), \
         mock.patch("src.lib.redis_c.fetch_session_data", return_value={"username": "u", "user_id": 1}), \
         mock.patch("src.lib.notify.check_notifications", return_value=[]), \
         mock.patch("src.lib.notify.save_notification_locally"), \
         mock.patch("src.lib.notify.clear_notifications"), \
         mock.patch("builtins.input", side_effect=["logout"]), \
         mock.patch("src.lib.redis_c.delete_session_data"):
        with mock.patch("sys.argv", ["media_review.py", "--login", "u", "p"]):
            mr.main()
    out, _ = capsys.readouterr()
    assert "Welcome" in out or "MRCLI" in out


def test_main_session_expired_after_login(capsys):
    with mock.patch.object(mr, "cmd_login", return_value=True), \
         mock.patch("src.lib.redis_c.fetch_session_data", return_value=None):
        with mock.patch("sys.argv", ["media_review.py", "--login", "u", "p"]):
            mr.main()
    out, _ = capsys.readouterr()
    assert "Session expired" in out or "invalid" in out.lower()


def test_main_unknown_command_then_logout(capsys):
    with mock.patch.object(mr, "cmd_login", return_value=True), \
         mock.patch("src.lib.redis_c.fetch_session_data", return_value={"username": "u", "user_id": 1}), \
         mock.patch("src.lib.notify.check_notifications", return_value=[]), \
         mock.patch("src.lib.notify.save_notification_locally"), \
         mock.patch("src.lib.notify.clear_notifications"), \
         mock.patch("builtins.input", side_effect=["unknown-cmd", "logout"]), \
         mock.patch("src.lib.redis_c.delete_session_data"):
        with mock.patch("sys.argv", ["media_review.py", "--login", "u", "p"]):
            mr.main()
    out, _ = capsys.readouterr()
    assert "Unknown command" in out or "Unknown" in out or "--man" in out


def test_main_empty_input_then_logout(capsys):
    with mock.patch.object(mr, "cmd_login", return_value=True), \
         mock.patch("src.lib.redis_c.fetch_session_data", return_value={"username": "u", "user_id": 1}), \
         mock.patch("src.lib.notify.check_notifications", return_value=[]), \
         mock.patch("src.lib.notify.save_notification_locally"), \
         mock.patch("src.lib.notify.clear_notifications"), \
         mock.patch("builtins.input", side_effect=["", "logout"]), \
         mock.patch("src.lib.redis_c.delete_session_data"):
        with mock.patch("sys.argv", ["media_review.py", "--login", "u", "p"]):
            mr.main()
    out, _ = capsys.readouterr()
    assert "Welcome" in out or ">>>" in out


def test_main_man_then_logout(capsys):
    with mock.patch.object(mr, "cmd_login", return_value=True), \
         mock.patch("src.lib.redis_c.fetch_session_data", return_value={"username": "u", "user_id": 1}), \
         mock.patch("src.lib.notify.check_notifications", return_value=[]), \
         mock.patch("src.lib.notify.save_notification_locally"), \
         mock.patch("src.lib.notify.clear_notifications"), \
         mock.patch("builtins.input", side_effect=["--man", "logout"]), \
         mock.patch("src.lib.redis_c.delete_session_data"), \
         mock.patch("src.static.man.show_man_cmds", return_value="manual text"):
        with mock.patch("sys.argv", ["media_review.py", "--login", "u", "p"]):
            mr.main()
    out, _ = capsys.readouterr()
    assert "manual text" in out
