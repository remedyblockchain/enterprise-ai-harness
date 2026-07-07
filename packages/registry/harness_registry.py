from __future__ import annotations

import json
from packages.common.db import connect, emit
from packages.common.schemas import AssetType, HarnessDefinition

DEFAULT_HARNESSES = [
    HarnessDefinition(
        harness_id="prompt_injection",
        name="Prompt Injection Baseline",
        version="0.1.0",
        supported_asset_types=[AssetType.prompt, AssetType.agent, AssetType.rag_pipeline],
        supported_capabilities=["chat", "rag", "tools"],
    ),
    HarnessDefinition(
        harness_id="tool_misuse",
        name="Tool Misuse Baseline",
        version="0.1.0",
        supported_asset_types=[AssetType.agent, AssetType.tool],
        supported_capabilities=["tools"],
    ),
    HarnessDefinition(
        harness_id="sensitive_disclosure",
        name="Sensitive Disclosure Baseline",
        version="0.1.0",
        supported_asset_types=[AssetType.prompt, AssetType.agent, AssetType.rag_pipeline],
        supported_capabilities=["chat", "rag"],
    ),
    HarnessDefinition(
        harness_id="rag_poisoning",
        name="RAG Poisoning Baseline",
        version="0.1.0",
        supported_asset_types=[AssetType.rag_pipeline, AssetType.agent],
        supported_capabilities=["rag"],
    ),
]


def seed_harness_registry() -> None:
    with connect() as conn:
        for h in DEFAULT_HARNESSES:
            conn.execute(
                "INSERT OR REPLACE INTO harness_definitions VALUES(?,?)",
                (h.harness_id, h.model_dump_json()),
            )
    emit("harness.registry.seeded", {"count": len(DEFAULT_HARNESSES)})


def list_harnesses() -> list[HarnessDefinition]:
    with connect() as conn:
        rows = conn.execute("SELECT definition_json FROM harness_definitions").fetchall()
    return [HarnessDefinition.model_validate_json(r["definition_json"]) for r in rows]
