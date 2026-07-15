from app.agents.state import IncidentState
from app.rag.retriever import index_incident_summary


def run_learner(state: IncidentState, feedback: dict | None = None) -> IncidentState:
    if feedback:
        state["feedback"] = feedback
        if not feedback.get("was_diagnosis_correct") and feedback.get("corrected_root_cause"):
            state["root_cause"] = feedback["corrected_root_cause"]

    summary = (
        f"Incident: {state.get('title')}. Root cause: {state.get('root_cause')}. "
        f"Affected services: {', '.join(state.get('affected_services', []))}. "
        f"Resolved via: {_chosen_strategy(state)}."
    )

    incident_id = state.get("incident_id")
    if incident_id is not None:
        index_incident_summary(incident_id, summary)

    return state


def _chosen_strategy(state: IncidentState) -> str:
    options = state.get("remediation_options", [])
    for opt in options:
        if opt.get("recommended"):
            return opt.get("strategy", "unknown")
    return options[0]["strategy"] if options else "unknown"
