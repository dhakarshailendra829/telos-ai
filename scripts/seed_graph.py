"""Seed the service-dependency knowledge graph with a representative telecom topology."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from app.graph.graph_backend import get_graph_backend
from app.graph.models import ServiceNode, DependencyEdge

TOPOLOGY = {
    "nodes": [
        {"name": "redis", "kind": "cache"},
        {"name": "auth-service", "kind": "service"},
        {"name": "payment-api", "kind": "service"},
        {"name": "recharge-api", "kind": "service"},
        {"name": "billing-db", "kind": "database"},
        {"name": "customer-portal", "kind": "external"},
    ],
    "edges": [
        {"source": "auth-service", "target": "redis"},
        {"source": "payment-api", "target": "auth-service"},
        {"source": "recharge-api", "target": "payment-api"},
        {"source": "recharge-api", "target": "billing-db"},
        {"source": "customer-portal", "target": "recharge-api"},
    ],
}


def seed() -> None:
    backend = get_graph_backend()
    for node in TOPOLOGY["nodes"]:
        backend.add_node(ServiceNode(**node))
    for edge in TOPOLOGY["edges"]:
        backend.add_edge(DependencyEdge(**edge))
    print(f"Seeded {len(TOPOLOGY['nodes'])} nodes and {len(TOPOLOGY['edges'])} edges")


if __name__ == "__main__":
    seed()
