import json
import re

from rank_bm25 import BM25Okapi

print("Loading catalog for BM25...")

with open("data/catalog.json", "r", encoding="utf-8") as f:
    catalog = json.load(f)


def preprocess(text):
    """
    Basic tokenizer for BM25.
    """

    text = text.lower()

    words = re.findall(r"\w+", text)

    return words


print("Building BM25 corpus...")

documents = []

for assessment in catalog:

    text = f"""
    {assessment.get('name', '')}
    {assessment.get('description', '')}
    {' '.join(assessment.get('job_levels', []))}
    {' '.join(assessment.get('languages', []))}
    {' '.join(assessment.get('keys', []))}
    """

    documents.append(preprocess(text))

bm25 = BM25Okapi(documents)

print(f"BM25 indexed {len(documents)} assessments.")


def search(query, top_k=10):

    tokens = preprocess(query)

    scores = bm25.get_scores(tokens)

    ranked = sorted(
        enumerate(scores),
        key=lambda x: x[1],
        reverse=True
    )

    results = []

    for idx, score in ranked[:top_k]:

        assessment = catalog[idx]

        results.append({

            "score": float(score),

            "name": assessment.get("name"),

            "url": assessment.get("link"),

            "description": assessment.get("description"),

            "duration": assessment.get("duration"),

            "job_levels": assessment.get("job_levels", []),

            "languages": assessment.get("languages", [])

        })

    return results


if __name__ == "__main__":

    while True:

        query = input("\nBM25 Search: ")

        results = search(query)

        print("\nTop Results\n")

        for i, item in enumerate(results, start=1):

            print("=" * 70)

            print(f"{i}. {item['name']}")

            print(f"Score : {item['score']:.3f}")

            print(item["url"])