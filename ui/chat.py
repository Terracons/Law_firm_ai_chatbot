import os
import streamlit as st

def render_chat_bubble(content, role="user"):
    tpl_path = os.path.join("templates", "chat_bubble_user.html" if role == "user" else "chat_bubble_bot.html")
    if os.path.exists(tpl_path):
        with open(tpl_path, "r", encoding="utf-8") as f:
            html = f.read().replace("{{MSG}}", content)
        st.markdown(html, unsafe_allow_html=True)
    else:
        prefix = "Lawyer:" if role == "user" else "Assistant:"
        st.write(f"**{prefix}** {content}")

def render_chat_history(chat_history):
    if not chat_history:
        return
    for i, msg in enumerate(chat_history):
        role = "user" if i % 2 == 0 else "assistant"
        render_chat_bubble(msg.content, role=role)

def render_sources(source_documents):
    if not source_documents:
        return
    st.markdown("<div class='divider'></div>", unsafe_allow_html=True)
    st.subheader("Referenced documents")
    for doc in source_documents:
        src = doc.metadata.get("source", "Unknown")
        page = doc.metadata.get("page", "?")
        st.markdown(f"- **File:** {src}  |  Page {page}")

def download_transcript_button(history):
    if not history:
        return
    txt = []
    for i, msg in enumerate(history):
        label = "Lawyer" if i % 2 == 0 else "Assistant"
        txt.append(f"{label}: {msg.content}")
    payload = "\n\n".join(txt)
    st.download_button(
        "Download transcript",
        data=payload,
        file_name="legal_chat_transcript.txt",
        mime="text/plain"
    )
