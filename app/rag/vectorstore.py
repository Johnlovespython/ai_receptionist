from functools import lru_cache

from langchain_chroma import Chroma
from langchain_core.documents import Document

from app.config import settings
from app.rag.embeddings import get_embeddings


@lru_cache(maxsize=1)
def get_vectorstore() -> Chroma:
    return Chroma(
        collection_name="clinic_lite" if settings.lite_mode else "clinic",
        embedding_function=get_embeddings(),
        persist_directory=settings.vector_db_path,
    )


def is_empty() -> bool:
    return not get_vectorstore().get(limit=1)["ids"]


def search(query: str, k: int = 5) -> list[tuple[Document, float]]:
    """Return the closest chunks with their cosine similarity."""
    # Chroma returns squared L2 distance. For normalized vectors, cosine = 1 - distance / 2.
    found = get_vectorstore().similarity_search_with_score(query, k=k)
    return [(doc, 1 - distance / 2) for doc, distance in found]


def search_conversation(questions: list[str]) -> list[tuple[Document, float]]:
    """Search the latest question alone, then with the previous one for follow-ups.

    A single combined search lets an unrelated earlier question push out the right document.
    """
    found = search(questions[-1])
    if len(questions) > 1:
        seen = {doc.page_content for doc, _ in found}
        follow_up = search("\n".join(questions[-2:]), k=3)
        found += [(doc, score) for doc, score in follow_up if doc.page_content not in seen]
    return found
