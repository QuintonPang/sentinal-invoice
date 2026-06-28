# SentinelInvoice

SentinelInvoice is a NexHack 2026 fintech risk and fraud intelligence demo for detecting Business Email Compromise invoice fraud in Malaysian SMEs.

The scaffold is deliberately structured as a visible multi-agent pipeline:

1. **Extraction Agent** parses uploaded invoice PDFs into structured fields.
2. **Rule Verification Agent** checks bank accounts and amount ranges against `vendor_master.json`.
3. **Risk Reasoning Agent** uses a hybrid approach: deterministic fraud signals plus a local LLM (`distilgpt2`) for concise reasoning text, with cached demo responses for known invoices.
4. **Action/Alert Agent** recommends the payment workflow action.

## Project Structure

```text
backend/
  agents/
    extraction_agent.py
    rule_agent.py
    risk_reasoning_agent.py
    action_agent.py
    audit_agent.py
  data/
    vendor_master.json
    risk_reasoning_cache.json
  main.py
  models.py
frontend/
  streamlit_app.py
docs/
  architecture.md
samples/
  high_risk_awan_timur.pdf
  medium_risk_meranti_parts.pdf
  low_risk_bumi_cekap.pdf
requirements.txt
```

## Run Locally

```bash
pip install -r requirements.txt
uvicorn backend.main:app --reload
streamlit run frontend/streamlit_app.py
```

The frontend expects the API at `http://localhost:8000`.

> Note: The app now includes a local AI reasoning step in the Risk Reasoning Agent using `transformers` and `distilgpt2`, so the first run may download the model weights.

## Demo PDFs

Three prebuilt PDFs are available in `samples/`:

- `low_risk_bumi_cekap.pdf`
- `medium_risk_meranti_parts.pdf`
- `high_risk_awan_timur.pdf`

They use invoice IDs that are already present in the cached reasoning file, so the Risk Reasoning Agent returns deterministic pre-cached responses with no live API call.

## Demo Mode

The Streamlit app includes Low, Medium, and High demo buttons that call the backend demo endpoint:

```text
GET /demo-invoice/{low|medium|high}
```

Each completed scan writes an audit report to `reports/` with the extracted evidence, rule checks, score breakdown, BEC pattern explanation, recommended action, and agent handoffs.

See [docs/architecture.md](docs/architecture.md) for the pitch-deck architecture diagram.

For the full slide deck, see [docs/pitch_deck.md](docs/pitch_deck.md).
