# 2026-12-22 landing six overlapping pull requests (#51, #54 to #58)

All six appended to RESEARCH.md and added commands to dw.py, so each one merged put the next in conflict.

What worked, for the next stack like this:

1. In a worktree, merge every PR head in turn into one local branch, resolve once, and tag the result of each step. Run the suite at each tag (158, 172, 179, 183, 188, 188 tests).
2. Then per PR, in the same order: build a merge commit with `git commit-tree <tag>^{tree} -p <PR head> -p origin/main`, push it to the PR branch, wait until all five checks are done, and squash-merge with `--match-head-commit`. Before each step, compare the tree of origin/main with the previous tag and stop if they differ, because someone else merged in between.

Why not simply push the stacked branches: after a squash merge main shares no commit with them, and the append-only files conflict again.

Conflicts resolved by hand: the command table in dw.py (kept `late`, `shift` and `level`, and the OverflowError catch from #60). Entries in RESEARCH.md were all kept. The proposed ID C-20261222-6 was already taken by `late`, so shift became -12; conformal became -9.

Release: v0.26.0 is a tag without a GitHub release. Publishing a release starts the PyPI workflow, which failed on v0.24.2 with "Trusted publishing exchange failure" (no trusted publisher matches on PyPI).
