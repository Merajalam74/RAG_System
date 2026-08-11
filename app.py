import os
import streamlit as st
import vector_store as vs
from config import DATA_DIRECTORY
from rag_engine import query_supply_chain_rag

st.set_page_config(page_title="Meridian Supply Chain RAG", page_icon="🏭", layout="wide")

st.title("🏭 Meridian Supply Chain & Procurement RAG System")
st.caption("Synthesize facts across the Procurement Policy Handbook & Quarterly Supply Chain Performance Review")

# Sidebar - Configuration and Ingestion
with st.sidebar:
    st.header("1. Document Ingestion")
    
    # Display detected PDF files from the local data folder
    st.markdown("**Detected Files in `./data`:**")
    if os.path.exists(DATA_DIRECTORY):
        local_pdfs = [f for f in os.listdir(DATA_DIRECTORY) if f.lower().endswith(".pdf")]
        if local_pdfs:
            for pdf_name in local_pdfs:
                st.markdown(f"- 📄 `{pdf_name}`")
        else:
            st.warning("No `.pdf` files found in `./data/` directory.")
    else:
        st.error("Directory `./data/` does not exist.")
    
    col1, col2 = st.columns(2)
    chunk_size = col1.number_input("Chunk Size", value=1000, step=100)
    overlap = col2.number_input("Overlap", value=150, step=20)
    top_k_setting = st.slider("Top-K Chunks Retrieved", min_value=4, max_value=10, value=6)
    
    if st.button("Index Built-in Documents", type="primary"):
        with st.spinner("Scanning `./data/` and generating embeddings..."):
            num_files, num_chunks, file_list = vs.index_local_directory(
                directory_path=DATA_DIRECTORY,
                chunk_size=chunk_size,
                overlap=overlap
            )
            if num_files > 0:
                st.success(f"Indexed {num_files} files ({num_chunks} total chunks)!")
            else:
                st.error("No PDFs could be indexed. Check that `.pdf` files exist in `./data/`.")
            
    st.divider()
    st.header("Database Status")
    db_count = vs.get_chunk_count()
    st.metric("Total Chunks in Collection", value=db_count)
    if st.button("Clear Vector Database"):
        vs.clear_vector_store()
        st.rerun()

# Conversation State
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

st.header("2. Ask Procurement & Supplier Questions")

user_query = st.chat_input("e.g., Kaveri Metals recorded 1,150 defects per million. Which clause does that trigger, and what does it cost?")

if user_query:
    if vs.get_chunk_count() == 0:
        st.error("The vector database is empty. Please click 'Index Built-in Documents' in the sidebar first.")
    else:
        with st.spinner("Retrieving from Review & Handbook and generating response..."):
            answer, sources = query_supply_chain_rag(user_query, top_k=top_k_setting)
            st.session_state.chat_history.append({
                "question": user_query,
                "answer": answer,
                "sources": sources
            })

# Render Conversation History
for item in reversed(st.session_state.chat_history):
    with st.chat_message("user"):
        st.write(item["question"])
    with st.chat_message("assistant"):
        st.write(item["answer"])
        
        st.markdown("---")
        st.markdown("### 📚 Source Documents Consulted")
        col_rev, col_pol = st.columns(2)
        
        with col_rev:
            st.markdown("**Quarterly Performance Review:**")
            if item["sources"].get("review"):
                for src in item["sources"]["review"]:
                    st.markdown(f"- `{src}`")
            else:
                st.caption("No chunks retrieved from Review")
                
        with col_pol:
            st.markdown("**Procurement Policy Handbook:**")
            if item["sources"].get("policy"):
                for src in item["sources"]["policy"]:
                    st.markdown(f"- `{src}`")
            else:
                st.caption("No chunks retrieved from Handbook")
    st.divider()