from __future__ import annotations

import hashlib
from pathlib import Path
from packages.common.config import EVIDENCE_DIR
from packages.common.db import connect, emit


def write_evidence(run_id: str, artifact_type: str, name: str, content: str) -> str:
    run_dir = EVIDENCE_DIR / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    path = run_dir / name
    path.write_text(content)
    digest = hashlib.sha256(content.encode()).hexdigest()
    artifact_id = f"ART-{run_id}-{artifact_type}-{digest[:8]}"
    with connect() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO evidence_artifacts VALUES(?,?,?,?,?)",
            (artifact_id, run_id, artifact_type, str(path), digest),
        )
    emit("evidence.created", {"artifact_id": artifact_id, "run_id": run_id, "uri": str(path)})
    return str(path)
