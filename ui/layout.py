import os
import streamlit as st

def load_css():
    css_path = os.path.join("styles", "styles.css")
    if os.path.exists(css_path):
        with open(css_path, "r", encoding="utf-8") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

def render_logo():
    logo_path = os.path.join("assets", "logo.svg")
    if os.path.exists(logo_path):
        with open(logo_path, "r", encoding="utf-8") as f:
            st.sidebar.markdown(f"{f.read()}", unsafe_allow_html=True)
    st.sidebar.markdown("<h2 class='brand'>AI Legal Assistant</h2>", unsafe_allow_html=True)
    st.sidebar.caption("Upload case files, contracts, or regulations and query them with citations.")

def sidebar_controls():
    st.sidebar.markdown("### Document upload")
    uploaded = st.sidebar.file_uploader("Upload PDFs", type=["pdf"], accept_multiple_files=True)
    chunk_size = st.sidebar.slider("Chunk size", 500, 2000, 1000, 100)
    overlap = st.sidebar.slider("Chunk overlap", 100, 500, 200, 50)
    temperature = st.sidebar.slider("Model temperature", 0.0, 1.0, 0.2, 0.05)
    k_docs = st.sidebar.slider("Citations per answer", 1, 8, 3, 1)
    process_clicked = st.sidebar.button("Process documents")
    return uploaded, chunk_size, overlap, temperature, k_docs, process_clicked
