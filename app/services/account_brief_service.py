from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List, Tuple

from app.data.loader import load_accounts, load_tickets


CHURN_TERMS = [
    "cancel",
    "cancellation",
    "terminate",
    "non-renewal",
    "not renewing",
    "alternative vendor",
    "competitor",
    "switching",
    "unacceptable",
    "downgrade",
    "renewal",
]

ESCALATION_TERMS = [
    "executive escalation",
    "executive",
    "escalation",
    "sla",
    "legal",
    "urgent",
    "critical",
]

SEVERE_TERMS = [
    "production down",
    "production unavailable",
    "all users",
    "entire company",
    "completely unavailable",
    "data loss",
    "security breach",
    "outage",
    "blocked",
    "cannot login",
    "can't login",
    "failing",
]


class AccountBriefService:
    def __init__(self) -> None:
        self.accounts = load_accounts()
        self.tickets = load_tickets()
        self.account_map = {account.get("account_id"): account for account in self.accounts if account.get("account_id")}
        self.reference_timestamp = self._latest_timestamp()

    def build_account_brief(self, account_id: str) -> Dict[str, Any]:
        account = self.account_map.get(account_id)
        if not account:
            return {
                "account_id": account_id,
                "error": "account_not_found",
                "message": "No account was found for the supplied account ID.",
            }

        recent_tickets = self._get_recent_tickets(account_id, days=90)
        risk_flags = self._collect_risk_flags(recent_tickets)

        executive_summary = self._build_executive_summary(account, recent_tickets, risk_flags)
        open_risks = self._build_open_risks(risk_flags)
        talking_points = self._build_talking_points(account, recent_tickets, risk_flags)

        return {
            "account_id": account_id,
            "company": account.get("company") or "Unknown account",
            "sections": {
                "executive_summary": executive_summary,
                "open_risks": open_risks,
                "recommended_tam_talking_points": talking_points,
            },
            "risk_flags": risk_flags,
        }

    def _latest_timestamp(self) -> datetime:
        timestamps = []
        for ticket in self.tickets:
            created_at = ticket.get("created_at")
            if created_at:
                try:
                    timestamps.append(self._parse_timestamp(created_at))
                except ValueError:
                    continue
        if timestamps:
            return max(timestamps)
        return datetime.now(timezone.utc)

    def _get_recent_tickets(self, account_id: str, days: int = 90) -> List[Dict[str, Any]]:
        cutoff = self.reference_timestamp - timedelta(days=days)
        account_tickets = [
            ticket
            for ticket in self.tickets
            if ticket.get("account_id") == account_id
            and ticket.get("created_at")
            and self._parse_timestamp(ticket["created_at"]) >= cutoff
        ]
        account_tickets.sort(key=lambda item: (item.get("created_at") or "", item.get("ticket_id") or ""))
        return account_tickets

    def _collect_risk_flags(self, tickets: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        flags: List[Dict[str, Any]] = []
        for ticket in tickets:
            text = self._ticket_text(ticket)
            lower_text = text.lower()

            matched_risks: List[Tuple[str, str]] = []
            if any(term in lower_text for term in CHURN_TERMS):
                matched_risks.append(("churn_signal", "Customer language indicates churn intent or competitive pressure."))
            if any(term in lower_text for term in ESCALATION_TERMS):
                matched_risks.append(("escalation_signal", "The ticket includes escalation or executive-level urgency."))
            if self._is_severe_unresolved(ticket):
                matched_risks.append(("severe_unresolved_issue", "The issue is severe and still unresolved, increasing account risk."))

            for risk_type, justification in matched_risks:
                quote = self._extract_quote(ticket, lower_text)
                flags.append(
                    {
                        "ticket_id": ticket.get("ticket_id") or "Unknown",
                        "risk_type": risk_type,
                        "justification": justification,
                        "quote": quote,
                    }
                )

        return sorted(flags, key=lambda item: (item["ticket_id"], item["risk_type"]))

    def _is_severe_unresolved(self, ticket: Dict[str, Any]) -> bool:
        text = self._ticket_text(ticket).lower()
        urgency = str(ticket.get("urgency") or "").upper()
        status = str(ticket.get("status") or "")
        if urgency in {"P1", "P2"} and status not in {"Resolved", "Closed"}:
            return True
        return any(term in text for term in SEVERE_TERMS)

    def _build_executive_summary(self, account: Dict[str, Any], tickets: List[Dict[str, Any]], risk_flags: List[Dict[str, Any]]) -> str:
        if not tickets:
            return (
                f"{account.get('company') or 'This account'} has no tickets in the recent 90-day window. "
                "The immediate focus should be on maintaining adoption and validating that the account remains in a healthy operating state."
            )

        open_count = sum(1 for ticket in tickets if str(ticket.get("status") or "") not in {"Resolved", "Closed"})
        recent_count = len(tickets)
        risk_count = len(risk_flags)
        plan_tier = account.get("plan_tier") or "unknown"
        summary = (
            f"{account.get('company') or 'This account'} has {recent_count} relevant tickets in the recent window and {open_count} remain open. "
            f"The account is on the {plan_tier} plan and should be monitored closely for recurring support issues and customer sentiment."
        )
        if risk_count:
            summary += f" {risk_count} ticket(s) show elevated risk signals that warrant proactive TAM follow-up."
        else:
            summary += " The current ticket activity is manageable, but the TAM should continue to watch for adoption or renewal pressure."
        return summary

    def _build_open_risks(self, risk_flags: List[Dict[str, Any]]) -> List[str]:
        if not risk_flags:
            return ["No urgent risk signals were detected in the recent ticket window."]
        lines = []
        for flag in risk_flags[:5]:
            lines.append(f"{flag['ticket_id']} — {flag['risk_type']}: {flag['justification']}")
        return lines

    def _build_talking_points(self, account: Dict[str, Any], tickets: List[Dict[str, Any]], risk_flags: List[Dict[str, Any]]) -> List[str]:
        plan_tier = account.get("plan_tier") or "unknown"
        points = []
        points.append(f"Confirm renewal readiness and usage trends for the {plan_tier} account before the next QBR.")
        if tickets:
            points.append("Review the most recent support themes to identify whether the customer needs proactive enablement or a product walkthrough.")
        if risk_flags:
            points.append("Use the flagged tickets as concrete evidence to discuss executive sponsorship, SLA expectations, or migration concerns.")
        points.append("Offer a short remediation plan that prioritises stability, adoption, and clear ownership for the next 30 days.")
        return points

    def _ticket_text(self, ticket: Dict[str, Any]) -> str:
        subject = ticket.get("subject") or ""
        body = ticket.get("body") or ""
        return f"{subject}\n{body}"

    def _extract_quote(self, ticket: Dict[str, Any], lower_text: str) -> str:
        subject = ticket.get("subject") or ""
        body = ticket.get("body") or ""
        if subject and any(term in lower_text for term in CHURN_TERMS + ESCALATION_TERMS + SEVERE_TERMS):
            return subject
        if body:
            return body.splitlines()[0] if body.splitlines() else body
        return ""

    def _parse_timestamp(self, value: str) -> datetime:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))


def timedelta(days: int):
    from datetime import timedelta as _timedelta

    return _timedelta(days=days)
