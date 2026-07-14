from app.llm.client import classify_ticket
from app.services.retrieval_service import KnowledgeBaseRetriever
from app.services.urgency_engine import calculate_urgency


class TriageService:
    def __init__(self):
        self.retriever = KnowledgeBaseRetriever()

    def triage(self, subject: str, body: str):
        ticket_text = f"{subject}\n{body}".strip()

        kb_results = self.retriever.retrieve(
            ticket_text or f"{subject} {body}",
            top_k=3,
        )

        knowledge_context = "\n\n".join(
            [
                f"Document: {result['path']}\n"
                f"{result['content']}"
                for result in kb_results
            ]
        )

        llm_result = classify_ticket(
            subject=subject,
            body=body,
            knowledge_context=knowledge_context,
        )

        urgency_result = calculate_urgency(
            subject=subject,
            body=body,
        )

        final_urgency = self._resolve_urgency(
            llm_urgency=llm_result.urgency,
            rule_urgency=urgency_result["urgency"],
        )

        best_kb_match = kb_results[0] if kb_results else None
        known_issue = self._is_known_issue(best_kb_match)

        return {
            "product_area": llm_result.product_area,
            "issue_category": llm_result.issue_category,
            "urgency": final_urgency,
            "reasoning": llm_result.reasoning,
            "known_issue": known_issue,
            "matched_document": (
                best_kb_match["path"]
                if best_kb_match and known_issue
                else None
            ),
            "kb_similarity_score": (
                round(float(best_kb_match["similarity_score"]), 4)
                if best_kb_match
                else 0.0
            ),
            "kb_retrieval_score": (
                round(float(best_kb_match["retrieval_score"]), 4)
                if best_kb_match
                else 0.0
            ),
            "recommended_team": llm_result.recommended_team,
            "draft_response": llm_result.draft_response,
            "urgency_signals": urgency_result["matched_signals"],
        }

    @staticmethod
    def _resolve_urgency(llm_urgency: str, rule_urgency: str):
        priority = {
            "P1": 1,
            "P2": 2,
            "P3": 3,
            "P4": 4,
        }
        if llm_urgency not in priority or rule_urgency not in priority:
            return "P3"

        if llm_urgency == "P4" and rule_urgency in {"P3", "P4"}:
            return "P4"

        if rule_urgency == "P4" and llm_urgency in {"P1", "P2", "P3"}:
            return "P4"

        if llm_urgency == "P3" and rule_urgency == "P4":
            return "P4"

        return min(
            [llm_urgency, rule_urgency],
            key=lambda urgency: priority[urgency],
        )

    @staticmethod
    def _is_known_issue(best_kb_match):
        if not best_kb_match:
            return False
        return (
            best_kb_match.get("retrieval_score", 0.0) >= 0.16
            or best_kb_match.get("keyword_hits", 0) >= 2
        )