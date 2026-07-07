"""AgentSpec — declarative description of an agent. Files in /agents/ are just these."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable

# verify contract: (invoke_result, backend) -> (ok, evidence). Ground truth from the
# environment, never the model's words.
Verifier = Callable[[dict, Any], tuple[bool, str]]


@dataclass
class AgentSpec:
    name: str
    system_prompt: str
    description: str = ""  # how a PARENT agent picks this spec as a subagent
    model: str = "anthropic:claude-sonnet-4-5"
    tools: list[Any] = field(default_factory=list)
    backend: str = "state"  # "state" | "local:<dir>" | "daytona"
    approve: list[str] = field(default_factory=list)  # tools gated by a human (HITL)
    deny: list[str] = field(default_factory=list)  # tools hard-blocked by policy
    subagents: list[AgentSpec] = field(default_factory=list)
    skills: list[str] = field(default_factory=list)  # backend paths holding SKILL.md folders
    verify: Verifier | None = None
    compaction: tuple[int, int] | None = None  # (trigger_msgs, keep_msgs)
    checkpoint: bool = True  # sqlite persistence -> resumable threads
    max_attempts: int = 2  # verify-retry budget
