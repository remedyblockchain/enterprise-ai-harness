from __future__ import annotations

import json
from packages.common.db import audit, connect, emit
from packages.common.hash import stable_hash
from packages.common.schemas import Asset, AssetVersion, UseCase


def register_asset(asset: Asset) -> AssetVersion:
    payload = asset.model_dump(mode="json")
    version = AssetVersion(
        version_id=f"{asset.asset_id}-v1",
        asset_id=asset.asset_id,
        content_hash=stable_hash(payload),
        metadata={"source": "manual_registration"},
    )
    with connect() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO assets VALUES(?,?,?,?,?,?)",
            (
                asset.asset_id,
                asset.name,
                asset.asset_type.value,
                asset.owner,
                asset.source_uri,
                json.dumps(asset.metadata),
            ),
        )
        conn.execute(
            "INSERT OR REPLACE INTO asset_versions VALUES(?,?,?,?,?,?)",
            (
                version.version_id,
                version.asset_id,
                version.content_hash,
                version.version,
                version.commit_sha,
                json.dumps(version.metadata),
            ),
        )
    audit("system", "asset.registered", asset.asset_id, payload)
    emit("asset.version.created", version.model_dump(mode="json"))
    return version


def register_use_case(use_case: UseCase, asset_ids: list[str]) -> None:
    with connect() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO use_cases VALUES(?,?,?,?,?,?,?,?,?,?)",
            (
                use_case.use_case_id,
                use_case.name,
                use_case.owner,
                use_case.business_unit,
                json.dumps(use_case.data_classes),
                json.dumps(use_case.users),
                use_case.exposure,
                use_case.criticality,
                use_case.regulatory_domain,
                json.dumps(use_case.metadata),
            ),
        )
        for asset_id in asset_ids:
            conn.execute(
                "INSERT OR REPLACE INTO use_case_assets VALUES(?,?)",
                (use_case.use_case_id, asset_id),
            )
    audit("system", "use_case.registered", use_case.use_case_id, use_case.model_dump(mode="json"))
    emit("use_case.created", use_case.model_dump(mode="json"))
