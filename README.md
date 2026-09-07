# my-ai-proj

Episode 03 of the [Symvion](https://pypi.org/project/symvion/) series: recap episodes 1–2, then stream the Jane thread with `chat_stream()`.

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Set your OpenAI key in `.env`:

```
OPENAI_API_KEY=your-key-here
```

## Run

All three proofs, with separators in the terminal:

```bash
python main.py
```

Or one file at a time (each is a full copy of that slice of `main.py`):

```bash
python main_common.py
python main_tenant_wall.py
python main_routing.py
python main_memory.py
```

You should see four proofs:

1. **Tenant wall** — `runtime_a.chat(tenant="globex_inc", ...)` raises `Tenant mismatch. Expected acme_corp, got globex_inc`
2. **Routing** — `"I want a refund"` prints `Miss agent: default`; `"refund_processor: I want a refund"` prints `Hit agent: refund_processor` (keyword routing matches the agent **name**)
3. **Memory** — `chat_jane` remembers Jane; `chat_other` does not
4. **Streaming** — `chat_stream()` on `chat_jane` prints `[Agent: …]`, then tokens, then `--- success ---`

Same `session_id` on Acme and Globex is still two threads: `acme_corp:chat_jane` vs `globex_inc:chat_jane`.

## What changed from episode 2

Episode 2 ended on Jane’s memory. This file keeps those proofs, then asks `"What is my name?"` again through `chat_stream()`. Tokens print as they arrive. If `done.status == "interrupted"`, the loop breaks — HITL comes later.

## What changed from episode 1

Episode 1 was one tenant, one agent, one `chat()`. Episode 2 added a second `Symvion` instance (`globex_inc`), a second Acme agent, and a second session. Router stays keyword (default). Tools and HITL are left for later episodes.

Scaffold extras (`agents/`, `tools/`) are unused in this run.
