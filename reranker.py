
from sentence_transformers import CrossEncoder


# 1. Load reranking model
reranker = CrossEncoder(
    "cross-encoder/ms-marco-MiniLM-L-6-v2"
)


# 2. Rerank retrieved chunks
def rerank_chunks(question, chunks, top_k=5):

    # Create question-chunk pairs
    pairs = [
        [question, chunk]
        for chunk in chunks
    ]

    # Predict relevance scores
    scores = reranker.predict(pairs)

    # Combine chunks with their scores
    results = [
        {
            "chunk": chunk,
            "score": float(score)
        }
        for chunk, score in zip(chunks, scores)
    ]

    # Sort by relevance score (highest first)
    results.sort(
        key=lambda x: x["score"],
        reverse=True
    )

    return results[:top_k]
