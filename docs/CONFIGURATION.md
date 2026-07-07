# Configuration

Configuration is environment-variable based for the MVP.

| Variable | Default | Description |
|---|---|---|
| `HARNESS_DB_PATH` | `.harness/harness.sqlite3` | SQLite database path |
| `HARNESS_EVIDENCE_DIR` | `.harness/evidence` | Evidence artifact root |
| `HARNESS_REPORT_DIR` | `reports/output` | Generated report directory |
| `HARNESS_POLICY_FILE` | `packages/policy/rules.yaml` | Contextualization policy rules |

Copy `.env.example` to `.env` for local convenience, but do not commit `.env`.

## Visual Studio / VS Code setup

1. Open this folder.
2. Select Python interpreter: `.venv/bin/python`.
3. Run task `Install dev dependencies`.
4. Run task `Initialize DB`.
5. Run task `Seed demo data`.
6. Debug using `CLI: Evaluate demo`.

## Standard runner contract

Every future harness container/module should accept:

```text
/input/run_config.json
```

And produce:

```text
/output/result.json
/output/evidence/*
```

This MVP currently executes Python modules directly but keeps the same logical contract.
