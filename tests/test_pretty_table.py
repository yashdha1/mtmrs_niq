import enum
import pytest
from src.lib.pretty_table import _cell_value, render_pretty_table


class _FakeEnum(enum.Enum):
    A = "a"
    B = "b"


def test_cell_value_none():
    class Obj:
        x = None
    assert _cell_value(Obj(), "x") == ""


def test_cell_value_plain():
    class Obj:
        x = 1
    assert _cell_value(Obj(), "x") == 1


def test_cell_value_enum():
    class Obj:
        e = _FakeEnum.A
    assert _cell_value(Obj(), "e") == "a"


def test_cell_value_missing_attr():
    class Obj:
        pass
    assert _cell_value(Obj(), "y") == ""


def test_render_pretty_table_empty(capsys):
    render_pretty_table([])
    out, _ = capsys.readouterr()
    assert "No data found" in out


def test_render_pretty_table_none(capsys):
    render_pretty_table(None)
    out, _ = capsys.readouterr()
    assert "No data found" in out


def test_render_pretty_table_dict_list(capsys):
    data = [{"media_id": 1, "title": "X", "media_type": "MOVIE", "genre": "Drama", "creator": "Y", "fav": 0}]
    render_pretty_table(data, title="Test")
    out, _ = capsys.readouterr()
    assert "Test" in out
    assert "ID" in out or "media_id" in out or "1" in out
    assert "X" in out


def test_render_pretty_table_custom_columns(capsys):
    data = [{"a": 1, "b": 2}]
    render_pretty_table(data, columns=["a", "b"])
    out, _ = capsys.readouterr()
    assert "1" in out and "2" in out


def test_render_pretty_table_object_rows(capsys):
    """ORM-style rows: list of objects with attributes (no MEDIA_DISPLAY)."""
    class Row:
        def __init__(self, a, b):
            self.a = a
            self.b = b
    data = [Row(1, "x"), Row(2, "y")]
    render_pretty_table(data, columns=["a", "b"])
    out, _ = capsys.readouterr()
    assert "1" in out and "2" in out and "x" in out and "y" in out


def test_render_pretty_table_single_row(capsys):
    data = [{"id": 1, "name": "Only"}]
    render_pretty_table(data)
    out, _ = capsys.readouterr()
    assert "1" in out and "Only" in out


def test_cell_value_enum_none():
    class Obj:
        e = None
    assert _cell_value(Obj(), "e") == ""
