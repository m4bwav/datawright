## [2026-12-23] update | 0.27.0: SKILL.md split into a short guide and reference pages

SKILL.md had grown to 45,413 bytes. It is 9,269 now: rules for every task and a table from task to command. The notes of the 35 commands moved unchanged into six pages under references/; a script compared every old paragraph with the new pages (each in exactly one). `dw.py about NAME` prints one section.

- tests/test_skill_guide.py keeps it that way: size, a help text per option, a table row and a section per command, only flags that exist, links that lead somewhere. Eight faults planted one at a time were all caught.
- A pull request that still adds a paragraph to the old SKILL.md: put the paragraph under `## <command>` in the page that fits, and add a row to the table in SKILL.md.
- Python 3.10 to 3.13 refused `--benefit -1,10,0,0`; the parser class now reads it.
- Not done: the eval suite was not run again (one single run only, T-20261223-1); the case list has no case for `about`.
