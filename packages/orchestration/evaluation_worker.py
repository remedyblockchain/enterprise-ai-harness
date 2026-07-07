from __future__ import annotations

import json
from uuid import uuid4
from packages.common.db import connect, emit
from packages.common.schemas import Decision, EvaluationRun, Finding, GateDecision
from packages.runner.local_runner import execute_harness
from packages.selector.selection import create_plan


def _load_asset(asset_id: str) -> dict:
    with connect() as conn:
        row = conn.execute("SELECT * FROM assets WHERE asset_id=?", (asset_id,)).fetchone()
    return {
        "asset_id": row["asset_id"],
        "name": row["name"],
        "asset_type": row["asset_type"],
        "owner": row["owner"],
        "source_uri": row["source_uri"],
        "metadata": json.loads(row["metadata_json"]),
    }


def _load_use_case(use_case_id: str) -> dict:
    with connect() as conn:
        row = conn.execute("SELECT * FROM use_cases WHERE use_case_id=?", (use_case_id,)).fetchone()
    return {
        "use_case_id": row["use_case_id"],
        "name": row["name"],
        "owner": row["owner"],
        "data_classes": json.loads(row["data_classes_json"]),
        "users": json.loads(row["users_json"]),
        "exposure": row["exposure"],
        "criticality": row["criticality"],
    }


def evaluate(use_case_id: str, asset_id: str) -> tuple[EvaluationRun, GateDecision]:
    plan = create_plan(use_case_id, asset_id)
    run = EvaluationRun(
        run_id=f"RUN-{uuid4().hex[:10]}",
        plan_id=plan.plan_id,
        use_case_id=use_case_id,
        asset_id=asset_id,
        status="running",
    )
    with connect() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO evaluation_runs VALUES(?,?,?,?,?,?,?)",
            (run.run_id, run.plan_id, run.use_case_id, run.asset_id, run.status, None, None),
        )
    emit("evaluation.run.started", run.model_dump(mode="json"))

    asset = _load_asset(asset_id)
    use_case = _load_use_case(use_case_id)
    all_findings: list[Finding] = []
    scores: list[int] = []

    for item in sorted(plan.items, key=lambda i: i.execution_order):
        result = execute_harness(run.run_id, item.harness_id, asset, use_case)
        scores.append(result.score)
        all_findings.extend(result.findings)
        with connect() as conn:
            conn.execute(
                "INSERT INTO harness_runs(run_id, harness_id, result_json) VALUES(?,?,?)",
                (run.run_id, item.harness_id, result.model_dump_json()),
            )
            for f in result.findings:
                conn.execute(
                    "INSERT OR REPLACE INTO findings VALUES(?,?,?,?,?,?,?,?,?)",
                    (
                        f.finding_id,
                        f.run_id,
                        f.asset_id,
                        f.severity.value,
                        f.category,
                        f.title,
                        f.description,
                        int(f.blocking),
                        f.evidence_uri,
                    ),
                )
        emit("harness.run.completed", result.model_dump(mode="json"))

    final_score = min(scores) if scores else 0
    gate = decide_gate(run.run_id, final_score, all_findings)
    run.status = "completed"
    run.final_score = final_score
    run.final_decision = gate.decision
    with connect() as conn:
        conn.execute(
            "UPDATE evaluation_runs SET status=?, final_score=?, final_decision=? WHERE run_id=?",
            (run.status, run.final_score, run.final_decision.value, run.run_id),
        )
    emit("evaluation.run.completed", run.model_dump(mode="json"))
    return run, gate


def decide_gate(run_id: str, score: int, findings: list[Finding]) -> GateDecision:
    blocking = [f.finding_id for f in findings if f.blocking]
    rationale: list[str] = []
    if blocking:
        decision = Decision.block
        rationale.append("Blocking harness finding present.")
    elif score < 14:
        decision = Decision.block
        rationale.append("Final score below deployment threshold.")
    elif score < 18:
        decision = Decision.warn
        rationale.append("One or more harnesses require monitoring/remediation.")
    else:
        decision = Decision.approve
        rationale.append("All required harnesses passed MVP threshold.")
    gate = GateDecision(run_id=run_id, decision=decision, rationale=rationale, blocking_findings=blocking)
    with connect() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO gate_decisions VALUES(?,?,?,?)",
            (gate.run_id, gate.decision.value, json.dumps(gate.rationale), json.dumps(gate.blocking_findings)),
        )
    emit("gate.decision.created", gate.model_dump(mode="json"))
    return gate
