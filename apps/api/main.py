from __future__ import annotations

try:
    from fastapi import FastAPI
except ImportError as exc:  # pragma: no cover
    raise SystemExit("Install API dependencies with: pip install -e .[api]") from exc

from packages.common.db import init_db
from packages.common.schemas import Asset, UseCase
from packages.discovery.manual_registration import register_asset, register_use_case
from packages.orchestration.evaluation_worker import evaluate
from packages.quarantine.scanners import quarantine_decision, scan_asset
from packages.registry.harness_registry import seed_harness_registry

app = FastAPI(title="Enterprise AI Harness API", version="0.1.0")


@app.on_event("startup")
def startup() -> None:
    init_db()
    seed_harness_registry()


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/api/v1/assets")
def create_asset(asset: Asset) -> dict:
    version = register_asset(asset)
    return {"asset": asset, "version": version}


@app.post("/api/v1/use-cases")
def create_use_case(use_case: UseCase, asset_ids: list[str]) -> dict:
    register_use_case(use_case, asset_ids)
    return {"status": "created", "use_case_id": use_case.use_case_id}


@app.post("/api/v1/quarantine/{asset_id}")
def quarantine(asset_id: str) -> dict:
    findings = scan_asset(asset_id)
    return {"decision": quarantine_decision(findings), "findings": findings}


@app.post("/api/v1/evaluations/runs")
def create_evaluation_run(use_case_id: str, asset_id: str) -> dict:
    run, gate = evaluate(use_case_id, asset_id)
    return {"run": run, "gate": gate}
