from pypdf import PdfReader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.docstore.document import Document

def extract_text_from_pdfs(uploaded_files):
    """Extract text from multiple uploaded PDF files using pypdf"""
    docs = []
    for uploaded_file in uploaded_files:
        print(f"[DEBUG] Reading PDF: {uploaded_file.name}")
        pdf_reader = PdfReader(uploaded_file)
        text = ""
        for i, page in enumerate(pdf_reader.pages):
            extracted = page.extract_text() or ""
            print(f"[DEBUG] Extracted chars from page {i}: {len(extracted)}")
            text += extracted
        docs.append(Document(page_content=text, metadata={"source": uploaded_file.name}))
    print("[DEBUG] Total documents extracted:", len(docs))
    return docs

def split_text(docs, chunk_size=1000, chunk_overlap=200):
    """Split long documents into smaller chunks"""
    print("[DEBUG] Splitting documents into chunks...")
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap
    )
    chunks = text_splitter.split_documents(docs)
    print("[DEBUG] Number of chunks created:", len(chunks))
    if len(chunks) > 0:
        print("[DEBUG] Example chunk:", chunks[0])
    return chunks
