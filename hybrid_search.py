
from rank_bm25 import BM25Okapi


# 1. Create BM25 index
def create_bm25_index(chunks):

    tokenized_chunks = [
        chunk.lower().split()
        for chunk in chunks
    ]

    return BM25Okapi(tokenized_chunks)


# 2. Search using BM25
def bm25_search(query, bm25, chunks, top_k=5):

    tokenized_query = query.lower().split()

    scores = bm25.get_scores(tokenized_query)

    top_indexes = sorted(
        range(len(scores)),
        key=lambda i: scores[i],
        reverse=True
    )[:top_k]

    return [
        {
            "chunk": chunks[i],
            "score": float(scores[i]),
            "index": i
        }
        for i in top_indexes
    ]


# 3. Reciprocal Rank Fusion
def reciprocal_rank_fusion(
    vector_results,
    keyword_results,
    top_k=5,
    k=60
):

    fused_scores = {}

    # Process vector search results
    for rank, chunk in enumerate(vector_results, start=1):

        if chunk not in fused_scores:
            fused_scores[chunk] = 0

        fused_scores[chunk] += 1 / (k + rank)

    # Process BM25 results
    for rank, result in enumerate(keyword_results, start=1):

        chunk = result["chunk"]

        if chunk not in fused_scores:
            fused_scores[chunk] = 0

        fused_scores[chunk] += 1 / (k + rank)

    # Sort by combined score
    ranked_chunks = sorted(
        fused_scores.items(),
        key=lambda item: item[1],
        reverse=True
    )

    return [
        {
            "chunk": chunk,
            "score": score
        }
        for chunk, score in ranked_chunks[:top_k]
    ]
