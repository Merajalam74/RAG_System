import os
import chromadb
from chromadb.utils import embedding_functions
from config import OPENAI_API_KEY, PERSIST_DIRECTORY, COLLECTION_NAME, EMBEDDING_MODEL, DATA_DIRECTORY
from pdf_processor import extract_chunks_from_pdf

# Initialize persistent ChromaDB client
chroma_client = chromadb.PersistentClient(path=PERSIST_DIRECTORY)

# Initialize OpenAI embedding function
openai_ef = embedding_functions.OpenAIEmbeddingFunction(
    api_key=OPENAI_API_KEY,
    model_name=EMBEDDING_MODEL
)

def get_collection():
    """Gets or creates the unified ChromaDB collection."""
    return chroma_client.get_or_create_collection(
        name=COLLECTION_NAME,
        embedding_function=openai_ef
    )

def index_local_directory(directory_path=DATA_DIRECTORY, chunk_size=1000, overlap=150):
    """Scans a local directory for PDF files and indexes them into ChromaDB."""
    collection = get_collection()
    
    if not os.path.exists(directory_path):
        return 0, 0, [f"Error: Directory '{directory_path}' not found."]
        
    pdf_files = [
        os.path.join(directory_path, f) 
        for f in os.listdir(directory_path) 
        if f.lower().endswith(".pdf")
    ]
    
    if not pdf_files:
        return 0, 0, []
        
    all_documents = []
    all_metadatas = []
    all_ids = []
    
    for file_path in pdf_files:
        chunks = extract_chunks_from_pdf(file_path, chunk_size, overlap)
        for chunk_item in chunks:
            all_documents.append(chunk_item["document"])
            all_metadatas.append(chunk_item["metadata"])
            all_ids.append(chunk_item["id"])
            
    if all_documents:
        collection.upsert(
            documents=all_documents,
            metadatas=all_metadatas,
            ids=all_ids
        )
        
    file_names = [os.path.basename(p) for p in pdf_files]
    return len(pdf_files), len(all_documents), file_names

def clear_vector_store():
    """Deletes and re-initializes the collection."""
    chroma_client.delete_collection(COLLECTION_NAME)
    return get_collection()

def get_chunk_count() -> int:
    """Returns total chunk count in the collection."""
    collection = get_collection()
    return collection.count()