"""Metric calculation functions for RAG evaluation."""

import statistics


def precision_at_k(
    retrieved_ids: list[str],
    expected_ids: list[str],
    k: int = 3,
) -> float:
    """
    Calculate precision@k: proportion of top-k retrieved that are relevant.

    Formula: |retrieved@k ∩ expected| / k

    Args:
        retrieved_ids: List of retrieved chunk IDs in rank order
        expected_ids: List of expected/relevant chunk IDs
        k: Number of top results to consider

    Returns:
        Float between 0.0 and 1.0
    """
    if k <= 0:
        return 0.0

    top_k = retrieved_ids[:k]
    relevant_in_top_k = set(top_k) & set(expected_ids)
    return len(relevant_in_top_k) / k


def recall_at_k(
    retrieved_ids: list[str],
    expected_ids: list[str],
    k: int = 3,
) -> float:
    """
    Calculate recall@k: proportion of relevant docs found in top-k.

    Formula: |retrieved@k ∩ expected| / |expected|

    Args:
        retrieved_ids: List of retrieved chunk IDs in rank order
        expected_ids: List of expected/relevant chunk IDs
        k: Number of top results to consider

    Returns:
        Float between 0.0 and 1.0
    """
    if not expected_ids:
        return 0.0

    top_k = retrieved_ids[:k]
    relevant_in_top_k = set(top_k) & set(expected_ids)
    return len(relevant_in_top_k) / len(expected_ids)


def topic_match_rate(
    retrieved_topics: list[str],
    expected_topics: list[str],
) -> float:
    """
    Calculate topic coverage: how many expected topics appear in retrieved.

    Uses case-insensitive matching.

    Args:
        retrieved_topics: List of topics from retrieved chunks
        expected_topics: List of expected topic names

    Returns:
        Float between 0.0 and 1.0
    """
    if not expected_topics:
        return 0.0

    retrieved_lower = {t.lower().strip() for t in retrieved_topics}
    matches = sum(
        1 for t in expected_topics if t.lower().strip() in retrieved_lower
    )
    return matches / len(expected_topics)


def keyword_match_rate(
    text: str,
    keywords: list[str],
    case_sensitive: bool = False,
) -> tuple[float, list[str], list[str]]:
    """
    Calculate what proportion of expected keywords appear in text.

    Args:
        text: The text to search within
        keywords: List of keywords to find
        case_sensitive: Whether to match case-sensitively

    Returns:
        Tuple of (match_rate, keywords_found, keywords_missing)
    """
    if not keywords:
        return 0.0, [], []

    search_text = text if case_sensitive else text.lower()
    keywords_found = []
    keywords_missing = []

    for keyword in keywords:
        search_keyword = keyword if case_sensitive else keyword.lower()
        if search_keyword in search_text:
            keywords_found.append(keyword)
        else:
            keywords_missing.append(keyword)

    match_rate = len(keywords_found) / len(keywords)
    return match_rate, keywords_found, keywords_missing


def mean_reciprocal_rank(
    retrieved_ids: list[str],
    expected_ids: list[str],
) -> float:
    """
    Calculate MRR: 1/rank of first relevant result.

    Args:
        retrieved_ids: List of retrieved chunk IDs in rank order
        expected_ids: List of expected/relevant chunk IDs

    Returns:
        Float between 0.0 and 1.0 (0 if no relevant found)
    """
    expected_set = set(expected_ids)
    for rank, chunk_id in enumerate(retrieved_ids, start=1):
        if chunk_id in expected_set:
            return 1.0 / rank
    return 0.0


def calculate_aggregate_metrics(
    precision_scores: list[float],
    recall_scores: list[float],
    topic_match_scores: list[float],
    keyword_match_scores: list[float],
    citation_match_scores: list[float],
) -> dict[str, dict[str, float]]:
    """
    Calculate aggregate metrics across all test results.

    Args:
        precision_scores: List of precision@k values
        recall_scores: List of recall@k values
        topic_match_scores: List of topic match rates
        keyword_match_scores: List of keyword match rates
        citation_match_scores: List of citation match rates

    Returns:
        Dict with mean, stdev, min, max for each metric
    """

    def compute_stats(scores: list[float], name: str) -> dict[str, float]:
        if not scores:
            return {
                f"{name}_mean": 0.0,
                f"{name}_stdev": 0.0,
                f"{name}_min": 0.0,
                f"{name}_max": 0.0,
            }
        mean_val = statistics.mean(scores)
        stdev_val = statistics.stdev(scores) if len(scores) > 1 else 0.0
        return {
            f"{name}_mean": mean_val,
            f"{name}_stdev": stdev_val,
            f"{name}_min": min(scores),
            f"{name}_max": max(scores),
        }

    result = {}
    result.update(compute_stats(precision_scores, "precision"))
    result.update(compute_stats(recall_scores, "recall"))
    result.update(compute_stats(topic_match_scores, "topic_match"))
    result.update(compute_stats(keyword_match_scores, "keyword_match"))
    result.update(compute_stats(citation_match_scores, "citation_match"))

    return result
