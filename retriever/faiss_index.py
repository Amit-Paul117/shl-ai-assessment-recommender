import json
import pickle
import re

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

print("Loading embedding model...")
model = SentenceTransformer("all-MiniLM-L6-v2")

print("Loading catalog...")
with open("data/catalog.json", "r", encoding="utf-8") as f:
    catalog = json.load(f)

print("Loading embeddings...")
with open("embeddings/embeddings.pkl", "rb") as f:
    data = pickle.load(f)

embeddings = np.array(data["embeddings"]).astype("float32")

print("Loading FAISS index...")
index = faiss.read_index("retriever/shl.index")


# Generic words that should not affect ranking
STOPWORDS = {
    "developer",
    "developers",
    "engineer",
    "engineers",
    "assessment",
    "assessments",
    "recommend",
    "recommended",
    "recommendation",
    "hire",
    "hiring",
    "role",
    "roles",
    "candidate",
    "candidates",
    "job",
    "jobs",
    "need",
    "looking",
    "for",
    "with",
    "and",
    "or",
    "a",
    "an",
    "the"
}


def clean_query(query):
    words = re.findall(r"\w+", query.lower())

    return [
        word
        for word in words
        if word not in STOPWORDS
    ]


# ==========================================================
# NEW FUNCTION
# Exact name search for comparison
# ==========================================================

def _get_test_type(assessment):
    return assessment.get("test_type") or ", ".join(assessment.get("keys", []))


def search_exact(query):
    """
    Finds an assessment whose name closely matches the query.
    Used by compare.py.
    """

    query = query.lower().strip()

    # Exact / substring match first
    for assessment in catalog:

        name = assessment.get("name", "").lower()

        if query == name or query in name:

            return {
                "name": assessment.get("name"),
                "url": assessment.get("link"),
                "description": assessment.get("description"),
                "duration": assessment.get("duration"),
                "test_type": _get_test_type(assessment),
                "job_levels": assessment.get("job_levels", []),
                "languages": assessment.get("languages", [])
            }

    # Fallback to semantic search
    results = search(query, top_k=1)

    if results:
        return results[0]

    return None


# ==========================================================
# Semantic Search
# ==========================================================

def search(query, top_k=5):

    query_embedding = model.encode(
        [query],
        convert_to_numpy=True,
        normalize_embeddings=True
    ).astype("float32")

    similarities, indices = index.search(query_embedding, 20)

    query_words = clean_query(query)

    ranked_results = []

    for similarity, idx in zip(similarities[0], indices[0]):

        assessment = catalog[idx]

        name = (assessment.get("name") or "").lower()
        description = (assessment.get("description") or "").lower()

        keyword_bonus = 0

        for word in query_words:

            if word in name:
                keyword_bonus += 1.0

            elif word in description:
                keyword_bonus += 0.4

        final_score = float(similarity) + (keyword_bonus * 0.02)

        ranked_results.append(
            (
                final_score,
                {
                    "name": assessment.get("name"),
                    "url": assessment.get("link"),
                    "description": assessment.get("description"),
                    "duration": assessment.get("duration"),
                    "test_type": _get_test_type(assessment),
                    "job_levels": assessment.get("job_levels", []),
                    "languages": assessment.get("languages", [])
                }
            )
        )

    ranked_results.sort(
        key=lambda x: x[0],
        reverse=True
    )

    return [
        assessment
        for _, assessment in ranked_results[:top_k]
    ]


if __name__ == "__main__":

    query = input("Search: ")

    results = search(query)

    print("\nTop Matching Assessments\n")

    for i, assessment in enumerate(results, start=1):

        print("=" * 70)
        print(f"{i}. {assessment['name']}")
        print(f"URL        : {assessment['url']}")
        print(f"Duration   : {assessment['duration']}")
        print(f"Test Type  : {assessment['test_type']}")
        print(f"Languages  : {', '.join(assessment['languages'])}")
        print(f"Job Levels : {', '.join(assessment['job_levels'])}")

        description = assessment["description"] or "N/A"

        print(f"Description: {description}")