from __future__ import annotations

import re
from typing import Dict, List, Pattern

from textcall.exceptions import ParseException


class DiffParser:
    """Diff-based parser that extracts slot values from filled templates."""

    slot_pattern: Pattern[str] = re.compile(r"#([a-zA-Z0-9_]+)#")

    def extract(self, template: str, filled: str) -> Dict[str, str]:
        slots = self.slot_pattern.findall(template)
        if not slots:
            if template == filled:
                return {}
            raise ParseException("Template without slots must match filled text exactly.")
        pattern = self._build_pattern(template, slots)
        matcher = re.compile(pattern, re.DOTALL)
        match = matcher.match(filled)
        if match is None:
            raise ParseException("Filled text does not match the template structure.")
        values = list(match.groups())
        return dict(zip(slots, values))

    def _build_pattern(self, template: str, slots: List[str]) -> str:
        parts: List[str] = []
        last_index = 0
        for match in self.slot_pattern.finditer(template):
            static_text = template[last_index:match.start()]
            parts.append(re.escape(static_text))
            parts.append("(.*?)")
            last_index = match.end()
        trailing_text = template[last_index:]
        parts.append(re.escape(trailing_text))
        return "^" + "".join(parts) + "$"
