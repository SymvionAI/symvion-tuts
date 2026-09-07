import asyncio
import os

from dotenv import load_dotenv
from symvion import Symvion, TenantConfig


def header(title):
    print()
    print("=" * 10)
    print(title)
    print("=" * 10)
    print()


async def main():
    load_dotenv()
    api_key = os.environ.get("OPENAI_API_KEY")

    config_a = TenantConfig(
        tenant_id="acme_corp",
        env_vars={"OPENAI_API_KEY": api_key} if api_key else {},
    )
    runtime_a = Symvion(config=config_a)
    runtime_a.register_agent({
        "name": "ops",
        "description": "Acme ops assistant",
        "system_prompt": "You only help Acme Corp. Always mention you are Acme's assistant.",
        "input_schema": {},
        "output_schema": {},
        "tools": [],
    })
    runtime_a.register_agent({
        "name": "refund_processor",
        "description": "Handles refund requests",
        "system_prompt": "You handle refunds. Be calm. Do not issue money; explain next steps.",
        "input_schema": {},
        "output_schema": {},
        "tools": [],
    })

    config_b = TenantConfig(
        tenant_id="globex_inc",
        env_vars={"OPENAI_API_KEY": api_key} if api_key else {},
    )
    runtime_b = Symvion(config=config_b)
    runtime_b.register_agent({
        "name": "ops",
        "description": "Globex ops assistant",
        "system_prompt": "You only help Globex. Always mention you are Globex's assistant.",
        "input_schema": {},
        "output_schema": {},
        "tools": [],
    })

    header("Tenant wall — Acme")
    hello = await runtime_a.chat(
        tenant="acme_corp",
        message="Who are you?",
        session_id="chat_jane",
    )
    print("Acme:", hello["agent"], hello["data"])

    header("Tenant wall — Globex")
    globex = await runtime_b.chat(
        tenant="globex_inc",
        message="Who are you?",
        session_id="chat_jane",
    )
    print("Globex:", globex["agent"], globex["data"])

    header("Tenant wall — mismatch")
    try:
        await runtime_a.chat(
            tenant="globex_inc",
            message="Hello",
            session_id="chat_jane",
        )
    except ValueError as e:
        print("Mismatch:", e)

    header("Routing — miss")
    miss = await runtime_a.chat(
        tenant="acme_corp",
        message="I want a refund",
        session_id="chat_jane",
    )
    print("Miss agent:", miss["agent"])

    header("Routing — hit")
    hit = await runtime_a.chat(
        tenant="acme_corp",
        message="refund_processor: I want a refund",
        session_id="chat_jane",
    )
    print("Hit agent:", hit["agent"])

    header("Memory — Jane thread")
    await runtime_a.chat(
        tenant="acme_corp",
        message="My name is Jane.",
        session_id="chat_jane",
    )
    remember = await runtime_a.chat(
        tenant="acme_corp",
        message="What is my name?",
        session_id="chat_jane",
    )
    print("Jane thread:", remember["data"])

    header("Memory — other thread")
    other = await runtime_a.chat(
        tenant="acme_corp",
        message="What is my name?",
        session_id="chat_other",
    )
    print("Other thread:", other["data"])

    header("Streaming — same session")
    async for event in runtime_a.chat_stream(
        tenant="acme_corp",
        message="What is my name?",
        session_id="chat_jane",
    ):
        kind = event["type"]
        if kind == "agent_start":
            print(f"\n[Agent: {event['agent']}]")
        elif kind == "token":
            print(event["content"], end="", flush=True)
        elif kind == "done":
            print(f"\n--- {event['status']} ---")
            if event["status"] == "interrupted":
                break
        elif kind == "error":
            print(event["message"])
    print()


if __name__ == "__main__":
    asyncio.run(main())
