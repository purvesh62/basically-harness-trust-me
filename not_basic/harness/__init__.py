"""The harness: everything around the model.

spec        what an agent IS (declarative)
builder     assembles deepagents from a spec
backends    the environment (state / local disk / daytona VM)
persistence sqlite checkpointer - resumable threads
middleware  pre/post tool hooks + compaction
guardrails  deny (code) + approve (human) per tool
subagents   spawn any spec as a child agent
verify      ground truth from the environment
runner      outer loop: invoke -> HITL -> verify -> retry
"""

from .builder import build
from .runner import run
from .spec import AgentSpec

__all__ = ["AgentSpec", "build", "run"]
