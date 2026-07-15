"""
Impact Agent
------------
Quantifies business impact: affected users/services and estimated
revenue/SLA risk. This business context is the key gap Telos AI fills
that purely technical incident tools miss.
"""
import json
from app.agents.llm_client import complete
from app.agents.state import IncidentState
from app.utils.json_utils import extract_json_block
from app.graph.graph_backend import get_graph_backend

SYSTEM_PROMPT = """You are the Impact Agent inside Telos AI. Given the root cause, the \
affected service, and its downstream dependents in the service graph, estimate the \
business impact of this incident.

Respond ONLY with JSON:
{
  "affected_users": <int>,
  "affected_services": [<service names>],
  "estimated_revenue_at_risk": <float, USD>,
  "severity": "<low|medium|high|critical>"
}
"""


def run_impact(state: IncidentState) -> IncidentState:
    alerts = state.get("alerts", [])
    services = list({a.get("service") for a in alerts if a.get("service")})

    backend = get_graph_backend()
    cascade: list[str] = []
    for svc in services:
        deps = backend.get_dependents(svc) if hasattr(backend, "get_dependents") else []
        cascade.extend(deps)
    cascade = list(set(cascade) | set(services))
    state["graph_cascade"] = cascade

    context = {
        "root_cause": state.get("root_cause"),
        "primary_services": services,
        "cascade_impacted_services": cascade,
    }
    prompt = "Context:\n" + json.dumps(context, indent=2)

    raw = complete(SYSTEM_PROMPT, prompt, max_tokens=400)
    try:
        parsed = extract_json_block(raw)
        state["affected_users"] = parsed.get("affected_users")
        state["affected_services"] = parsed.get("affected_services", cascade)
        state["estimated_revenue_at_risk"] = parsed.get("estimated_revenue_at_risk")
        state["severity"] = parsed.get("severity", "medium")
    except (json.JSONDecodeError, ValueError):
        state.setdefault("errors", []).append("impact: failed to parse LLM output")
        state["affected_services"] = cascade
        state["severity"] = "medium"

    return state
