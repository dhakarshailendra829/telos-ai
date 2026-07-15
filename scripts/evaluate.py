"""Evaluate diagnosis accuracy against a labeled test set of incidents."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from app.agents.orchestrator import run_incident_workflow

EVAL_SET_PATH = Path(__file__).resolve().parent.parent / "data" / "eval_incidents.json"


def load_eval_set() -> list[dict]:
    if not EVAL_SET_PATH.exists():
        raise FileNotFoundError(
            f"{EVAL_SET_PATH} not found. Create it with entries like: "
            '[{"alerts": [...], "expected_root_cause_keywords": ["redis"]}]'
        )
    return json.loads(EVAL_SET_PATH.read_text())


def run_evaluation() -> None:
    cases = load_eval_set()
    correct = 0

    for case in cases:
        result = run_incident_workflow(case["alerts"])
        predicted = (result.get("root_cause") or "").lower()
        expected_keywords = case.get("expected_root_cause_keywords", [])
        is_correct = any(kw.lower() in predicted for kw in expected_keywords)
        correct += int(is_correct)
        print(f"[{'OK' if is_correct else 'MISS'}] predicted='{predicted}'")

    accuracy = correct / len(cases) if cases else 0.0
    print(f"\nDiagnosis accuracy: {accuracy:.1%} ({correct}/{len(cases)})")


if __name__ == "__main__":
    run_evaluation()
