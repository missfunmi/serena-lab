import chromadb
from pprint import pprint


def main():
    print("Hello from serena-lab!")


def test_chroma_db():
    client = chromadb.Client()
    collection = client.create_collection("my_documents")
    collection.add(
        documents=[
            "this is a document about pineapple",
            "this is a document about oranges",
        ],
        metadatas=[{"source": "gemini"}, {"source": "claude"}],
        ids=["doc1", "doc2"],
    )
    results = collection.query(
        query_texts=["this is a query document about hawaii"], n_results=2
    )
    pprint(results)


if __name__ == "__main__":
    main()
    test_chroma_db()
