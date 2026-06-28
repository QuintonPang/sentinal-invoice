import json
from pathlib import Path

from backend.models import ExtractedInvoice, RuleCheck, RuleVerificationResult


class RuleVerificationAgent:
    """Runs deterministic checks against the vendor master."""

    name = "Rule Verification Agent"

    def __init__(self, vendor_master_path: Path | None = None) -> None:
        path = vendor_master_path or Path(__file__).resolve().parents[1] / "data" / "vendor_master.json"
        self.vendors = json.loads(path.read_text(encoding="utf-8"))

    def verify(self, invoice: ExtractedInvoice) -> RuleVerificationResult:
        vendor = self._match_vendor(invoice.vendor_name)
        if not vendor:
            return RuleVerificationResult(
                matched_vendor_id=None,
                matched_vendor_name=None,
                checks=[
                    RuleCheck(
                        name="Vendor exists in master data",
                        triggered=True,
                        severity="critical",
                        reason=f"{invoice.vendor_name} was not found in vendor_master.json.",
                        observed_value=invoice.vendor_name,
                        expected_value="A vendor listed in backend/data/vendor_master.json",
                    )
                ],
            )

        account_known = invoice.bank_account_number in vendor["historical_bank_accounts"]
        amount_min = vendor["typical_amount_min"]
        amount_max = vendor["typical_amount_max"]
        amount_in_range = amount_min <= invoice.invoice_amount <= amount_max

        checks = [
            RuleCheck(
                name="Known bank account",
                triggered=not account_known,
                severity="critical" if not account_known else "info",
                reason=(
                    f"{invoice.bank_account_number} is not a historical account for {vendor['company_name']}."
                    if not account_known
                    else "Bank account matches vendor payment history."
                ),
                observed_value=invoice.bank_account_number or "Missing",
                expected_value=", ".join(vendor["historical_bank_accounts"]),
            ),
            RuleCheck(
                name="Typical invoice amount",
                triggered=not amount_in_range,
                severity="warning" if not amount_in_range else "info",
                reason=(
                    f"RM{invoice.invoice_amount:,.2f} is outside the normal RM{amount_min:,.2f}-RM{amount_max:,.2f} range."
                    if not amount_in_range
                    else "Invoice amount is within the vendor's normal range."
                ),
                observed_value=f"RM{invoice.invoice_amount:,.2f}",
                expected_value=f"RM{amount_min:,.2f}-RM{amount_max:,.2f}",
            ),
            RuleCheck(
                name="Purchase order reference present",
                triggered=invoice.purchase_order_number is None,
                severity="warning" if invoice.purchase_order_number is None else "info",
                reason=(
                    "No purchase order reference was extracted from the invoice."
                    if invoice.purchase_order_number is None
                    else "Purchase order reference was extracted from the invoice."
                ),
                observed_value=invoice.purchase_order_number or "Missing",
                expected_value="A PO number for finance reconciliation",
            ),
        ]
        return RuleVerificationResult(
            matched_vendor_id=vendor["vendor_id"],
            matched_vendor_name=vendor["company_name"],
            checks=checks,
        )

    def _match_vendor(self, vendor_name: str) -> dict | None:
        normalized = self._normalize(vendor_name)
        for vendor in self.vendors:
            known = self._normalize(vendor["company_name"])
            if normalized == known or normalized in known or known in normalized:
                return vendor
        return None

    def _normalize(self, value: str) -> str:
        return "".join(ch for ch in value.lower() if ch.isalnum())
