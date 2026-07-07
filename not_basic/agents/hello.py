"""Hello world on the harness: 6-line spec, full machinery underneath.

Shows: sqlite persistence, tool logging middleware, HITL guardrail on file writes.
Run from repo root:  uv run python -m not_basic.agents.hello
(fresh demo: rm workspace/harness.db - otherwise the thread resumes)
"""

from dotenv import load_dotenv

load_dotenv()

from not_basic.harness import AgentSpec, run

spec = AgentSpec(
    name="hello",
    system_prompt="Be terse.",
    approve=["write_file", "edit_file"],  # human gates every file mutation
)

if __name__ == "__main__":
    run(spec, "Write a haiku about agent harnesses to /haiku.txt, then read it back to me.")
