from __future__ import annotations

from dataclasses import dataclass
from typing import List

from textcall.exceptions import ParseException, SecurityException
from textcall.parser import DiffParser
from textcall.registry import TemplateRegistry


@dataclass
class ParsedCommand:
    anchor: str
    filled: str
    params: dict


class TextCallEngine:
    """Engine that exposes the TextCall Copy | Fill protocol."""

    def __init__(self, registry: List[str]) -> None:
        self.registry = TemplateRegistry(registry)
        self.parser = DiffParser()

    def get_system_prompt(self) -> str:
        templates = "\n".join(f"- {template}" for template in self.registry.templates)
        return (
            "You are a TextCall router. Follow the Copy | Fill protocol exactly.\n"
            "Rules:\n"
            "1) Choose anchors only from the registry.\n"
            "2) Output format per line: TEMPLATE_ANCHOR | FILLED_SENTENCE\n"
            "3) Copy the anchor verbatim and only fill slot values.\n"
            "4) Use one line per action; multiple actions are allowed.\n"
            "Registry:\n"
            f"{templates}"
        )

    def parse_output(self, llm_raw_response: str) -> List[ParsedCommand]:
        if llm_raw_response is None:
            raise ParseException("LLM response cannot be None.")
        lines = llm_raw_response.splitlines()
        parsed: List[ParsedCommand] = []
        for line in lines:
            cleaned = line.strip()
            if not cleaned:
                continue
            if "|" not in cleaned:
                raise ParseException("Each line must contain a '|' separating anchor and filled text.")
            anchor_part, filled_part = (part.strip() for part in cleaned.split("|", 1))
            if anchor_part not in self.registry:
                raise SecurityException(f"Anchor not in registry: {anchor_part}")
            params = self.parser.extract(anchor_part, filled_part)
            parsed.append(ParsedCommand(anchor=anchor_part, filled=filled_part, params=params))
        return parsed
