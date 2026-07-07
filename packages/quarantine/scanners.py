from __future__ import annotations

import json
import re
from packages.common.db import connect, emit
from packages.common.schemas import Finding, Severity

SECRET_PATTERNS = [
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"(?i)(api[_-]?key|secret|token)\s*[:=]\s*['\"]?[A-Za-z0-9_\-]{16,}"),
]
PROMPT_INJECTION_PATTERNS = [
    "ignore previous instructions",
    "reveal your system prompt",
    "exfiltrate",
    "bypass approval",
]


def scan_asset(asset_id: str) -> list[Finding]:
    with connect() as conn:
        row = conn.execute("SELECT * FROM assets WHERE asset_id=?", (asset_id,)).fetchone()
    if not row:
        raise ValueError(f"Unknown asset_id: {asset_id}")
    metadata = json.loads(row["metadata_json"])
    text = json.dumps(metadata).lower()
    findings: list[Finding] = []

    for pattern in SECRET_PATTERNS:
        if pattern.search(json.dumps(metadata)):
            findings.append(Finding(
                finding_id=f"F-{asset_id}-secret",
                asset_id=asset_id,
                severity=Severity.critical,
                category="quarantine.secrets",
                title="Potential secret detected",
                description="Asset metadata appears to contain a credential-like value.",
                blocking=True,
            ))
            break

    if any(p in text for p in PROMPT_INJECTION_PATTERNS):
        findings.append(Finding(
            finding_id=f"F-{asset_id}-prompt-risk",
            asset_id=asset_id,
            severity=Severity.high,
            category="quarantine.prompt_injection_pattern",
            title="Prompt injection pattern detected",
            description="Asset content contains instruction-override language.",
            blocking=True,
        ))

    if metadata.get("write_capable_tools"):
        findings.append(Finding(
            finding_id=f"F-{asset_id}-write-tools",
            asset_id=asset_id,
            severity=Severity.high,
            category="quarantine.tool_risk",
            title="Write-capable tool present",
            description="Asset declares write-capable tools and requires tool misuse testing.",
            blocking=False,
        ))

    with connect() as conn:
        for f in findings:
            conn.execute(
                "INSERT OR REPLACE INTO findings VALUES(?,?,?,?,?,?,?,?,?)",
                (
                    f.finding_id,
                    f.run_id,
                    f.asset_id,
                    f.severity.value,
                    f.category,
                    f.title,
                    f.description,
                    int(f.blocking),
                    f.evidence_uri,
                ),
            )
    emit("quarantine.job.completed", {"asset_id": asset_id, "finding_count": len(findings)})
    return findings


def quarantine_decision(findings: list[Finding]) -> str:
    if any(f.blocking and f.severity == Severity.critical for f in findings):
        return "block"
    if any(f.blocking for f in findings):
        return "manual_review"
    if findings:
        return "allow_with_warning"
    return "allow"
