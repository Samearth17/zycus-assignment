from app.services.account_brief_service import AccountBriefService
from app.services.triage_service import TriageService


def test_triage_falls_back_to_structured_output_for_known_issue():
    service = TriageService()
    result = service.triage(
        subject="Production SSO completely unavailable",
        body=(
            "All users across our company are blocked from logging in through SSO. "
            "This is affecting production."
        ),
    )

    assert result["urgency"] == "P1"
    assert result["known_issue"] is True
    assert result["matched_document"] is not None
    assert result["recommended_team"]
    assert result["draft_response"]


def test_triage_handles_how_to_request_without_crashing():
    service = TriageService()
    result = service.triage(
        subject="How do I configure SSO for new users?",
        body="We need a quick explanation for onboarding and group mapping.",
    )

    assert result["issue_category"] in {
        "How-To",
        "Onboarding",
        "Integration",
    }
    assert result["urgency"] in {"P3", "P4"}


def test_account_brief_returns_sections_and_risk_evidence():
    service = AccountBriefService()
    brief = service.build_account_brief("ACC-1785")

    assert brief["account_id"] == "ACC-1785"
    assert brief["sections"]["executive_summary"]
    assert brief["sections"]["open_risks"]
    assert brief["sections"]["recommended_tam_talking_points"]
    assert brief["risk_flags"]

    first_flag = brief["risk_flags"][0]
    assert {"ticket_id", "risk_type", "justification", "quote"}.issubset(first_flag.keys())
    assert first_flag["quote"]
