import json
from difflib import SequenceMatcher
from datetime import datetime
from pathlib import Path

import torch
from transformers import pipeline

from backend.models import ExtractedInvoice, FraudSignal, RiskReasoningResult, RuleVerificationResult, ScoreComponent


class RiskReasoningAgent:
    """Loads pre-cached LLM reasoning and falls back to deterministic synthesis."""

    name = "Risk Reasoning Agent"

    def __init__(self, cache_path: Path | None = None, vendor_master_path: Path | None = None) -> None:
        data_dir = Path(__file__).resolve().parents[1] / "data"
        self.cache = json.loads((cache_path or data_dir / "risk_reasoning_cache.json").read_text(encoding="utf-8"))
        self.vendors = json.loads((vendor_master_path or data_dir / "vendor_master.json").read_text(encoding="utf-8"))
        self.llm = self._load_reasoning_model()

    def _load_reasoning_model(self):
        try:
            device = 0 if torch.cuda.is_available() else -1
            return pipeline(
                "text-generation",
                model="distilgpt2",
                device=device,
                return_full_text=False,
            )
        except Exception:
            return None

    def reason(self, invoice: ExtractedInvoice, rules: RuleVerificationResult) -> RiskReasoningResult:
        domain_analysis = self._domain_analysis(invoice, rules)
        fraud_signals = self._fraud_signals(invoice, rules, domain_analysis)
        score_breakdown = [
            ScoreComponent(label=signal.name, points=signal.points, reason=signal.reason)
            for signal in fraud_signals
            if signal.triggered and signal.points > 0
        ]
        risk_score = min(sum(item.points for item in score_breakdown), 100)
        bec_pattern_explanation = self._bec_pattern_explanation(invoice, rules, fraud_signals)
        triggered = [check for check in rules.checks if check.triggered]
        cached = self.cache.get(invoice.invoice_id) or self.cache.get(invoice.content_hash)
        llm_explanation = self._generate_llm_explanation(invoice, rules, fraud_signals, risk_score)

        if cached:
            return RiskReasoningResult(
                cache_key=invoice.invoice_id,
                source="llm_augmented" if llm_explanation else "pre_cached",
                risk_score=risk_score,
                fraud_signals=fraud_signals,
                score_breakdown=score_breakdown,
                bec_pattern_explanation=bec_pattern_explanation,
                explanation=llm_explanation or cached.get("explanation", ""),
                domain_analysis=cached.get("domain_analysis", domain_analysis),
                verdict=cached.get("verdict", "High" if risk_score >= 70 else "Medium" if risk_score >= 35 or triggered else "Low"),
                **{k: v for k, v in cached.items() if k not in {"explanation", "domain_analysis", "verdict"}},
            )

        verdict = "High" if risk_score >= 70 else "Medium" if risk_score >= 35 or triggered else "Low"
        fallback_explanation = (
            "Pre-cached Groq reasoning was not found for this invoice, so the demo fallback synthesized the rule outputs. "
            f"{len(triggered)} rule check(s) triggered. {domain_analysis}"
        )
        explanation = llm_explanation or fallback_explanation
        return RiskReasoningResult(
            verdict=verdict,
            risk_score=risk_score,
            explanation=explanation,
            domain_analysis=domain_analysis,
            bec_pattern_explanation=bec_pattern_explanation,
            fraud_signals=fraud_signals,
            score_breakdown=score_breakdown,
            cache_key=invoice.content_hash,
            source="llm_augmented" if llm_explanation else "fallback_rule_based",
        )

    def _generate_llm_explanation(self, invoice: ExtractedInvoice, rules: RuleVerificationResult, fraud_signals: list[FraudSignal], risk_score: int) -> str | None:
        if not self.llm:
            return None

        checks = []
        for check in rules.checks:
            status = "Triggered" if check.triggered else "Clear"
            checks.append(f"- {check.name}: {status}. {check.reason}")

        prompt = (
            "You are an invoice fraud detection analyst. Review the invoice details and rule checks below, "
            "then write one concise paragraph explaining the likely risk level and what makes this invoice suspicious or safe.\n\n"
            "Invoice details:\n"
            f"Invoice ID: {invoice.invoice_id}\n"
            f"Vendor: {invoice.vendor_name}\n"
            f"Amount: RM{invoice.invoice_amount:,.2f}\n"
            f"Bank account: {invoice.bank_account_number}\n"
            f"Sender email domain: {invoice.sender_email_domain}\n"
            f"Invoice date: {invoice.invoice_date}\n"
            f"Purchase order number: {invoice.purchase_order_number or 'Missing'}\n"
            f"Text excerpt: {invoice.text_excerpt[:250]}\n\n"
            "Rule checks:\n"
            + "\n".join(checks)
            + "\n\nPlease write a concise, professional risk explanation." 
        )

        try:
            response = self.llm(prompt, max_new_tokens=120, do_sample=False)
            generated = response[0]["generated_text"].strip()
            return generated
        except Exception:
            return None

    def _domain_analysis(self, invoice: ExtractedInvoice, rules: RuleVerificationResult) -> str:
        vendor = next((item for item in self.vendors if item["vendor_id"] == rules.matched_vendor_id), None)
        if not vendor:
            return "No legitimate domain could be checked because the vendor was not matched."
        legitimate = vendor["legitimate_email_domain"]
        observed = invoice.sender_email_domain
        if observed == legitimate:
            return "The sender domain matches the legitimate vendor domain."
        similarity = SequenceMatcher(None, observed, legitimate).ratio()
        if similarity >= 0.78:
            return f"The sender domain {observed} is similar to {legitimate}, which may indicate typosquatting."
        return f"The sender domain {observed} does not match the legitimate domain {legitimate}."

    def _fraud_signals(
        self,
        invoice: ExtractedInvoice,
        rules: RuleVerificationResult,
        domain_analysis: str,
    ) -> list[FraudSignal]:
        rule_points = {
            "Vendor exists in master data": 45,
            "Known bank account": 40,
            "Typical invoice amount": 20,
            "Purchase order reference present": 12,
        }
        signals = [
            FraudSignal(
                name=check.name,
                triggered=check.triggered,
                points=rule_points.get(check.name, 10) if check.triggered else 0,
                reason=check.reason,
                evidence=f"Observed: {check.observed_value or 'n/a'}; Expected: {check.expected_value or 'n/a'}",
            )
            for check in rules.checks
        ]

        vendor = next((item for item in self.vendors if item["vendor_id"] == rules.matched_vendor_id), None)
        if vendor:
            legitimate = vendor["legitimate_email_domain"]
            observed = invoice.sender_email_domain
            similarity = SequenceMatcher(None, observed, legitimate).ratio()
            domain_triggered = observed != legitimate
            signals.append(
                FraudSignal(
                    name="Sender domain anomaly",
                    triggered=domain_triggered,
                    points=30 if similarity >= 0.78 else 22 if domain_triggered else 0,
                    reason=domain_analysis,
                    evidence=f"Observed domain: {observed}; Legitimate domain: {legitimate}; Similarity: {similarity:.2f}",
                )
            )

        urgent_terms = ["urgent", "immediate", "within 24 hours", "expedited", "updated settlement", "new account"]
        excerpt = invoice.text_excerpt.lower()
        matched_terms = [term for term in urgent_terms if term in excerpt]
        signals.append(
            FraudSignal(
                name="Urgency or payment-change language",
                triggered=bool(matched_terms),
                points=10 if matched_terms else 0,
                reason=(
                    "Invoice text contains wording often seen in payment-redirection attempts."
                    if matched_terms
                    else "No urgency or payment-change language was detected."
                ),
                evidence=", ".join(matched_terms) if matched_terms else "No matching terms",
            )
        )

        weekend = self._is_weekend(invoice.invoice_date)
        signals.append(
            FraudSignal(
                name="Weekend invoice date",
                triggered=weekend,
                points=6 if weekend else 0,
                reason=(
                    "The invoice date falls on a weekend, which can be a mild operational anomaly."
                    if weekend
                    else "The invoice date is not a weekend."
                ),
                evidence=invoice.invoice_date,
            )
        )
        return signals

    def _is_weekend(self, raw_date: str) -> bool:
        for pattern in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%m/%d/%Y", "%m-%d-%Y"):
            try:
                return datetime.strptime(raw_date, pattern).weekday() >= 5
            except ValueError:
                continue
        return False

    def _bec_pattern_explanation(
        self,
        invoice: ExtractedInvoice,
        rules: RuleVerificationResult,
        fraud_signals: list[FraudSignal],
    ) -> str:
        triggered = {signal.name for signal in fraud_signals if signal.triggered}
        if "Known bank account" in triggered and "Sender domain anomaly" in triggered:
            return (
                "This resembles payment-redirection BEC: the invoice uses a known vendor identity while introducing "
                "a different payment account and a lookalike sender domain."
            )
        if "Sender domain anomaly" in triggered:
            return (
                "This resembles supplier-impersonation BEC because the email domain does not cleanly match the "
                "vendor's trusted domain."
            )
        if "Known bank account" in triggered:
            return (
                "This resembles bank-account substitution risk because the payment destination does not match "
                "vendor history."
            )
        if not rules.matched_vendor_id:
            return "This could indicate unknown-vendor fraud because the supplier identity was not found in master data."
        return "No strong BEC pattern was detected from the current invoice evidence."
