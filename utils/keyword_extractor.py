from collections import Counter
import re


CATEGORY_COLORS = {
    "Method": "#00C2FF",
    "Dataset": "#7B2FFF",
    "Metric": "#00FFAA",
    "Concept": "#FF6B35",
    "Tool": "#FFD700",
    "Domain": "#FF69B4",
    "Other": "#AAAAAA",
}

IMPORTANCE_SIZES = {
    "high": 20,
    "medium": 15,
}


def get_keyword_stats(keywords: list) -> dict:
    """Get statistics about extracted keywords."""
    categories = Counter(k.get("category", "Other") for k in keywords)
    high_importance = [k for k in keywords if k.get("importance") == "high"]

    return {
        "total": len(keywords),
        "categories": dict(categories),
        "high_importance": len(high_importance),
        "top_keywords": [k["term"] for k in high_importance[:8]],
    }


def format_keywords_for_display(keywords: list) -> list:
    """Format keywords with display metadata."""
    formatted = []
    for kw in keywords:
        formatted.append({
            "term": kw.get("term", ""),
            "category": kw.get("category", "Other"),
            "importance": kw.get("importance", "medium"),
            "color": CATEGORY_COLORS.get(kw.get("category", "Other"), "#AAAAAA"),
            "size": IMPORTANCE_SIZES.get(kw.get("importance", "medium"), 15),
        })
    return formatted
