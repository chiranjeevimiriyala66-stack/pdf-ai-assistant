import streamlit as st
import os

import chromadb
from dotenv import load_dotenv
from google import genai
from sentence_transformers import SentenceTransformer

# 1. Load API key
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    try:
        api_key = st.secrets["GEMINI_API_KEY"]
    except (KeyError, FileNotFoundError):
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

    # Rewrite question
    rewritten_question = rewrite_query(
        question,
        chat_history
    )

    # Generate question embedding
    question_embedding = model.encode(rewritten_question)

    # Retrieve relevant chunks from uploaded PDF
    total_chunks = collection.count()

    if total_chunks == 0:
        return "No text chunks are available in this PDF."

    results = collection.query(
        query_embeddings=[question_embedding.tolist()],
        n_results=min(5, total_chunks)
    )

    retrieved_chunks = results["documents"][0]
    distances = results["distances"][0]

    print("\n===== RETRIEVAL EVALUATION =====")

    for i, chunk in enumerate(retrieved_chunks):

        print(f"\nChunk {i+1}:")
        print(chunk)

        print("Distance:", distances[i])

    print("\n===== END EVALUATION =====")

    # Check retrieval result
    if not retrieved_chunks:
        return "Relevant information was not found in this PDF."

    # Prepare PDF context
    context = "\n\n".join(retrieved_chunks)

    # Prepare conversation history
    history = ""

    for message in chat_history:
        history += f"{message['role']}: {message['content']}\n"

    # Final prompt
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

    # Generate answer using Gemini
    response = client_gemini.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return response.text
