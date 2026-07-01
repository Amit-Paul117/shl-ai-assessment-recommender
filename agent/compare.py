import re

from retriever.faiss_index import search_exact
from llm.groq_client import generate_comparison_reply


COMPARE_PATTERN = re.compile(
    r"\bvs\b|\bversus\b|\bcompare\b|&",
    re.IGNORECASE,
)


def compare_assessments(user_query):
    """
    Compare two SHL assessments using catalog-grounded data.
    Returns the standard chat response dictionary.
    """

    query = user_query.strip()

    parts = [
        p.strip()
        for p in COMPARE_PATTERN.split(query)
        if p.strip()
    ]

    if len(parts) < 2:
        return {
            "reply": (
                "Please specify the two SHL assessments "
                "you'd like me to compare."
            ),
            "recommendations": [],
            "end_of_conversation": True,
        }

    first = search_exact(parts[0])
    second = search_exact(parts[1])

    if first is None or second is None:
        return {
            "reply": (
                "I couldn't find one or both of those "
                "assessments in the SHL catalog."
            ),
            "recommendations": [],
            "end_of_conversation": True,
        }

    reply = generate_comparison_reply(first, second)

    return {
        "reply": reply,
        "recommendations": [first, second],
        "end_of_conversation": True,
    }