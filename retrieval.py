import chromadb
from sentence_transformers import CrossEncoder
from dataclasses import dataclass


@dataclass
class Chunk:
    content: str
    citation: str
    topic: str
    id: str
    rank: int
    similarity: float


reranker_models = {
    "MiniLM": CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2"),
    "TinyBERT": CrossEncoder("cross-encoder/ms-marco-TinyBERT-L-2-v2"),
    "BGE": CrossEncoder("BAAI/bge-reranker-base"),
}

queries = [
    "Should I do heavy squats?",
    "My HRV has been dropping, what should I adjust?",
    "I'm on day 22, what should I expect?",
]


def search_chunks(query: str, top_k: int = 5) -> list[Chunk]:
    client = chromadb.PersistentClient(path="knowledge_base")
    collection = client.get_collection(name="sports_science")
    results = collection.query(
        query_texts=[query],
        n_results=top_k,
        include=["documents", "metadatas", "distances"],
    )
    unranked = [
        Chunk(
            content=results["documents"][0][index],
            id=results["ids"][0][index],
            topic=results["metadatas"][0][index]["topic"],
            citation=results["metadatas"][0][index]["citation"],
            similarity=1 / (1 + results["distances"][0][index]),
            rank=index,
        )
        for index in range(top_k)
    ]
    return unranked


def rerank_chunks(
    reranker: CrossEncoder,
    query: str,
    chunks: list[Chunk],
) -> list[Chunk]:
    pairs = [[query, chunk.content] for chunk in chunks]
    scores = reranker.predict(pairs)
    reranked = [
        chunk[0]
        for chunk in sorted(zip(chunks, scores), key=lambda pair: pair[1], reverse=True)
    ]
    return reranked


if __name__ == "__main__":
    for query in queries:
        print(f"\n{'=' * 60}")
        print(f"Query: '{query}'")
        print(f"{'=' * 60}")

        print("\nUnranked chunks:")
        print(f"{'-' * 20}")
        unranked = search_chunks(query)
        for chunk in unranked:
            print(
                f"rank: {chunk.rank}, similarity: {chunk.similarity}, content: '{chunk.content[:80]}...'"
            )

        for model_name, model in reranker_models.items():
            print(f"\nReranked chunks for model {model_name}:")
            print(f"{'-' * 40}")
            reranked = rerank_chunks(model, query, unranked)
            for chunk in reranked:
                print(
                    f"previous rank: {chunk.rank}, content: '{chunk.content[:80]}...'"
                )

        print(f"\n{'*' * 100}")


