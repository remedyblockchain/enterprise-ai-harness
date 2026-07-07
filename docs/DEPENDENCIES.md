# Dependencies and Module Connections

## Runtime dependencies

| Dependency | Why it exists | Used by |
|---|---|---|
| `pydantic` | canonical typed schemas | `packages/common/schemas.py` |
| `pyyaml` | YAML policy rules | `packages/policy/contextualization.py` |
| `jinja2` | report rendering | `packages/evidence/report_builder.py` |
| `typer` | developer CLI | `apps/cli/harnessctl.py` |
| `rich` | readable CLI output | `apps/cli/harnessctl.py` |
| `fastapi` | optional API app | `apps/api/main.py` |
| `uvicorn` | local API server | `make api` / VS Code launch |
| `pytest` | tests | `tests/` |

## Internal dependency graph

```mermaid
flowchart TD
  schemas[packages.common.schemas] --> discovery[packages.discovery]
  db[packages.common.db] --> discovery
  db --> quarantine[packages.quarantine]
  db --> normalization[packages.normalization]
  normalization --> policy[packages.policy]
  policy --> selector[packages.selector]
  registry[packages.registry] --> selector
  selector --> orchestration[packages.orchestration]
  runner[packages.runner] --> orchestration
  evidence[packages.evidence] --> runner
  evidence --> reports[reports/templates]
  orchestration --> gate[gate_decisions table]
  cli[apps.cli.harnessctl] --> discovery
  cli --> quarantine
  cli --> orchestration
  cli --> reports
  api[apps.api.main] --> discovery
  api --> quarantine
  api --> orchestration
```

## Data connections

| Table | Written by | Read by |
|---|---|---|
| `assets` | discovery/manual registration | quarantine, normalization, selector, orchestration |
| `asset_versions` | discovery/manual registration | provenance/future CI |
| `use_cases` | use case intake | contextualization, orchestration |
| `findings` | quarantine + harness runner | reports, gate decision |
| `risk_contexts` | contextualization | selector |
| `harness_definitions` | registry seed | selector |
| `harness_execution_plans` | selector | orchestration |
| `evaluation_runs` | orchestration | reports/API |
| `harness_runs` | orchestration | reports/analytics |
| `evidence_artifacts` | evidence store | reports/audit |
| `gate_decisions` | orchestration/gate | CI/CD/reporting |
| `audit_events` | all sensitive actions | governance/audit |
| `event_outbox` | all lifecycle modules | future event bus worker |
