"""
Retrieval helpers used by agents: past incidents + runbook/KB search.

Every function here is safe to call even if Chroma is completely
unreachable — they return [] instead of raising, so a RAG outage
degrades the diagnosis quality but never crashes the incident pipeline.
"""
from app.core.logging import log
from app.rag.vector_store import get_vector_store


def retrieve_similar_incidents(alert_text: str, k: int = 3) -> list[dict]:
    try:
        store = get_vector_store()
        return store.query(alert_text, n_results=k, where={"type": "incident_summary"})
    except Exception as exc:
        log.warning(f"retrieve_similar_incidents failed, continuing without RAG context: {exc}")
        return []


def retrieve_runbooks(query: str, k: int = 3) -> list[dict]:
    try:
        store = get_vector_store()
        return store.query(query, n_results=k, where={"type": "runbook"})
    except Exception as exc:
        log.warning(f"retrieve_runbooks failed, continuing without RAG context: {exc}")
        return []


def index_incident_summary(incident_id: int, summary_text: str) -> None:
    try:
        store = get_vector_store()
        store.add_document(
            doc_id=f"incident-{incident_id}",
            text=summary_text,
            metadata={"type": "incident_summary", "incident_id": incident_id},
        )
    except Exception as exc:
        log.warning(f"index_incident_summary failed, skipping: {exc}")
