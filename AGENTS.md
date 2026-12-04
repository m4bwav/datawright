# datawright

Agent plugin for one-machine data engineering and data science. Read README.md. The skill lives in skills/datawright/SKILL.md and is an evergreen unit (evergreen.json, RESEARCH.md, LEARNINGS.md, CHANGELOG.md, TESTS.md, evals/, harvest.json). The CLI is skills/datawright/scripts/dw.py, standard library only.

- Run `python -m unittest discover -s tests` after any change; it must pass.
- Keep dw.py stdlib-only and cross-platform.
- Handoff state: ai-docs/HANDOFF.md; dated events: ai-docs/log/.
