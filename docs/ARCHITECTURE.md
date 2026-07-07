# Architecture

The platform is split into a control plane and a data plane.

```mermaid
flowchart LR
  Dev[Developer / Visual Studio] --> CLI[harnessctl CLI]
  Dev --> API[FastAPI Control Plane API]
  CLI --> DB[(SQLite MVP DB)]
  API --> DB
  API --> Discovery[Discovery]
  Discovery --> Quarantine[Quarantine Scanners]
  Quarantine --> Normalization[Provider-Agnostic Normalization]
  Normalization --> Context[Contextualization Policy]
  Context --> Selector[Harness Selection]
  Selector --> Orchestrator[Evaluation Orchestrator]
  Orchestrator --> Runner[Local Harness Runner]
  Runner --> H1[Prompt Injection Harness]
  Runner --> H2[Tool Misuse Harness]
  Runner --> H3[Sensitive Disclosure Harness]
  Runner --> H4[RAG Poisoning Harness]
  Runner --> Evidence[Evidence Store]
  Evidence --> Report[Jinja2 Reports]
  Orchestrator --> Gate[CI/CD Gate Decision]
  Gate --> Remediation[Remediation Records]
```

## Vertical Slice

```mermaid
sequenceDiagram
  participant U as User/CI
  participant C as harnessctl/API
  participant D as Discovery
  participant Q as Quarantine
  participant P as Policy
  participant S as Selector
  participant O as Orchestrator
  participant R as Runner
  participant E as Evidence
  participant G as Gate

  U->>C: register asset/use case
  C->>D: create asset version + provenance hash
  U->>C: evaluate(asset, use case)
  C->>Q: scan asset
  Q-->>C: allow/warn/manual review/block
  C->>P: contextualize risk
  P-->>S: required harnesses
  S-->>O: execution plan
  O->>R: run harnesses
  R->>E: write traces/results
  O->>G: aggregate decision
  G-->>U: approve/warn/block/manual_review
```

## Current MVP Boundaries

- SQLite instead of enterprise PostgreSQL/object storage.
- Local runner instead of Kubernetes Jobs.
- DB outbox instead of Kafka/Pulsar.
- Local roles/docs instead of enterprise SSO.
- Mock provider adapter instead of production model calls.
