from __future__ import annotations

from textcall.engine import TextCallEngine


REGISTRY = [
    "Select dataset #dataset_name#",
    "Filter dataset where #filter_expression#",
    "Aggregate metric #metric_name# using #aggregation# over #time_range# grouped by #group_keys#",
    "Return analytics result as #output_style#",
]


def build_engine() -> TextCallEngine:
    return TextCallEngine(REGISTRY)


def demo() -> None:
    engine = build_engine()
    print("=== Analytics TextCall Registry ===")
    print(engine.get_system_prompt())
    print("\n=== Sample LLM Output ===")
    sample_output = (
        "Select dataset #dataset_name# | Select dataset events_30d\n"
        "Filter dataset where #filter_expression# | Filter dataset where user_status = 'active'\n"
        "Aggregate metric #metric_name# using #aggregation# over #time_range# grouped by #group_keys# | "
        "Aggregate metric session_length using avg over last 30 days grouped by country, device_type\n"
        "Return analytics result as #output_style# | Return analytics result as a compact table\n"
    )
    print(sample_output)
    print("=== Parsed Commands ===")
    for command in engine.parse_output(sample_output):
        print(command)


if __name__ == "__main__":
    demo()
