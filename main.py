from symvion import AgentRegistration, Symvion, TenantConfig
import asyncio
import os

from dotenv import load_dotenv

from agents.custom_agent import CustomAgent
from tools.custom_tool import multiply_and_add

async def main():
    load_dotenv()

    config = TenantConfig(
        env_vars={"OPENAI_API_KEY": os.environ.get("OPENAI_API_KEY")},
        tenant_id="acme-corp",
        llm_provider="openai",
        llm_config={"model": "gpt-4", "temperature": 0.7},
        router_type="llm",
        iam_policies={
            "user": ["multiply_and_add"],
            "tenant_admin": ["*"],
        },
    )

    runtime = Symvion(config)
    runtime.register_agent(
        AgentRegistration(
            name="math",
            description="Uses multiply_and_add to multiply two numbers and add a third.",
            system_prompt=(
                "You are a math assistant. When the user asks to multiply and add numbers, "
                "you must call the multiply_and_add tool. Do not compute the result yourself."
            ),
            tools=["multiply_and_add"],
        )
    )

    runtime.register_agent({
        "name": "custom",
        "agent_class": CustomAgent,
        "description": "A simple agent that can perform custom tasks.",
        "system_prompt": (
            "You are a custom assistant. When the user asks to perform custom tasks, "
            "you must call the custom tool. Do not compute the result yourself."
        ),
        "tools": [],
    })

    print("Symvion AI Runtime Initialized.")
    print("-" * 30)

    response = await runtime.chat(
        tenant="acme-corp",
        session_id="session-math-4",
        message="Use the multiply_and_add tool to multiply 2 and 3 and add 4",
    )

    print(f"Agent: {response['agent']}")
    print(f"Agent Response: {response['data']}")


if __name__ == "__main__":
    asyncio.run(main())
