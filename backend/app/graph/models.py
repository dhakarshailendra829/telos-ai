"""
Graph data-transfer models shared by both NetworkX and Neo4j backends.
"""
from pydantic import BaseModel


class ServiceNode(BaseModel):
    name: str
    kind: str = "service"          # service | database | cache | external
    metadata: dict = {}


class DependencyEdge(BaseModel):
    source: str
    target: str
    relation: str = "depends_on"   # depends_on | calls | writes_to
