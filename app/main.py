from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from app.services.account_brief_service import AccountBriefService
from app.services.triage_service import TriageService


app = FastAPI(
    title="SupportIQ API",
    description="AI tooling for Technical Support and TAM teams",
    version="1.0.0",
)

triage_service = TriageService()
account_brief_service = AccountBriefService()


class TicketInput(BaseModel):
    subject: str
    body: str


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
    }


@app.post("/triage")
def triage_ticket(ticket: TicketInput):
    try:
        return triage_service.triage(
            subject=ticket.subject,
            body=ticket.body,
        )
    except Exception as exc:  # pragma: no cover - defensive API handling
        return JSONResponse(
            status_code=500,
            content={
                "error": "triage_failed",
                "message": str(exc),
            },
        )


@app.get("/accounts/{account_id}/brief")
def get_account_brief(account_id: str):
    try:
        brief = account_brief_service.build_account_brief(account_id)
    except Exception as exc:  # pragma: no cover - defensive API handling
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    if brief.get("error") == "account_not_found":
        raise HTTPException(status_code=404, detail=brief)

    return brief