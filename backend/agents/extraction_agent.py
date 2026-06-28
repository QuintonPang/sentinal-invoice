import hashlib
import re
from pathlib import Path

import fitz

from backend.models import ExtractedInvoice


FIELD_PATTERNS = {
    "invoice_id": r"(?:Invoice\s*(?:No\.?|ID|#)\s*[:\-]\s*)([A-Z0-9\-\/]+)",
    "vendor_name": r"(?:Vendor|Supplier|Supplier\s*Name|Bill\s*From|Beneficiary\s*Name)\s*[:\-]\s*(.+)",
    "bank_account_number": r"(?:Bank\s*Account|Beneficiary\s*Account|Payment\s*Account|Account\s*No\.?|Acct\s*No\.?)\s*[:\-]\s*([0-9\-\s]+)",
    "invoice_amount": r"(?:Grand\s*Total|Amount\s*Due|Total\s*(?:Due|Amount)?|Amount)\s*[:\-]\s*(?:RM|MYR)?\s*([0-9,]+(?:\.[0-9]{2})?)",
    "sender_email_domain": r"(?:Sender\s*Domain|Email\s*Domain|From)\s*[:\-]\s*(?:[A-Z0-9._%+\-]+@)?([A-Z0-9.\-]+\.[A-Z]{2,})",
    "invoice_date": r"(?:Invoice\s*Date|Date)\s*[:\-]\s*([0-9]{1,2}[\/\-][0-9]{1,2}[\/\-][0-9]{2,4}|[0-9]{4}\-[0-9]{2}\-[0-9]{2})",
    "purchase_order_number": r"(?:Purchase\s*Order|PO\s*(?:No\.?|Number|#)?)\s*[:\-]\s*([A-Z0-9\-\/]+)",
}


class ExtractionAgent:
    """Parses invoice PDFs into a normalized structure for downstream agents."""

    name = "Extraction Agent"

    def extract(self, pdf_bytes: bytes, filename: str = "uploaded_invoice.pdf") -> ExtractedInvoice:
        text = self._read_pdf_text(pdf_bytes)
        content_hash = hashlib.sha256(pdf_bytes).hexdigest()

        values = {field: self._find_value(pattern, text) for field, pattern in FIELD_PATTERNS.items()}
        invoice_id = values["invoice_id"] or Path(filename).stem.upper()

        return ExtractedInvoice(
            invoice_id=invoice_id,
            vendor_name=values["vendor_name"] or "Unknown Vendor",
            bank_account_number=self._normalize_account(values["bank_account_number"] or ""),
            invoice_amount=self._parse_amount(values["invoice_amount"] or "0"),
            sender_email_domain=(values["sender_email_domain"] or "unknown.local").lower(),
            invoice_date=values["invoice_date"] or "Unknown",
            purchase_order_number=values["purchase_order_number"],
            content_hash=content_hash,
            extracted_evidence={key: value for key, value in values.items() if value},
            text_excerpt=self._excerpt(text),
        )

    def _read_pdf_text(self, pdf_bytes: bytes) -> str:
        with fitz.open(stream=pdf_bytes, filetype="pdf") as document:
            return "\n".join(page.get_text("text") for page in document)

    def _find_value(self, pattern: str, text: str) -> str | None:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if not match:
            return None
        return match.group(1).strip()

    def _normalize_account(self, account: str) -> str:
        return re.sub(r"\D", "", account)

    def _parse_amount(self, amount: str) -> float:
        return float(amount.replace(",", ""))

    def _excerpt(self, text: str) -> str:
        clean = re.sub(r"\s+", " ", text).strip()
        return clean[:1800]
