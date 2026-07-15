"""
ChromaDB-backed vector store for runbooks, docs, and past-incident summaries.

Wrapped defensively: if Chroma or its embedding model is unreachable (no
internet in the container, model not cached, etc.), RAG calls degrade to
empty results instead of crashing the whole incident pipeline. The agents
already treat empty retrieval results as "no similar incidents found",
so this fails safe.
"""
import chromadb
from app.core.config import settings
from app.core.logging import log


class VectorStore:
    def __init__(self):
        self.client = chromadb.HttpClient(host=settings.CHROMA_HOST, port=settings.CHROMA_PORT)
        self.collection = self.client.get_or_create_collection(settings.CHROMA_COLLECTION)

    def add_document(self, doc_id: str, text: str, metadata: dict | None = None) -> None:
        try:
            self.collection.upsert(ids=[doc_id], documents=[text], metadatas=[metadata or {}])
            log.debug(f"Upserted doc into vector store: {doc_id}")
        except Exception as exc:
            log.warning(f"vector_store.add_document failed, skipping: {exc}")

    def add_documents(self, ids: list[str], texts: list[str], metadatas: list[dict]) -> None:
        try:
            self.collection.upsert(ids=ids, documents=texts, metadatas=metadatas)
        except Exception as exc:
            log.warning(f"vector_store.add_documents failed, skipping: {exc}")

    def query(self, text: str, n_results: int = 5, where: dict | None = None) -> list[dict]:
        """Return top-N most similar docs. Returns [] on any failure instead of raising."""
        try:
            results = self.collection.query(query_texts=[text], n_results=n_results, where=where)
        except Exception as exc:
            log.warning(f"vector_store.query failed, returning empty results: {exc}")
            return []

        out = []
        for i in range(len(results["ids"][0])):
            out.append({
                "id": results["ids"][0][i],
                "text": results["documents"][0][i],
                "metadata": results["metadatas"][0][i],
                "distance": results["distances"][0][i] if results.get("distances") else None,
            })
        return out


_vector_store: VectorStore | None = None


def get_vector_store() -> VectorStore:
    global _vector_store
    if _vector_store is None:
        _vector_store = VectorStore()
    return _vector_store
