# TextCall Protocol (TCP)

TextCall is an LLM-native tool-calling protocol built on deterministic text templates instead of fragile JSON schemas.  
Its long-term mission is clear: **make traditional JSON function calling obsolete**.

Rather than asking the model to hallucinate perfect JSON, TextCall turns tool calling into a simple, robust operation:

- The model **copies a natural-language template** (the “anchor”).
- It **fills the `#slots#` with free text**.
- The engine **parses the filled text into a safe command** you can route to real code.

No JSON juggling, no schema babysitting, no brittle post-processing.

## Why TextCall (and why it is different)

TextCall is designed as a drop-in mental model replacement for function calling, optimized for production agents and tools:

- **Deterministic Copy | Fill** – the model only selects an anchor and fills slots; parsing is deterministic, not probabilistic.
- **Ultra-low token cost** – anchors are short sentences, not huge JSON schemas.
- **Registry whitelisting** – every call must target a known anchor; hallucinated tools are rejected upfront.
- **Unlimited registry size** – you can fit hundreds of anchors into context without overwhelming the model.
- **Human-first design** – the same anchors that models use double as readable documentation for humans.
- **Model & vendor agnostic** – works with any LLM that can follow a simple text contract, not just providers with a special “function call” API.

TextCall is not “another wrapper around function calling”.  
It is a **protocol that treats tool calling as text**, making it portable across models and stacks.

## JSON Function Calling Pain Points

Traditional JSON-based function calling has well-known sharp edges that TextCall avoids by design.  
Here are some of the recurring pain points:

1. **Brittle JSON formatting**
   - The model often returns almost-correct JSON: extra commas, comments, trailing text, or partial objects.
   - You end up writing fragile JSON repair code or regexes that break on edge cases.
   - Multi-step calls (arrays of calls) become especially chaotic as payloads grow.
   - **With TextCall**: the model only needs to copy an anchor line and fill slots in natural language. Parsing is robust and fully deterministic.

2. **Schema bloat & token waste**
   - Every tool needs a verbose JSON schema, often dozens of lines each.
   - Large tools or many tools quickly consume context and increase latency/cost.
   - Updating schemas requires keeping code, docs, and prompts in sync.
   - **With TextCall**: each tool is one concise sentence anchor. Hundreds of tools fit into context with minimal token overhead.

3. **Hallucinated tools & unsafe arguments**
   - Models invent new function names or call tools that do not exist in your backend.
   - Poorly typed or mis-ordered arguments slip through until runtime.
   - Input validation must be fully re-done on the server side anyway.
   - **With TextCall**: the registry whitelist enforces which anchors are allowed; anything outside the registry is rejected before hitting your code.

4. **Rigid types, weak semantics**
   - JSON schemas capture structure but not meaning (“`string`” can be anything).
   - Semantically rich constraints (date ranges, business rules) leak into ad-hoc logic scattered in your codebase.
   - **With TextCall**: semantics live in human-readable anchors and slot names (`#date_iso8601#`, `#percent_int#`, `#email_address#`), making intent obvious in logs and prompts.

5. **Vendor lock-in & protocol mismatch**
   - Each provider has its own flavor of function calling and response structure.
   - Migrating across models means rewriting both prompts and tool plumbing.
   - **With TextCall**: the protocol is pure text. The same registry and prompt format travel across providers and models.

TextCall directly targets these pain points with a protocol that is deliberately **simple, composable, and language-agnostic**.

## How TextCall Solves It

- **Text-first protocol** – tools are described as natural-language anchors, not JSON schemas.
- **Copy | Fill contract** – the model copies one of the anchors verbatim and only fills the `#slots#`.
- **Deterministic parsing** – anchors are compiled into robust regexes; parsing is 100% predictable.
- **Security by construction** – only anchors from the registry can be used; unknown anchors trigger a `SecurityException`.
- **Observability built in** – logs show readable sentences, not opaque blobs of JSON.

In other words: TextCall keeps the **semantics in text** and the **structure in the engine**, rather than forcing the model to generate both perfectly.

## Function Calling vs. TextCall

| Feature | OpenAI Function Call | TextCall (Anchor Protocol) |
| --- | --- | --- |
| Definition | JSON Schema (Code) | Natural Language (Human) |
| Token Cost | High (Structure overhead) | Ultra Low (Semantic density) |
| Mechanism | Generation (Open-ended) | Selection + Filling (Constrained) |
| Safety | Low (Can hallucinate args) | High (Registry whitelist enforced) |
| Context | Limited (Max ~50 tools) | Unlimited (Can fit 500+ tools) |
| Portability | Provider-specific API | Pure text, model/vendor agnostic |
| Debuggability | JSON blobs in logs | Human-readable sentences |

The goal is not to decorate existing function calling.  
The goal is to **replace it** with something simpler and more robust.

## Architecture

- `DiffParser`: escapes the anchor, replaces `#slot#` with non-greedy captures, and maps captured groups to slot names.
- `TemplateRegistry`: validates anchors, prevents duplicates, and exposes membership checks.
- `TextCallEngine`: builds the system prompt, enforces the registry whitelist, and parses Copy | Fill lines into `ParsedCommand`.

This architecture keeps your **tooling logic** in Python while letting the **LLM interact purely through text**.

## Installation

```bash
pip install -e .
```

Requires Python 3.8+.

## Quickstart

At a high level:

- Define a registry of natural-language anchors with `#slots#`.
- Create a `TextCallEngine` with that registry.
- Send the engine’s system prompt to your LLM.
- Receive Copy | Fill lines from the model and parse them into commands.

