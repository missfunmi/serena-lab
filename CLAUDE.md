# CLAUDE.md

This file provides context for Claude Code when working on this project.

## Project Overview

Serena Lab is a RAG (Retrieval-Augmented Generation) pipeline for providing evidence-based training recommendations to female athletes based on their menstrual cycle phase and HRV (Heart Rate Variability) data.

## Tech Stack

- **Python 3.13+** with `uv` for package/environment management
- **ChromaDB** for vector storage (persisted in `knowledge_base/` directory)
- **Sentence Transformers** for embeddings and cross-encoder reranking
- **Ollama** with Mistral model for LLM generation

## Project Structure

```
serena-lab/
├── chunks.py           # KNOWLEDGE_BASE: 10 chunks of sports science research
├── ingestion.py        # Ingests chunks into ChromaDB collection "sports_science"
├── retrieval.py        # search_chunks() and rerank_chunks() functions
├── llm.py              # generate_recommendation() using Mistral via Ollama
├── sample_data.py      # TEST_CASES and USER_CONTEXTS for evaluation
├── main.py             # Entry point (if exists)
├── knowledge_base/     # ChromaDB persistent storage
├── evaluation/         # Evaluation harness package
│   ├── cli.py          # Command-line interface
│   ├── harness.py      # Main evaluation loop
│   ├── metrics.py      # Precision, recall, keyword match functions
│   ├── keyword_extractor.py  # Extract keywords from expected directions
│   └── report.py       # Markdown report generation
├── reports/            # Generated evaluation reports
└── pyproject.toml      # Project dependencies
```

## Key Components

### Data Structures

**Chunk** (in `retrieval.py`):
```python
@dataclass
class Chunk:
    content: str      # Text content
    citation: str     # Academic citation
    topic: str        # Topic category
    id: str           # Unique ID (e.g., "chunk_1")
    rank: int         # Ranking position
    similarity: float # Similarity score
```

**UserContext** (in `llm.py`):
```python
@dataclass
class UserContext:
    cycle_day: int      # Day of menstrual cycle (1-28)
    phase: str          # e.g., "late luteal", "follicular"
    hrv: int            # Current HRV value
    hrv_baseline: int   # Baseline HRV for comparison
```

### Key Functions

- `ingestion.ingest_chunks()` - Loads KNOWLEDGE_BASE into ChromaDB
- `retrieval.search_chunks(query, top_k=5)` - Vector search, returns list[Chunk]
- `retrieval.rerank_chunks(reranker, query, chunks)` - Cross-encoder reranking
- `llm.generate_recommendation(query, user_context, top_k=3)` - Full RAG pipeline

### Available Rerankers

```python
reranker_models = {
    "MiniLM": CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2"),
    "TinyBERT": CrossEncoder("cross-encoder/ms-marco-TinyBERT-L-2-v2"),
    "BGE": CrossEncoder("BAAI/bge-reranker-base"),  # Default
}
```

## Common Commands

```bash
# Run with uv
uv run python <script.py>

# Ingest chunks into ChromaDB
uv run python -c "from ingestion import ingest_chunks; ingest_chunks()"

# Run evaluation harness (after implementation)
uv run python -m evaluation.cli --verbose
uv run python -m evaluation.cli --skip-llm  # Retrieval only, faster
```

## Knowledge Base Topics

The 10 chunks cover female athlete sports science:
1. Cycle phase & performance
2. Luteal thermoregulation
3. Estrogen & muscle repair
4. ACL risk & laxity
5. HRV for training load
6. HRV cycle variation
7. Cycle-based periodization
8. Iron deficiency
9. Late luteal inflammation
10. Wearables & methodology

## Test Data

`sample_data.py` contains:
- `USER_CONTEXTS`: 10 scenarios with cycle day, phase, HRV values
- `TEST_CASES`: 10 test cases with queries, expected chunks, and expected recommendation direction
- Helper: `get_user_context(context_id)`, `get_test_case_with_context(test_case_id)`

## Evaluation Harness

Run the evaluation harness to measure retrieval precision and recommendation quality:

```bash
# Run all test cases with full LLM evaluation
uv run python -m evaluation.cli --verbose

# Retrieval-only evaluation (faster, no Ollama required)
uv run python -m evaluation.cli --skip-llm --verbose

# Run specific test cases
uv run python -m evaluation.cli --test-ids 1 2 3

# Use a different reranker
uv run python -m evaluation.cli --reranker MiniLM
```

**Pass/Fail Criteria:**
- A test **passes** if `precision@3 >= 0.5`
- A test **fails** if `precision@3 < 0.5`

**Retrieval Strategy:**
- Retrieves top-5 chunks after reranking
- Evaluates precision/recall on top-3 only
- Shows all 5 chunks in report with eval window marker (✓ for ranks 1-3, — for ranks 4-5)
- Includes similarity scores for each chunk

**Metrics calculated:**
- Precision@3: Proportion of top-3 retrieved chunks that are expected
- Recall@3: Proportion of expected chunks found in top-3
- Topic Match Rate: Coverage of expected topics
- Keyword Match Rate: Expected keywords found in recommendation (when LLM is enabled)

Reports are saved to `reports/` directory as Markdown files.

## Development Notes

- ChromaDB collection name: `"sports_science"`
- Default LLM: Mistral via Ollama (must be running locally)
- Embeddings: ChromaDB's default embedding function
- The pipeline uses two-stage retrieval: vector search → cross-encoder reranking
