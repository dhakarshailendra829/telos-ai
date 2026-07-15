"""
Abstract graph backend + NetworkX (default, in-process) and Neo4j implementations.
Switch via GRAPH_BACKEND=networkx|neo4j in .env.
"""
from abc import ABC, abstractmethod
import networkx as nx
from app.graph.models import ServiceNode, DependencyEdge


class GraphBackend(ABC):
    @abstractmethod
    def add_node(self, node: ServiceNode) -> None: ...

    @abstractmethod
    def add_edge(self, edge: DependencyEdge) -> None: ...

    @abstractmethod
    def get_dependents(self, service: str) -> list[str]:
        """Services that depend ON `service` (i.e. would be affected if it fails)."""

    @abstractmethod
    def get_dependencies(self, service: str) -> list[str]:
        """Services that `service` depends on."""

    @abstractmethod
    def export_full_graph(self) -> dict:
        """Return {nodes: [...], edges: [...]} for the frontend graph view."""


class NetworkXGraphBackend(GraphBackend):
    """Default, zero-infra graph backend held in memory (persisted via data/graph.gpickle if needed)."""

    def __init__(self):
        self.g = nx.DiGraph()

    def add_node(self, node: ServiceNode) -> None:
        self.g.add_node(node.name, kind=node.kind, **node.metadata)

    def add_edge(self, edge: DependencyEdge) -> None:
        self.g.add_edge(edge.source, edge.target, relation=edge.relation)

    def get_dependents(self, service: str) -> list[str]:
        # Edge direction: source depends_on target, so dependents = predecessors
        return list(self.g.predecessors(service)) if service in self.g else []

    def get_dependencies(self, service: str) -> list[str]:
        return list(self.g.successors(service)) if service in self.g else []

    def get_cascade_path(self, failed_service: str) -> list[str]:
        """BFS of everything that could be impacted downstream of a failure."""
        if failed_service not in self.g:
            return []
        return list(nx.bfs_tree(self.g.reverse(), failed_service).nodes)

    def export_full_graph(self) -> dict:
        nodes = [{"id": n, **self.g.nodes[n]} for n in self.g.nodes]
        edges = [{"source": u, "target": v, **self.g.edges[u, v]} for u, v in self.g.edges]
        return {"nodes": nodes, "edges": edges}


class Neo4jGraphBackend(GraphBackend):
    """Optional production-grade backend for large service topologies."""

    def __init__(self, uri: str, user: str, password: str):
        from neo4j import GraphDatabase
        self.driver = GraphDatabase.driver(uri, auth=(user, password))

    def add_node(self, node: ServiceNode) -> None:
        with self.driver.session() as s:
            s.run(
                "MERGE (n:Service {name: $name}) SET n.kind = $kind",
                name=node.name, kind=node.kind,
            )

    def add_edge(self, edge: DependencyEdge) -> None:
        with self.driver.session() as s:
            s.run(
                "MATCH (a:Service {name: $src}), (b:Service {name: $tgt}) "
                "MERGE (a)-[:DEPENDS_ON {relation: $rel}]->(b)",
                src=edge.source, tgt=edge.target, rel=edge.relation,
            )

    def get_dependents(self, service: str) -> list[str]:
        with self.driver.session() as s:
            res = s.run(
                "MATCH (a:Service)-[:DEPENDS_ON]->(b:Service {name: $name}) RETURN a.name AS n",
                name=service,
            )
            return [r["n"] for r in res]

    def get_dependencies(self, service: str) -> list[str]:
        with self.driver.session() as s:
            res = s.run(
                "MATCH (a:Service {name: $name})-[:DEPENDS_ON]->(b:Service) RETURN b.name AS n",
                name=service,
            )
            return [r["n"] for r in res]

    def export_full_graph(self) -> dict:
        with self.driver.session() as s:
            nodes = [r["n"] for r in s.run("MATCH (n:Service) RETURN n.name AS n")]
            edges = s.run("MATCH (a)-[r:DEPENDS_ON]->(b) RETURN a.name AS s, b.name AS t")
            return {
                "nodes": [{"id": n} for n in nodes],
                "edges": [{"source": r["s"], "target": r["t"]} for r in edges],
            }


_backend: GraphBackend | None = None


def get_graph_backend() -> GraphBackend:
    global _backend
    if _backend is None:
        from app.core.config import settings
        if settings.GRAPH_BACKEND == "neo4j":
            _backend = Neo4jGraphBackend(settings.NEO4J_URI, settings.NEO4J_USER, settings.NEO4J_PASSWORD)
        else:
            _backend = NetworkXGraphBackend()
    return _backend
