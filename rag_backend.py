
import streamlit as st
import os
import chromadb

from dotenv import load_dotenv
from google import genai
from sentence_transformers import SentenceTransformer

from hybrid_search import (
    create_bm25_index,
    bm25_search,
    reciprocal_rank_fusion
)

from reranker import rerank_chunks


# 1. Load API key
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    try:
        api_key = st.secrets["GEMINI_API_KEY"]
    except Exception:
        api_key = None

if not api_key:
    raise ValueError("GEMINI_API_KEY not found")

client_gemini = genai.Client(api_key=api_key)


# 2. Load embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")


# 3. Connect to ChromaDB
client = chromadb.PersistentClient(path="chroma_db")


# 4. Query Rewriting
def rewrite_query(question, chat_history):

    history = ""

    for message in chat_history:
        history += f"{message['role']}: {message['content']}\n"

    prompt = f"""
    You are a query rewriting assistant.

    Convert the user's latest question into a standalone
    question using the conversation history.

    Rules:
    - Do not answer the question.
    - If it is a follow-up, use previous context.
    - If unrelated, preserve its original meaning.
    - Return only the rewritten question.

    Conversation History:
    {history}

    Current Question:
    {question}
    """

    response = client_gemini.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return response.text.strip()


# 5. Main RAG function
def get_answer(question, chat_history, collection):

    # STEP 1: Rewrite question
    rewritten_question = rewrite_query(
        question,
        chat_history
    )

    print("\nRewritten Question:", rewritten_question)


    # STEP 2: Check available chunks
    total_chunks = collection.count()

    if total_chunks == 0:
        return "No text chunks are available in this PDF."


    # STEP 3: Get all chunks from ChromaDB
    all_data = collection.get(
        include=["documents"]
    )

    all_chunks = all_data["documents"]


    # STEP 4: VECTOR SEARCH
    question_embedding = model.encode(rewritten_question)

    vector_results = collection.query(
        query_embeddings=[question_embedding.tolist()],
        n_results=min(10, total_chunks)
    )

    vector_chunks = vector_results["documents"][0]


    # STEP 5: BM25 KEYWORD SEARCH
    bm25 = create_bm25_index(all_chunks)

    keyword_results = bm25_search(
        rewritten_question,
        bm25,
        all_chunks,
        top_k=10
    )


    # STEP 6: COMBINE USING RRF
    hybrid_results = reciprocal_rank_fusion(
        vector_chunks,
        keyword_results,
        top_k=10
    )


    # STEP 7: RERANK USING CROSS-ENCODER
    candidate_chunks = [
        result["chunk"]
        for result in hybrid_results
    ]

    reranked_results = rerank_chunks(
        rewritten_question,
        candidate_chunks,
        top_k=5
    )

    retrieved_chunks = [
        result["chunk"]
        for result in reranked_results
    ]


    # STEP 8: DISPLAY RERANKING EVALUATION
    print("\n===== RERANKING EVALUATION =====")

    for i, result in enumerate(reranked_results):

        print(f"\nRank {i+1}:")
        print(result["chunk"])
        print("Reranker Score:", result["score"])

    print("\n===== END EVALUATION =====")


    # STEP 9: CHECK RETRIEVAL RESULTS
    if not retrieved_chunks:
        return "Relevant information was not found in this PDF."


    # STEP 10: PREPARE PDF CONTEXT
    context = "\n\n".join(retrieved_chunks)


    # STEP 11: PREPARE CONVERSATION HISTORY
    history = ""

    for message in chat_history:
        history += f"{message['role']}: {message['content']}\n"


    # STEP 12: FINAL PROMPT
    prompt = f"""
    You are a helpful PDF question-answering assistant.

    Answer the user's question using only the information
    available in the provided PDF context.

    Rules:
    - Do not use outside knowledge.
    - Do not invent information.
    - If the answer is not present in the PDF context,
      clearly say that the information is not available
      in the uploaded PDF.
    - Use conversation history only to understand follow-up
      questions, not as a source of factual information.

    Previous Conversation:
    {history}

    PDF Context:
    {context}

    Original User Question:
    {question}
    """


    # STEP 13: GENERATE ANSWER USING GEMINI
    response = client_gemini.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return response.text
