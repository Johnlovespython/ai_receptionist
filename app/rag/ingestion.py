from threading import Lock

from app.rag.loaders import load_documents
from app.rag.splitter import split_documents
from app.rag.vectorstore import get_vectorstore

_lock = Lock()


def ingest() -> dict[str, int]:
    with _lock:
        documents = load_documents()
        chunks = split_documents(documents)
        if not chunks:
            raise RuntimeError("The clinic database returned no documents")
        ids = [chunk.metadata["chunk_id"] for chunk in chunks]
        vectorstore = get_vectorstore()
        existing = set(vectorstore.get(include=[])["ids"])
        vectorstore.add_documents(chunks, ids=ids)
        stale = list(existing - set(ids))
        if stale:
            vectorstore.delete(ids=stale)
        return {"documents": len(documents), "chunks": len(chunks)}
