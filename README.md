# Basically Harness Trust Me

Why "a model in a loop" isn't an agent - and what a harness adds.

```
basic/       naive.py (model+loop) -> baby_harness.py (logging, retries bolted on)
not_basic/   the real thing: a ~9-file harness on LangGraph deepagents
  harness/   spec, builder, backends, persistence, middleware, guardrails,
             subagents, verify, runner
  agents/    hello, skilled, coder, travel_agent - each just an AgentSpec
```

## The harness, in one breath

An agent is **data** (`AgentSpec`), not code. `build(spec)` assembles it:

- **backends** - where the agent lives: `state` (in-memory, zero risk),
  `local:<dir>` (real disk, jailed), `daytona` (disposable cloud VM)
- **guardrails** - `deny` = hard block in code; `approve` = human-in-the-loop
  gate before the tool runs
- **persistence** - sqlite checkpoints: resume, HITL, fresh-thread retries
- **middleware** - hooks around every tool call (logging, compaction)
- **skills** - SKILL.md folders loaded lazily; edit the .md, behavior changes
- **subagents** - any spec spawnable as a child, own context window
- **verify** - rerun the tests in the environment; never trust the transcript
- **runner** - outer loop: invoke → HITL → verify → retry → cleanup

The model runs the inner loop (pick tool, read result, repeat). The harness
runs the outer loop. The model can lie; the outer loop doesn't care.


## Setup

```bash
uv sync                          # python >=3.13, deps incl. langgraph-cli[inmem]
cp .env.sample .env
```

`.env` at repo root:

```
ANTHROPIC_API_KEY=...            # required
DAYTONA_API_KEY=...              # coder agent only (cloud sandbox)
LANGSMITH_API_KEY=...            # Studio only
```

## Run the agents (terminal - full harness: HITL + verify + retry)

```bash
uv run python -m not_basic.agents.hello     # HITL: type y to approve writes
uv run python -m not_basic.agents.skilled   # behavior from a SKILL.md, not the prompt
uv run python -m not_basic.agents.coder     # Daytona VM + subagent + verify/retry
```

Fresh run: `rm workspace/harness.db` (sqlite threads resume otherwise).

## LangGraph Studio

```bash
uv run langgraph dev             # :2024, opens Studio
```

Graphs: `hello`, `skilled`, `coder`, `travel_agent`. Studio runs the graph
only - verify/retry live in the terminal runner.
