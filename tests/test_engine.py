import pytest

from textcall.engine import TextCallEngine
from textcall.exceptions import ParseException, SecurityException


def test_parse_output_success_multiple_lines():
    registry = [
        "Schedule meeting with #attendees# on #date# regarding #topic#",
        "Read file #filepath#",
    ]
    engine = TextCallEngine(registry)
    response = (
        "Schedule meeting with #attendees# on #date# regarding #topic# | "
        "Schedule meeting with Ada and Bob on Monday regarding quarterly review\n"
        "Read file #filepath# | Read file /tmp/report.txt\n"
    )
    parsed = engine.parse_output(response)
    assert len(parsed) == 2
    assert parsed[0].params == {
        "attendees": "Ada and Bob",
        "date": "Monday",
        "topic": "quarterly review",
    }
    assert parsed[1].params == {"filepath": "/tmp/report.txt"}


def test_parse_output_rejects_unknown_anchor():
    engine = TextCallEngine(["Known anchor #value#"])
    with pytest.raises(SecurityException):
        engine.parse_output("Unknown anchor #value# | Unknown anchor test")


def test_parse_output_requires_pipe():
    engine = TextCallEngine(["Anchor #slot#"])
    with pytest.raises(ParseException):
        engine.parse_output("Anchor #slot# without separator")


def test_parse_output_rejects_none_response():
    engine = TextCallEngine(["Anchor #slot#"])
    with pytest.raises(ParseException):
        engine.parse_output(None)  # type: ignore[arg-type]
