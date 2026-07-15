"""
Simulator Agent
----------------
Proposes and compares multiple remediation strategies (e.g. Restart Pods vs
Rollback Deployment vs Restart Database) with risk/time trade-offs, so
engineers can choose optimally instead of receiving one generic fix.
"""
import json
from app.agents.llm_client import complete
from app.agents.state import IncidentState
from app.utils.json_utils import extract_json_block

SYSTEM_PROMPT = """You are the Simulator Agent inside Telos AI. Given the diagnosed root \
cause and affected services, propose 2-4 plausible remediation strategies. For each, \
estimate risk and recovery time. Recommend exactly one as the best default choice, \
balancing risk and speed.

Respond ONLY with JSON:
{"options": [
  {"strategy": "<name>", "description": "<1 sentence>", "risk": "<low|medium|high>", \
"estimated_recovery_minutes": <float>, "recommended": <bool>}
]}
"""


def run_simulator(state: IncidentState) -> IncidentState:
    context = {
        "root_cause": state.get("root_cause"),
        "affected_services": state.get("affected_services", []),
        "severity": state.get("severity"),
    }
    prompt = "Context:\n" + json.dumps(context, indent=2)

    raw = complete(SYSTEM_PROMPT, prompt, max_tokens=700)
    try:
        parsed = extract_json_block(raw)
        state["remediation_options"] = parsed.get("options", [])
    except (json.JSONDecodeError, ValueError):
        state.setdefault("errors", []).append("simulator: failed to parse LLM output")
        state["remediation_options"] = [
            {
                "strategy": "Restart affected pods",
                "description": "Fallback default option; LLM output could not be parsed.",
                "risk": "low",
                "estimated_recovery_minutes": 5,
                "recommended": True,
            }
        ]

    return state
