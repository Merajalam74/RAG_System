import os
import io
from typing import List, Tuple
from pypdf import PdfReader
import chromadb
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

# Point to the persistent volume mount path for Fly.io
CHROMA_PATH = "/data/chroma_db"
COLLECTION_NAME = "financial_reports"

def get_chroma_collection():
    """Initializes and returns the persistent ChromaDB collection."""
    os.makedirs(CHROMA_PATH, exist_ok=True)
    client = chromadb.PersistentClient(path=CHROMA_PATH)
    return client.get_or_create_collection(name=COLLECTION_NAME)

def clear_database():
    """Safely deletes the existing collection to reset the database."""
    client = chromadb.PersistentClient(path=CHROMA_PATH)
    try:
        client.delete_collection(name=COLLECTION_NAME)
    except ValueError:
        pass # Collection already deleted or doesn't exist

def extract_pages_from_pdf(file_bytes: bytes, filename: str) -> List[Tuple[str, int, str]]:
    """Extracts text and page numbers from a PDF file."""
    reader = PdfReader(io.BytesIO(file_bytes))
    pages_data = []
    for page_idx, page in enumerate(reader.pages):
        text = page.extract_text() or ""
        if text.strip():
            pages_data.append((filename, page_idx + 1, text))
    return pages_data

def recursive_character_splitter(text: str, chunk_size: int = 1000, chunk_overlap: int = 150) -> List[str]:
    """Splits text into chunks respecting paragraphs and sentences."""
    if len(text) <= chunk_size:
        return [text]
    
    separators = ["\n\n", "\n", ". ", " ", ""]
    chunks = []
    
    def _split(txt: str, seps: List[str]):
        if len(txt) <= chunk_size or not seps:
            chunks.append(txt)
            return
        sep = seps[0]
        splits = txt.split(sep)
        current = ""
        for s in splits:
            piece = s if not current else current + sep + s
            if len(piece) <= chunk_size:
                current = piece
            else:
                if current:
                    chunks.append(current)
                    # apply overlap
                    overlap_start = max(0, len(current) - chunk_overlap)
                    current = current[overlap_start:] + sep + s
                else:
                    _split(s, seps[1:])
        if current:
            chunks.append(current)

    _split(text, separators)
    return [c.strip() for c in chunks if c.strip()]

def get_embeddings(texts: List[str], client: OpenAI) -> List[List[float]]:
    """Generates embeddings using OpenAI text-embedding-3-small."""
    response = client.embeddings.create(
        model="text-embedding-3-small",
        input=texts
    )
    return [item.embedding for item in response.data]

def process_and_index_pdfs(files: List[Tuple[str, bytes]]) -> Tuple[int, int]:
    """Processes uploaded PDF files, generates chunks, and persists them into Chroma."""
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    collection = get_chroma_collection()
    
    total_chunks = 0
    all_chunks = []
    all_metadatas = []
    all_ids = []
    
    for filename, content in files:
        pages = extract_pages_from_pdf(content, filename)
        for fname, page_num, text in pages:
            chunks = recursive_character_splitter(text, chunk_size=1000, chunk_overlap=150)
            for chunk_idx, chunk in enumerate(chunks):
                chunk_id = f"{fname}_p{page_num}_c{chunk_idx}"
                all_chunks.append(chunk)
                all_metadatas.append({"file": fname, "page": page_num})
                all_ids.append(chunk_id)

    if all_chunks:
        # Batch embedding generation (batches of 100)
        batch_size = 100
        for i in range(0, len(all_chunks), batch_size):
            batch_texts = all_chunks[i:i + batch_size]
            batch_ids = all_ids[i:i + batch_size]
            batch_meta = all_metadatas[i:i + batch_size]
            
            embeddings = get_embeddings(batch_texts, client)
            collection.upsert(
                ids=batch_ids,
                embeddings=embeddings,
                documents=batch_texts,
                metadatas=batch_meta
            )
        total_chunks = len(all_chunks)

    return len(files), total_chunks