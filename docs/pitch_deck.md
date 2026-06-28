# SentinelInvoice Pitch Deck

## Slide 1: Title
- SentinelInvoice
- Fintech invoice fraud detection for Malaysian SMEs
- Multi-agent invoice risk intelligence with local AI reasoning
- Demo-ready: Streamlit frontend + FastAPI backend

## Slide 2: Problem Statement
- SMEs receive thousands of supplier invoices each month.
- Business Email Compromise (BEC) and supplier impersonation are top payment fraud risks.
- Existing workflows rely on manual review and spreadsheets.
- The cost of a single BEC payment redirection can be catastrophic.

## Slide 3: Target Users
- Procurement and finance teams in SMEs
- Accounts payable operations managers
- CFOs and finance controllers
- Risk/compliance teams in mid-market businesses

## Slide 4: Real Workflow Pain
- Invoices arrive by email, often with urgent payment-change language.
- Accounts payable teams must verify supplier details, bank accounts, amounts, and PO matches.
- Manual checks are slow, error-prone, and hard to document.
- Fraud detection needs explainability and audit trail for approvals.

## Slide 5: Solution Overview
- SentinelInvoice automates invoice fraud detection with a four-agent pipeline.
- Supports demo invoices and real PDF upload.
- Uses invoice extraction, rule verification, AI-augmented reasoning, and action recommendation.
- Produces a transparent audit report for every invoice.

## Slide 6: Key Features
- PDF invoice extraction into structured fields.
- Vendor master verification for bank accounts and amount ranges.
- Local LLM-powered risk explanation with deterministic fraud scoring.
- Action/alert recommendations for payment workflows.
- Full agent handoff trace and audit report generation.

## Slide 7: Technical Architecture
- Frontend: Streamlit app for upload and demo control.
- Backend: FastAPI API for invoice analysis.
- Agent pipeline:
  1. Extraction Agent
  2. Rule Verification Agent
  3. Risk Reasoning Agent
  4. Action/Alert Agent
- Data: `vendor_master.json` and `risk_reasoning_cache.json`
- Local AI: `transformers` + `distilgpt2` for reasoning text

## Slide 8: Market and Adoption
- Target market: Malaysian SME finance teams and regional AP departments.
- Adoption path: pilot with supplier invoice review teams.
- Value propositions:
  - faster fraud detection
  - reduced payment risk
  - audit trail for approvals
  - explainable recommendations

## Slide 9: Pricing / Commercial Model
- SaaS or on-premise deployment for finance and accounting teams.
- Pricing tiers based on monthly invoice volume:
  - Starter: basic supplier verification + demo analytics
  - Professional: full agent pipeline + local reasoning
  - Enterprise: integration to ERP, audit reports, policy custom rules
- Additional value: fraud investigation support, vendor onboarding verification

## Slide 10: Innovation & Differentiation
- Not just a chatbot: agentic pipeline with explainability.
- Combines rules, structured invoice extraction, and AI-generated reasoning.
- Uses local AI inference to avoid dependency on external LLM APIs.
- Designed for real finance workflows and risk mitigation, not generative chat.

## Slide 11: Demo Flow
- Launch backend and frontend.
- Choose a demo invoice: Low, Medium, or High risk.
- Watch the flow through extraction, rule verification, reasoning, and action recommendation.
- Inspect the audit report and agent handoff details.

## Slide 12: Summary
- SentinelInvoice addresses a real fintech fraud problem.
- The app is built as a multi-agent pipeline with local AI augmentation.
- It is demo-ready and designed for rapid SME adoption.
- Next step: pilot with an accounts payable team.
