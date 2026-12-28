# Agent Instructions

Read [CONTRIBUTING.md](CONTRIBUTING.md) before contributing. Its review loop is mandatory.

- Start with the project wiki and a numbered issue assigned to its milestone. For example, `10.2 — Check convergence` is part 2 of `M10`.
- Organize `src/<package>/` by physical or numerical domain. Keep tests in `tests/` and maintenance and verification tools in `scripts/`. Keep milestone numbers out of package names and top-level directories.
- Build a transparent reference implementation first. Profile before optimizing and keep an independent reference for comparison.
- State assumptions, units, initial and boundary conditions, tolerances, and the source of reference values. Report the measured error and limits of the model. Never relax an acceptance threshold to make a run pass or claim an unimplemented capability.
- Keep generated arrays, raw data, and production runs out of Git. Record reproducible configurations and results on the issue.
- Target `master` with a focused PR. After bootstrap, separate changes to top-level Markdown from code and configuration changes.
- Set up a fresh template copy with `python scripts/prepare_package.py`. Run `python -m pip install -e ".[dev]"`, `python -m pytest`, and `python scripts/repo_hygiene.py`.
- **Comment `@codex review` on every ready PR.** Fix and test findings, push, and request review again after each update. Wait for a completed review of the current head with no unresolved findings, passing CI, and maintainer authorization before merging. Never bypass the review gate.
