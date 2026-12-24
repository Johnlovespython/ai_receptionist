from app.rag.loaders import load_documents
from app.rag.splitter import split_documents
from app.rag.vectorstore import get_vectorstore

def ingest() -> None:
    vectorstore = get_vectorstore()
    vectorstore.reset_collection()  

    documents = load_documents()
    chunks = split_documents(documents)

    if chunks:
        vectorstore.add_documents(chunks)
    print(f"Loaded {len(documents)} documents and {len(chunks)} chunks into the vectorstore.")

if __name__ == "__main__":
    ingest()