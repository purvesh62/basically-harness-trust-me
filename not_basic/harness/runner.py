"""run(spec, task) — the outer loop: build -> invoke -> HITL gate -> verify -> retry."""

from typing import Any

from langgraph.types import Command

from .builder import build
from .verify import check


def _hitl(agent, r: dict, config: Any) -> dict:
    while "__interrupt__" in r:  # guardrailed tools wait here for a human
        print(f"\n[HITL] {r['__interrupt__'][0].value}")
        answer = input("[HITL] > ").strip() or "n"  # same string protocol as the Studio resume box
        r = agent.invoke(Command(resume=answer), config=config)
    return r


def run(spec, task: str, thread_id: str | None = None) -> dict:
    print(f"Agent: {spec.name}   Model: {spec.model}   Backend: {spec.backend}\n")
    agent, backend, cleanup = build(spec)
    try:
        for attempt in range(1, spec.max_attempts + 1):
            config: Any = {"configurable": {"thread_id": f"{thread_id or spec.name}-a{attempt}"}}
            r = agent.invoke({"messages": [{"role": "user", "content": task}]}, config=config)
            r = _hitl(agent, r, config)

            print(f"\nmodel says: {r['messages'][-1].text.strip()[:300]}")
            ok, evidence = check(spec, r, backend)
            print(f"verify: {'PASS' if ok else 'FAIL'} - {evidence}")
            if ok or attempt == spec.max_attempts:
                return r
            print("\n[harness] verify failed - retrying on a fresh thread\n")
        return r
    finally:
        cleanup()
