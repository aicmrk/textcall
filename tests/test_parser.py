import pytest

from textcall.exceptions import ParseException
from textcall.parser import DiffParser


def test_extract_basic_slots():
    parser = DiffParser()
    template = "Send email to #recipient# with subject #subject#"
    filled = "Send email to Boss with subject the delay"
    assert parser.extract(template, filled) == {"recipient": "Boss", "subject": "the delay"}


def test_extract_with_slots_at_edges_and_adjacent():
    parser = DiffParser()
    template = "#greeting#, #name#! Version: #major##minor#"
    filled = "Hello, Ada! Version: 3.11"
    assert parser.extract(template, filled) == {
        "greeting": "Hello",
        "name": "Ada",
        "major": "",
        "minor": "3.11",
    }


def test_extract_handles_special_characters():
    parser = DiffParser()
    template = "Path: [#filepath#] (safe)"
    filled = "Path: [/tmp/data.csv] (safe)"
    assert parser.extract(template, filled) == {"filepath": "/tmp/data.csv"}


def test_extract_without_slots_requires_exact_match():
    parser = DiffParser()
    template = "Static text only"
    assert parser.extract(template, "Static text only") == {}
    with pytest.raises(ParseException):
        parser.extract(template, "Static text only with change")


def test_extract_raises_on_mismatch():
    parser = DiffParser()
    template = "Order #item# by #date#"
    with pytest.raises(ParseException):
        parser.extract(template, "Order just item today")
