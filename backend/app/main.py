from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.logging import log
from app.core.database import init_db
from app.api.v1 import incidents, dashboard, simulation, graph


DEMO_TOPOLOGY = {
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


def _seed_demo_graph() -> None:
    from app.graph.graph_backend import get_graph_backend
    from app.graph.models import ServiceNode, DependencyEdge

    backend = get_graph_backend()
    for node in DEMO_TOPOLOGY["nodes"]:
        backend.add_node(ServiceNode(**node))
    for edge in DEMO_TOPOLOGY["edges"]:
        backend.add_edge(DependencyEdge(**edge))
    log.info(f"Auto-seeded demo graph: {len(DEMO_TOPOLOGY['nodes'])} nodes, {len(DEMO_TOPOLOGY['edges'])} edges")


@asynccontextmanager
async def lifespan(app: FastAPI):
    log.info(f"Starting Telos AI backend [{settings.APP_ENV}]")
    await init_db()
    if settings.GRAPH_BACKEND == "networkx":
        # NetworkX graph lives in-process memory only, so it must be
        # re-seeded every time the backend restarts. Neo4j is persistent
        # and does not need this.
        _seed_demo_graph()
    yield
    log.info("Shutting down Telos AI backend")


app = FastAPI(
    title="Telos AI",
    description="Autonomous Telecom Reliability Orchestrator",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(incidents.router, prefix="/api/v1")
app.include_router(dashboard.router, prefix="/api/v1")
app.include_router(simulation.router, prefix="/api/v1")
app.include_router(graph.router, prefix="/api/v1")


@app.get("/health")
async def health():
    return {"status": "ok", "env": settings.APP_ENV}
