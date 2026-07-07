"""LangGraph Studio entrypoints — compiled graphs only, no run().

langgraph dev supplies its own persistence layer, so specs are built with
checkpoint=False here (Studio threads + HITL resume still work — the platform
checkpoints for you). runner.py's verify/retry loop is NOT in play here: Studio
tests the agent graph, the terminal scripts test the full harness.
"""

import asyncio
from dataclasses import replace

from dotenv import load_dotenv

load_dotenv()

from not_basic.harness import build

from not_basic.agents.coder import spec as coder_spec
from not_basic.agents.hello import spec as hello_spec
from not_basic.agents.skilled import spec as skilled_spec

hello, _, _ = build(replace(hello_spec, checkpoint=False))
skilled, _, _ = build(replace(skilled_spec, checkpoint=False))


_coder = None


async def coder():
    # factory -> Daytona sandbox spins only when the coder graph is first used.
    # Memoized: langgraph dev calls the factory on EVERY graph access (schema
    # fetch, each run) — without the cache that leaked a new sandbox per call.
    # Still one sandbox per server process; auto-stops after 1 idle minute.
    # async + to_thread: Daytona create is sync socket IO; on langgraph dev's
    # event loop the blocking detector 500s the graph (Studio then hides it).
    global _coder
    if _coder is None:
        _coder, _, _ = await asyncio.to_thread(build, replace(coder_spec, checkpoint=False))
    return _coder
