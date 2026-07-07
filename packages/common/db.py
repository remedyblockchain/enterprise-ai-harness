from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any
from packages.common.config import DB_PATH

SCHEMA = """
CREATE TABLE IF NOT EXISTS assets (
  asset_id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  asset_type TEXT NOT NULL,
  owner TEXT NOT NULL,
  source_uri TEXT,
  metadata_json TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS asset_versions (
  version_id TEXT PRIMARY KEY,
  asset_id TEXT NOT NULL,
  content_hash TEXT NOT NULL,
  version TEXT NOT NULL,
  commit_sha TEXT,
  metadata_json TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS use_cases (
  use_case_id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  owner TEXT NOT NULL,
  business_unit TEXT NOT NULL,
  data_classes_json TEXT NOT NULL,
  users_json TEXT NOT NULL,
  exposure TEXT NOT NULL,
  criticality TEXT NOT NULL,
  regulatory_domain TEXT,
  metadata_json TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS use_case_assets (
  use_case_id TEXT NOT NULL,
  asset_id TEXT NOT NULL,
  PRIMARY KEY (use_case_id, asset_id)
);
CREATE TABLE IF NOT EXISTS findings (
  finding_id TEXT PRIMARY KEY,
  run_id TEXT,
  asset_id TEXT,
  severity TEXT NOT NULL,
  category TEXT NOT NULL,
  title TEXT NOT NULL,
  description TEXT NOT NULL,
  blocking INTEGER NOT NULL,
  evidence_uri TEXT
);
CREATE TABLE IF NOT EXISTS risk_contexts (
  use_case_id TEXT PRIMARY KEY,
  risk_score INTEGER NOT NULL,
  risk_tier TEXT NOT NULL,
  required_harnesses_json TEXT NOT NULL,
  required_approvals_json TEXT NOT NULL,
  rationale_json TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS harness_definitions (
  harness_id TEXT PRIMARY KEY,
  definition_json TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS harness_execution_plans (
  plan_id TEXT PRIMARY KEY,
  use_case_id TEXT NOT NULL,
  asset_id TEXT NOT NULL,
  risk_tier TEXT NOT NULL,
  plan_json TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS evaluation_runs (
  run_id TEXT PRIMARY KEY,
  plan_id TEXT NOT NULL,
  use_case_id TEXT NOT NULL,
  asset_id TEXT NOT NULL,
  status TEXT NOT NULL,
  final_score INTEGER,
  final_decision TEXT
);
CREATE TABLE IF NOT EXISTS harness_runs (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  run_id TEXT NOT NULL,
  harness_id TEXT NOT NULL,
  result_json TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS evidence_artifacts (
  artifact_id TEXT PRIMARY KEY,
  run_id TEXT NOT NULL,
  artifact_type TEXT NOT NULL,
  uri TEXT NOT NULL,
  content_hash TEXT
);
CREATE TABLE IF NOT EXISTS gate_decisions (
  run_id TEXT PRIMARY KEY,
  decision TEXT NOT NULL,
  rationale_json TEXT NOT NULL,
  blocking_findings_json TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS audit_events (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  actor TEXT NOT NULL,
  action TEXT NOT NULL,
  resource TEXT NOT NULL,
  details_json TEXT NOT NULL,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS event_outbox (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  topic TEXT NOT NULL,
  payload_json TEXT NOT NULL,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP,
  delivered_at TEXT
);
"""


def connect(path: Path = DB_PATH) -> sqlite3.Connection:
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with connect() as conn:
        conn.executescript(SCHEMA)


def put_json(table: str, key_col: str, key: str, data_col: str, data: dict[str, Any]) -> None:
    with connect() as conn:
        cols = [key_col, data_col]
        vals = [key, json.dumps(data, default=str)]
        placeholders = ",".join("?" for _ in vals)
        conn.execute(
            f"INSERT OR REPLACE INTO {table} ({','.join(cols)}) VALUES ({placeholders})",
            vals,
        )


def audit(actor: str, action: str, resource: str, details: dict[str, Any] | None = None) -> None:
    with connect() as conn:
        conn.execute(
            "INSERT INTO audit_events(actor, action, resource, details_json) VALUES(?,?,?,?)",
            (actor, action, resource, json.dumps(details or {})),
        )


def emit(topic: str, payload: dict[str, Any]) -> None:
    with connect() as conn:
        conn.execute(
            "INSERT INTO event_outbox(topic, payload_json) VALUES(?,?)",
            (topic, json.dumps(payload, default=str)),
        )
