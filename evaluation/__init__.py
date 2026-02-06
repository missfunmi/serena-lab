"""RAG Evaluation Harness package."""

from evaluation.harness import (
    run_evaluation,
    run_single_test_case,
    EvaluationReport,
    TestCaseResult,
    RetrievalResult,
    RecommendationResult,
    RetrievedChunkInfo,
    PRECISION_PASS_THRESHOLD,
)
from evaluation.metrics import (
    precision_at_k,
    recall_at_k,
    topic_match_rate,
    keyword_match_rate,
)
from evaluation.report import generate_markdown_report, save_report

__all__ = [
    "run_evaluation",
    "run_single_test_case",
    "EvaluationReport",
    "TestCaseResult",
    "RetrievalResult",
    "RecommendationResult",
    "RetrievedChunkInfo",
    "PRECISION_PASS_THRESHOLD",
    "precision_at_k",
    "recall_at_k",
    "topic_match_rate",
    "keyword_match_rate",
    "generate_markdown_report",
    "save_report",
]
