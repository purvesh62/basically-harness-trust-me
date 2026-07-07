"""Guardrails — per-tool policy. deny = hard block in code; approve = human gate (HITL).

Both sync and async hooks: terminal runs invoke(), langgraph dev ainvoke()s.
"""

from langchain.agents.middleware.types import AgentMiddleware
from langchain_core.messages import ToolMessage
from langgraph.types import interrupt


class DenyTools(AgentMiddleware):
    """Denied tools never execute — the model just gets told no."""

    def __init__(self, denied: list[str]):
        self.denied = set(denied)

    def _blocked(self, request) -> ToolMessage | None:
        name = request.tool_call["name"]
        if name in self.denied:
            print(f"  [guardrail] DENIED {name}")
            return ToolMessage(content=f"GUARDRAIL: tool '{name}' is denied by policy.",
                               tool_call_id=request.tool_call["id"])
        return None

    def wrap_tool_call(self, request, handler):
        return self._blocked(request) or handler(request)

    async def awrap_tool_call(self, request, handler):
        return self._blocked(request) or await handler(request)


class ApproveTools(AgentMiddleware):
    """Gated tools pause for a human BEFORE running. Resume with a plain string —
    'y' approves, anything else rejects and the text becomes feedback to the model.
    (String protocol so any UI works: terminal input, Studio resume box, API.)"""

    def __init__(self, gated: list[str]):
        self.gated = set(gated)

    def _ask(self, request) -> str | None:
        """Returns None to approve, else the rejection feedback."""
        name = request.tool_call["name"]
        if name not in self.gated:
            return None
        answer = str(interrupt(
            f"approve {name}({str(request.tool_call['args'])[:200]})? "
            "y = run it, anything else = reject with feedback"
        )).strip()
        if answer.lower() in ("y", "yes", "approve", "approved", "ok"):
            return None
        print(f"  [guardrail] human REJECTED {name}")
        return answer or "none"

    def _rejection(self, request, feedback: str) -> ToolMessage:
        return ToolMessage(
            content=f"GUARDRAIL: human rejected {request.tool_call['name']}. Feedback: {feedback}",
            tool_call_id=request.tool_call["id"])

    def wrap_tool_call(self, request, handler):
        feedback = self._ask(request)
        return handler(request) if feedback is None else self._rejection(request, feedback)

    async def awrap_tool_call(self, request, handler):
        feedback = self._ask(request)
        return await handler(request) if feedback is None else self._rejection(request, feedback)
