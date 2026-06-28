from backend.models import ActionResult, RiskReasoningResult


class ActionAlertAgent:
    """Turns the verdict into a simulated payment workflow action."""

    name = "Action/Alert Agent"

    def recommend(self, risk: RiskReasoningResult) -> ActionResult:
        if risk.verdict == "High":
            return ActionResult(
                action="Hold payment pending finance manager review and vendor callback verification.",
                workflow_status="Payment run paused",
                integration_note="In production, this agent would place a hold in Xero or QuickBooks before bank release.",
                requires_human_review=True,
                escalation_channel="Finance Manager + Procurement Owner",
                next_steps=[
                    "Freeze the scheduled payment run for this invoice.",
                    "Call the vendor using an existing trusted phone number, not the invoice email.",
                    "Request written confirmation for any bank-account change.",
                    "Attach the agent evidence to the finance review ticket.",
                ],
            )
        if risk.verdict == "Medium":
            return ActionResult(
                action="Route to finance operations for manual verification before approval.",
                workflow_status="Approval requires review",
                integration_note="In production, this agent would create a review task and attach the invoice evidence.",
                requires_human_review=True,
                escalation_channel="Finance Operations Queue",
                next_steps=[
                    "Check the invoice against the purchase order and goods receipt.",
                    "Confirm the sender domain with the vendor master record.",
                    "Ask a finance reviewer to approve or reject the payment release.",
                ],
            )
        return ActionResult(
            action="Auto-approve, no anomalies detected.",
            workflow_status="Ready for scheduled payment",
            integration_note="In production, this agent would allow the payment workflow to continue normally.",
            requires_human_review=False,
            escalation_channel=None,
            next_steps=[
                "Attach the clean analysis to the invoice audit trail.",
                "Keep the invoice in the standard payment schedule.",
            ],
        )
