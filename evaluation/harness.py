"""Main evaluation harness for RAG pipeline."""

import time
from dataclasses import dataclass, field
from datetime import datetime

from retrieval import search_chunks, rerank_chunks, reranker_models, Chunk
from llm import generate_recommendation, UserContext
from sample_data import TEST_CASES, get_user_context

from evaluation.metrics import (
    precision_at_k,
    recall_at_k,
    topic_match_rate,
    keyword_match_rate,
)
from evaluation.keyword_extractor import extract_keywords_from_direction


# Pass/fail threshold for precision@3
PRECISION_PASS_THRESHOLD = 0.5


@dataclass
class RetrievedChunkInfo:
    """Information about a single retrieved chunk."""

    chunk_id: str
    topic: str
    similarity: float
    rank: int
    in_eval_window: bool  # True if rank <= top_k_eval (i.e., ranks 1-3)
    is_expected: bool  # True if this chunk was in expected_chunk_ids


@dataclass
class RetrievalResult:
    """Stores retrieval evaluation for a single test case."""

    test_case_id: int
    test_case_name: str
    query: str
    expected_chunk_ids: list[str]
    expected_topics: list[str]
    retrieved_chunks: list[RetrievedChunkInfo]  # All retrieved chunks with details
    precision_at_3: float
    recall_at_3: float
    topic_match_rate: float
    chunks_found: list[str]  # Expected chunks found in eval window
    chunks_missing: list[str]  # Expected chunks not found in eval window
    passed: bool  # True if precision@3 >= threshold


@dataclass
class RecommendationResult:
    """Stores recommendation evaluation for a single test case."""

    test_case_id: int
    test_case_name: str
    query: str
    user_context_summary: str
    generated_recommendation: str
    expected_direction: str
    keywords_expected: list[str]
    keywords_found: list[str]
    keywords_missing: list[str]
    keyword_match_rate: float
    citations_expected: list[str]
    citations_found: list[str]
    citation_match_rate: float


@dataclass
class TestCaseResult:
    """Combined result for a single test case."""

    test_case_id: int
    test_case_name: str
    retrieval: RetrievalResult
    recommendation: RecommendationResult | None
    execution_time_seconds: float
    passed: bool  # True if precision@3 >= threshold (based on retrieval)
    error: str | None = None


@dataclass
class EvaluationReport:
    """Complete evaluation run results."""

    timestamp: datetime
    total_test_cases: int
    passed_count: int  # Tests with precision@3 >= threshold
    failed_count: int  # Tests with precision@3 < threshold
    error_count: int  # Tests that encountered errors
    avg_precision_at_3: float
    avg_recall_at_3: float
    avg_topic_match_rate: float
    avg_keyword_match_rate: float
    avg_citation_match_rate: float
    total_execution_time_seconds: float
    precision_threshold: float  # The threshold used for pass/fail
    test_results: list[TestCaseResult] = field(default_factory=list)


def evaluate_retrieval(
    query: str,
    expected_chunk_ids: list[str],
    expected_topics: list[str],
    test_case_id: int,
    test_case_name: str,
    top_k_retrieval: int = 5,
    top_k_eval: int = 3,
    reranker_model: str = "BGE",
) -> tuple[RetrievalResult, list[Chunk]]:
    """
    Evaluate retrieval quality for a single query.

    Retrieves top_k_retrieval chunks but evaluates precision/recall on top_k_eval.

    Args:
        query: The search query
        expected_chunk_ids: Expected chunk IDs
        expected_topics: Expected topic names
        test_case_id: Test case identifier
        test_case_name: Test case name
        top_k_retrieval: Number of chunks to retrieve and display (default: 5)
        top_k_eval: Number of chunks for precision/recall evaluation (default: 3)
        reranker_model: Which reranker to use

    Returns:
        Tuple of (RetrievalResult, retrieved_chunks)
    """
    # Retrieve chunks
    chunks = search_chunks(query, top_k=top_k_retrieval)

    # Rerank
    reranker = reranker_models[reranker_model]
    reranked_chunks = rerank_chunks(reranker, query, chunks)

    # Build detailed chunk info for all retrieved chunks
    retrieved_chunks_info = []
    for rank, chunk in enumerate(reranked_chunks, start=1):
        info = RetrievedChunkInfo(
            chunk_id=chunk.id,
            topic=chunk.topic,
            similarity=chunk.similarity,
            rank=rank,
            in_eval_window=(rank <= top_k_eval),
            is_expected=(chunk.id in expected_chunk_ids),
        )
        retrieved_chunks_info.append(info)

    # Get top-k for evaluation (precision/recall calculated on eval window only)
    eval_window_ids = [c.chunk_id for c in retrieved_chunks_info if c.in_eval_window]
    eval_window_topics = [c.topic for c in retrieved_chunks_info if c.in_eval_window]

    # Calculate metrics on eval window
    p_at_k = precision_at_k(eval_window_ids, expected_chunk_ids, k=top_k_eval)
    r_at_k = recall_at_k(eval_window_ids, expected_chunk_ids, k=top_k_eval)
    t_match = topic_match_rate(eval_window_topics, expected_topics)

    # Find which expected chunks were found vs missing (in eval window)
    chunks_found = [cid for cid in expected_chunk_ids if cid in eval_window_ids]
    chunks_missing = [cid for cid in expected_chunk_ids if cid not in eval_window_ids]

    # Determine pass/fail based on precision threshold
    passed = p_at_k >= PRECISION_PASS_THRESHOLD

    result = RetrievalResult(
        test_case_id=test_case_id,
        test_case_name=test_case_name,
        query=query,
        expected_chunk_ids=expected_chunk_ids,
        expected_topics=expected_topics,
        retrieved_chunks=retrieved_chunks_info,
        precision_at_3=p_at_k,
        recall_at_3=r_at_k,
        topic_match_rate=t_match,
        chunks_found=chunks_found,
        chunks_missing=chunks_missing,
        passed=passed,
    )

    return result, reranked_chunks[:top_k_eval]


