"""Coding agent on the harness: disposable Daytona VM, reviewer subagent, verified.

Shows: daytona backend (no HITL needed - blast radius is the VM), subagent
spawning, compaction, verify = actually rerunning the tests in the sandbox.
Run:  uv run python -m agents.coder
"""

from dotenv import load_dotenv

load_dotenv()

from not_basic.harness import AgentSpec, run


def tests_pass(result, backend):
    r = backend.execute("cd /home/daytona && python3 test_rle.py")
    return r.exit_code == 0, f"reran tests in sandbox: exit {r.exit_code} - {r.output.strip()[-60:]}"


reviewer = AgentSpec(
    name="code-reviewer",
    description="Reviews Python files already written in the sandbox; give it file paths.",
    system_prompt=("Read the given files and return a 3-bullet review: correctness, "
                   "style, one improvement. Be blunt."),
)

spec = AgentSpec(
    name="coder",
    system_prompt=("Terse coding agent inside a disposable Linux sandbox - file tools and "
                   "execute run there. Use absolute paths under /home/daytona. "
                   "Verify your work by running it."),
    backend="daytona",
    subagents=[reviewer],
    verify=tests_pass,
    compaction=(24, 6),
)

if __name__ == "__main__":
    run(spec, ("Write /home/daytona/rle.py with run-length encode/decode functions and "
               "/home/daytona/test_rle.py with plain asserts (incl. round-trip) ending with "
               "print('ALL TESTS PASSED'). Run the tests until they pass, then delegate a "
               "review of both files to code-reviewer and report its verdict."))
