from langgraph.graph import StateGraph, END
from app.agents.state import IncidentState
from app.agents.correlator_agent import run_correlator
from app.agents.root_cause_agent import run_root_cause
from app.agents.impact_agent import run_impact
from app.agents.simulator_agent import run_simulator
from app.agents.graph_agent import run_graph
from app.agents.reporter_agent import run_reporter


def build_incident_graph():
    workflow = StateGraph(IncidentState)

    workflow.add_node("correlator_node", run_correlator)
    workflow.add_node("root_cause_node", run_root_cause)
    workflow.add_node("impact_node", run_impact)
    workflow.add_node("graph_analysis_node", run_graph)
    workflow.add_node("simulator_node", run_simulator)
    workflow.add_node("reporter_node", run_reporter)

    workflow.set_entry_point("correlator_node")
    workflow.add_edge("correlator_node", "root_cause_node")
    workflow.add_edge("root_cause_node", "impact_node")
    workflow.add_edge("impact_node", "graph_analysis_node")
    workflow.add_edge("graph_analysis_node", "simulator_node")
    workflow.add_edge("simulator_node", "reporter_node")
    workflow.add_edge("reporter_node", END)

    return workflow.compile()


_compiled_graph = None


def get_incident_graph():
    global _compiled_graph
    if _compiled_graph is None:
        _compiled_graph = build_incident_graph()
    return _compiled_graph


def run_incident_workflow(alerts: list[dict], incident_id: int | None = None) -> IncidentState:
    graph = get_incident_graph()
    initial_state: IncidentState = {
        "alerts": alerts,
        "incident_id": incident_id,
        "errors": [],
    }
    return graph.invoke(initial_state)