def evaluate_recommendation(
    query: str,
    user_context_dict: dict,
    expected_direction: str,
    test_case_id: int,
    test_case_name: str,
    top_k: int = 3,
) -> RecommendationResult:
    """
    Evaluate recommendation quality for a single query.

    Args:
        query: The user's query
        user_context_dict: User context dictionary
        expected_direction: Expected recommendation direction text
        test_case_id: Test case identifier
        test_case_name: Test case name
        top_k: Number of chunks to use in recommendation

    Returns:
        RecommendationResult
    """
    # Create UserContext from dict
    user_context = UserContext(
        cycle_day=user_context_dict["cycle_day"],
        phase=user_context_dict["phase"],
        hrv=user_context_dict["hrv"],
        hrv_baseline=user_context_dict["hrv_baseline"],
    )

    # Generate recommendation
    recommendation = generate_recommendation(query, user_context, top_k=top_k)

    # Extract expected keywords
    action_keywords, citation_keywords = extract_keywords_from_direction(
        expected_direction
    )

    # Evaluate keyword matches
    kw_rate, kw_found, kw_missing = keyword_match_rate(recommendation, action_keywords)
    cite_rate, cite_found, cite_missing = keyword_match_rate(
        recommendation, citation_keywords
    )

    # Create user context summary
    hrv_pct = ((user_context.hrv - user_context.hrv_baseline) / user_context.hrv_baseline) * 100
    context_summary = (
        f"Day {user_context.cycle_day}, {user_context.phase}, "
        f"HRV {user_context.hrv}/{user_context.hrv_baseline} ({hrv_pct:+.0f}%)"
    )

    return RecommendationResult(
        test_case_id=test_case_id,
        test_case_name=test_case_name,
        query=query,
        user_context_summary=context_summary,
        generated_recommendation=recommendation,
        expected_direction=expected_direction,
        keywords_expected=action_keywords,
        keywords_found=kw_found,
        keywords_missing=kw_missing,
        keyword_match_rate=kw_rate,
        citations_expected=citation_keywords,
        citations_found=cite_found,
        citation_match_rate=cite_rate,
    )


def run_single_test_case(
    test_case: dict,
    top_k_retrieval: int = 5,
    top_k_eval: int = 3,
    reranker_model: str = "BGE",
    skip_recommendation: bool = False,
    verbose: bool = False,
) -> TestCaseResult:
    """
    Execute a single test case through the full RAG pipeline.

    Args:
        test_case: Test case dict with query, user_context_id, expected values
        top_k_retrieval: Number of chunks to retrieve and display (default: 5)
        top_k_eval: Number of chunks for precision/recall evaluation (default: 3)
        reranker_model: Which reranker to use
        skip_recommendation: If True, only evaluate retrieval
        verbose: Print progress messages

    Returns:
        TestCaseResult with retrieval and recommendation evaluations
    """
    start_time = time.time()
    error = None
    retrieval_result = None
    recommendation_result = None
    passed = False

    test_id = test_case["id"]
    test_name = test_case["name"]

    if verbose:
        print(f"  Running test case {test_id}: {test_name}...")

    try:
        # Get user context
        user_context = get_user_context(test_case["user_context_id"])

        # Evaluate retrieval
        retrieval_result, _ = evaluate_retrieval(
            query=test_case["query"],
            expected_chunk_ids=test_case["expected_chunk_ids"],
            expected_topics=test_case["expected_chunk_topics"],
            test_case_id=test_id,
            test_case_name=test_name,
            top_k_retrieval=top_k_retrieval,
            top_k_eval=top_k_eval,
            reranker_model=reranker_model,
        )

        # Pass/fail based on retrieval precision
        passed = retrieval_result.passed

        # Evaluate recommendation (if not skipped)
        if not skip_recommendation:
            recommendation_result = evaluate_recommendation(
                query=test_case["query"],
                user_context_dict=user_context,
                expected_direction=test_case["expected_recommendation_direction"],
                test_case_id=test_id,
                test_case_name=test_name,
                top_k=top_k_eval,
            )

    except Exception as e:
        error = str(e)
        if verbose:
            print(f"    Error: {error}")

    execution_time = time.time() - start_time

    if verbose and error is None:
        p3 = retrieval_result.precision_at_3 if retrieval_result else 0
        status = "PASS" if passed else "FAIL"
        print(f"    Precision@3: {p3:.2f} [{status}] ({execution_time:.1f}s)")

    return TestCaseResult(
        test_case_id=test_id,
        test_case_name=test_name,
        retrieval=retrieval_result,
        recommendation=recommendation_result,
        execution_time_seconds=execution_time,
        passed=passed,
        error=error,
    )


