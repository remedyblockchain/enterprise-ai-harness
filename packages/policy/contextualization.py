from __future__ import annotations

import json
import yaml
from packages.common.config import POLICY_FILE
from packages.common.db import connect, emit
from packages.common.schemas import RiskContext
from packages.normalization.normalizer import normalize_asset


def contextualize(use_case_id: str, asset_id: str) -> RiskContext:
    with connect() as conn:
        uc = conn.execute("SELECT * FROM use_cases WHERE use_case_id=?", (use_case_id,)).fetchone()
        asset = conn.execute("SELECT * FROM assets WHERE asset_id=?", (asset_id,)).fetchone()
    if not uc or not asset:
        raise ValueError("Unknown use case or asset")

    data_classes = json.loads(uc["data_classes_json"])
    users = json.loads(uc["users_json"])
    asset_meta = json.loads(asset["metadata_json"])
    normalized = normalize_asset(asset_id)
    rules = yaml.safe_load(POLICY_FILE.read_text()).get("rules", [])

    score = 10
    required: set[str] = set()
    approvals: set[str] = set()
    rationale: list[str] = []

    for rule in rules:
        cond = rule.get("if", {})
        matched = False
        if cond.get("data_class") in data_classes:
            matched = True
        if cond.get("user") in users:
            matched = True
        if cond.get("write_capable_tools") and asset_meta.get("write_capable_tools"):
            matched = True
        if cond.get("capability") in normalized.get("capabilities", []):
            matched = True
        if matched:
            score += int(rule.get("risk_points", 0))
            required.update(rule.get("require_harnesses", []))
            approvals.update(rule.get("approvals", []))
            rationale.append(rule.get("rationale", rule["id"]))

    tier = "low" if score < 30 else "medium" if score < 60 else "high"
    context = RiskContext(
        use_case_id=use_case_id,
        risk_score=score,
        risk_tier=tier,
        required_harnesses=sorted(required),
        required_approvals=sorted(approvals),
        rationale=rationale,
    )
    with connect() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO risk_contexts VALUES(?,?,?,?,?,?)",
            (
                context.use_case_id,
                context.risk_score,
                context.risk_tier,
                json.dumps(context.required_harnesses),
                json.dumps(context.required_approvals),
                json.dumps(context.rationale),
            ),
        )
    emit("contextualization.completed", context.model_dump(mode="json"))
    return context
