import pickle
import faiss
import numpy as np

print("Loading embeddings...")

with open("embeddings/embeddings.pkl", "rb") as f:
    data = pickle.load(f)

embeddings = np.array(data["embeddings"]).astype("float32")

print("Creating FAISS Cosine Similarity Index...")

# Since embeddings are normalized, Inner Product = Cosine Similarity
index = faiss.IndexFlatIP(embeddings.shape[1])

index.add(embeddings)

faiss.write_index(index, "retriever/shl.index")

print("=" * 50)
print(f"✅ Indexed {index.ntotal} assessments")
print("Using Cosine Similarity (IndexFlatIP)")
print("Saved to retriever/shl.index")
print("=" * 50)