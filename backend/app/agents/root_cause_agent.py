"""
Root-Cause Agent
----------------
Given a correlated group of alerts/logs, uses an LLM + RAG (over past incidents
and runbooks) to hypothesize the root cause, with cited evidence and a
confidence score. This is the "investigation" step, inspired by multi-agent
platforms like Incident.io that search code, logs, metrics, and traces in parallel.
"""
import json
from app.agents.llm_client import complete
from app.agents.state import IncidentState
from app.utils.json_utils import extract_json_block
from app.rag.retriever import retrieve_similar_incidents, retrieve_runbooks

SYSTEM_PROMPT = """You are the Root-Cause Agent inside Telos AI. Given correlated alerts, \
similar past incidents, and relevant runbook excerpts, hypothesize the most likely root \
cause of this telecom service incident. Cite the evidence you used.

Respond ONLY with JSON:
{
  "root_cause": "<one sentence>",
  "confidence": <float 0.0-1.0>,
  "evidence": [{"source": "<logs|metrics|runbook:<name>|past_incident:<id>>", "snippet": "<short excerpt>", "relevance": <float>}]
}
"""


def run_root_cause(state: IncidentState) -> IncidentState:
    alerts = state.get("alerts", [])
    alert_text = " ".join(a.get("message", "") for a in alerts)

    similar_incidents = retrieve_similar_incidents(alert_text)
    runbooks = retrieve_runbooks(alert_text)

    context = {
        "alerts": alerts,
        "similar_past_incidents": similar_incidents,
        "runbook_excerpts": runbooks,
    }
    prompt = "Context:\n" + json.dumps(context, indent=2)

    raw = complete(SYSTEM_PROMPT, prompt, max_tokens=1000)
    try:
        parsed = extract_json_block(raw)
        state["root_cause"] = parsed.get("root_cause")
        state["confidence"] = parsed.get("confidence")
        state["evidence"] = parsed.get("evidence", [])
    except (json.JSONDecodeError, ValueError):
        state.setdefault("errors", []).append("root_cause: failed to parse LLM output")
        state["root_cause"] = "Unknown — investigation inconclusive"
        state["confidence"] = 0.0
        state["evidence"] = []

    return state
