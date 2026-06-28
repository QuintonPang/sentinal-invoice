# SentinelInvoice Architecture

```mermaid
flowchart LR
    A[Invoice PDF Upload or Demo Case] --> B[Extraction Agent]
    B --> C[Rule Verification Agent]
    C --> D[Risk Reasoning Agent]
    D --> E[Action/Alert Agent]
    E --> F[Payment Workflow Decision]
    E --> G[Audit Report JSON]

    B -. structured invoice fields .-> C
    C -. deterministic rule evidence .-> D
    D -. verdict, score, BEC explanation .-> E
```

## Agent Responsibilities

| Agent | Responsibility | Output |
| --- | --- | --- |
| Extraction Agent | Parse invoice PDF text into structured fields. | Vendor, bank account, amount, sender domain, date, PO number, evidence map. |
| Rule Verification Agent | Run deterministic controls against vendor master data. | Triggered checks with observed and expected values. |
| Risk Reasoning Agent | Combine cached LLM-style reasoning with fraud signals and scoring. | Low/Medium/High verdict, risk score, BEC explanation, score breakdown. |
| Action/Alert Agent | Convert the verdict into a finance workflow decision. | Hold, review, or approve recommendation plus human-in-the-loop next steps. |
| Audit Report Agent | Persist the decision trail. | JSON report under `reports/`. |
