# Working rules

- Log every change in DEVLOG.md in the same commit.
- Big changes (new services, costs, data collection, redesigns, renames, removing features,
  deployment) go on the DEVLOG.md approval board and wait for the owner's yes. Small changes don't.
- Targeted edits; keep existing data and features working.
- Run `pytest -q` and `ruff check .` before committing. Never commit `instance/`.
