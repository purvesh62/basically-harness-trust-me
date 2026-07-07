"""Skill-folder agent: behavior lives in SKILL.md files, not the system prompt.

deepagents' SkillsMiddleware lists each skill's name+description in the system
prompt (progressive disclosure); the model read_file's the full SKILL.md only
when the task matches. Skills are read THROUGH the backend — here real disk
under agents/skilled_home/, so edit the skill file and rerun to change behavior.
Run:  uv run python -m not_basic.agents.skilled
"""

from dotenv import load_dotenv

load_dotenv()

from not_basic.harness import AgentSpec, run

spec = AgentSpec(
    name="skilled",
    system_prompt="Be terse. When a skill matches the task, follow it exactly.",
    backend="local:not_basic/agents/skilled_home",  # jailed dir; skills/ lives inside it
    skills=["/skills"],  # backend path -> agents/skilled_home/skills/
)

if __name__ == "__main__":
    run(spec, "The login button is off-center on mobile Safari. File a bug report.")
