# Dynamic tool search (meta-search over a big tool catalog)

Problem: 100s of tools → binding all of them blows up prompt size + degrades tool choice.
Solution: model starts with meta tool(s) only; real capability discovered per turn.

```
registry.py          FULL catalog: 16 typed fns -> StructuredTool.from_function
                     (tool.args = the "tool schema" piece) + keyword search_registry()

01_meta_search.py    V1 — three fixed meta tools, catalog NEVER bound:
                       search_tools(query) -> names+descriptions
                       get_tool_schema(name) -> tool.args JSON
                       execute_tool(name, arguments) -> BY_NAME[name].invoke(arguments)

02_middleware_inject.py  V2 — ToolSearch style (what Claude Code does):
                       1. ALL real tools registered w/ create_agent (executor knows all)
                       2. state channel loaded_tools (set-union reducer)
                       3. search_tools returns Command(update={"loaded_tools": [...]})
                       4. middleware wrap_model_call: request.override(tools=
                          search_tools + loaded)  -> model SEES only loaded subset
```

Run (from repo root, uses root venv):

```
uv run projects/dynamic_tool_search/01_meta_search.py
uv run projects/dynamic_tool_search/02_middleware_inject.py
```

## V1 vs V2

| | V1 meta-execute | V2 middleware inject |
|---|---|---|
| bound tools | constant 3 | grows as loaded |
| arg validation | ours, at execute time | provider-native |
| extra hops | search + schema before every new tool | search once, then direct calls |
| needs middleware | no | yes (`wrap_model_call` + `state_schema`) |
| catalog can be remote/DB | trivially | needs tools constructible upfront |

