# RAG Evaluation Harness Specification

## Overview

Build an evaluation harness to measure retrieval precision and recommendation quality for the RAG pipeline. Work will be done on a separate branch for PR review.

## Files to Create

```
evaluation/
├── __init__.py           # Package marker
├── metrics.py            # Precision@3, recall@3, topic match, keyword match
├── keyword_extractor.py  # Extract keywords from expected_recommendation_direction
├── harness.py            # Main evaluation loop
├── report.py             # Markdown report generation
└── cli.py                # Command-line interface

reports/
└── .gitkeep              # Output directory for reports
```

## Key Design Decisions

### Pass/Fail Criteria
- A test case **passes** if `precision@3 >= 0.5`
- A test case **fails** if `precision@3 < 0.5`
- Tests that encounter errors are counted separately

### Retrieval Strategy
- **Retrieve top-5** chunks after reranking
- **Evaluate top-3** for precision/recall metrics
- **Display all 5** in report with evaluation window marker:
  - ✓ for ranks 1-3 (in evaluation window)
  - — for ranks 4-5 (outside evaluation window)
- This reveals if expected chunks are "just outside the cutoff"

### Similarity Scores
- Each retrieved chunk shows its similarity score in the report
- Helps identify ranking quality and margin between chunks

## Data Structures

### RetrievedChunkInfo
```python
@dataclass
class RetrievedChunkInfo:
    """Information about a single retrieved chunk."""
    chunk_id: str
    topic: str
    similarity: float
    rank: int
    in_eval_window: bool  # True if rank <= 3
    is_expected: bool     # True if in expected_chunk_ids
```

### RetrievalResult
```python
@dataclass
class RetrievalResult:
    test_case_id: int
    test_case_name: str
    query: str
    expected_chunk_ids: list[str]
    expected_topics: list[str]
    retrieved_chunks: list[RetrievedChunkInfo]  # All 5 chunks
    precision_at_3: float
    recall_at_3: float
    topic_match_rate: float
    chunks_found: list[str]    # Expected chunks in eval window
    chunks_missing: list[str]  # Expected chunks not in eval window
    passed: bool               # precision@3 >= 0.5
```

### TestCaseResult
```python
@dataclass
class TestCaseResult:
    test_case_id: int
    test_case_name: str
    retrieval: RetrievalResult
    recommendation: RecommendationResult | None
    execution_time_seconds: float
    passed: bool        # Based on retrieval precision
    error: str | None
```

### EvaluationReport
```python
@dataclass
class EvaluationReport:
    timestamp: datetime
    total_test_cases: int
    passed_count: int      # precision@3 >= threshold
    failed_count: int      # precision@3 < threshold
    error_count: int       # Tests with errors
    avg_precision_at_3: float
    avg_recall_at_3: float
    avg_topic_match_rate: float
    avg_keyword_match_rate: float
    avg_citation_match_rate: float
    total_execution_time_seconds: float
    precision_threshold: float  # 0.5
    test_results: list[TestCaseResult]
```

## Metrics

| Metric | Formula | Description |
|--------|---------|-------------|
| Precision@3 | \|retrieved@3 ∩ expected\| / 3 | Proportion of top-3 retrieved chunks that are expected |
| Recall@3 | \|retrieved@3 ∩ expected\| / \|expected\| | Proportion of expected chunks found in top-3 |
| Topic Match Rate | \|retrieved_topics ∩ expected_topics\| / \|expected_topics\| | Coverage of expected topics |
| Keyword Match Rate | \|keywords_found\| / \|keywords_expected\| | Expected keywords found in recommendation |
| Citation Match Rate | \|citations_found\| / \|citations_expected\| | Expected citation topics mentioned |

## Report Structure

```markdown
# RAG Evaluation Report

**Generated:** YYYY-MM-DD HH:MM:SS
**Test Cases:** N | **Passed:** X | **Failed:** Y
**Pass Criteria:** precision@3 >= 0.5
**Total Execution Time:** Z seconds

## Executive Summary
- Overall retrieval quality (EXCELLENT/GOOD/MODERATE/NEEDS IMPROVEMENT)
- Pass rate: X/N test cases passed

## Aggregate Metrics
| Metric | Value |
|--------|-------|
| Precision@3 | 0.XX |
| Recall@3 | 0.XX |

## Individual Test Results
### Test Case N: [Name] [✓ PASS / ✗ FAIL]

**Query:** "..."

#### Retrieval Results

| Rank | Eval | Chunk ID | Topic | Similarity | Expected? |
|------|------|----------|-------|------------|-----------|
| 1 | ✓ | chunk_7 | Cycle-based periodization | 0.842 | Yes |
| 2 | ✓ | chunk_9 | Late luteal inflammation | 0.831 | Yes |
| 3 | ✓ | chunk_1 | Cycle phase & performance | 0.798 | No |
| 4 | — | chunk_5 | HRV for training load | 0.756 | Yes |
| 5 | — | chunk_2 | Luteal thermoregulation | 0.721 | No |

**Precision@3:** 0.67 | **Recall@3:** 0.67

**Expected but outside eval window (ranks 4-5):** chunk_5

## Failure Analysis
- Expected chunks just outside eval window
- Frequently missing chunks
- Over-retrieved chunks

## Configuration
- Reranker Model: BGE
- Top-K Retrieval: 5
- Top-K Evaluation: 3
- Pass Threshold: precision@3 >= 0.5
```

## CLI Usage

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

## Verification

1. **Create branch and run evaluation:**
   ```bash
   git checkout -b feature/evaluation-harness
   uv run python -m evaluation.cli --verbose
   ```

2. **Quick retrieval-only test:**
   ```bash
   uv run python -m evaluation.cli --skip-llm --test-ids 1 2 3
   ```

3. **Verify report output:**
   - Check `reports/` directory for generated markdown file
   - Verify pass/fail based on precision@3 >= 0.5
   - Confirm all 5 retrieved chunks shown with similarity scores
   - Check that eval window markers (✓/—) are correct

4. **Expected behavior:**
   - Test cases with precision@3 >= 0.5 show [✓ PASS]
   - Test cases with precision@3 < 0.5 show [✗ FAIL]
   - Failure analysis shows chunks just outside the eval window
