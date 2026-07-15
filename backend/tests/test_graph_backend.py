from app.graph.graph_backend import NetworkXGraphBackend
from app.graph.models import ServiceNode, DependencyEdge


def test_cascade_detection():
    backend = NetworkXGraphBackend()
    backend.add_node(ServiceNode(name="redis"))
    backend.add_node(ServiceNode(name="auth"))
    backend.add_node(ServiceNode(name="payment"))
    backend.add_edge(DependencyEdge(source="auth", target="redis"))
    backend.add_edge(DependencyEdge(source="payment", target="auth"))

    dependents = backend.get_dependents("redis")
    assert "auth" in dependents

    cascade = backend.get_cascade_path("redis")
    assert "payment" in cascade
    assert "auth" in cascade
