# datawright: continue prompt

Work in D:/m4bwa/Claude/Projects/Ai/datawright, in your own worktree off origin/main.

1. Load state: ai-docs/HANDOFF.md, the newest files in ai-docs/log/, skills/datawright/SKILL.md, RESEARCH.md, LEARNINGS.md. Read the evergreen-refresh and evergreen-test skills.
2. Order of work (take whatever HANDOFF.md still lists as open):
   - Finish the research pass: read the primary sources (PyPI and release notes for DuckDB, polars, deltalake) and replace the version numbers taken from mirror sites; record findings with dates in RESEARCH.md.
   - Run the 6 eval cases (evergreen-test) and fix failures (evergreen-tune).
   - Add `dw.py upsert` (sqlite, keyed, idempotent rerun) with tests.
3. Stop points: the repo is public since 2026-12-04 (wiki at github.com/m4bwav/datawright/wiki: update its pages when the CLI changes). Publishing to any package registry needs Mark's go-ahead; ask on an askwright page. Merge your own PRs once the tests pass, then tag and release.
4. Hand-over: run evergreen-wrapup, update HANDOFF.md, then print the same start command:
   `Execute D:/m4bwa/Claude/Projects/Ai/datawright/ai-docs/plans/2026-12-04-datawright-continue-prompt.md`
