# Build Plan Traceability

This repository implements the first vertical slice from the Enterprise AI Harness build plan.

| Build-plan layer | Repo implementation |
|---|---|
| Discovery | `packages/discovery/manual_registration.py` |
| Provenance/version hash | `AssetVersion`, `stable_hash`, `asset_versions` table |
| Quarantine/Security | `packages/quarantine/scanners.py` |
| Provider normalization | `packages/normalization/normalizer.py` |
| Use case intake | `UseCase` schema + CLI/API registration |
| Contextualization | `packages/policy/contextualization.py`, `rules.yaml` |
| Harness registry | `packages/registry/harness_registry.py` |
| Harness selection | `packages/selector/selection.py` |
| Evaluation orchestration | `packages/orchestration/evaluation_worker.py` |
| Harness runner | `packages/runner/local_runner.py` |
| Evidence store | `packages/evidence/store.py` |
| CI/CD gate decision | `GateDecision`, `decide_gate()` |
| Reports | `packages/evidence/report_builder.py` |
| Event bus MVP | `event_outbox` table |
| Governance/audit MVP | `audit_events` table |

## What is intentionally deferred

- Kubernetes namespace runner
- Temporal/Argo workflows
- Kafka/Pulsar
- Enterprise OIDC/SSO
- Jira/ServiceNow
- Wazuh/OpenSearch/Elastic
- Production provider adapters
- Runtime telemetry replay beyond schema planning
