import os
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEndpointEmbeddings

def build_or_load_faiss(chunks, persist_dir="data/faiss_index"):
    os.makedirs(persist_dir, exist_ok=True)

    texts = [getattr(chunk, "page_content", str(chunk)) for chunk in chunks]

    metadatas = []
    for chunk in chunks:
        if hasattr(chunk, "metadata") and isinstance(chunk.metadata, dict):
            metadatas.append(chunk.metadata)
        else:
            metadatas.append({"source": "unknown"})

    # Use Hugging Face Inference API
    embeddings = HuggingFaceEndpointEmbeddings(
        model="sentence-transformers/all-MiniLM-L6-v2",
        huggingfacehub_api_token=os.getenv("HUGGINGFACEHUB_API_TOKEN"),
    )

    index_files = os.listdir(persist_dir) if os.path.exists(persist_dir) else []

    if index_files:
        vectorstore = FAISS.load_local(
            persist_dir,
            embeddings,
            allow_dangerous_deserialization=True
        )
    else:
        vectorstore = FAISS.from_texts(texts, embeddings, metadatas=metadatas)
        vectorstore.save_local(persist_dir)

    return vectorstore
