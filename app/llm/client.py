import os

from dotenv import load_dotenv
from google import genai

from app.models.triage import TriageLLMOutput


load_dotenv()

client = None
if os.getenv("GEMINI_API_KEY"):
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


def _fallback_classification(subject: str, body: str, knowledge_context: str):
    combined = f"{subject} {body}".lower()

    if any(term in combined for term in ["sso", "login", "authenticate", "authentication"]):
        product_area = "Authentication"
        if any(term in combined for term in ["new user", "new joiner", "onboarding"]):
            if any(term in subject.lower() for term in ["how", "configure", "setup", "implement", "enable"]):
                issue_category = "How-To"
            else:
                issue_category = "Onboarding"
        else:
            issue_category = "Integration"
    elif any(term in combined for term in ["billing", "invoice", "payment", "plan"]):
        product_area = "Billing"
        issue_category = "Billing"
    elif any(term in combined for term in ["slow", "latency", "timeout", "performance", "degraded"]):
        product_area = "Performance"
        issue_category = "Performance"
    elif any(term in combined for term in ["data loss", "lost", "missing", "corrupt"]):
        product_area = "Data Management"
        issue_category = "Data Loss"
    elif any(term in combined for term in ["feature", "request", "bulk", "export"]):
        product_area = "Product Feedback"
        issue_category = "Feature Request"
    else:
        product_area = "Support"
        issue_category = "How-To"

    if any(term in combined for term in ["production", "outage", "all users", "entire company", "completely unavailable", "business stopped"]):
        urgency = "P1"
    elif any(term in combined for term in ["blocked", "cannot login", "can't login", "failing", "urgent", "sla"]):
        urgency = "P2"
    elif any(term in combined for term in ["slow", "latency", "intermittent", "degraded"]):
        urgency = "P3"
    else:
        urgency = "P4"

    if "team" in knowledge_context.lower() or "document" in knowledge_context.lower():
        recommended_team = "Product Support"
    elif issue_category == "Billing":
        recommended_team = "Billing Ops"
    elif issue_category in {"Onboarding", "How-To"}:
        recommended_team = "Customer Success"
    elif urgency == "P1":
        recommended_team = "Escalations Engineering"
    else:
        recommended_team = "Product Support"

    draft_response = (
        "Thanks for flagging this issue. We are reviewing the details and will follow up "
        "with the next best action and any relevant guidance."
    )

    return TriageLLMOutput(
        product_area=product_area,
        issue_category=issue_category,
        urgency=urgency,
        reasoning="The request was classified using the ticket text and the supplied knowledge-base context.",
        recommended_team=recommended_team,
        draft_response=draft_response,
    )


def classify_ticket(subject: str, body: str, knowledge_context: str):
    if client is None:
        return _fallback_classification(subject, body, knowledge_context)

    prompt = f"""
Subject:
{subject}

Ticket body:
{body}

Relevant knowledge-base context:
{knowledge_context}

Classify this support ticket.

Return:
- product area
- issue category
- urgency tier
- concise reasoning
- recommended responder team
- professional draft first-response message
"""

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config={
                "temperature": 0,
                "response_mime_type": "application/json",
                "response_schema": TriageLLMOutput,
            },
        )
        return TriageLLMOutput.model_validate_json(response.text)
    except Exception:
        return _fallback_classification(subject, body, knowledge_context)


def summarize_account_risks(risk_flags: list[dict], account_name: str):
    if not risk_flags:
        return f"{account_name} does not show immediate risk signals in the recent ticket window."

    risk_summary = ", ".join(
        f"{flag['ticket_id']} ({flag['risk_type']})" for flag in risk_flags[:3]
    )
    return (
        f"The recent activity for {account_name} shows elevated concern around {risk_summary}. "
        "The TAM should prioritise evidence-backed follow-up and clarify remediation plans."
    )