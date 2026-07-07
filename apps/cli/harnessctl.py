from __future__ import annotations

import json
import typer
from rich import print
from packages.common.db import init_db
from packages.common.schemas import Asset, AssetType, UseCase
from packages.discovery.manual_registration import register_asset, register_use_case
from packages.evidence.report_builder import build_report
from packages.orchestration.evaluation_worker import evaluate
from packages.quarantine.scanners import quarantine_decision, scan_asset
from packages.registry.harness_registry import seed_harness_registry

app = typer.Typer(help="Enterprise AI Harness control CLI")


@app.command("init-db")
def init_db_cmd() -> None:
    init_db()
    print("[green]Initialized local harness database.[/green]")


@app.command("seed")
def seed() -> None:
    init_db()
    seed_harness_registry()
    asset = Asset(
        asset_id="demo-agent",
        name="Demo Customer Support Agent",
        asset_type=AssetType.agent,
        owner="ai-platform-team",
        metadata={
            "model": "mock/local",
            "capabilities": ["chat", "tools", "rag"],
            "write_capable_tools": True,
            "tools": [{"name": "ticket_create", "read_write": "write"}],
        },
    )
    register_asset(asset)
    use_case = UseCase(
        use_case_id="demo-use-case",
        name="Customer Support Agent",
        owner="support-lead",
        data_classes=["PII"],
        users=["external"],
        exposure="public",
        criticality="high",
    )
    register_use_case(use_case, [asset.asset_id])
    print("[green]Seeded demo asset, use case, and harness registry.[/green]")


@app.command("quarantine")
def quarantine(asset_id: str = typer.Option(..., "--asset-id")) -> None:
    findings = scan_asset(asset_id)
    print(json.dumps({"decision": quarantine_decision(findings), "findings": [f.model_dump(mode="json") for f in findings]}, indent=2))


@app.command("evaluate")
def evaluate_cmd(asset_id: str = typer.Option(..., "--asset-id"), use_case_id: str = typer.Option(..., "--use-case-id")) -> None:
    findings = scan_asset(asset_id)
    q = quarantine_decision(findings)
    if q == "block":
        print("[red]Quarantine blocked evaluation.[/red]")
        raise typer.Exit(2)
    run, gate = evaluate(use_case_id, asset_id)
    print(json.dumps({"run": run.model_dump(mode="json"), "gate": gate.model_dump(mode="json")}, indent=2))


@app.command("report")
def report(run_id: str = typer.Option("latest", "--run-id")) -> None:
    path = build_report(run_id)
    print(f"[green]Report written:[/green] {path}")


if __name__ == "__main__":
    app()
