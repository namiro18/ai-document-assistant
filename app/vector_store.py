import faiss
import numpy as np

from app.embedding import (
    generate_embeddings,
    generate_query_embedding
)

def create_vector_store(chunks):
    """
    Generate embeddings and store them in FAISS
    """
    texts = [chunk["text"]for chunk in chunks]
    embeddings = generate_embeddings(texts)
    dimension = embeddings.shape[1]
    index = faiss.IndexFlatIP(dimension)
    embeddings = np.asarray(
        embeddings,
        dtype=np.float32
    )
    index.add(embeddings)
    return index

def search_similar_chunks(query, index, chunks, top_k=3):
    """
    Search for the most similar document chunks.
    """
    query_embedding = generate_query_embedding(query)
    query_embedding = np.asarray(
        query_embedding,
        dtype=np.float32
    )
    scores, indices = index.search(
        query_embedding,
        top_k
    )
    results = []
    for score, idx in zip(scores[0], indices[0]):
        if idx == -1:
            continue
        results.append({
            "score": float(score),
            "chunk_id": chunks[idx]["chunk_id"],
            "page":chunks[idx]["page"],
            "text": chunks[idx]["text"]
        })
    return results
    