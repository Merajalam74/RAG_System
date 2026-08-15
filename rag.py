import os
from typing import Dict, Any, List
from openai import OpenAI
from dotenv import load_dotenv
from ingest import get_chroma_collection, get_embeddings

load_dotenv()

SYSTEM_PROMPT = """You are a financial analyst research assistant.
Answer only from the context provided below. If the context does not contain the answer, reply that the information is not available in the uploaded documents.
Do not speculate or extrapolate figures. Keep your answers clear, fact-based, and precise."""

def query_rag_system(question: str, top_k: int = 4) -> Dict[str, Any]:
    """Retrieves context from ChromaDB and generates an answer using GPT-4o."""
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    collection = get_chroma_collection()

    if collection.count() == 0:
        return {
            "answer": "No documents have been indexed yet. Please upload and ingest quarterly PDFs first.",
            "sources": []
        }

    # Generate embedding for the user question
    question_embedding = get_embeddings([question], client)[0]

    # Query Chroma
    results = collection.query(
        query_embeddings=[question_embedding],
        n_results=min(top_k, collection.count())
    )

    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]

    sources: List[Dict[str, Any]] = []
    context_blocks: List[str] = []

    for doc, meta in zip(documents, metadatas):
        file_name = meta.get("file", "Unknown")
        page_num = meta.get("page", 0)
        sources.append({"file": file_name, "page": page_num})
        context_blocks.append(f"[Source: {file_name}, Page: {page_num}]\n{doc}")

    full_context = "\n\n---\n\n".join(context_blocks)
    user_prompt = f"Context:\n{full_context}\n\nQuestion: {question}"

    # Answering with GPT-4o (temperature 0.0 - 0.2)
    response = client.chat.completions.create(
        model="gpt-4o",
        temperature=0.1,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt}
        ]
    )

    answer = response.choices[0].message.content

    return {
        "answer": answer,
        "sources": sources
    }