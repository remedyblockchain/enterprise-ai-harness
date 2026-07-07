# Enterprise AI Harness

Provider-independent enterprise AI assurance platform MVP.

This repository is scaffolded from the Bluey `enterprise_harness_build_plan.md` and implements the first vertical slice:

```text
Asset registration → quarantine → normalization → contextualization → harness selection → local harness run → evidence → gate decision → report
```

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .[dev,api]
python -m apps.cli.harnessctl init-db
python -m apps.cli.harnessctl seed
python -m apps.cli.harnessctl evaluate --asset-id demo-agent --use-case-id demo-use-case
python -m apps.cli.harnessctl report --run-id latest
```

## Open in Visual Studio / VS Code

Open the folder `enterprise-ai-harness` directly. VS Code settings, launch configs, and tasks are included under `.vscode/`.

Recommended workflow:

1. Create/select `.venv` as interpreter.
2. Run task: `Install dev dependencies`.
3. Run task: `Initialize DB`.
4. Run task: `Seed demo data`.
5. Start debugging: `CLI: Evaluate demo` or `API: FastAPI`.

## MVP modules

- `packages/common` — canonical schemas and DB helpers
- `packages/discovery` — manual/GitHub-style asset registration
- `packages/quarantine` — scanners and policy decisions
- `packages/normalization` — provider/model/tool/agent normalized metadata
- `packages/policy` — contextualization and gate rules
- `packages/registry` — harness definitions
- `packages/selector` — deterministic harness selection
- `packages/orchestration` — evaluation run state machine
- `packages/runner` — standard local runner contract
- `packages/evidence` — evidence store and report builder
- `apps/cli` — `harnessctl` developer CLI
- `apps/api` — FastAPI control-plane API

## Safety boundary

This MVP is defensive and simulation-only. It uses synthetic scenarios, mock targets, local evidence, and no production credentials.
