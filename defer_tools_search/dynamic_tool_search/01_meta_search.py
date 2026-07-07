"""V1 — Meta-search with exactly THREE bound tools (your design).

The model NEVER sees the 16 real tools. It only gets:
    1. search_tools(query)      -> discover candidates (name + description)
    2. get_tool_schema(name)    -> full arg schema for one tool
    3. execute_tool(name, args) -> dispatch into the registry

Context cost is constant (3 tool schemas) no matter how big the catalog gets.
Trade-off vs V2: model can't natively "call" a real tool, so arg validation is
on us at execute time, and every real call costs an extra hop (search/schema).

Run: uv run projects/dynamic_tool_search/01_meta_search.py
"""

import json
from typing import Any

from dotenv import load_dotenv

load_dotenv("../../.env")

from langchain.agents import create_agent
from langchain.tools import tool

from registry import BY_NAME, search_registry


@tool
def search_tools(query: str) -> str:
    """Search the tool catalog by keywords. Returns matching tool names + descriptions.

    ALWAYS call this first — you do not know the catalog contents.
    """
    hits = search_registry(query)
    if not hits:
        return "No tools matched. Try different keywords."
    return "\n".join(f"- {t.name}: {t.description}" for t in hits)


@tool
def get_tool_schema(name: str) -> str:
    """Get the JSON argument schema for a tool found via search_tools."""
    t = BY_NAME.get(name)
    if t is None:
        return f"Unknown tool '{name}'. Use search_tools first."
    return json.dumps({"name": t.name, "description": t.description, "args": t.args})


@tool
def execute_tool(name: str, arguments: dict[str, Any]) -> str:
    """Execute a catalog tool by name with a JSON arguments object matching its schema.

    NOTE: param can't be named `args` — pydantic's function-schema inference
    reserves args/kwargs and silently renames it to v__args, breaking the call.
    """
    t = BY_NAME.get(name)
    if t is None:
        return f"Unknown tool '{name}'. Use search_tools first."
    try:
        return str(t.invoke(arguments))  # StructuredTool validates against its schema
    except Exception as e:
        return f"ERROR: {e}. Check the schema with get_tool_schema('{name}')."


agent = create_agent(
    model="anthropic:claude-haiku-4-5-20251001",
    tools=[search_tools, get_tool_schema, execute_tool],
    system_prompt=(
        "You have access to a large tool catalog, but only through three meta tools. "
        "Protocol: search_tools to discover -> get_tool_schema to learn args -> "
        "execute_tool to run. Never guess tool names or argument shapes."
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
    print("=== final ===")
    print(result["messages"][-1].content)
