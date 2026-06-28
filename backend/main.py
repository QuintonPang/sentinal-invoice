from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile

from backend.agents.action_agent import ActionAlertAgent
from backend.agents.audit_agent import AuditReportAgent
from backend.agents.extraction_agent import ExtractionAgent
from backend.agents.risk_reasoning_agent import RiskReasoningAgent
from backend.agents.rule_agent import RuleVerificationAgent
from backend.models import HandoffRecord, PipelineResult


app = FastAPI(title="SentinelInvoice API", version="0.1.0")

extraction_agent = ExtractionAgent()
rule_agent = RuleVerificationAgent()
risk_reasoning_agent = RiskReasoningAgent()
action_agent = ActionAlertAgent()
audit_report_agent = AuditReportAgent()

ROOT_DIR = Path(__file__).resolve().parents[1]
DEMO_INVOICES = {
    "low": ROOT_DIR / "samples" / "low_risk_bumi_cekap.pdf",
    "medium": ROOT_DIR / "samples" / "medium_risk_meranti_parts.pdf",
    "high": ROOT_DIR / "samples" / "high_risk_awan_timur.pdf",
}


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/analyze-invoice", response_model=PipelineResult)
async def analyze_invoice(file: UploadFile = File(...)) -> PipelineResult:
    pdf_bytes = await file.read()
    return run_pipeline(pdf_bytes, filename=file.filename or "uploaded_invoice.pdf")


@app.get("/demo-invoice/{case_id}", response_model=PipelineResult)
def analyze_demo_invoice(case_id: str) -> PipelineResult:
    pdf_path = DEMO_INVOICES.get(case_id.lower())
    if not pdf_path or not pdf_path.exists():
        raise HTTPException(status_code=404, detail="Demo invoice case must be low, medium, or high.")
    return run_pipeline(pdf_path.read_bytes(), filename=pdf_path.name)


def run_pipeline(pdf_bytes: bytes, filename: str) -> PipelineResult:
    extraction = extraction_agent.extract(pdf_bytes, filename=filename)
    rule_verification = rule_agent.verify(extraction)
    risk_reasoning = risk_reasoning_agent.reason(extraction, rule_verification)
    recommended_action = action_agent.recommend(risk_reasoning)
    result = PipelineResult(
        extraction=extraction,
        rule_verification=rule_verification,
        risk_reasoning=risk_reasoning,
        recommended_action=recommended_action,
        handoffs=[
            HandoffRecord(
                from_agent="Extraction Agent",
                to_agent="Rule Verification Agent",
                payload_summary=(
                    f"Structured invoice {extraction.invoice_id}: vendor={extraction.vendor_name}, "
                    f"account={extraction.bank_account_number}, amount=RM{extraction.invoice_amount:,.2f}."
                ),
            ),
            HandoffRecord(
                from_agent="Rule Verification Agent",
                to_agent="Risk Reasoning Agent",
                payload_summary=(
                    f"{sum(1 for check in rule_verification.checks if check.triggered)} rule(s) triggered "
                    f"for matched vendor {rule_verification.matched_vendor_name or 'None'}."
                ),
            ),
            HandoffRecord(
                from_agent="Risk Reasoning Agent",
                to_agent="Action/Alert Agent",
                payload_summary=(
                    f"Verdict={risk_reasoning.verdict}, score={risk_reasoning.risk_score}/100, "
                    f"source={risk_reasoning.source}."
                ),
            ),
        ],
    )
    report_path = audit_report_agent.write(result)
    result.audit_report_path = report_path
    audit_report_agent.write(result)
    return result
