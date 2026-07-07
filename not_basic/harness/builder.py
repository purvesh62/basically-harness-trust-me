"""build(spec) -> compiled agent. The whole harness assembled in one place."""

from deepagents import create_deep_agent

from .backends import make_backend
from .guardrails import ApproveTools, DenyTools
from .middleware import ToolLog, compaction
from .persistence import sqlite_checkpointer
from .subagents import to_subagent


def build(spec):
    backend, cleanup = make_backend(spec.backend)

    mw = []  # guardrails first: earlier middleware wraps outer, so gates run before logging
    if spec.deny:
        mw.append(DenyTools(spec.deny))
    if spec.approve:
        mw.append(ApproveTools(spec.approve))  # needs a checkpointer (ours or the platform's)
    mw.append(ToolLog())
    if spec.compaction:
        mw.append(compaction(spec.model, backend, *spec.compaction))

    agent = create_deep_agent(
        model=spec.model,
        tools=spec.tools,
        system_prompt=spec.system_prompt,
        backend=backend,
        middleware=mw,
        subagents=[to_subagent(s) for s in spec.subagents] or None,
        skills=spec.skills or None,  # SKILL.md folders, read through the backend
        checkpointer=sqlite_checkpointer() if spec.checkpoint else None,
        name=spec.name,
    )
    return agent, backend, cleanup
