from pptx import Presentation
from pptx.util import Pt

prs = Presentation()

slides = [
    (
        "SentinelInvoice",
        [
            "Fintech invoice fraud detection for Malaysian SMEs",
            "Multi-agent invoice risk intelligence with local AI reasoning",
            "Demo-ready: Streamlit frontend + FastAPI backend",
        ],
        "Introduce yourself and the product. Mention it is a demo for SME invoice fraud detection.",
    ),
    (
        "Problem Statement",
        [
            "SMEs process supplier invoices manually and face high fraud risk.",
            "Business Email Compromise and supplier impersonation are common threats.",
            "Manual review is slow, error-prone, and lacks strong audit trails.",
            "A single fraudulent payment can cause major financial loss.",
        ],
        "Explain the real pain point for finance and procurement teams.",
    ),
    (
        "Target Users",
        [
            "Procurement and finance teams in SMEs",
            "Accounts payable operations managers",
            "CFOs and finance controllers",
            "Risk and compliance teams in mid-market companies",
        ],
        "Describe who benefits most from this solution.",
    ),
    (
        "Workflow Pain",
        [
            "Invoices arrive with urgent or payment-change language.",
            "Teams must verify supplier identity, bank account, and PO matches.",
            "Manual checks take time and are inconsistent.",
            "Auditable, explainable fraud intelligence is required.",
        ],
        "Highlight how current processes fail and why it matters.",
    ),
    (
        "Solution Overview",
        [
            "SentinelInvoice automates invoice fraud detection.",
            "It uses a four-agent pipeline for extraction, verification, reasoning, and action.",
            "Supports demo invoices and real PDF upload.",
            "Produces transparent audit reports for every review.",
        ],
        "Summarize the product and why it solves the problem.",
    ),
    (
        "Key Features",
        [
            "PDF invoice extraction into structured fields",
            "Vendor master verification for bank account and amount checks",
            "Local AI reasoning using distilgpt2 for concise risk explanations",
            "Action/alert recommendations with human review guidance",
            "Agent handoff trace and audit report generation",
        ],
        "Walk through the core capabilities users will see.",
    ),
    (
        "Technical Architecture",
        [
            "Frontend: Streamlit app for demo and upload",
            "Backend: FastAPI service for invoice analysis",
            "Agents: Extraction, Rule Verification, Risk Reasoning, Action/Alert",
            "Data: vendor_master.json, risk_reasoning_cache.json",
            "Local AI: transformers + distilgpt2 for reasoning text",
        ],
        "Explain the backend/frontend split and data flow.",
    ),
    (
        "Market Adoption",
        [
            "Target market: Malaysian SMEs and regional AP teams",
            "Adoption path: pilot with accounts payable and procurement teams",
            "Value: faster fraud detection, lower payment risk, better auditability",
            "Implementation: lightweight local demo or pilot system",
        ],
        "Describe how customers can adopt the product.",
    ),
    (
        "Commercial Model",
        [
            "SaaS or on-premise deployment for finance teams",
            "Pricing tiers by invoice volume: Starter, Professional, Enterprise",
            "Professional tier includes full agent workflow and AI reasoning",
            "Enterprise adds ERP integration, custom rules, audit reporting",
        ],
        "Explain the business and pricing logic.",
    ),
    (
        "Innovation & Differentiation",
        [
            "Not just a chatbot: an agentic workflow with explainability",
            "Combines structured extraction, rules, and AI-generated reasoning",
            "Uses local AI inference to reduce external API dependency",
            "Designed for real finance workflows, not generic chat",
        ],
        "Highlight what makes this product unique.",
    ),
    (
        "Demo Flow",
        [
            "Launch backend and frontend",
            "Select a demo invoice: Low, Medium, or High risk",
            "Observe extraction, verification, AI reasoning, and action recommendation",
            "Review the audit report and agent handoff details",
        ],
        "Describe the live demo the judges will see.",
    ),
    (
        "Summary",
        [
            "SentinelInvoice solves a real fintech invoice fraud problem",
            "Built as a multi-agent pipeline with local AI augmentation",
            "Demo-ready and positioned for rapid SME adoption",
            "Next step: pilot with an accounts payable team",
        ],
        "Close with the main value proposition and next step.",
    ),
]

for title, bullets, notes in slides:
    slide_layout = prs.slide_layouts[1]
    slide = prs.slides.add_slide(slide_layout)
    slide.shapes.title.text = title
    body = slide.shapes.placeholders[1].text_frame
    body.clear()
    for i, bullet in enumerate(bullets):
        if i == 0:
            p = body.paragraphs[0]
            p.text = bullet
        else:
            p = body.add_paragraph()
            p.text = bullet
            p.level = 0
        p.font.size = Pt(18)
    if notes:
        slide.notes_slide.notes_text_frame.text = notes

prs.save('docs/SentinelInvoice_pitch_deck.pptx')
print('Created docs/SentinelInvoice_pitch_deck.pptx')
