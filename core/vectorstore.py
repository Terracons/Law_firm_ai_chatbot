import os
import copy
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEndpointEmbeddings

# --- Split PDF text into chunks with unique metadata ---
def split_text(docs, chunk_size=1000, overlap=200):
    """
    Splits text into chunks and preserves unique metadata per chunk.
    """
    chunks = []
    for doc in docs:
        text = doc["text"]
        meta = doc.get("metadata", {"source": "unknown", "page": "?"})
        start = 0
        while start < len(text):
            end = min(start + chunk_size, len(text))
            chunk_text = text[start:end]

            # copy metadata for each chunk to avoid overwriting
            chunk_meta = copy.deepcopy(meta)

            chunks.append({
                "page_content": chunk_text,
                "metadata": chunk_meta
            })
            start += chunk_size - overlap
    return chunks

# --- Build or update FAISS vectorstore ---
def build_or_load_faiss(chunks, persist_dir="data/faiss_index"):
    """
    Build a new FAISS index or load an existing one, 
    and update it with new chunks if available.
    """
    os.makedirs(persist_dir, exist_ok=True)

    # Extract texts and metadata
    texts = [chunk["page_content"] for chunk in chunks]
    metadatas = [chunk["metadata"] for chunk in chunks]

    # Create embeddings (HuggingFace or any other)
    embeddings = HuggingFaceEndpointEmbeddings(
        model="sentence-transformers/all-MiniLM-L6-v2",
        huggingfacehub_api_token=os.getenv("HUGGINGFACEHUB_API_TOKEN"),
    )

    if os.listdir(persist_dir):
        # Load existing FAISS index
        vectorstore = FAISS.load_local(
            persist_dir,
            embeddings,
            allow_dangerous_deserialization=True
        )
        # Add new chunks to it
        vectorstore.add_texts(texts=texts, metadatas=metadatas)
    else:
        # Build new FAISS index from texts + metadata
        vectorstore = FAISS.from_texts(
            texts=texts,
            embedding=embeddings,
            metadatas=metadatas
        )

    # Save back to disk so future uploads accumulate
    vectorstore.save_local(persist_dir)

    return vectorstore
