import pytest

from textcall.exceptions import RegistryException
from textcall.registry import TemplateRegistry


def test_registry_rejects_empty_and_duplicates():
    with pytest.raises(RegistryException):
        TemplateRegistry([])
    with pytest.raises(RegistryException):
        TemplateRegistry(["Anchor #one#", "Anchor #one#"])


def test_registry_contains_and_preserves_templates():
    registry = TemplateRegistry(["First #a#", "Second #b#"])
    assert "First #a#" in registry
    assert "Missing #x#" not in registry
    assert registry.templates == ["First #a#", "Second #b#"]
