"""Markdown report generation for RAG evaluation results."""

import os
from datetime import datetime
from pathlib import Path

from evaluation.harness import EvaluationReport, TestCaseResult


def generate_markdown_report(
    report: EvaluationReport,
    include_full_recommendations: bool = True,
) -> str:
    """
    Generate a comprehensive Markdown report.

    Args:
        report: The evaluation report to format
        include_full_recommendations: Whether to include full recommendation text

    Returns:
        Complete Markdown string
    """
    sections = [
        _format_header(report),
        _format_summary(report),
        _format_aggregate_metrics(report),
        _format_individual_results(report.test_results, include_full_recommendations),
        _format_failure_analysis(report.test_results),
        _format_configuration(report),
    ]

    return "\n\n".join(sections)


def _format_header(report: EvaluationReport) -> str:
    """Generate the report header."""
    timestamp = report.timestamp.strftime("%Y-%m-%d %H:%M:%S")
    passed = report.passed_count
    failed = report.failed_count
    errors = report.error_count
    total = report.total_test_cases
    threshold = report.precision_threshold

    header = f"""# RAG Evaluation Report

**Generated:** {timestamp}
**Test Cases:** {total} | **Passed:** {passed} | **Failed:** {failed}"""

    if errors > 0:
        header += f" | **Errors:** {errors}"

    header += f"""
**Pass Criteria:** precision@3 >= {threshold}
**Total Execution Time:** {report.total_execution_time_seconds:.1f} seconds"""

    return header


def _format_summary(report: EvaluationReport) -> str:
    """Generate the executive summary section."""
    # Determine quality levels
    p3 = report.avg_precision_at_3
    if p3 >= 0.8:
        retrieval_quality = "EXCELLENT"
    elif p3 >= 0.6:
        retrieval_quality = "GOOD"
    elif p3 >= 0.4:
        retrieval_quality = "MODERATE"
    else:
        retrieval_quality = "NEEDS IMPROVEMENT"

    pass_rate = report.passed_count / report.total_test_cases if report.total_test_cases > 0 else 0

    summary = f"""## Executive Summary

Overall retrieval quality is **{retrieval_quality}** with {p3:.0%} average precision@3.
**{report.passed_count}/{report.total_test_cases}** test cases passed (pass rate: {pass_rate:.0%})."""

    kw_rate = report.avg_keyword_match_rate
    if kw_rate > 0:
        if kw_rate >= 0.7:
            rec_quality = "GOOD"
        elif kw_rate >= 0.5:
            rec_quality = "MODERATE"
        else:
            rec_quality = "NEEDS IMPROVEMENT"
        summary += f"""
Recommendation alignment shows **{rec_quality}** performance at {kw_rate:.0%} keyword match rate."""

    return summary


def _format_aggregate_metrics(report: EvaluationReport) -> str:
    """Generate the aggregate metrics tables."""
    retrieval_table = f"""## Aggregate Metrics

### Retrieval Performance

| Metric | Value |
|--------|-------|
| Precision@3 | {report.avg_precision_at_3:.2f} |
| Recall@3 | {report.avg_recall_at_3:.2f} |
| Topic Match Rate | {report.avg_topic_match_rate:.2f} |"""

    if report.avg_keyword_match_rate > 0 or report.avg_citation_match_rate > 0:
        retrieval_table += f"""

### Recommendation Performance

| Metric | Value |
|--------|-------|
| Keyword Match Rate | {report.avg_keyword_match_rate:.2f} |
| Citation Match Rate | {report.avg_citation_match_rate:.2f} |"""

    return retrieval_table


def _format_individual_results(
    results: list[TestCaseResult],
    include_full_recommendations: bool,
) -> str:
    """Generate detailed per-test-case results."""
    sections = ["## Individual Test Results"]

    for result in results:
        sections.append(_format_single_result(result, include_full_recommendations))

    return "\n\n".join(sections)


