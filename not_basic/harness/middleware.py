"""Middlewares — pre/post hooks around every tool call, plus compaction.

This is baby_harness's MIDDLEWARE list grown up: hooks wrap the loop instead of
being bolted after it.
"""

import time

from langchain.agents.middleware.types import AgentMiddleware

from deepagents.middleware import SummarizationMiddleware


class ToolLog(AgentMiddleware):
    """pre-tool: log the call. post-tool: log timing + truncated result.
    Both sync and async hooks: terminal runs invoke(), langgraph dev ainvoke()s."""

    def _pre(self, request):
        print(f"  [tool >] {request.tool_call['name']}({str(request.tool_call['args'])[:60]})")
        return time.perf_counter()

    def _post(self, t, result):
        out = str(getattr(result, "content", result)).replace("\n", " ")
        print(f"  [tool <] {time.perf_counter() - t:4.1f}s  {out[:70]}")
        return result

    def wrap_tool_call(self, request, handler):
        t = self._pre(request)
        return self._post(t, handler(request))

    async def awrap_tool_call(self, request, handler):
        t = self._pre(request)
        return self._post(t, await handler(request))


class Compaction(SummarizationMiddleware):
    """Built-in engine, distinct class name -> stacks beside the default one."""


def compaction(model: str, backend, trigger: int, keep: int) -> Compaction:
    # evicted history is offloaded to the backend before summarizing
    return Compaction(model=model, backend=backend,
                      trigger=("messages", trigger), keep=("messages", keep))
