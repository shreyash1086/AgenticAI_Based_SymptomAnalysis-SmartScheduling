from app.models.schemas import IntakeOutput, TriageOutput, SafetyOutput


def run_safety_agent(
    intake: IntakeOutput,
    triage: TriageOutput
) -> SafetyOutput:
    print("[Safety Agent] This agent has been called.")
    """
    Enforces medical safety and consent rules.
    """

    # 🚨 Emergency case
    if triage.severity == "HIGH":
        return SafetyOutput(
            allowed=False,
            reason="High-risk symptoms detected. Automated scheduling is unsafe.",
            next_action="seek_emergency_care"
        )

    # 🔐 Consent check for non-emergency cases
    if intake.consent is None:
        return SafetyOutput(
            allowed=False,
            reason="Patient consent is required before proceeding.",
            next_action="request_consent"
        )

    # ✅ Safe to proceed
    return SafetyOutput(
        allowed=True,
        reason="Safety checks passed and consent obtained.",
        next_action="proceed"
    )
