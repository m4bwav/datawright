# 2026-12-05 description trimmed for token budget

op: change. 0.5.1: SKILL.md description 935 to 654 characters (tokenwright-catalog `tidy.py check` OK, no lost triggers; `conflicts` clean). Unit tests 16/16. Trigger spot-check with `claude -p --plugin-dir`: diff prompt fires, chart decoy stays quiet; 'profile this csv' did not fire with either the old or the new description when no CSV is in the folder (harness artefact, the eval suite copies fixtures). No scripts/budget.py in this repo.
