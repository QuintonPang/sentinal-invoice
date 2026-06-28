from pathlib import Path

import fitz


ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = ROOT / "samples"


INVOICES = [
    {
        "filename": "low_risk_bumi_cekap.pdf",
        "title": "Bumi Cekap Office Supplies Sdn Bhd",
        "invoice_id": "INV-BUMI-2026-0094",
        "vendor": "Bumi Cekap Office Supplies Sdn Bhd",
        "bank_account": "860133440021",
        "amount": "RM4,800.00",
        "from": "accounts@bumicekap.my",
        "date": "2026-06-23",
        "po_number": "PO-BC-2026-0194",
        "notes": "Routine office supplies and pantry restocking for June 2026.",
    },
    {
        "filename": "medium_risk_meranti_parts.pdf",
        "title": "Meranti Industrial Parts Sdn Bhd",
        "invoice_id": "INV-MERANTI-2026-1188",
        "vendor": "Meranti Industrial Parts Sdn Bhd",
        "bank_account": "704488120077",
        "amount": "RM91,000.00",
        "from": "finance@meranti-parts.com.my",
        "date": "2026-06-22",
        "po_number": "PO-MIP-2026-0331",
        "notes": "Industrial pump assemblies and urgent maintenance replacement parts.",
    },
    {
        "filename": "high_risk_awan_timur.pdf",
        "title": "Awan Timur Logistics Sdn Bhd",
        "invoice_id": "INV-AWAN-2026-0417",
        "vendor": "Awan Timur Logistics Sdn Bhd",
        "bank_account": "998877665544",
        "amount": "RM18,500.00",
        "from": "billing@awantirnur.com.my",
        "date": "2026-06-20",
        "po_number": "",
        "notes": "Expedited freight charges. Payment requested to updated settlement account.",
    },
]


def add_text(page: fitz.Page, x: int, y: int, text: str, size: int = 11, bold: bool = False) -> int:
    font = "helv" if not bold else "hebo"
    page.insert_text((x, y), text, fontsize=size, fontname=font, color=(0.08, 0.11, 0.18))
    return y + int(size * 1.7)


def create_invoice_pdf(invoice: dict[str, str]) -> None:
    document = fitz.open()
    page = document.new_page(width=595, height=842)

    page.draw_rect(fitz.Rect(0, 0, 595, 96), color=(0.07, 0.16, 0.29), fill=(0.07, 0.16, 0.29))
    page.insert_text((48, 58), "SentinelInvoice Demo Invoice", fontsize=20, fontname="hebo", color=(1, 1, 1))
    page.insert_text((48, 82), invoice["title"], fontsize=11, fontname="helv", color=(0.86, 0.9, 0.96))

    y = 145
    y = add_text(page, 48, y, "Invoice Details", size=15, bold=True)
    y = add_text(page, 48, y + 8, f"Invoice ID: {invoice['invoice_id']}")
    y = add_text(page, 48, y, f"Vendor: {invoice['vendor']}")
    y = add_text(page, 48, y, f"Bank Account: {invoice['bank_account']}")
    y = add_text(page, 48, y, f"Total Amount: {invoice['amount']}")
    y = add_text(page, 48, y, f"From: {invoice['from']}")
    y = add_text(page, 48, y, f"Invoice Date: {invoice['date']}")
    if invoice["po_number"]:
        y = add_text(page, 48, y, f"PO Number: {invoice['po_number']}")

    y += 24
    y = add_text(page, 48, y, "Description", size=15, bold=True)
    y = add_text(page, 48, y + 8, invoice["notes"])

    y += 40
    page.draw_rect(fitz.Rect(48, y, 547, y + 92), color=(0.82, 0.84, 0.88), fill=(0.98, 0.98, 0.99))
    add_text(page, 68, y + 30, "Payment Instructions", size=13, bold=True)
    add_text(page, 68, y + 58, f"Please remit payment to account {invoice['bank_account']} within 7 days.")

    page.insert_text(
        (48, 790),
        "Generated sample for SentinelInvoice agentic fraud-detection demo.",
        fontsize=9,
        fontname="helv",
        color=(0.4, 0.45, 0.52),
    )

    output_path = OUTPUT_DIR / invoice["filename"]
    document.save(output_path)
    document.close()
    print(output_path)


def main() -> None:
    OUTPUT_DIR.mkdir(exist_ok=True)
    for invoice in INVOICES:
        create_invoice_pdf(invoice)


if __name__ == "__main__":
    main()
