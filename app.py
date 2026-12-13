
# import streamlit as st
# import hashlib

# from pdf_reader import extract_text_from_pdf
# from chunking import create_chunks
# from vector_store import store_chunks
# from rag_backend import get_answer
# from ui_styles import apply_custom_theme


# # 1. Page configuration
# st.set_page_config(
#     page_title="PDF AI Assistant",
#     page_icon="📚",
#     layout="wide"
# )

# # 2. Apply dark theme
# apply_custom_theme()


# # 3. Initialize session state
# if "messages" not in st.session_state:
#     st.session_state.messages = []

# if "active_pdf_id" not in st.session_state:
#     st.session_state.active_pdf_id = None

# if "active_collection" not in st.session_state:
#     st.session_state.active_collection = None

# if "uploaded_pdf_hash" not in st.session_state:
#     st.session_state.uploaded_pdf_hash = None

# if "uploaded_filename" not in st.session_state:
#     st.session_state.uploaded_filename = None

# if "total_chunks" not in st.session_state:
#     st.session_state.total_chunks = 0


# # 4. Sidebar
# st.sidebar.title("📚 PDF Assistant")
# st.sidebar.caption("Your AI document companion")

# st.sidebar.divider()

# st.sidebar.subheader("📂 Upload Document")

# uploaded_file = st.sidebar.file_uploader(
#     "Choose a PDF file",
#     type=["pdf"]
# )


# # 5. Process uploaded PDF
# if uploaded_file is not None:

#     pdf_bytes = uploaded_file.getvalue()
#     pdf_hash = hashlib.sha256(pdf_bytes).hexdigest()

#     if pdf_hash != st.session_state.uploaded_pdf_hash:

#         try:
#             with st.spinner("Processing your PDF..."):

#                 text = extract_text_from_pdf(uploaded_file)

#                 if not text or not text.strip():
#                     st.error("No readable text found in this PDF.")
#                     st.stop()

#                 chunks = create_chunks(text)

#                 if not chunks:
#                     st.error("Could not create chunks from this PDF.")
#                     st.stop()

#                 document_id, collection = store_chunks(chunks)

#                 st.session_state.active_pdf_id = document_id
#                 st.session_state.active_collection = collection
#                 st.session_state.uploaded_pdf_hash = pdf_hash
#                 st.session_state.uploaded_filename = uploaded_file.name
#                 st.session_state.total_chunks = len(chunks)
#                 st.session_state.messages = []

#             st.sidebar.success("PDF processed successfully!")

#         except Exception as e:
#             st.sidebar.error(f"PDF processing failed: {e}")
#             st.stop()


# # 6. Display document information
# if st.session_state.active_collection is not None:

#     st.sidebar.divider()
#     st.sidebar.subheader("📄 Current Document")

#     st.sidebar.write(
#         f"**File:** {st.session_state.uploaded_filename}"
#     )

#     st.sidebar.write(
#         f"**Total chunks:** {st.session_state.total_chunks}"
#     )

#     st.sidebar.success("Document ready")


# # 7. Clear chat button
# st.sidebar.divider()

# if st.sidebar.button("🗑️ Clear Chat", use_container_width=True):
#     st.session_state.messages = []
#     st.rerun()


# # 8. Main page
# st.title("💬 Chat with Your Documents")

# st.markdown(
#     "Ask questions about your PDF and get AI-powered answers "
#     "based on its content."
# )

# st.divider()


# # 9. Welcome section
# if st.session_state.active_collection is None:

#     st.markdown("### 👋 Welcome to PDF AI Assistant")

#     st.write(
#         "Upload a PDF from the sidebar to start asking questions."
#     )

#     st.info(
#         "📌 Upload your document first. "
#         "I'll process it and prepare it for question answering."
#     )

# else:

#     st.markdown("### Your document is ready!")

#     st.caption(
#         f"Currently chatting with: "
#         f"{st.session_state.uploaded_filename}"
#     )


# # 10. Display previous chat messages
# for message in st.session_state.messages:

#     with st.chat_message(message["role"]):
#         st.markdown(message["content"])


# # 11. Chat input
# question = st.chat_input(
#     "Ask something about your PDF...",
#     disabled=st.session_state.active_collection is None
# )


# # 12. Generate answer
# if question:

#     st.session_state.messages.append({
#         "role": "user",
#         "content": question
#     })

#     with st.chat_message("user"):
#         st.markdown(question)

#     with st.chat_message("assistant"):

#         with st.spinner("🔍 Searching your document..."):

#             try:

#                 answer = get_answer(
#                     question,
#                     st.session_state.messages[:-1],
#                     st.session_state.active_collection
#                 )

