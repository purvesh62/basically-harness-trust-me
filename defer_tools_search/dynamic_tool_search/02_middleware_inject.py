"""V2 — Meta-search that INJECTS real tools into the visible set (ToolSearch style).

Difference vs V1: after search_tools "loads" a tool, the model gets the REAL
tool bound natively on subsequent turns — provider-side schema validation,
no execute_tool dispatch layer, no per-call schema fetch.

Moving parts:
    1. ALL 16 real tools registered with create_agent -> tool node can execute any
    2. custom state channel `loaded_tools` (set-union reducer) -> what's visible
    3. search_tools tool returns Command(update={"loaded_tools": [...]})
    4. middleware wrap_model_call: request.override(tools = search_tools + loaded)

This is exactly how Claude Code's deferred-MCP-tool ToolSearch works.

Run: uv run projects/dynamic_tool_search/02_middleware_inject.py
"""

import json
from typing import Annotated

from dotenv import load_dotenv

load_dotenv("../../.env")

from langchain.agents import create_agent
from langchain.agents.middleware import AgentMiddleware, AgentState, ModelRequest
from langchain.tools import tool
from langchain_core.messages import ToolMessage
from langchain_core.tools import InjectedToolCallId
from langgraph.types import Command
from typing_extensions import NotRequired

from registry import TOOLS, search_registry


def _union(a: list[str] | None, b: list[str] | None) -> list[str]:
    return sorted(set(a or []) | set(b or []))


class ToolSearchState(AgentState):
    loaded_tools: NotRequired[Annotated[list[str], _union]]


@tool
def search_tools(query: str, tool_call_id: Annotated[str, InjectedToolCallId]) -> Command:
    """Search the tool catalog and LOAD matching tools. Loaded tools become
    directly callable on your next turn. Call this before attempting any task."""
    hits = search_registry(query)
    listing = "\n".join(f"- {t.name}: {t.description}" for t in hits) or "no matches"
    return Command(
        update={
            "loaded_tools": [t.name for t in hits],
            "messages": [
                ToolMessage(f"Loaded tools:\n{listing}", tool_call_id=tool_call_id)
            ],
        }
    )


class DynamicToolMiddleware(AgentMiddleware):
    """Visibility filter: model sees search_tools + whatever it has loaded."""

    state_schema = ToolSearchState
    tools = [search_tools]  # registered by the middleware itself

    def wrap_model_call(self, request: ModelRequest, handler):
        loaded = set(request.state.get("loaded_tools", []))
        visible = [
            t for t in request.tools
            if getattr(t, "name", "") in loaded | {"search_tools"}
        ]
        print(f"  [middleware] visible this turn: {sorted(getattr(t, 'name', '?') for t in visible)}")
        return handler(request.override(tools=visible))


agent = create_agent(
    model="anthropic:claude-haiku-4-5-20251001",
    tools=TOOLS,  # full catalog registered for EXECUTION; visibility is filtered
    middleware=[DynamicToolMiddleware()],
    system_prompt=(
        "You start with only search_tools. Discover and load what you need, "
        "then call the loaded tools directly. Never guess capabilities."
    ),
)

if __name__ == "__main__":
    result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": (
                        "1) sha256 of the string 'deepagents' "
                        "2) days between 2024-01-01 and 2024-03-15 "
                        "3) monthly payment on a 300000 loan, 6% annual, 360 months"
                    ),
                }
            ]
        }
    )
    print("=== trace ===")
    for m in result["messages"]:
        for tc in getattr(m, "tool_calls", []) or []:
            print(f"  -> {tc['name']}({json.dumps(tc['args'])[:110]})")
    print("loaded_tools state:", result.get("loaded_tools"))
    print("=== final ===")
    print(result["messages"][-1].content)