def run_evaluation(
    test_cases: list[dict] | None = None,
    test_case_ids: list[int] | None = None,
    top_k_retrieval: int = 5,
    top_k_eval: int = 3,
    reranker_model: str = "BGE",
    skip_recommendation: bool = False,
    verbose: bool = False,
) -> EvaluationReport:
    """
    Run evaluation across multiple test cases.

    Args:
        test_cases: List of test case dicts (defaults to TEST_CASES)
        test_case_ids: Optional filter to run only specific test IDs
        top_k_retrieval: Chunks to retrieve and display (default: 5)
        top_k_eval: Chunks for precision/recall evaluation (default: 3)
        reranker_model: Reranker model name
        skip_recommendation: If True, only evaluate retrieval
        verbose: Print progress messages

    Returns:
        EvaluationReport with aggregate and individual results
    """
    if test_cases is None:
        test_cases = TEST_CASES

    # Filter by IDs if specified
    if test_case_ids is not None:
        test_cases = [tc for tc in test_cases if tc["id"] in test_case_ids]

    if verbose:
        print(f"Running evaluation on {len(test_cases)} test cases...")
        print(f"  Reranker: {reranker_model}")
        print(f"  Retrieve top-{top_k_retrieval}, evaluate top-{top_k_eval}")
        print(f"  Pass threshold: precision@{top_k_eval} >= {PRECISION_PASS_THRESHOLD}")
        print(f"  Skip LLM: {skip_recommendation}")
        print()

    start_time = time.time()
    results = []

    for test_case in test_cases:
        result = run_single_test_case(
            test_case=test_case,
            top_k_retrieval=top_k_retrieval,
            top_k_eval=top_k_eval,
            reranker_model=reranker_model,
            skip_recommendation=skip_recommendation,
            verbose=verbose,
        )
        results.append(result)

    total_time = time.time() - start_time

    # Calculate aggregate metrics
    no_error = [r for r in results if r.error is None]
    with_error = [r for r in results if r.error is not None]
    passed = [r for r in no_error if r.passed]
    failed = [r for r in no_error if not r.passed]

    precision_scores = [r.retrieval.precision_at_3 for r in no_error if r.retrieval]
    recall_scores = [r.retrieval.recall_at_3 for r in no_error if r.retrieval]
    topic_scores = [r.retrieval.topic_match_rate for r in no_error if r.retrieval]

    keyword_scores = []
    citation_scores = []
    if not skip_recommendation:
        keyword_scores = [
            r.recommendation.keyword_match_rate
            for r in no_error
            if r.recommendation
        ]
        citation_scores = [
            r.recommendation.citation_match_rate
            for r in no_error
            if r.recommendation
        ]

    def safe_mean(scores: list[float]) -> float:
        return sum(scores) / len(scores) if scores else 0.0

    report = EvaluationReport(
        timestamp=datetime.now(),
        total_test_cases=len(test_cases),
        passed_count=len(passed),
        failed_count=len(failed),
        error_count=len(with_error),
        avg_precision_at_3=safe_mean(precision_scores),
        avg_recall_at_3=safe_mean(recall_scores),
        avg_topic_match_rate=safe_mean(topic_scores),
        avg_keyword_match_rate=safe_mean(keyword_scores),
        avg_citation_match_rate=safe_mean(citation_scores),
        total_execution_time_seconds=total_time,
        precision_threshold=PRECISION_PASS_THRESHOLD,
        test_results=results,
    )

    if verbose:
        print()
        print("=" * 50)
        print("Evaluation Complete")
        print(f"  Total time: {total_time:.1f}s")
        print(f"  Passed: {len(passed)}/{len(test_cases)} (precision@3 >= {PRECISION_PASS_THRESHOLD})")
        print(f"  Failed: {len(failed)}/{len(test_cases)}")
        if with_error:
            print(f"  Errors: {len(with_error)}/{len(test_cases)}")
        print(f"  Avg Precision@3: {report.avg_precision_at_3:.2f}")
        print(f"  Avg Recall@3: {report.avg_recall_at_3:.2f}")
        if not skip_recommendation:
            print(f"  Avg Keyword Match: {report.avg_keyword_match_rate:.2f}")

    return report
