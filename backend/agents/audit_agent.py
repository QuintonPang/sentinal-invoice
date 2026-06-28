import json
from pathlib import Path

from backend.models import PipelineResult


class AuditReportAgent:
    """Persists each analysis as a JSON audit report for finance review."""

    name = "Audit Report Agent"

    def __init__(self, reports_dir: Path | None = None) -> None:
        self.reports_dir = reports_dir or Path(__file__).resolve().parents[2] / "reports"

    def write(self, result: PipelineResult) -> str:
        self.reports_dir.mkdir(exist_ok=True)
        safe_invoice_id = "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in result.extraction.invoice_id)
        path = self.reports_dir / f"{safe_invoice_id}_analysis.json"
        path.write_text(json.dumps(result.model_dump(), indent=2), encoding="utf-8")
        return str(path)
