import json
from app.agents.llm_client import complete
from app.agents.state import IncidentState
from app.graph.graph_backend import get_graph_backend

SYSTEM_PROMPT = """You are the Graph Agent inside Telos AI. Given a cascade of impacted \
services, summarize the failure propagation path in one clear sentence, ordered from \
root cause outward (e.g. "Redis -> Auth -> Payment -> Recharge -> Customers").

Respond ONLY with JSON: {"cascade_summary": "<sentence>"}
"""


def run_graph(state: IncidentState) -> IncidentState:
    cascade = state.get("graph_cascade", [])
    if not cascade:
        state["evidence"] = state.get("evidence", [])
        return state

    backend = get_graph_backend()
    edges = []
    for svc in cascade:
        for dep in backend.get_dependencies(svc):
            if dep in cascade:
                edges.append(f"{svc} -> {dep}")

    prompt = json.dumps({"cascade_services": cascade, "known_edges": edges})
    raw = complete(SYSTEM_PROMPT, prompt, max_tokens=200)

    try:
        parsed = json.loads(raw)
        summary = parsed.get("cascade_summary", " -> ".join(cascade))
    except json.JSONDecodeError:
        summary = " -> ".join(cascade)

    state.setdefault("evidence", []).append(
        {"source": "knowledge_graph", "snippet": summary, "relevance": 0.9}
    )
    return state
