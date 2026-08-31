# my-ai-proj

A small demo of the [Symvion](https://pypi.org/project/symvion/) AI runtime: tenant-scoped agents, IAM-gated tools, and an LLM router (OpenAI GPT-4).

## Setup

1. Create a virtual environment and install dependencies:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

2. Copy `.env` (or create one) and set your OpenAI key:

```
OPENAI_API_KEY=your-key-here
```

## Run

```bash
python main.py
```

This boots the runtime for tenant `acme-corp`, registers two agents, and sends a sample chat that should invoke the `multiply_and_add` tool.

## Layout

| Path | Role |
|------|------|
| `main.py` | Tenant config, agent registration, sample chat |
| `agents/custom_agent.py` | Custom `BaseAgent` with tool calls and HITL |
| `tools/custom_tool.py` | `multiply_and_add` and `search_internal_docs` |

The **math** agent is registered via `AgentRegistration` and is allowed to call `multiply_and_add`. The **custom** agent is a subclass of `BaseAgent` for more control over execution.
