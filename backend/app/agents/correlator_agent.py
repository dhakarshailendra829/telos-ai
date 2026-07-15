"""
Correlator Agent
----------------
Groups related raw alerts (e.g. "API Down", "Database Slow", "Redis Error")
into a single incident, mirroring how expert engineers connect the dots
across systems instead of treating each alert in isolation.
"""
import json
from app.agents.llm_client import complete
from app.agents.state import IncidentState
from app.utils.json_utils import extract_json_block

SYSTEM_PROMPT = """You are the Correlator Agent inside Telos AI, an autonomous telecom \
reliability platform. Given a batch of raw monitoring alerts, decide which ones describe \
the SAME underlying incident. Group by shared services, timing proximity, and plausible \
causal chains (e.g. a Redis failure causing an Auth timeout causing a Payment API outage).

Respond ONLY with JSON in this exact shape:
{"title": "<short incident title>", "grouped_alert_ids": [<ids>], "reasoning": "<1-2 sentences>"}
"""


def run_correlator(state: IncidentState) -> IncidentState:
    alerts = state.get("alerts", [])
    prompt = "Alerts:\n" + json.dumps(alerts, indent=2)

    raw = complete(SYSTEM_PROMPT, prompt, max_tokens=500)
    try:
        parsed = extract_json_block(raw)
        state["title"] = parsed.get("title", "Untitled Incident")
        state["correlated"] = True
    except (json.JSONDecodeError, ValueError):
        state.setdefault("errors", []).append("correlator: failed to parse LLM output")
        state["title"] = state.get("title") or "Uncorrelated Incident"
        state["correlated"] = False

    return state
