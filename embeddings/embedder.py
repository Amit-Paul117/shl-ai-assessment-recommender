import json
import os
import pickle

from sentence_transformers import SentenceTransformer

print("Loading embedding model...")
model = SentenceTransformer("all-MiniLM-L6-v2")

print("Loading SHL catalog...")

with open("data/catalog.json", "r", encoding="utf-8") as f:
    catalog = json.load(f)

texts = []

for assessment in catalog:

    text = f"""
Name: {assessment.get('name', '')}

Description:
{assessment.get('description', '')}

Job Levels:
{', '.join(assessment.get('job_levels', []))}

Languages:
{', '.join(assessment.get('languages', []))}

Duration:
{assessment.get('duration', '')}
"""

    texts.append(text)

print(f"Generating embeddings for {len(texts)} assessments...")

embeddings = model.encode(
    texts,
    show_progress_bar=True,
    convert_to_numpy=True,
    normalize_embeddings=True
)

os.makedirs("embeddings", exist_ok=True)

with open("embeddings/embeddings.pkl", "wb") as f:
    pickle.dump(
        {
            "catalog": catalog,
            "embeddings": embeddings
        },
        f
    )

print("===================================")
print("✅ Embeddings generated successfully!")
print(f"Total Assessments : {len(catalog)}")
print(f"Embedding Shape   : {embeddings.shape}")
print("Saved to embeddings/embeddings.pkl")
print("===================================")