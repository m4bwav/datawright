# datawright

Agent plugin for one-machine data engineering and data science. Read README.md. The skill lives in skills/datawright/SKILL.md and is an evergreen unit (evergreen.json, RESEARCH.md, LEARNINGS.md, CHANGELOG.md, TESTS.md, evals/, harvest.json). The CLI is skills/datawright/scripts/dw.py, standard library only.

- Run `python -m unittest discover -s tests` after any change; it must pass.
- SKILL.md is loaded whole at every use and stays under 12,000 bytes: rules for every task and a table from task to command. What a command needs explained (how to read it, limits, measurements) goes under `## name` in the page of `references/` that its table names; `dw.py about name` prints it. A new command needs a help text for each option, a row and a section; tests/test_skill_guide.py checks all three.
- The version stands in .claude-plugin/plugin.json and in the header of SKILL.md. Release by tag only: publishing a GitHub release starts the PyPI workflow.
- Keep dw.py stdlib-only and cross-platform.
- Handoff state: ai-docs/HANDOFF.md; dated events: ai-docs/log/.
