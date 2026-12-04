# Learnings: datawright

Procedural lessons for [SKILL.md](SKILL.md). Research findings live in [RESEARCH.md](RESEARCH.md); every change is logged in [CHANGELOG.md](CHANGELOG.md); test runs in [TESTS.md](TESTS.md); state in `evergreen.json`. Format and write-time gate: MAINTENANCE.md (LEARNINGS-FORMAT). Retired entries go to LEARNINGS-ARCHIVE.md with a reason.

Write an entry the moment a real signal happens: a user correction, the same error twice, a discovered workaround, an environment fact, a stated preference, a failed test or a failure in use. Check existing entries first, by meaning (`evergreen.py search "<the lesson>" --kinds learnings` finds near-duplicates in every registered unit): add / update / retire / none. Trigger and Hypothesis are required. Promote after three confirmations; retire when harmful > helpful.

## Active

### L-002 · 2026-12-04 · A description that names the CLI's subcommands lets the model skip the skill
- Trigger: T-20261204-2; the model ran or reimplemented dw.py without loading SKILL.md, and a regression prompt missed 'fit a model to these values'
- Hypothesis: a description that already says what the script does reads as enough; matching needs the user's words (regression, assessor, diff X by id)
- Rule: say in the description that the skill holds the script's path and flags and must load first; quote real prompt shapes, not paraphrases

### L-001 · 2026-12-04 · Numeric text must compare by value in a diff
- Trigger: first dw.py test run; keys and values like 101 vs 101.0 and 2 vs 2.0 showed as changes or mismatched keys
- Hypothesis: CSV gives strings, JSON gives numbers; comparing raw text makes false positives
- Rule: normalize numbers (integral floats as ints) before fingerprinting; keep the no-change rerun test
- Evidence: tests/test_dw.py test_no_change_rerun_has_zero_false_positives
- Scope: skill
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-12-04

<!-- Example (delete once you have a real entry):
### L-001 · 2026-12-04 · One-line lesson in plain words
- Trigger: what happened, with dates or counts
- Hypothesis: why
- Rule: the shortest instruction that prevents the trigger
- Evidence: C-20261204-1, T-20261204-1, confirmed 2026-12-04
- Scope: skill | repo:<slug> | env:<name> | global
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-12-04
-->
