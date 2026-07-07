"""Subagents — any AgentSpec can be spawned as a child of another via the task tool.

Child burns its own context; only its final report returns to the parent thread.
"""


def to_subagent(spec) -> dict:
    return {
        "name": spec.name,
        "description": spec.description or spec.system_prompt[:100],
        "system_prompt": spec.system_prompt,
        "tools": spec.tools,
        "model": spec.model,
    }
