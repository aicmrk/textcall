from __future__ import annotations

from textcall.engine import TextCallEngine


REGISTRY = [
    "Schedule meeting with #attendees# on #date# regarding #topic#",
    "Calculate #expression#",
    "Write a poem about #topic# in #style# style",
    "Read file #filepath#",
]


def build_engine() -> TextCallEngine:
    return TextCallEngine(REGISTRY)


def demo() -> None:
    engine = build_engine()
    print("=== TextCall System Prompt ===")
    print(engine.get_system_prompt())
    print("\n=== Sample LLM Output ===")
    sample_output = (
        "Read file #filepath# | Read file report.txt\n"
        "Schedule meeting with #attendees# on #date# regarding #topic# | "
        "Schedule meeting with Alice and Bob on next Monday regarding the report findings\n"
        "Calculate #expression# | Calculate (42 * 2) + 10\n"
    )
    print(sample_output)
    print("=== Parsed Commands ===")
    for command in engine.parse_output(sample_output):
        print(command)


if __name__ == "__main__":
    demo()
