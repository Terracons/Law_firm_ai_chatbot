import streamlit as st
from dotenv import load_dotenv

# UI + core imports
from ui.layout import load_css, render_logo, sidebar_controls
from ui.chat import render_chat_history, render_sources, download_transcript_button
from core.pdf_utils import extract_text_from_pdfs, split_text
from core.vectorstore import build_or_load_faiss
from core.conversation import make_conversation_chain

APP_TITLE = "AI Legal Document Assistant"
INDEX_DIR = "data/faiss_index"


def main():
    load_dotenv()
    st.set_page_config(page_title=APP_TITLE, page_icon="⚖️", layout="wide")
    load_css()

    # Sidebar UI
    render_logo()
    uploaded, chunk_size, overlap, temperature, k_docs, process_clicked = sidebar_controls()

    # Initialize session state
    if "conversation" not in st.session_state:
        st.session_state.conversation = None
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = None

    # Handle document processing
    if process_clicked:
        if not uploaded:
            st.sidebar.warning("Please upload at least one PDF.")
        else:
            with st.spinner("Processing case files..."):
                docs = extract_text_from_pdfs(uploaded)
                if not docs:
                    st.error("No text could be extracted from the PDFs.")
                    return
                chunks = split_text(docs, chunk_size, overlap)
                
                vectorstore = build_or_load_faiss(chunks, persist_dir=INDEX_DIR)
                st.session_state.conversation = make_conversation_chain(vectorstore, temperature, k_docs)
                st.success("Documents processed successfully.")

    # Main title + instructions
    st.markdown("<h1 class='page-title'>⚖️ AI Legal Document Assistant</h1>", unsafe_allow_html=True)
    st.write("Ask precise legal questions about your uploaded PDFs. Answers include citations to source documents.")

    # Show uploaded file names
    if uploaded:
        st.markdown("#### Uploaded files")
        for f in uploaded:
            st.markdown(f"- {f.name}")

    # Q&A loop
    q = st.text_input("Type your legal question")
    if q and st.session_state.conversation:
        response = st.session_state.conversation({"question": q})
        st.session_state.chat_history = response["chat_history"]

        # Render chat + sources + transcript
        render_chat_history(st.session_state.chat_history)
        render_sources(response.get("source_documents", []))
        download_transcript_button(st.session_state.chat_history)
    elif q and not st.session_state.conversation:
        st.info("Please upload and process documents first.")


if __name__ == "__main__":
    main()
