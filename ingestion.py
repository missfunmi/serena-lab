import chromadb
from chunks import KNOWLEDGE_BASE


def ingest_chunks():
    client = chromadb.PersistentClient(path="knowledge_base")
    collection = client.create_collection("sports_science")
    collection.add(
        documents=[chunk["content"] for chunk in KNOWLEDGE_BASE],
        metadatas=[
            {"topic": chunk["topic"], "citation": chunk["citation"]}
            for chunk in KNOWLEDGE_BASE
        ],
        ids=[chunk["id"] for chunk in KNOWLEDGE_BASE],
    )


if __name__ == "__main__":
    ingest_chunks()
