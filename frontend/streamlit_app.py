import requests
import streamlit as st


API_BASE = "http://localhost:8000"


st.set_page_config(page_title="SentinelInvoice", page_icon="SI", layout="wide")

st.markdown(
    """
    <style>
    .stApp { background: #f7f8fa; color: #101828; }
    .main .block-container { padding-top: 1.5rem; max-width: 1220px; }
    .sentinel-header { border-bottom: 1px solid #d0d5dd; padding-bottom: 1rem; margin-bottom: 1.1rem; }
    .sentinel-header h1 { margin-bottom: 0.2rem; }
    div.agent-card, .stMarkdown div.agent-card { background: transparent !important; border: none !important; border-radius: 0 !important; padding: 0 !important; min-height: auto !important; }
    .agent-card { width: 100%; box-sizing: border-box; }
    .agent-label { color: #475467; font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0; font-weight: 700; }
    .handoff { border-left: 3px solid #2563eb; padding-left: 0.75rem; margin: 0.55rem 0; }
    .evidence { background: #f2f4f7; border-radius: 6px; padding: 0.55rem; font-size: 0.9rem; }
    .verdict { display: inline-block; padding: 0.25rem 0.6rem; border-radius: 999px; font-weight: 700; }
    .High { background: #fee4e2; color: #b42318; }
    .Medium { background: #fef0c7; color: #b54708; }
    .Low { background: #dcfae6; color: #067647; }
    .stButton button {
      color: #101828 !important;
      background-color: #e2e8f0 !important;
      border: 1px solid #94a3b8 !important;
    }
    .stButton button:hover {
      background-color: #cbd5e1 !important;
      color: #101828 !important;
    }
    .stButton button[kind="primary"],
    .stButton button:focus,
    .stButton button:active {
      background-color: #2563eb !important;
      color: #ffffff !important;
      border-color: #2563eb !important;
    }
    .stButton button:disabled {
      color: #64748b !important;
      background-color: #f1f5f9 !important;
      border-color: #cbd5e1 !important;
    }
    .stAlert {
      color: #0f172a !important;
      background-color: #dbeafe !important;
      border: 1px solid #93c5fd !important;
    }
    .stAlert p,
    .stAlert span,
    .stAlert div {
      color: #0f172a !important;
    }
    .arch { background: #101828; color: #f9fafb; border-radius: 8px; padding: 0.9rem; font-family: monospace; overflow-wrap: anywhere; }
    </style>
    """,
    unsafe_allow_html=True,
)


def post_upload(uploaded_file):
    return requests.post(
        f"{API_BASE}/analyze-invoice",
        files={"file": (uploaded_file.name, uploaded_file.getvalue(), "application/pdf")},
        timeout=30,
    )


def get_demo(case_id: str):
    return requests.get(f"{API_BASE}/demo-invoice/{case_id}", timeout=30)