#                 st.markdown(answer)

#                 st.session_state.messages.append({
#                     "role": "assistant",
#                     "content": answer
#                 })

#             except Exception as e:

#                 st.error(f"Something went wrong: {e}")

import streamlit as st
import hashlib

from pdf_reader import extract_text_from_pdf
from chunking import create_chunks
from vector_store import store_chunks
from rag_backend import get_answer, client_gemini
from ui_styles import apply_custom_theme


# 1. Page configuration
st.set_page_config(
    page_title="PDF AI Assistant",
    page_icon="📚",
    layout="wide"
)


# 2. Apply dark theme
apply_custom_theme()


# 3. Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []

if "active_pdf_id" not in st.session_state:
    st.session_state.active_pdf_id = None

if "active_collection" not in st.session_state:
    st.session_state.active_collection = None

if "uploaded_pdf_hash" not in st.session_state:
    st.session_state.uploaded_pdf_hash = None

if "uploaded_filename" not in st.session_state:
    st.session_state.uploaded_filename = None

if "total_chunks" not in st.session_state:
    st.session_state.total_chunks = 0


# 4. Sidebar
st.sidebar.title("📚 PDF Assistant")
st.sidebar.caption("Your AI document companion")

st.sidebar.divider()

st.sidebar.subheader("📂 Upload Document")

uploaded_file = st.sidebar.file_uploader(
    "Choose a PDF file",
    type=["pdf"]
)


# 5. Process uploaded PDF
if uploaded_file is not None:

    pdf_bytes = uploaded_file.getvalue()

    pdf_hash = hashlib.sha256(
        pdf_bytes
    ).hexdigest()

    if pdf_hash != st.session_state.uploaded_pdf_hash:

        try:

            with st.spinner(
                "Reading PDF pages (including handwriting)..."
            ):

                # Extract digital and handwritten text
                text = extract_text_from_pdf(
                    uploaded_file,
                    client_gemini
                )

                if not text or not text.strip():

                    st.error(
                        "No readable text found in this PDF."
                    )

                    st.stop()


                # Create chunks
                chunks = create_chunks(text)

                if not chunks:

                    st.error(
                        "Could not create chunks from this PDF."
                    )

                    st.stop()


                # Store chunks in ChromaDB
                document_id, collection = store_chunks(
                    chunks
                )


                # Update session state
                st.session_state.active_pdf_id = document_id

                st.session_state.active_collection = collection

                st.session_state.uploaded_pdf_hash = pdf_hash

                st.session_state.uploaded_filename = uploaded_file.name

                st.session_state.total_chunks = len(chunks)

                st.session_state.messages = []


            st.sidebar.success(
                "PDF processed successfully!"
            )


        except Exception as e:

            st.sidebar.error(
                f"PDF processing failed: {e}"
            )

            st.stop()


# 6. Display document information
if st.session_state.active_collection is not None:

    st.sidebar.divider()

    st.sidebar.subheader("📄 Current Document")

    st.sidebar.write(
        f"**File:** {st.session_state.uploaded_filename}"
    )

    st.sidebar.write(
        f"**Total chunks:** {st.session_state.total_chunks}"
    )

    st.sidebar.success("Document ready")


# 7. Clear chat button
st.sidebar.divider()

if st.sidebar.button(
    "🗑️ Clear Chat",
    use_container_width=True
):

    st.session_state.messages = []

    st.rerun()


# 8. Main page
st.title("💬 Chat with Your Documents")

st.markdown(
    "Ask questions about your PDF and get AI-powered answers "
    "based on its content."
)

st.divider()


# 9. Welcome section
if st.session_state.active_collection is None:

    st.markdown(
        "### 👋 Welcome to PDF AI Assistant"
    )

    st.write(
        "Upload a PDF from the sidebar to start asking questions."
    )

    st.info(
        "📌 Upload your document first. "
        "I'll process it and prepare it for question answering."
    )

else:

    st.markdown(
        "### Your document is ready!"
    )

    st.caption(
        f"Currently chatting with: "
        f"{st.session_state.uploaded_filename}"
    )


# 10. Display previous chat messages
for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])


# 11. Chat input
question = st.chat_input(
    "Ask something about your PDF...",
    disabled=st.session_state.active_collection is None
)


# 12. Generate answer
if question:

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):

        st.markdown(question)


    with st.chat_message("assistant"):

        with st.spinner(
            "🔍 Searching your document..."
        ):

            try:

                answer = get_answer(
                    question,
                    st.session_state.messages[:-1],
                    st.session_state.active_collection
                )

                st.markdown(answer)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })


            except Exception as e:

                st.error(
                    f"Something went wrong: {e}"
                )
