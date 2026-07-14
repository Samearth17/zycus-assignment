import json
from pathlib import Path
from typing import Any, Dict, List

from app.services.account_brief_service import AccountBriefService
from app.services.triage_service import TriageService


ROOT = Path(__file__).resolve().parent.parent


def evaluate_triage_case(case: Dict[str, Any]) -> Dict[str, Any]:
    service = TriageService()
    result = service.triage(**case["input"])

    expected = case.get("expected", {})
    components: Dict[str, float] = {}
    reasons: List[str] = []

    all_expected_met = True

    if "urgency" in expected:
        if result.get("urgency") == expected["urgency"]:
            components["urgency"] = 1.0
        else:
            reasons.append(f"Expected urgency {expected['urgency']} but saw {result.get('urgency')}")
            components["urgency"] = 0.0
            all_expected_met = False

    if "known_issue" in expected:
        if result.get("known_issue") == expected["known_issue"]:
            components["known_issue"] = 1.0
        else:
            reasons.append(f"Expected known_issue {expected['known_issue']} but saw {result.get('known_issue')}")
            components["known_issue"] = 0.0
            all_expected_met = False

    if "issue_category" in expected:
        if result.get("issue_category") == expected["issue_category"]:
            components["issue_category"] = 1.0
        else:
            reasons.append(f"Expected issue_category {expected['issue_category']} but saw {result.get('issue_category')}")
            components["issue_category"] = 0.0
            all_expected_met = False

    if result.get("recommended_team") and result.get("draft_response"):
        components["format"] = 1.0
    else:
        reasons.append("Missing responder team or draft response")
        components["format"] = 0.0
        all_expected_met = False

    if all_expected_met:
        score = 1.0
    else:
        score = sum(components.values()) / len(components) if components else 0.0

    return {
        "id": case["id"],
        "name": case.get("name", case["id"]),
        "passed": all_expected_met,
        "quality_score": round(score, 3),
        "components": components,
        "reason": "; ".join(reasons) if reasons else "All required fields present",
    }


def evaluate_tam_case(case: Dict[str, Any]) -> Dict[str, Any]:
    service = AccountBriefService()
    account_id = case["input"].get("account_id", "")
    result = service.build_account_brief(account_id)

    components: Dict[str, float] = {}
    reasons: List[str] = []
    expected = case.get("expected", {})

    all_expected_met = True

    if expected.get("error"):
        if result.get("error") == expected["error"]:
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
        all_expected_met = False
    else:
        components["error_handling"] = 1.0

    if expected.get("has_sections"):
        sections = result.get("sections", {})
        if sections.get("executive_summary") and sections.get("open_risks") and sections.get("recommended_tam_talking_points"):
            components["sections"] = 1.0
        else:
            reasons.append("Missing required brief sections")
            components["sections"] = 0.0
            all_expected_met = False

    if "has_risks" in expected:
        if expected.get("has_risks") is False:
            if not result.get("risk_flags"):
                components["risk_flags"] = 1.0
            else:
                reasons.append("Expected no risk flags but found some")
                components["risk_flags"] = 0.0
                all_expected_met = False
        elif expected.get("has_risks"):
            if result.get("risk_flags"):
                components["risk_flags"] = 1.0
            else:
                reasons.append("Expected at least one risk flag")
                components["risk_flags"] = 0.0
                all_expected_met = False

    if all_expected_met:
        score = 1.0
    else:
        score = sum(components.values()) / len(components) if components else 0.0

    return {
        "id": case["id"],
        "name": case.get("name", case["id"]),
        "passed": all_expected_met,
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
