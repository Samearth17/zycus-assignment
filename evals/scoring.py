import json
from pathlib import Path
from typing import Any, Dict, List

from app.services.account_brief_service import AccountBriefService
from app.services.triage_service import TriageService


ROOT = Path(__file__).resolve().parent.parent


def evaluate_triage_case(case: Dict[str, Any]) -> Dict[str, Any]:
    service = TriageService()
    result = service.triage(**case["input"])

    score = 0.0
    components: Dict[str, float] = {}
    reasons: List[str] = []

    expected = case.get("expected", {})
    if expected.get("urgency"):
        if result.get("urgency") == expected["urgency"]:
            score += 0.4
            components["urgency"] = 1.0
        elif expected["urgency"] == "P4" and result.get("urgency") in {"P3", "P4"}:
            score += 0.3
            components["urgency"] = 0.75
        else:
            reasons.append(f"Expected urgency {expected['urgency']} but saw {result.get('urgency')}")
            components["urgency"] = 0.0
    else:
        components["urgency"] = 1.0

    if expected.get("issue_category"):
        if result.get("issue_category") == expected["issue_category"]:
            score += 0.4
            components["issue_category"] = 1.0
        else:
            reasons.append(f"Expected issue category {expected['issue_category']} but saw {result.get('issue_category')}")
            components["issue_category"] = 0.0
    else:
        components["issue_category"] = 1.0

    if result.get("recommended_team") and result.get("draft_response"):
        score += 0.2
        components["format"] = 1.0
    else:
        reasons.append("Missing responder team or draft response")
        components["format"] = 0.0

    return {
        "id": case["id"],
        "name": case.get("name", case["id"]),
        "passed": score >= 0.8,
        "quality_score": round(score, 3),
        "components": components,
        "reason": "; ".join(reasons) if reasons else "All required fields present",
    }


def evaluate_tam_case(case: Dict[str, Any]) -> Dict[str, Any]:
    service = AccountBriefService()
    account_id = case["input"].get("account_id", "")
    result = service.build_account_brief(account_id)

    score = 0.0
    components: Dict[str, float] = {}
    reasons: List[str] = []
    expected = case.get("expected", {})

    if expected.get("error"):
        if result.get("error") == expected["error"]:
            score += 1.0
            components["error_handling"] = 1.0
            return {
                "id": case["id"],
                "name": case.get("name", case["id"]),
                "passed": True,
                "quality_score": 1.0,
                "components": components,
                "reason": "Account lookup handled gracefully",
            }
        reasons.append("Expected account lookup error but did not receive one")
        components["error_handling"] = 0.0
    else:
        components["error_handling"] = 1.0
        score += 0.3

    if expected.get("has_sections"):
        sections = result.get("sections", {})
        if sections.get("executive_summary") and sections.get("open_risks") and sections.get("recommended_tam_talking_points"):
            score += 0.4
            components["sections"] = 1.0
        else:
            reasons.append("Missing required brief sections")
            components["sections"] = 0.0
    else:
        components["sections"] = 1.0

    if expected.get("has_risks") is False:
        if not result.get("risk_flags"):
            score += 0.3
            components["risk_flags"] = 1.0
        else:
            reasons.append("Expected no risk flags but found some")
            components["risk_flags"] = 0.0
    elif expected.get("has_risks"):
        if result.get("risk_flags"):
            score += 0.3
            components["risk_flags"] = 1.0
        else:
            reasons.append("Expected at least one risk flag")
            components["risk_flags"] = 0.0
    else:
        components["risk_flags"] = 1.0

    return {
        "id": case["id"],
        "name": case.get("name", case["id"]),
        "passed": score >= 0.8,
        "quality_score": round(score, 3),
        "components": components,
        "reason": "; ".join(reasons) if reasons else "Brief generation completed successfully",
    }


def run_evaluations() -> Dict[str, Any]:
    with open(ROOT / "evals" / "triage_cases.json", "r", encoding="utf-8") as handle:
        triage_cases = json.load(handle)
    with open(ROOT / "evals" / "tam_cases.json", "r", encoding="utf-8") as handle:
        tam_cases = json.load(handle)

    triage_results = [evaluate_triage_case(case) for case in triage_cases]
    tam_results = [evaluate_tam_case(case) for case in tam_cases]

    triage_pass = sum(1 for result in triage_results if result["passed"])
    tam_pass = sum(1 for result in tam_results if result["passed"])

    return {
        "triage": {
            "cases": triage_results,
            "pass_rate": round(triage_pass / len(triage_results), 3) if triage_results else 0.0,
            "average_quality_score": round(sum(r["quality_score"] for r in triage_results) / len(triage_results), 3) if triage_results else 0.0,
        },
        "tam": {
            "cases": tam_results,
            "pass_rate": round(tam_pass / len(tam_results), 3) if tam_results else 0.0,
            "average_quality_score": round(sum(r["quality_score"] for r in tam_results) / len(tam_results), 3) if tam_results else 0.0,
        },
    }
