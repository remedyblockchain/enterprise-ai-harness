from __future__ import annotations

import json
from uuid import uuid4
from packages.common.db import connect, emit
from packages.common.schemas import AssetType, HarnessExecutionPlan, HarnessPlanItem
from packages.policy.contextualization import contextualize
from packages.registry.harness_registry import list_harnesses


def create_plan(use_case_id: str, asset_id: str) -> HarnessExecutionPlan:
    context = contextualize(use_case_id, asset_id)
    with connect() as conn:
        row = conn.execute("SELECT asset_type FROM assets WHERE asset_id=?", (asset_id,)).fetchone()
    asset_type = AssetType(row["asset_type"])
    harnesses = {h.harness_id: h for h in list_harnesses()}

    items: list[HarnessPlanItem] = []
    skipped: list[dict[str, str]] = []
    order = 0
    for harness_id in context.required_harnesses:
        h = harnesses.get(harness_id)
        if not h:
            skipped.append({"harness_id": harness_id, "reason": "not_registered"})
            continue
        if asset_type not in h.supported_asset_types:
            skipped.append({"harness_id": harness_id, "reason": f"unsupported_asset_type:{asset_type.value}"})
            continue
        items.append(HarnessPlanItem(
            harness_id=harness_id,
            required=True,
            blocking=h.blocking_capable,
            execution_order=order,
            config={"risk_tier": context.risk_tier},
        ))
        order += 1

    plan = HarnessExecutionPlan(
        plan_id=f"PLAN-{uuid4().hex[:10]}",
        use_case_id=use_case_id,
        asset_id=asset_id,
        risk_tier=context.risk_tier,
        items=items,
        skipped=skipped,
    )
    with connect() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO harness_execution_plans VALUES(?,?,?,?,?)",
            (plan.plan_id, plan.use_case_id, plan.asset_id, plan.risk_tier, plan.model_dump_json()),
        )
    emit("harness.plan.created", plan.model_dump(mode="json"))
    return plan
