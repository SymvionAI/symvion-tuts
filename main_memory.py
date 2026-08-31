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
    print()


if __name__ == "__main__":
    asyncio.run(main())