def _format_single_result(
    result: TestCaseResult,
    include_full_recommendations: bool,
) -> str:
    """Format a single test case result."""
    status = "PASS" if result.passed else "FAIL"
    status_emoji = "✓" if result.passed else "✗"

    section = f"### Test Case {result.test_case_id}: {result.test_case_name} [{status_emoji} {status}]\n"

    if result.error:
        section += f"\n**Error:** {result.error}\n"
        return section

    retrieval = result.retrieval
    if retrieval:
        section += f"""
**Query:** "{retrieval.query}"

#### Retrieval Results

| Rank | Eval | Chunk ID | Topic | Similarity | Expected? |
|------|------|----------|-------|------------|-----------|"""

        for chunk in retrieval.retrieved_chunks:
            eval_marker = "✓" if chunk.in_eval_window else "—"
            expected = "Yes" if chunk.is_expected else "No"
            section += f"\n| {chunk.rank} | {eval_marker} | {chunk.chunk_id} | {chunk.topic} | {chunk.similarity:.3f} | {expected} |"

        section += f"""

**Precision@3:** {retrieval.precision_at_3:.2f} | **Recall@3:** {retrieval.recall_at_3:.2f} | **Topic Match:** {retrieval.topic_match_rate:.2f}"""

        if retrieval.chunks_missing:
            # Check if any missing chunks appear outside eval window
            all_retrieved_ids = [c.chunk_id for c in retrieval.retrieved_chunks]
            outside_window = [cid for cid in retrieval.chunks_missing if cid in all_retrieved_ids]
            truly_missing = [cid for cid in retrieval.chunks_missing if cid not in all_retrieved_ids]

            if outside_window:
                section += f"\n\n**Expected but outside eval window (ranks 4-5):** {', '.join(outside_window)}"
            if truly_missing:
                section += f"\n\n**Expected but not retrieved:** {', '.join(truly_missing)}"

    recommendation = result.recommendation
    if recommendation:
        section += f"""

#### Recommendation Evaluation

**User Context:** {recommendation.user_context_summary}"""

        if include_full_recommendations:
            # Truncate if too long
            rec_text = recommendation.generated_recommendation
            if len(rec_text) > 500:
                rec_text = rec_text[:500] + "..."
            section += f"""

**Generated Recommendation:**
> {rec_text.replace(chr(10), chr(10) + '> ')}"""

        section += """

**Keyword Analysis:**

| Expected Keyword | Found? |
|-----------------|--------|"""

        for kw in recommendation.keywords_expected:
            found = "Yes" if kw in recommendation.keywords_found else "No"
            section += f"\n| {kw} | {found} |"

        section += f"""

**Keyword Match Rate:** {recommendation.keyword_match_rate:.2f} | **Citation Match Rate:** {recommendation.citation_match_rate:.2f}"""

    section += f"\n\n**Execution Time:** {result.execution_time_seconds:.1f}s"

    return section


def _format_failure_analysis(results: list[TestCaseResult]) -> str:
    """Identify patterns in failures for improvement suggestions."""
    section = "## Failure Analysis\n"

    # Collect missing chunks across all tests
    missing_chunks: dict[str, list[int]] = {}
    outside_eval_window: dict[str, list[int]] = {}
    over_retrieved: dict[str, list[int]] = {}

    for result in results:
        if result.retrieval:
            all_retrieved_ids = [c.chunk_id for c in result.retrieval.retrieved_chunks]
            eval_window_ids = [c.chunk_id for c in result.retrieval.retrieved_chunks if c.in_eval_window]

            for chunk_id in result.retrieval.chunks_missing:
                # Check if it's outside eval window vs truly missing
                if chunk_id in all_retrieved_ids:
                    if chunk_id not in outside_eval_window:
                        outside_eval_window[chunk_id] = []
                    outside_eval_window[chunk_id].append(result.test_case_id)
                else:
                    if chunk_id not in missing_chunks:
                        missing_chunks[chunk_id] = []
                    missing_chunks[chunk_id].append(result.test_case_id)

            for chunk in result.retrieval.retrieved_chunks:
                if chunk.in_eval_window and not chunk.is_expected:
                    if chunk.chunk_id not in over_retrieved:
                        over_retrieved[chunk.chunk_id] = []
                    over_retrieved[chunk.chunk_id].append(result.test_case_id)

    if not missing_chunks and not over_retrieved and not outside_eval_window:
        return section + "No significant failure patterns detected."

    if outside_eval_window:
        section += "\n### Expected Chunks Just Outside Eval Window (Ranks 4-5)\n"
        section += "\nThese chunks were retrieved but ranked outside the top-3 evaluation window:\n"
        for chunk_id, test_ids in sorted(
            outside_eval_window.items(), key=lambda x: -len(x[1])
        ):
            section += f"\n- **{chunk_id}** in test cases: {test_ids}"

    if missing_chunks:
        section += "\n\n### Frequently Missing Chunks\n"
        section += "\nThese expected chunks were not retrieved at all:\n"
        for chunk_id, test_ids in sorted(
            missing_chunks.items(), key=lambda x: -len(x[1])
        ):
            if len(test_ids) >= 1:
                section += f"\n- **{chunk_id}** missing in test cases: {test_ids}"

    if over_retrieved:
        section += "\n\n### Frequently Over-Retrieved Chunks\n"
        section += "\nThese unexpected chunks appeared in the top-3 eval window:\n"
        for chunk_id, test_ids in sorted(
            over_retrieved.items(), key=lambda x: -len(x[1])
        ):
            if len(test_ids) >= 2:
                section += f"\n- **{chunk_id}** unexpectedly in top-3 for test cases: {test_ids}"

    return section


def _format_configuration(report: EvaluationReport) -> str:
    """Format the configuration section."""
    return f"""## Configuration

- **Reranker Model:** BGE (BAAI/bge-reranker-base)
- **Top-K Retrieval:** 5 (chunks retrieved and displayed)
- **Top-K Evaluation:** 3 (chunks used for precision/recall)
- **Pass Threshold:** precision@3 >= {report.precision_threshold}
- **LLM Model:** Mistral (via Ollama)"""


def save_report(
    report_content: str,
    output_dir: str = "reports",
    filename: str | None = None,
) -> str:
    """
    Save report to file with timestamp.

    Args:
        report_content: The markdown content to save
        output_dir: Directory to save the report
        filename: Optional filename (auto-generated if not provided)

    Returns:
        Path to saved file
    """
    # Ensure output directory exists
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    # Generate filename if not provided
    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"eval_report_{timestamp}.md"

    filepath = os.path.join(output_dir, filename)

    with open(filepath, "w") as f:
        f.write(report_content)

    return filepath
