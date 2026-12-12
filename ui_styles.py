
import streamlit as st


def apply_custom_theme():

    css = """
    <style>

    /* Main background */
    .stApp {
        background-color: #0F172A;
        color: #F8FAFC;
    }

    /* Main content */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1200px;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #1E293B;
        border-right: 1px solid #334155;
    }

    /* Headings */
    h1, h2, h3 {
        color: #F8FAFC !important;
    }

    /* Paragraphs and labels */
    p, label, span {
        color: #CBD5E1;
    }

    /* Buttons */
    .stButton button {
        background-color: #2563EB;
        color: white;
        border: none;
        border-radius: 8px;
    }

    .stButton button:hover {
        background-color: #1D4ED8;
        color: white;
    }

    /* Input fields */
    .stTextInput input,
    .stTextArea textarea {
        background-color: #1E293B;
        color: white;
        border: 1px solid #475569;
        border-radius: 8px;
    }

    /* File uploader */
    [data-testid="stFileUploader"] {
        background-color: #1E293B;
        border: 1px dashed #475569;
        border-radius: 12px;
        padding: 10px;
    }

    /* Chat messages */
    [data-testid="stChatMessage"] {
        background-color: #1E293B;
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 12px;
    }

    /* Dividers */
    hr {
        border-color: #334155;
    }

    </style>
    """

    st.markdown(css, unsafe_allow_html=True)
