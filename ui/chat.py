import os
import streamlit as st

# --- existing bubble renderer stays the same ---
def render_chat_bubble(content, role="user"):
    tpl_path = os.path.join(
        "templates",
        "chat_bubble_user.html" if role == "user" else "chat_bubble_bot.html"
    )
    if os.path.exists(tpl_path):
        with open(tpl_path, "r", encoding="utf-8") as f:
            html = f.read().replace("{{MSG}}", content)
        st.markdown(html, unsafe_allow_html=True)
    else:
        prefix = "Lawyer:" if role == "user" else "Assistant:"
        st.write(f"**{prefix}** {content}")

# --- robust role + content detection (works across LangChain versions) ---
def _role_of(msg):
    t = getattr(msg, "type", None) or getattr(msg, "_type", None)
    if t in ("human", "user"): return "user"
    if t in ("ai", "assistant"): return "assistant"
    if t == "system": return "system"
    if t == "tool": return "assistant"
    # fallback by class name
    name = msg.__class__.__name__.lower()
    if "human" in name: return "user"
    if "ai" in name or "assistant" in name: return "assistant"
    if "system" in name: return "system"
    if "tool" in name: return "assistant"
    return "assistant"

def _text_of(msg):
    c = getattr(msg, "content", msg)
    # Some models return a list of content blocks
    if isinstance(c, list):
        parts = []
        for p in c:
            if isinstance(p, dict) and p.get("type") == "text":
                parts.append(p.get("text", ""))
        return "\n".join(parts) if parts else str(c)
    return str(c)

def render_chat_history(chat_history):
    if not chat_history:
        return
    for msg in chat_history:
        role = _role_of(msg)
        if role not in ("user", "assistant"):
            continue
        render_chat_bubble(_text_of(msg), role=role)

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
    lines = []
    for msg in history:
        role = _role_of(msg)
        if role not in ("user", "assistant"):
            continue
        who = "Lawyer" if role == "user" else "Assistant"
        lines.append(f"{who}: {_text_of(msg)}")
    payload = "\n\n".join(lines)
    st.download_button(
        "Download transcript",
        data=payload,
        file_name="legal_chat_transcript.txt",
        mime="text/plain",
    )
