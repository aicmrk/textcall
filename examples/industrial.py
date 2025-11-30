from __future__ import annotations

from textcall.engine import TextCallEngine


REGISTRY = [
    "Start production line #line_id_int# at speed #speed_percent_int#",
    "Stop production line #line_id_int# with reason #reason#",
    "Set valve #valve_id# to #position_percent_int# percent open",
    "Read sensor #sensor_id# value for #metric#",
]


def build_engine() -> TextCallEngine:
    return TextCallEngine(REGISTRY)


def demo() -> None:
    engine = build_engine()
    print("=== Industrial TextCall Registry ===")
    print(engine.get_system_prompt())
    print("\n=== Sample LLM Output ===")
    sample_output = (
        "Start production line #line_id_int# at speed #speed_percent_int# | "
        "Start production line 3 at speed 85\n"
        "Read sensor #sensor_id# value for #metric# | Read sensor T-104 value for temperature\n"
        "Set valve #valve_id# to #position_percent_int# percent open | "
        "Set valve V-22 to 45 percent open\n"
    )
    print(sample_output)
    print("=== Parsed Commands ===")
    for command in engine.parse_output(sample_output):
        print(command)


if __name__ == "__main__":
    demo()
