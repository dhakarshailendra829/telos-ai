import json
from app.agents.llm_client import complete
from app.agents.state import IncidentState

SYSTEM_PROMPT = """You are the Reporter Agent inside Telos AI. Compile a concise, \
professional postmortem in Markdown for this resolved incident: timeline, root cause, \
business impact, remediation taken, and lessons learned. Keep it under 400 words.

Respond ONLY with the Markdown document, no surrounding JSON or commentary.
"""


def run_reporter(state: IncidentState) -> IncidentState:
    context = {
        "title": state.get("title"),
        "root_cause": state.get("root_cause"),
        "confidence": state.get("confidence"),
        "evidence": state.get("evidence", []),
        "affected_users": state.get("affected_users"),
        "affected_services": state.get("affected_services", []),
        "estimated_revenue_at_risk": state.get("estimated_revenue_at_risk"),
        "remediation_options": state.get("remediation_options", []),
    }
    prompt = "Incident data:\n" + json.dumps(context, indent=2)
    state["postmortem"] = complete(SYSTEM_PROMPT, prompt, max_tokens=1200)
    return state
