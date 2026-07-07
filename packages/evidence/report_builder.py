from __future__ import annotations

import json
from pathlib import Path
from jinja2 import Environment, FileSystemLoader
from packages.common.config import REPORT_DIR, ROOT
from packages.common.db import connect


def latest_run_id() -> str:
    with connect() as conn:
        row = conn.execute("SELECT run_id FROM evaluation_runs ORDER BY rowid DESC LIMIT 1").fetchone()
    if not row:
        raise ValueError("No evaluation runs found")
    return row["run_id"]


def build_report(run_id: str = "latest") -> Path:
    if run_id == "latest":
        run_id = latest_run_id()
    with connect() as conn:
        run = conn.execute("SELECT * FROM evaluation_runs WHERE run_id=?", (run_id,)).fetchone()
        gate = conn.execute("SELECT * FROM gate_decisions WHERE run_id=?", (run_id,)).fetchone()
        findings = conn.execute("SELECT * FROM findings WHERE run_id=?", (run_id,)).fetchall()
        harness_runs = conn.execute("SELECT * FROM harness_runs WHERE run_id=?", (run_id,)).fetchall()
        evidence = conn.execute("SELECT * FROM evidence_artifacts WHERE run_id=?", (run_id,)).fetchall()
    env = Environment(loader=FileSystemLoader(ROOT / "reports" / "templates"), autoescape=False)
    template = env.get_template("executive_report.md.j2")
    rendered = template.render(
        run=run,
        gate=gate,
        gate_rationale=json.loads(gate["rationale_json"]) if gate else [],
        blocking_findings=json.loads(gate["blocking_findings_json"]) if gate else [],
        findings=findings,
        harness_runs=[json.loads(r["result_json"]) for r in harness_runs],
        evidence=evidence,
    )
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    out = REPORT_DIR / f"{run_id}-executive-report.md"
    out.write_text(rendered)
    return out
