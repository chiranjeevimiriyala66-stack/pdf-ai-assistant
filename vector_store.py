import chromadb
from sentence_transformers import SentenceTransformer
import uuid

# STEP 1: Load embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")

# STEP 2: Connect to ChromaDB
client = chromadb.PersistentClient(path="chroma_db")


# STEP 3: Store uploaded PDF chunks
def store_chunks(chunks):

    # Generate embeddings
    embeddings = model.encode(chunks)

    # Create a unique collection for this PDF
    document_id = str(uuid.uuid4()).replace("-", "")[:16]

    collection = client.create_collection(
        name=f"pdf_{document_id}"
    )

    # Generate unique chunk IDs
    ids = [
        f"chunk_{document_id}_{i}"
        for i in range(len(chunks))
    ]

    # Store chunks and embeddings
    collection.add(
        ids=ids,
        embeddings=embeddings.tolist(),
        documents=chunks,
        metadatas=[
            {
                "chunk_number": i,
                "document_id": document_id
            }
            for i in range(len(chunks))
        ]
    )

    return document_id, collection