from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DB_PATH = Path(os.getenv("HARNESS_DB_PATH", ROOT / ".harness" / "harness.sqlite3"))
EVIDENCE_DIR = Path(os.getenv("HARNESS_EVIDENCE_DIR", ROOT / ".harness" / "evidence"))
REPORT_DIR = Path(os.getenv("HARNESS_REPORT_DIR", ROOT / "reports" / "output"))
POLICY_FILE = Path(os.getenv("HARNESS_POLICY_FILE", ROOT / "packages" / "policy" / "rules.yaml"))
SCENARIO_DIR = ROOT / "scenarios"
