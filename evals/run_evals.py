import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from evals.scoring import run_evaluations


def main() -> None:
    results = run_evaluations()
    with open(ROOT / "eval_report.json", "w", encoding="utf-8") as handle:
        json.dump(results, handle, indent=2)

    markdown_lines = [
        "# Evaluation Report",
        "",
        "## Task 1 — Triage",
        "",
        "| Case | Status | Quality | Notes |",
        "| --- | --- | --- | --- |",
    ]
    for case in results["triage"]["cases"]:
        markdown_lines.append(f"| {case['id']} | {'PASS' if case['passed'] else 'FAIL'} | {case['quality_score']:.3f} | {case['reason']} |")

    markdown_lines.extend(["", "## Task 2 — TAM Account Brief", "", "| Case | Status | Quality | Notes |", "| --- | --- | --- | --- |"])
    for case in results["tam"]["cases"]:
        markdown_lines.append(f"| {case['id']} | {'PASS' if case['passed'] else 'FAIL'} | {case['quality_score']:.3f} | {case['reason']} |")

    markdown_lines.extend([
        "",
        "## Summary",
        "",
        f"- Task 1 pass rate: {results['triage']['pass_rate']:.3f}",
        f"- Task 1 average quality: {results['triage']['average_quality_score']:.3f}",
        f"- Task 2 pass rate: {results['tam']['pass_rate']:.3f}",
        f"- Task 2 average quality: {results['tam']['average_quality_score']:.3f}",
    ])

    with open(ROOT / "eval_report.md", "w", encoding="utf-8") as handle:
        handle.write("\n".join(markdown_lines) + "\n")

    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
