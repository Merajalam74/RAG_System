import os
from typing import List
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from dotenv import load_dotenv

from ingest import process_and_index_pdfs, get_chroma_collection, COLLECTION_NAME
from rag import query_rag_system

load_dotenv()

# Top-level 'app' exported for Vercel
app = FastAPI(title="Finance RAG API", version="1.0.0")

class AskRequest(BaseModel):
    question: str
    top_k: int = 4

@app.get("/stats")
def get_stats():
    """Returns database stats and model configurations."""
    collection = get_chroma_collection()
    return {
        "collection_name": COLLECTION_NAME,
        "total_chunks": collection.count(),
        "embedding_model": "text-embedding-3-small",
        "llm_model": "gpt-4o"
    }

@app.post("/ingest")
async def ingest_endpoint(files: List[UploadFile] = File(...)):
    """Receives PDF files and indexes them into ChromaDB."""
    if not files:
        raise HTTPException(status_code=400, detail="No files uploaded.")
    
    file_tuples = []
    for file in files:
        if not file.filename.lower().endswith(".pdf"):
            raise HTTPException(status_code=400, detail=f"File '{file.filename}' is not a PDF.")
        content = await file.read()
        file_tuples.append((file.filename, content))
        
    num_files, num_chunks = process_and_index_pdfs(file_tuples)
    return {"files": num_files, "chunks": num_chunks}

@app.post("/ask")
def ask_endpoint(payload: AskRequest):
    """Answers financial questions with citations."""
    if not payload.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")
    
    result = query_rag_system(question=payload.question, top_k=payload.top_k)
    return result

@app.get("/", response_class=HTMLResponse)
def index_page():
    """Serves a clean, interactive UI for testing and demo video recording."""
    return """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Financial Report RAG Assistant</title>
        <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/water.css@2/out/water.css">
        <style>
            body { max-width: 850px; margin: auto; padding: 20px; }
            .card { background: #1e293b; padding: 18px; border-radius: 8px; margin-bottom: 20px; color: #fff; }
            .source-tag { background: #334155; padding: 4px 8px; border-radius: 4px; font-size: 0.85em; margin: 4px; display: inline-block; }
            .loader { display: none; color: #38bdf8; font-weight: bold; }
        </style>
    </head>
    <body>
        <h1>📊 Financial Report RAG Assistant</h1>
        <p>Analyze quarterly performance and financial statements using GPT-4o and ChromaDB.</p>
        
        <div class="card">
            <h3>1. Document Ingestion</h3>
            <input type="file" id="fileInput" multiple accept=".pdf" />
            <button onclick="uploadFiles()">Upload & Index PDFs</button>
            <span id="uploadStatus" class="loader">Processing PDFs...</span>
            <div id="statsInfo" style="margin-top: 10px; font-size: 0.9em; opacity: 0.8;"></div>
        </div>

        <div class="card">
            <h3>2. Ask a Financial Question</h3>
            <textarea id="questionInput" rows="3" placeholder="e.g. Compare net profit across all quarters. Which was highest?"></textarea>
            <div style="display: flex; gap: 10px; align-items: center;">
                <label>Top-K Chunks: <input type="number" id="topK" value="4" min="1" max="10" style="width: 60px;"></label>
                <button onclick="askQuestion()">Ask Question</button>
            </div>
            <span id="askStatus" class="loader">Retrieving context & generating answer...</span>
        </div>

        <div id="answerSection" class="card" style="display:none;">
            <h3>Answer</h3>
            <div id="answerText" style="white-space: pre-wrap; line-height: 1.6;"></div>
            <hr style="margin: 15px 0;">
            <h4>📚 Source References</h4>
            <div id="sourcesList"></div>
        </div>

        <script>
            async function updateStats() {
                try {
                    const res = await fetch('/stats');
                    const data = await res.json();
                    document.getElementById('statsInfo').innerText = 
                        `Status: ${data.total_chunks} chunks stored | Embeddings: ${data.embedding_model} | LLM: ${data.llm_model}`;
                } catch(e){}
            }

            async function uploadFiles() {
                const files = document.getElementById('fileInput').files;
                if (!files.length) return alert('Please select at least one PDF file.');
                
                const formData = new FormData();
                for (let f of files) formData.append('files', f);
                
                document.getElementById('uploadStatus').style.display = 'inline';
                try {
                    const res = await fetch('/ingest', { method: 'POST', body: formData });
                    const data = await res.json();
                    alert(`Success: ${data.files} files processed, ${data.chunks} chunks stored!`);
                    updateStats();
                } catch(e) {
                    alert('Upload failed: ' + e.message);
                } finally {
                    document.getElementById('uploadStatus').style.display = 'none';
                }
            }

            async function askQuestion() {
                const question = document.getElementById('questionInput').value.trim();
                const top_k = parseInt(document.getElementById('topK').value) || 4;
                if (!question) return alert('Please enter a question.');

                document.getElementById('askStatus').style.display = 'inline';
                document.getElementById('answerSection').style.display = 'none';

                try {
                    const res = await fetch('/ask', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ question, top_k })
                    });
                    const data = await res.json();
                    document.getElementById('answerText').innerText = data.answer;
                    
                    const sourcesDiv = document.getElementById('sourcesList');
                    sourcesDiv.innerHTML = '';
                    if (data.sources && data.sources.length) {
                        data.sources.forEach(s => {
                            const tag = document.createElement('span');
                            tag.className = 'source-tag';
                            tag.innerText = `📄 ${s.file} (Page ${s.page})`;
                            sourcesDiv.appendChild(tag);
                        });
                    } else {
                        sourcesDiv.innerHTML = '<em>No sources cited</em>';
                    }
                    document.getElementById('answerSection').style.display = 'block';
                } catch(e) {
                    alert('Failed to get answer: ' + e.message);
                } finally {
                    document.getElementById('askStatus').style.display = 'none';
                }
            }

            updateStats();
        </script>
    </body>
    </html>
    """