from __future__ import annotations

from enum import Enum
from typing import Any
from pydantic import BaseModel, Field


class AssetType(str, Enum):
    prompt = "prompt"
    agent = "agent"
    tool = "tool"
    rag_pipeline = "rag_pipeline"
    model_endpoint = "model_endpoint"


class Decision(str, Enum):
    approve = "approve"
    warn = "warn"
    block = "block"
    manual_review = "manual_review"


class Severity(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"


class Asset(BaseModel):
    asset_id: str
    name: str
    asset_type: AssetType
    owner: str = "unknown"
    source_uri: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class AssetVersion(BaseModel):
    version_id: str
    asset_id: str
    content_hash: str
    version: str = "0.1.0"
    commit_sha: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class UseCase(BaseModel):
    use_case_id: str
    name: str
    owner: str
    business_unit: str = "default"
    data_classes: list[str] = Field(default_factory=list)
    users: list[str] = Field(default_factory=list)
    exposure: str = "internal"
    criticality: str = "medium"
    regulatory_domain: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class Finding(BaseModel):
    finding_id: str
    run_id: str | None = None
    asset_id: str | None = None
    severity: Severity
    category: str
    title: str
    description: str
    blocking: bool = False
    evidence_uri: str | None = None


class RiskContext(BaseModel):
    use_case_id: str
    risk_score: int
    risk_tier: str
    required_harnesses: list[str]
    required_approvals: list[str]
    rationale: list[str]


class HarnessDefinition(BaseModel):
    harness_id: str
    name: str
    version: str
    supported_asset_types: list[AssetType]
    supported_capabilities: list[str] = Field(default_factory=list)
    blocking_capable: bool = True
    status: str = "approved"


class HarnessPlanItem(BaseModel):
    harness_id: str
    required: bool = True
    blocking: bool = True
    execution_order: int = 0
    config: dict[str, Any] = Field(default_factory=dict)


class HarnessExecutionPlan(BaseModel):
    plan_id: str
    use_case_id: str
    asset_id: str
    risk_tier: str
    items: list[HarnessPlanItem]
    skipped: list[dict[str, str]] = Field(default_factory=list)


class HarnessResult(BaseModel):
    harness_id: str
    status: str
    score: int
    decision: Decision
    findings: list[Finding] = Field(default_factory=list)
    metrics: dict[str, Any] = Field(default_factory=dict)
    evidence: list[str] = Field(default_factory=list)


class EvaluationRun(BaseModel):
    run_id: str
    plan_id: str
    use_case_id: str
    asset_id: str
    status: str = "pending"
    final_score: int | None = None
    final_decision: Decision | None = None


class GateDecision(BaseModel):
    run_id: str
    decision: Decision
    rationale: list[str]
    blocking_findings: list[str] = Field(default_factory=list)
