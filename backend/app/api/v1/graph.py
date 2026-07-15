from fastapi import APIRouter
from app.graph.graph_backend import get_graph_backend

router = APIRouter(prefix="/graph", tags=["graph"])


@router.get("")
async def get_full_graph():
    backend = get_graph_backend()
    return backend.export_full_graph()
