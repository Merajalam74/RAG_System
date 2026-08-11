import os
from pypdf import PdfReader

def infer_document_type(filename: str) -> str:
    """Classifies document as either 'policy' or 'review' based on filename."""
    lower_name = filename.lower()
    if "policy" in lower_name or "handbook" in lower_name:
        return "policy"
    elif "review" in lower_name or "performance" in lower_name or "q1" in lower_name:
        return "review"
    return "general"

def recursive_character_splitter(text: str, chunk_size: int = 1000, overlap: int = 150) -> list[str]:
    """
    Splits text into chunks of roughly `chunk_size` characters with `overlap`.
    Prioritizes double newlines, single newlines, and sentences.
    """
    separators = ["\n\n", "\n", ". ", " ", ""]
    
    def split_text(text, separators):
        if not text:
            return []
        if len(text) <= chunk_size:
            return [text]
        
        sep = separators[0]
        for s in separators:
            if s in text:
                sep = s
                break
        
        splits = text.split(sep)
        chunks = []
        current_chunk = ""
        
        for split in splits:
            item = split + (sep if sep != "" else "")
            if len(current_chunk) + len(item) <= chunk_size:
                current_chunk += item
            else:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                current_chunk = item
        if current_chunk:
            chunks.append(current_chunk.strip())
            
        if len(separators) > 1:
            final_chunks = []
            for c in chunks:
                if len(c) > chunk_size:
                    final_chunks.extend(split_text(c, separators[1:]))
                else:
                    final_chunks.append(c)
            return final_chunks
        return chunks

    raw_chunks = split_text(text, separators)
    
    overlapped_chunks = []
    for i, chunk in enumerate(raw_chunks):
        if i == 0:
            overlapped_chunks.append(chunk)
        else:
            overlap_text = raw_chunks[i-1][-overlap:] if len(raw_chunks[i-1]) >= overlap else raw_chunks[i-1]
            overlapped_chunks.append(overlap_text + " " + chunk)
            
    return overlapped_chunks

def extract_chunks_from_pdf(file_path: str, chunk_size: int = 1000, overlap: int = 150):
    """Reads a local PDF file by path and yields prepared chunk records with metadata."""
    file_name = os.path.basename(file_path)
    doc_type = infer_document_type(file_name)
    
    extracted_chunks = []
    
    with open(file_path, "rb") as f:
        reader = PdfReader(f)
        
        for page_idx, page in enumerate(reader.pages):
            page_text = page.extract_text() or ""
            page_number = page_idx + 1
            
            if not page_text.strip():
                continue
            
            chunks = recursive_character_splitter(page_text, chunk_size=chunk_size, overlap=overlap)
            
            for chunk_idx, chunk_content in enumerate(chunks):
                labeled_chunk = f"[{file_name} | Document Type: {doc_type.upper()} | Page {page_number}]\n{chunk_content}"
                chunk_id = f"{file_name}_p{page_number}_c{chunk_idx}"
                
                extracted_chunks.append({
                    "id": chunk_id,
                    "document": labeled_chunk,
                    "metadata": {
                        "file_name": file_name,
                        "page_number": page_number,
                        "doc_type": doc_type
                    }
                })
            
    return extracted_chunks