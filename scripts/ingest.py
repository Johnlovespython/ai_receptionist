import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.rag.ingestion import ingest

if __name__ == "__main__":
    result = ingest()
    print(f"Loaded {result['documents']} documents and {result['chunks']} chunks into the vectorstore.")
