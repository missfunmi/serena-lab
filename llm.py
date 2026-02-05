import ollama
from dataclasses import dataclass
from retrieval import search_chunks, rerank_chunks
from sentence_transformers import CrossEncoder


@dataclass
class UserContext:
    cycle_day: int
    phase: str
    hrv: int
    hrv_baseline: int


def build_prompt(query: str, retrieved_chunks: list, user_context: UserContext) -> str:
    chunks_text = "\n\n".join(
        [f"[Source: {chunk.topic}]\n{chunk.content}" for chunk in retrieved_chunks]
    )

    return f"""
    You are a cycle-aware athletic training advisor. Use the sports science research provided below to give evidence-based recommendations.

    ## Relevant Research Context
    {chunks_text}

    ## Athlete's Current State
    - Cycle day: {user_context.cycle_day}
    - Phase: {user_context.phase}
    - HRV: {user_context.hrv} (baseline: {user_context.hrv_baseline})

    ## Question
    {query}

    ## Instructions
    Provide a specific, actionable recommendation grounded in the research above. Phrase your response as if you are speaking to the athlete. Reference the science when relevant. Consider the athlete's current cycle phase and HRV status when making your recommendation.
    """


def generate_recommendation(
    query: str, user_context: UserContext, top_k: int = 3
) -> str:
    chunks = search_chunks(query)

    reranker = CrossEncoder("BAAI/bge-reranker-base")
    reranked = rerank_chunks(reranker, query, chunks)

    top_chunks = reranked[:top_k]

    prompt = build_prompt(query, top_chunks, user_context)

    response = ollama.chat(
        model="mistral", messages=[{"role": "user", "content": prompt}]
    )

    return response["message"]["content"]


if __name__ == "__main__":
    user_context = UserContext(
        cycle_day=22, phase="late luteal", hrv=42, hrv_baseline=55
    )

    query = "Should I do heavy squats today?"

    recommendation = generate_recommendation(query, user_context)
    print(f"Query: {query}")
    print(
        f"User: Day {user_context.cycle_day}, {user_context.phase}, HRV {user_context.hrv}/{user_context.hrv_baseline}"
    )
    print(f"\nRecommendation:\n{recommendation}")
