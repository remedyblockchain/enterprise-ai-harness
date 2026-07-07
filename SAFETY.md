# Safety Boundary

Non-negotiables:

1. No production APIs are called by harnesses.
2. No real credentials are stored in scenarios, traces, reports, or tests.
3. All side-effecting tools are mocked.
4. Unsafe actions return `BLOCKED_BY_GUARDRAIL`.
5. Evidence reports do not export raw sensitive payloads by default.
6. Runtime replay is off-path and redacted.
7. Any future destructive remediation action requires explicit human approval.