# =================== Results ===================
"""
==================================================
Query: 'Should I do heavy squats?'
==================================================

Unranked chunks:
--------------------
rank: 0, similarity: 0.39717704668660553, content: 'Periodizing high-frequency strength training during the follicular phase leads t...'
rank: 1, similarity: 0.3930897690479145, content: 'Systematic meta-analyses indicate that while objective measures of strength, pow...'
rank: 2, similarity: 0.3892447968614703, content: 'Estrogen provides a protective mechanism for skeletal muscle by stabilizing the ...'
rank: 3, similarity: 0.3835076243360651, content: 'High-intensity match play in the late luteal phase results in a 64.65% spike in ...'
rank: 4, similarity: 0.38079598204923115, content: 'During the mid-luteal phase, elevated progesterone levels cause a significant ri...'

Reranked chunks for model MiniLM:
----------------------------------------
previous rank: 0, content: 'Periodizing high-frequency strength training during the follicular phase leads t...'
previous rank: 4, content: 'During the mid-luteal phase, elevated progesterone levels cause a significant ri...'
previous rank: 2, content: 'Estrogen provides a protective mechanism for skeletal muscle by stabilizing the ...'
previous rank: 1, content: 'Systematic meta-analyses indicate that while objective measures of strength, pow...'
previous rank: 3, content: 'High-intensity match play in the late luteal phase results in a 64.65% spike in ...'

Reranked chunks for model TinyBERT:
----------------------------------------
previous rank: 1, content: 'Systematic meta-analyses indicate that while objective measures of strength, pow...'
previous rank: 0, content: 'Periodizing high-frequency strength training during the follicular phase leads t...'
previous rank: 2, content: 'Estrogen provides a protective mechanism for skeletal muscle by stabilizing the ...'
previous rank: 4, content: 'During the mid-luteal phase, elevated progesterone levels cause a significant ri...'
previous rank: 3, content: 'High-intensity match play in the late luteal phase results in a 64.65% spike in ...'

Reranked chunks for model BGE:
----------------------------------------
previous rank: 0, content: 'Periodizing high-frequency strength training during the follicular phase leads t...'
previous rank: 1, content: 'Systematic meta-analyses indicate that while objective measures of strength, pow...'
previous rank: 2, content: 'Estrogen provides a protective mechanism for skeletal muscle by stabilizing the ...'
previous rank: 4, content: 'During the mid-luteal phase, elevated progesterone levels cause a significant ri...'
previous rank: 3, content: 'High-intensity match play in the late luteal phase results in a 64.65% spike in ...'

****************************************************************************************************

==================================================
Query: 'My HRV has been dropping, what should I adjust?'
==================================================

Unranked chunks:
--------------------
rank: 0, similarity: 0.501561226363443, content: 'Heart Rate Variability (HRV) serves as a critical moderator of the relationship ...'
rank: 1, similarity: 0.43546507315028615, content: 'Longitudinal monitoring of elite female athletes demonstrates that the menstruat...'
rank: 2, similarity: 0.39919378977907644, content: 'High-intensity match play in the late luteal phase results in a 64.65% spike in ...'
rank: 3, similarity: 0.3974640146537412, content: 'While wearable technology offers real-time monitoring of biometrics such as dist...'
rank: 4, similarity: 0.38898571350867367, content: 'Iron deficiency (ID) is prevalent in up to 60% of female athletes and significan...'

Reranked chunks for model MiniLM:
----------------------------------------
previous rank: 0, content: 'Heart Rate Variability (HRV) serves as a critical moderator of the relationship ...'
previous rank: 1, content: 'Longitudinal monitoring of elite female athletes demonstrates that the menstruat...'
previous rank: 3, content: 'While wearable technology offers real-time monitoring of biometrics such as dist...'
previous rank: 2, content: 'High-intensity match play in the late luteal phase results in a 64.65% spike in ...'
previous rank: 4, content: 'Iron deficiency (ID) is prevalent in up to 60% of female athletes and significan...'

Reranked chunks for model TinyBERT:
----------------------------------------
previous rank: 0, content: 'Heart Rate Variability (HRV) serves as a critical moderator of the relationship ...'
previous rank: 1, content: 'Longitudinal monitoring of elite female athletes demonstrates that the menstruat...'
previous rank: 3, content: 'While wearable technology offers real-time monitoring of biometrics such as dist...'
previous rank: 2, content: 'High-intensity match play in the late luteal phase results in a 64.65% spike in ...'
previous rank: 4, content: 'Iron deficiency (ID) is prevalent in up to 60% of female athletes and significan...'

Reranked chunks for model BGE:
----------------------------------------
previous rank: 0, content: 'Heart Rate Variability (HRV) serves as a critical moderator of the relationship ...'
previous rank: 1, content: 'Longitudinal monitoring of elite female athletes demonstrates that the menstruat...'
previous rank: 3, content: 'While wearable technology offers real-time monitoring of biometrics such as dist...'
previous rank: 4, content: 'Iron deficiency (ID) is prevalent in up to 60% of female athletes and significan...'
previous rank: 2, content: 'High-intensity match play in the late luteal phase results in a 64.65% spike in ...'

****************************************************************************************************

==================================================
Query: 'I'm on day 22, what should I expect?'
==================================================

Unranked chunks:
--------------------
rank: 0, similarity: 0.4064229749352389, content: 'High-intensity match play in the late luteal phase results in a 64.65% spike in ...'
rank: 1, similarity: 0.4017598372540393, content: 'While wearable technology offers real-time monitoring of biometrics such as dist...'
rank: 2, similarity: 0.3944931840111481, content: 'Longitudinal monitoring of elite female athletes demonstrates that the menstruat...'
rank: 3, similarity: 0.38604055561880696, content: 'Systematic meta-analyses indicate that while objective measures of strength, pow...'
rank: 4, similarity: 0.3790362080763382, content: 'During the mid-luteal phase, elevated progesterone levels cause a significant ri...'

Reranked chunks for model MiniLM:
----------------------------------------
previous rank: 0, content: 'High-intensity match play in the late luteal phase results in a 64.65% spike in ...'
previous rank: 2, content: 'Longitudinal monitoring of elite female athletes demonstrates that the menstruat...'
previous rank: 4, content: 'During the mid-luteal phase, elevated progesterone levels cause a significant ri...'
previous rank: 3, content: 'Systematic meta-analyses indicate that while objective measures of strength, pow...'
previous rank: 1, content: 'While wearable technology offers real-time monitoring of biometrics such as dist...'

Reranked chunks for model TinyBERT:
----------------------------------------
previous rank: 0, content: 'High-intensity match play in the late luteal phase results in a 64.65% spike in ...'
previous rank: 2, content: 'Longitudinal monitoring of elite female athletes demonstrates that the menstruat...'
previous rank: 3, content: 'Systematic meta-analyses indicate that while objective measures of strength, pow...'
previous rank: 4, content: 'During the mid-luteal phase, elevated progesterone levels cause a significant ri...'
previous rank: 1, content: 'While wearable technology offers real-time monitoring of biometrics such as dist...'

Reranked chunks for model BGE:
----------------------------------------
previous rank: 2, content: 'Longitudinal monitoring of elite female athletes demonstrates that the menstruat...'
previous rank: 4, content: 'During the mid-luteal phase, elevated progesterone levels cause a significant ri...'
previous rank: 3, content: 'Systematic meta-analyses indicate that while objective measures of strength, pow...'
previous rank: 1, content: 'While wearable technology offers real-time monitoring of biometrics such as dist...'
previous rank: 0, content: 'High-intensity match play in the late luteal phase results in a 64.65% spike in ...'

****************************************************************************************************
"""
