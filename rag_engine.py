import openai
from config import OPENAI_API_KEY, LLM_MODEL
from vector_store import get_collection

client = openai.OpenAI(api_key=OPENAI_API_KEY)

def query_supply_chain_rag(question: str, top_k: int = 6):
    """Queries vector DB and passes retrieved context to GPT-4o."""
    collection = get_collection()
    
    results = collection.query(
        query_texts=[question],
        n_results=top_k
    )
    
    retrieved_docs = results["documents"][0] if results["documents"] else []
    retrieved_meta = results["metadatas"][0] if results["metadatas"] else []
    
    if not retrieved_docs:
        return "No documents indexed. Please upload and index the Review and Handbook PDFs.", {}

    context_str = "\n\n--- NEXT DOCUMENT CHUNK ---\n\n".join(retrieved_docs)
    
    system_prompt = (
        "You are an expert procurement and supply chain analyst for Meridian Components Pvt. Ltd.\n"
        "Your task is to answer user questions accurately using ONLY the provided document context.\n\n"
        "MANDATORY RULES:\n"
        "1. Answer strictly based on facts in the context. Never invent numbers, clauses, or penalties.\n"
        "2. If the context does not contain the information needed, say clearly: "
        "'I cannot answer this based on the provided documents.'\n"
        "3. CROSS-DOCUMENT RULE: When a question requires evaluating a supplier's performance against policy rules, "
        "you MUST explicitly state all three of the following:\n"
        "   a) The performance figure / metric (from the Performance Review).\n"
        "   b) The specific clause number or rule triggered (from the Policy Handbook).\n"
        "   c) The resulting action or financial consequence required.\n"
        "4. Always cite specific figures, units, and supplier names clearly.\n\n"
        f"CONTEXT:\n{context_str}"
    )
    
    response = client.chat.completions.create(
        model=LLM_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": question}
        ],
        temperature=0.0
    )
    
    answer = response.choices[0].message.content
    
    # Group citations by document type
    grouped_sources = {"review": [], "policy": [], "general": []}
    seen = set()
    for meta in retrieved_meta:
        src_label = f"{meta['file_name']} (Page {meta['page_number']})"
        if src_label not in seen:
            seen.add(src_label)
            doc_t = meta.get("doc_type", "general")
            grouped_sources[doc_t].append(src_label)
            
    return answer, grouped_sources