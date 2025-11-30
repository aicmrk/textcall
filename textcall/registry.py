from __future__ import annotations

from typing import Iterable, List, Set

from textcall.exceptions import RegistryException


class TemplateRegistry:
    """In-memory registry for template anchors."""

    def __init__(self, templates: Iterable[str]) -> None:
        normalized = [template.strip() for template in templates if template is not None]
        if not normalized:
            raise RegistryException("Registry must contain at least one template.")
        if any(not template for template in normalized):
            raise RegistryException("Templates cannot be empty or whitespace.")
        self._templates: List[str] = normalized
        self._template_set: Set[str] = set(normalized)
        if len(self._template_set) != len(self._templates):
            raise RegistryException("Duplicate templates detected in registry.")

    @property
    def templates(self) -> List[str]:
        return list(self._templates)

    def __contains__(self, template: str) -> bool:
        return template in self._template_set
