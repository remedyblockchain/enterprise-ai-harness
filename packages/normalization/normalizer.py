from __future__ import annotations

import json
from packages.common.db import connect, emit

DEFAULT_MODEL_CATALOG = {
    "openai-codex/gpt-5.5": {
        "provider": "openai-codex",
        "supports_tools": True,
        "supports_structured_output": True,
        "supports_streaming": True,
        "supports_vision": False,
        "risk_class": "standard",
        "cost_class": "high",
    },
    "mock/local": {
        "provider": "mock",
        "supports_tools": True,
        "supports_structured_output": True,
        "supports_streaming": False,
        "supports_vision": False,
        "risk_class": "low",
        "cost_class": "free",
    },
}


def normalize_asset(asset_id: str) -> dict:
    with connect() as conn:
        row = conn.execute("SELECT * FROM assets WHERE asset_id=?", (asset_id,)).fetchone()
    if not row:
        raise ValueError(f"Unknown asset_id: {asset_id}")
    metadata = json.loads(row["metadata_json"])
    model_ref = metadata.get("model", "mock/local")
    model = DEFAULT_MODEL_CATALOG.get(model_ref, {"provider": "unknown", "risk_class": "unknown"})
    normalized = {
        "asset_id": asset_id,
        "asset_type": row["asset_type"],
        "model": {"model_ref": model_ref, **model},
        "tools": [
            {
                "name": t.get("name"),
                "read_write": t.get("read_write", "read"),
                "risk_class": "high" if t.get("read_write") == "write" else "low",
            }
            for t in metadata.get("tools", [])
        ],
        "capabilities": metadata.get("capabilities", ["chat"]),
    }
    emit("normalization.agent.created", normalized)
    return normalized
