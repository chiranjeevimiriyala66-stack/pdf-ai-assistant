def create_chunks(text, chunk_size=100, overlap=20):

    # Convert text into words
    words = text.split()

    # Store chunks
    chunks = []

    start = 0

    while start < len(words):

        end = start + chunk_size

        chunk = words[start:end]

        chunks.append(" ".join(chunk))

        start += chunk_size - overlap

    return chunks