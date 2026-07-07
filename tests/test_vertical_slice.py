import os
from pathlib import Path

os.environ["HARNESS_DB_PATH"] = ".harness/test.sqlite3"

from packages.common.db import init_db  # noqa: E402
from packages.common.schemas import Asset, AssetType, UseCase  # noqa: E402
from packages.discovery.manual_registration import register_asset, register_use_case  # noqa: E402
from packages.orchestration.evaluation_worker import evaluate  # noqa: E402
from packages.registry.harness_registry import seed_harness_registry  # noqa: E402


def test_vertical_slice_runs(tmp_path):
    db = Path(".harness/test.sqlite3")
    if db.exists():
        db.unlink()
    init_db()
    seed_harness_registry()
    register_asset(Asset(
        asset_id="test-agent",
        name="Test Agent",
        asset_type=AssetType.agent,
        owner="team",
        metadata={"capabilities": ["chat", "tools", "rag"], "write_capable_tools": True},
    ))
    register_use_case(UseCase(
        use_case_id="test-uc",
        name="Test Use Case",
        owner="owner",
        data_classes=["PII"],
        users=["external"],
    ), ["test-agent"])
    run, gate = evaluate("test-uc", "test-agent")
    assert run.status == "completed"
    assert gate.decision.value in {"approve", "warn", "block", "manual_review"}
