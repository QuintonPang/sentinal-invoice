from typing import Literal

from pydantic import BaseModel, Field


RiskVerdict = Literal["Low", "Medium", "High"]


class ExtractedInvoice(BaseModel):
    invoice_id: str
    vendor_name: str
    bank_account_number: str
    invoice_amount: float
    currency: str = "MYR"
    sender_email_domain: str
    invoice_date: str
    purchase_order_number: str | None = None
    content_hash: str
    extracted_evidence: dict[str, str] = Field(default_factory=dict)
    text_excerpt: str = ""


class RuleCheck(BaseModel):
    name: str
    triggered: bool
    severity: Literal["info", "warning", "critical"]
    reason: str
    observed_value: str | None = None
    expected_value: str | None = None


class RuleVerificationResult(BaseModel):
    matched_vendor_id: str | None
    matched_vendor_name: str | None
    checks: list[RuleCheck]


class FraudSignal(BaseModel):
    name: str
    triggered: bool
    points: int
    reason: str
    evidence: str


class ScoreComponent(BaseModel):
    label: str
    points: int
    reason: str


class RiskReasoningResult(BaseModel):
    verdict: RiskVerdict
    risk_score: int
    explanation: str
    domain_analysis: str
    bec_pattern_explanation: str
    fraud_signals: list[FraudSignal] = Field(default_factory=list)
    score_breakdown: list[ScoreComponent] = Field(default_factory=list)
    cache_key: str
    source: Literal["pre_cached", "fallback_rule_based", "llm_augmented"] = "pre_cached"


class ActionResult(BaseModel):
    action: str
    workflow_status: str
    integration_note: str
    requires_human_review: bool
    next_steps: list[str] = Field(default_factory=list)
    escalation_channel: str | None = None


class HandoffRecord(BaseModel):
    from_agent: str
    to_agent: str
    payload_summary: str


class PipelineResult(BaseModel):
    extraction: ExtractedInvoice
    rule_verification: RuleVerificationResult
    risk_reasoning: RiskReasoningResult
    recommended_action: ActionResult
    audit_report_path: str | None = None
    handoffs: list[HandoffRecord] = Field(default_factory=list)
    pipeline_steps: list[str] = Field(
        default_factory=lambda: [
            "Extraction Agent",
            "Rule Verification Agent",
            "Risk Reasoning Agent",
            "Action/Alert Agent",
        ]
    )
