"""Extract keywords from expected_recommendation_direction for evaluation."""

import re

# Domain keyword sets for reference
CYCLE_PHASE_KEYWORDS = [
    "follicular",
    "luteal",
    "ovulatory",
    "menstrual",
    "mid-luteal",
    "late luteal",
    "early follicular",
    "pre-ovulatory",
    "early luteal",
    "mid-follicular",
]

ACTION_KEYWORDS = [
    "recommend",
    "avoid",
    "reduce",
    "increase",
    "schedule",
    "rest",
    "recovery",
    "hydration",
    "deload",
    "warn",
    "encourage",
    "prioritize",
    "modify",
    "substitute",
]

METRIC_KEYWORDS = [
    "HRV",
    "baseline",
    "below baseline",
    "above baseline",
    "inflammatory",
    "inflammation",
    "temperature",
    "core temperature",
    "estrogen",
    "progesterone",
    "ACL",
    "laxity",
    "iron",
    "fatigue",
]


def extract_keywords_from_direction(
    expected_direction: str,
) -> tuple[list[str], list[str]]:
    """
    Extract testable keywords and citation hints from expected_recommendation_direction.

    Strategy:
    1. Parse "Should cite:" sections for citation keywords
    2. Parse "Should recommend:" / "Should warn:" sections for action keywords
    3. Extract domain-specific terms (cycle phases, HRV terms)
    4. Handle negation patterns ("against", "not", "avoid")

    Args:
        expected_direction: The expected_recommendation_direction text

    Returns:
        Tuple of (action_keywords, citation_keywords)
    """
    action_keywords = []
    citation_keywords = []

    text_lower = expected_direction.lower()

    # Extract action-related keywords
    # Look for patterns like "Should recommend against X" or "Should encourage X"
    action_patterns = [
        r"should recommend (\w+(?:\s+\w+)?)",
        r"should warn about ([^.]+)",
        r"should encourage ([^.]+)",
        r"should suggest ([^.]+)",
        r"should flag ([^.]+)",
        r"should note ([^.]+)",
        r"should acknowledge ([^.]+)",
    ]

    for pattern in action_patterns:
        matches = re.findall(pattern, text_lower)
        for match in matches:
            # Clean and add the matched phrase
            cleaned = match.strip().rstrip(".")
            if cleaned and len(cleaned) > 2:
                action_keywords.append(cleaned)

    # Check for negation keywords
    if "against" in text_lower:
        action_keywords.append("against")
    if "avoid" in text_lower or "avoiding" in text_lower:
        action_keywords.append("avoid")
    if "reduce" in text_lower or "reducing" in text_lower:
        action_keywords.append("reduce")

    # Extract citation-related keywords from "Should cite:" sections
    cite_pattern = r"should cite[:\s]+([^.]+)"
    cite_matches = re.findall(cite_pattern, text_lower)
    for match in cite_matches:
        # Split by comma and clean each phrase
        phrases = match.split(",")
        for phrase in phrases:
            cleaned = phrase.strip().rstrip(".")
            if cleaned and len(cleaned) > 2:
                citation_keywords.append(cleaned)

    # Extract domain keywords that appear in the text
    for keyword in CYCLE_PHASE_KEYWORDS:
        if keyword.lower() in text_lower:
            citation_keywords.append(keyword)

    for keyword in METRIC_KEYWORDS:
        if keyword.lower() in text_lower:
            citation_keywords.append(keyword)

    # Deduplicate while preserving order
    action_keywords = list(dict.fromkeys(action_keywords))
    citation_keywords = list(dict.fromkeys(citation_keywords))

    return action_keywords, citation_keywords


def extract_domain_keywords(text: str) -> list[str]:
    """
    Extract domain-specific keywords from any text.

    Args:
        text: Text to extract keywords from

    Returns:
        List of found domain keywords
    """
    found_keywords = []
    text_lower = text.lower()

    all_keywords = CYCLE_PHASE_KEYWORDS + ACTION_KEYWORDS + METRIC_KEYWORDS

    for keyword in all_keywords:
        if keyword.lower() in text_lower:
            found_keywords.append(keyword)

    return list(dict.fromkeys(found_keywords))


def extract_all_keywords(expected_direction: str) -> list[str]:
    """
    Extract all keywords (both action and citation) as a flat list.

    This is a convenience function for simple keyword matching.

    Args:
        expected_direction: The expected_recommendation_direction text

    Returns:
        Combined list of all extracted keywords
    """
    action_kw, citation_kw = extract_keywords_from_direction(expected_direction)
    # Combine and deduplicate
    all_keywords = action_kw + citation_kw
    return list(dict.fromkeys(all_keywords))
