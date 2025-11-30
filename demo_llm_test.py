import os
from typing import Dict, List

import requests
from textcall import TextCallEngine


API_URL = os.getenv("TEXTCALL_DEMO_API_URL", "").strip()
API_KEY = os.getenv("TEXTCALL_DEMO_API_KEY", "").strip()
MODEL_ID = os.getenv("TEXTCALL_DEMO_MODEL_ID", "").strip()
USE_STUB = os.getenv("TEXTCALL_DEMO_STUB", "false").lower() == "true"
REQUEST_TIMEOUT = 10


def call_model(messages: List[Dict[str, str]]) -> str:
    if USE_STUB:
        return (
            "Read file #filepath# | Read file quarterly_report.pdf\n"
            "Schedule meeting with #attendees# on #date# regarding #topic# | "
            "Schedule meeting with Alice and Bob on next Monday regarding the report"
        )
    if not API_URL or not API_KEY or not MODEL_ID:
        raise ValueError("Please set TEXTCALL_DEMO_API_URL, TEXTCALL_DEMO_API_KEY, and TEXTCALL_DEMO_MODEL_ID.")
    payload = {
        "messages": messages,
        "temperature": 0,
        "model": MODEL_ID,
    }
    headers = {
        "Content-Type": "application/json",
        "Authorization": API_KEY,
    }
    response = requests.post(API_URL, headers=headers, json=payload, timeout=REQUEST_TIMEOUT)
    data = response.json()
    if isinstance(data, dict):
        choices = data.get("choices")
        if isinstance(choices, list) and choices:
            choice = choices[0]
            if isinstance(choice, dict):
                message = choice.get("message")
                if isinstance(message, dict):
                    content = message.get("content")
                    if isinstance(content, str):
                        stripped = content.strip()
                        if stripped:
                            return stripped
    return "N"


def build_messages(engine: TextCallEngine) -> list[dict[str, str]]:
    user_prompt = (
        "Please read the file quarterly_report.pdf, and also set up a time next Monday with Alice "
        "and Bob to discuss the report. Return the actions using the required Copy | Fill format."
    )
    return [
        {"role": "system", "content": engine.get_system_prompt()},
        {"role": "user", "content": user_prompt},
    ]


def main() -> None:
    registry = [
        "Schedule meeting with #attendees# on #date# regarding #topic#",
        "Read file #filepath#",
    ]
    engine = TextCallEngine(registry)
    messages = build_messages(engine)
    raw_response = call_model(messages)
    print("LLM raw response:")
    print(raw_response)
    print("\nParsed commands:")
    for command in engine.parse_output(raw_response):
        print(f"{command.anchor} -> {command.params}")


if __name__ == "__main__":
    main()
