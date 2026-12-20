# 2026-12-19 PyPI packaging (option A)

- dw.py now also ships as the PyPI package `datawright-py` (import `datawright_py`, command `dw`). `pyproject.toml` (hatchling) packages `skills/datawright/scripts/dw.py` as-is; the version comes from `.claude-plugin/plugin.json` by regex. One copy of the code, one version.
- The name `datawright` on PyPI is a "Coming soon" 0.0.0 placeholder owned by someone else. A PEP 541 claim is possible later.
- `.github/workflows/publish.yml` publishes on each GitHub release through PyPI trusted publishing (environment `pypi`, no token). The tests workflow gains a `package` job: builds the wheel, checks its version equals plugin.json, runs `dw --help`.
- The stdout UTF-8 reconfigure moved from `__main__` into `main()` so the `dw` console script gets it too.
- Waiting on Mark: register the pending trusted publisher on pypi.org and create the `pypi` environment. Plan: package-backlog/ai-docs/plans/2026-12-19-plugins-on-pypi.md.
