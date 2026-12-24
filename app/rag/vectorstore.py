from langchain_chroma import Chroma
from langchain_core.vectorstores import VectorStoreRetriever

from app.config import settings  
from app.rag.embeddings import get_embeddings

def get_vectorstore() -> Chroma:
    return Chroma(
        collection_name="clinic",
        embedding_function=get_embeddings(),
        persist_directory=settings.vector_db_path,
    )

def reset_vectorstore() -> None:
    vectorstore = get_vectorstore()
    vectorstore.reset_collection()

def get_retriever(k: int = 4) -> VectorStoreRetriever:
    return get_vectorstore().as_retriever(search_kwargs={"k": k})