def render_architecture():
    st.markdown("### Architecture")
    st.markdown(
        """
        <div class="arch">
        PDF Upload / Demo Invoice -> Extraction Agent -> Rule Verification Agent -> Risk Reasoning Agent -> Action/Alert Agent -> Audit Report + Payment Workflow
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_handoffs(handoffs):
    st.markdown("### Agent Handoffs")
    for handoff in handoffs:
        st.markdown(
            f"""
            <div class="handoff">
              <strong>{handoff['from_agent']} -> {handoff['to_agent']}</strong><br />
              {handoff['payload_summary']}
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_result(result):
    extraction = result["extraction"]
    rules = result["rule_verification"]
    risk = result["risk_reasoning"]
    action = result["recommended_action"]

    render_architecture()

    st.markdown("### Final Risk")
    score_col, verdict_col, source_col = st.columns([1, 1, 2])
    score_col.metric("Risk Score", f"{risk['risk_score']} / 100")
    verdict_col.markdown(f"<span class='verdict {risk['verdict']}'>{risk['verdict']} Risk</span>", unsafe_allow_html=True)
    source_col.write(f"Reasoning source: **{risk['source']}**")
    st.progress(risk["risk_score"] / 100)

    render_handoffs(result.get("handoffs", []))

    st.markdown("### Multi-Agent Investigation")
    c1, c2 = st.columns(2)
    c3, c4 = st.columns(2)

    with c1:
        st.markdown('<div class="agent-card">', unsafe_allow_html=True)
        st.markdown('<div class="agent-label">Step 1 - Extraction Agent</div>', unsafe_allow_html=True)
        st.write(f"Vendor: **{extraction['vendor_name']}**")
        st.write(f"Invoice ID: `{extraction['invoice_id']}`")
        st.write(f"Amount: **RM{extraction['invoice_amount']:,.2f}**")
        st.write(f"Bank account: `{extraction['bank_account_number']}`")
        st.write(f"Sender domain: `{extraction['sender_email_domain']}`")
        st.write(f"PO number: `{extraction['purchase_order_number'] or 'Missing'}`")
        with st.expander("Extracted evidence"):
            st.json(extraction["extracted_evidence"])
        st.markdown("</div>", unsafe_allow_html=True)

    with c2:
        st.markdown('<div class="agent-card">', unsafe_allow_html=True)
        st.markdown('<div class="agent-label">Step 2 - Rule Verification Agent</div>', unsafe_allow_html=True)
        st.write(f"Matched vendor: **{rules['matched_vendor_name'] or 'No match'}**")
        for check in rules["checks"]:
            marker = "Triggered" if check["triggered"] else "Clear"
            st.write(f"**{marker}: {check['name']}**")
            st.caption(check["reason"])
            st.markdown(
                f"<div class='evidence'>Observed: {check['observed_value'] or 'n/a'}<br />Expected: {check['expected_value'] or 'n/a'}</div>",
                unsafe_allow_html=True,
            )
        st.markdown("</div>", unsafe_allow_html=True)

    with c3:
        st.markdown('<div class="agent-card">', unsafe_allow_html=True)
        st.markdown('<div class="agent-label">Step 3 - Risk Reasoning Agent</div>', unsafe_allow_html=True)
        st.markdown(f"<span class='verdict {risk['verdict']}'>{risk['verdict']} Risk</span>", unsafe_allow_html=True)
        st.write(risk["explanation"])
        st.write(f"**BEC pattern:** {risk['bec_pattern_explanation']}")
        st.caption(risk["domain_analysis"])
        with st.expander("Score breakdown"):
            if risk["score_breakdown"]:
                for item in risk["score_breakdown"]:
                    st.write(f"**+{item['points']} - {item['label']}**")
                    st.caption(item["reason"])
            else:
                st.write("No positive-risk score components.")
        with st.expander("Fraud signals"):
            for signal in risk["fraud_signals"]:
                status = "Triggered" if signal["triggered"] else "Clear"
                st.write(f"**{status}: {signal['name']} ({signal['points']} pts)**")
                st.caption(f"{signal['reason']} Evidence: {signal['evidence']}")
        st.markdown("</div>", unsafe_allow_html=True)

    with c4:
        st.markdown('<div class="agent-card">', unsafe_allow_html=True)
        st.markdown('<div class="agent-label">Step 4 - Action/Alert Agent</div>', unsafe_allow_html=True)
        st.write(f"**{action['workflow_status']}**")
        st.write(action["action"])
        st.write(f"Human review: **{'Required' if action['requires_human_review'] else 'Not required'}**")
        if action["escalation_channel"]:
            st.write(f"Escalation: **{action['escalation_channel']}**")
        st.write("Next steps:")
        for step in action["next_steps"]:
            st.write(f"- {step}")
        st.caption(action["integration_note"])
        st.markdown("</div>", unsafe_allow_html=True)

    if result.get("audit_report_path"):
        st.success(f"Audit report saved: {result['audit_report_path']}")


st.markdown(
    """
    <div class="sentinel-header">
      <h1>SentinelInvoice</h1>
      <p>Agentic AI invoice fraud detection for Malaysian SME payment runs.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown("### Demo Mode")
demo_low, demo_medium, demo_high = st.columns(3)
selected_response = None

if demo_low.button("Run Low Risk Demo", use_container_width=True):
    with st.spinner("Running low-risk invoice through the agents..."):
        selected_response = get_demo("low")
if demo_medium.button("Run Medium Risk Demo", use_container_width=True):
    with st.spinner("Running medium-risk invoice through the agents..."):
        selected_response = get_demo("medium")
if demo_high.button("Run High Risk Demo", use_container_width=True):
    with st.spinner("Running high-risk invoice through the agents..."):
        selected_response = get_demo("high")

st.markdown("### Upload Invoice")
uploaded = st.file_uploader("Upload invoice PDF", type=["pdf"])
if st.button("Run Uploaded Invoice", type="primary", disabled=uploaded is None):
    with st.spinner("Agents are analyzing the invoice..."):
        selected_response = post_upload(uploaded)

if selected_response is not None:
    if selected_response.ok:
        render_result(selected_response.json())
    else:
        st.error(f"API error {selected_response.status_code}: {selected_response.text}")
else:
    st.info("Use a demo case or upload an invoice PDF to run the four-agent pipeline.")