```python
from textcall import TextCallEngine

registry = [
    "Schedule meeting with #attendees# on #date# regarding #topic#",
    "Read file #filepath#",
]
engine = TextCallEngine(registry)

print(engine.get_system_prompt())

llm_output = (
    "Read file #filepath# | Read file quarterly_report.pdf\n"
    "Schedule meeting with #attendees# on #date# regarding #topic# | "
    "Schedule meeting with Alice and Bob on next Monday regarding the report\n"
)

for command in engine.parse_output(llm_output):
    print(command.anchor, command.params)
```

You now have **structured, typed commands** without ever asking the model to emit JSON.

### LLM Quickstart (env-based, secrets hidden)

`demo_llm_test.py` shows how to send the TextCall system prompt to any chat-completions API without hardcoding credentials or endpoints:

```bash
export TEXTCALL_DEMO_API_URL="https://your-llm-endpoint.example.com/v1/chat/completions"
export TEXTCALL_DEMO_API_KEY="Bearer your-token"
export TEXTCALL_DEMO_MODEL_ID="your-model-id"
python demo_llm_test.py
```

For offline exploration (no network or creds), you can stub the LLM response:

```bash
TEXTCALL_DEMO_STUB=true python demo_llm_test.py
```

## Copy | Fill Prompt Contract

- Format per line: `TEMPLATE_ANCHOR | FILLED_SENTENCE`
- Copy the anchor verbatim; only fill values for `#slots#`.
- Multiple lines allowed for multi-step intents.
- Any anchor outside the registry triggers a `SecurityException`.

## Examples

- `examples/personal_assistant.py`: universal assistant (meeting scheduling, calculation, creative writing, file IO).
- `examples/data_analyst.py`: analytics decomposition (select, filter, aggregate, return).
- `examples/industrial.py`: industrial control (lines, valves, sensors).

Run any example directly to see the prompt, a sample LLM output, and parsed commands.

## Universal Applicability Strategy

TextCall is intended as a universal replacement for JSON function calling across office automation, analytics, industrial control, and more. The protocol supports both implicit typing and large, mixed registries so a single engine instance can safely cover many domains.

### Implicit Typing via Slot Names

Instead of JSON types, TextCall relies on semantic slot names to hint formats and types to both the model and your validators:

- `#date_iso8601#` – hints an ISO date in `YYYY-MM-DD` format.
- `#percent_int#` – hints an integer percentage.
- `#email_address#` – hints an email-style value.

These conventions keep type semantics in human-readable text while still allowing strict validation in your code.

### One Engine, Many Domains

The `examples/personal_assistant.py` demo shows how one `TextCallEngine` instance can span multiple categories simply by expanding the registry:

```text
Office:   Schedule meeting with #attendees# on #date# regarding #topic#
Tools:    Calculate #expression#
Creative: Write a poem about #topic# in #style# style
IO:       Read file #filepath#
```

A single user request such as “Read report.txt and schedule a meeting about it” can produce multiple Copy | Fill lines – one per intent – which the engine parses into separate, deterministic commands.

### Decomposing Complex Function Calls

Traditional JSON function calling often bundles a large, abstract operation into one complex schema. TextCall instead encourages breaking these into small, composable anchors that mirror how users naturally describe tasks:

- **Workflow orchestration** – `Plan workflow for #goal# with constraints #constraints#`, `Execute step #step_index_int# using tool #tool_name# with input #input_payload#`, `Summarize workflow result for #goal# as #summary#`.
- **Analytics queries** – `Select dataset #dataset_name#`, `Filter dataset where #filter_expression#`, `Aggregate metric #metric_name# using #aggregation# over #time_range# grouped by #group_keys#`, `Return analytics result as #output_style#`.
- **Multi-tool assistants** – `Read file #filepath#`, `Summarize text for #audience# in #style# style about #topic#`, `Schedule meeting with #attendees# on #date# regarding #topic#`, `Attach document #filepath# to meeting about #topic#`.

Each line stays simple and auditable, while the combination of lines expresses arbitrarily complex behavior without ever requiring the model to construct or manipulate nested JSON.

## Where TextCall Shines

Some concrete scenarios where TextCall is a strong fit:

- **Production agents and copilots** – reduce tool-calling flakiness, simplify logs, and make failures easier to debug.
- **Multi-provider stacks** – keep one tool-calling protocol while you experiment with different LLM vendors.
- **Highly regulated workflows** – guarantee that only whitelisted anchors are executed, and keep a clear, auditable text trace.
- **Industrial / operational systems** – represent operational commands as readable anchors instead of opaque function names.
- **Prompt engineering and testing** – anchors are easy to read, diff, and version control as text specs.

## Testing

```bash
pytest -q
```

## Migration Guide (Function Calling → TextCall)

1. List your tools as natural-language anchors with `#slots#` instead of JSON schemas.
2. Build a `TextCallEngine` with that registry and send `get_system_prompt()` as the system message.
3. Instruct the model to return Copy | Fill lines; parse with `parse_output`.
4. Route `ParsedCommand.anchor` to the corresponding function and map `params` to your call signature.

Tips:
- Encode implicit types in slot names (e.g., `#date_iso8601#`, `#percent_int#`, `#email_address#`).
- Break complex, nested tools into several narrow anchors (plan, execute step, summarize).
- Keep anchors human-readable so logs double as documentation.

## Roadmap

- Streaming parsers for partial outputs.
- Registry loading from YAML and remote stores.
- Rich slot validators (e.g., ISO dates, numeric ranges).

If you are currently relying on JSON function calling, TextCall lets you **incrementally adopt** a protocol whose endgame is simple:

- One text-native way for LLMs to call tools.  
- Portable across models and providers.  
- Simple enough to reason about, robust enough for production.
