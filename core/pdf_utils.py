from pypdf import PdfReader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.docstore.document import Document
from pypdf import PdfReader

def extract_text_from_pdfs(uploaded_files):
    docs = []
    for f in uploaded_files:
        reader = PdfReader(f)
        for i, page in enumerate(reader.pages, start=1):
            text = page.extract_text()
            if text:
                # store source filename and page number in metadata
                docs.append({
                    "text": text,
                    "metadata": {"source": f.name, "page": i}
                })
    return docs

def split_text(docs, chunk_size=1000, overlap=200):
    chunks = []
    for doc in docs:
        text = doc["text"]
        meta = doc.get("metadata", {"source": "unknown", "page": "?"})
        start = 0
        while start < len(text):
            end = min(start + chunk_size, len(text))
            chunk_text = text[start:end]
            chunks.append({
                "page_content": chunk_text,
                "metadata": meta
            })
            start += chunk_size - overlap
    return chunks
