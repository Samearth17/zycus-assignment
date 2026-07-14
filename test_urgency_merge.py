from app.services.triage_service import TriageService


def test_vague_ticket_does_not_escalate_to_p2():
    service = TriageService()

    result = service.triage(
        subject="We have a problem",
        body="Please help with this issue as soon as possible.",
    )

    assert result["urgency"] == "P4"
