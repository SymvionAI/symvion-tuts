from typing import Any, Dict, Optional

from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage
from langchain_core.runnables import RunnableConfig

from symvion.agents.base import BaseAgent
from symvion.core.context import TenantContext
from symvion.tools.base import ToolSafetyWrapper
from symvion.tools.hitl import run_tool_with_hitl
from symvion.utils.helpers import ensure_messages, filter_allowed_tools
from tools.custom_tool import multiply_and_add

class CustomAgent(BaseAgent):
    """
    A simple agent that can perform custom tasks.
    """
    def __init__(self, tenant_id, config, tools=None):
        super().__init__(tenant_id, config)
        self.name = config.get("name", "custom")
        self.description = config.get(
            "description",
            "A simple agent that can perform custom tasks.",
        )
        self.system_prompt = config.get(
            "system_prompt",
            "You are a custom assistant. When the user asks to perform custom tasks, "
            "you must call the custom tool. Do not compute the result yourself.",
        )
        self.tools = tools or []

    async def execute(
        self,
        context: TenantContext,
        input_data: Dict[str, Any],
        tools: Optional[Any] = None,
        config: Optional[RunnableConfig] = None,
    ) -> Dict[str, Any]:
        message = input_data.get("message", "")
        history = input_data.get("history", [])

        allowed_tools = filter_allowed_tools(context, self.tools)
        llm_with_tools = self.llm.bind_tools(allowed_tools) if allowed_tools else self.llm

        messages = [SystemMessage(content=self.system_prompt)]
        messages.extend(ensure_messages(history[-5:]))
        messages.append(HumanMessage(content=message))

        response = None
        usage = {}
        async for chunk in llm_with_tools.astream(messages, config=config):
            if response is None:
                response = chunk
            else:
                response += chunk
            if hasattr(chunk, "usage_metadata") and chunk.usage_metadata:
                usage = chunk.usage_metadata

        tools_called = False
        if getattr(response, "tool_calls", None):
            import json

            tools_called = True
            messages.append(response)
            for tool_call in response.tool_calls:
                tool_name = tool_call["name"]
                tool_args = dict(tool_call.get("args") or {})
                call_id = tool_call.get("id", f"call_{tool_name}")
                matched_tool = next((t for t in allowed_tools if t.name == tool_name), None)

                async def _exec(name=tool_name, **kwargs):
                    iam = context.metadata.get("iam_policies")
                    fn = next((t for t in allowed_tools if t.name == name), None)
                    if fn is None:
                        return f"Error: Tool {name} not found"
                    t_func = getattr(fn, "func", fn)
                    if hasattr(t_func, "func"):
                        t_func = t_func.func
                    return await ToolSafetyWrapper.invoke(
                        t_func, context, name, kwargs or {}, iam_policies=iam
                    )

                result = await run_tool_with_hitl(
                    tool_name=tool_name,
                    tool_args=tool_args,
                    call_id=call_id,
                    execute=_exec,
                    config=config,
                    tool=matched_tool,
                )
                messages.append(
                    ToolMessage(
                        content=json.dumps(result) if not isinstance(result, str) else result,
                        tool_call_id=tool_call["id"],
                    )
                )

            response = None
            async for chunk in self.llm.astream(messages, config=config):
                if response is None:
                    response = chunk
                else:
                    response += chunk
                if hasattr(chunk, "usage_metadata") and chunk.usage_metadata:
                    usage = chunk.usage_metadata

        if hasattr(response, "usage_metadata") and response.usage_metadata:
            usage = response.usage_metadata

        return {
            "agent_response": response.content,
            "agent_type": self.name,
            "token_usage": usage,
            "tools_called": tools_called,
        }
