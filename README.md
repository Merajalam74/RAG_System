# 🏭 Meridian Supply Chain RAG Assistant

**Developer:** Md Meraj Alam, National Institute of Technology Nagaland

## 📋 Project Overview
This project implements a complete Retrieval Augmented Generation (RAG) system tailored for the procurement and supply chain team at Meridian Components Pvt. Ltd.

Large Language Models (LLMs) are powerful but lack awareness of internal, proprietary company data. If a buyer asks a generic AI about late delivery penalties, the AI will invent a plausible but factually incorrect answer. This RAG system solves that problem by ingesting Meridian's specific Q1 FY2025-26 Performance Review and the internal Procurement Policy Handbook v4.2.

By converting these documents into searchable vector embeddings, the system allows buyers to ask plain-English questions and receive highly accurate, context-aware answers that cross-reference both raw performance numbers and governing policy rules.

## ⚙️ Technical Architecture
*   **Language Model:** GPT-4o (Temperature: 0.0 for factual consistency)
*   **Embedding Model:** OpenAI `text-embedding-3-small`
*   **Vector Database:** ChromaDB (Persisted locally to `./chroma_db`)
*   **Frontend:** Streamlit
*   **Core Libraries:** PyPDF, LangChain (custom implementation), OpenAI

### Chunking Strategy
*   **Chunk Size:** 1000 characters
*   **Chunk Overlap:** 150 characters

**Reasoning:** Supply chain documents contain dense, structured tables such as the Q1 supplier scorecard and logistics transit charts. A chunk size of 1000 characters ensures that complete scorecard rows, footnotes, and governing policy clauses remain together within a single chunk, preserving the necessary context for accurate retrieval.

## ⚡ How It Works
The application follows a standard RAG pipeline:

1.  **Ingestion & Processing:** PDF documents placed in the `/data` directory are processed by `pdf_processor.py`. It extracts text, splits it into chunks based on the configured size and overlap, and attaches metadata (file name, page number, document type).
2.  **Indexing:** The `vector_store.py` module takes the processed chunks and uses the OpenAI embedding model to create vector representations. These embeddings, along with their text and metadata, are stored in a persistent ChromaDB collection.
3.  **Retrieval:** When a user submits a query through the Streamlit UI, `rag_engine.py` converts the query into a vector and uses it to find the most semantically similar chunks from the ChromaDB collection.
4.  **Augmentation & Generation:** The retrieved chunks are compiled into a context block and prepended to a detailed system prompt. This prompt instructs the LLM (`gpt-4o`) to act as an expert analyst and answer the user's question *only* using the provided context.
5.  **Response:** The LLM generates a fact-based answer. The Streamlit app (`app.py`) displays the final answer and lists the source documents that were consulted to generate it.

## 📁 Project Structure

*   **`api/`**: Contains the API routing and web framework logic.
*   **`assets/`**: UI components, static files, or images.
*   **`data/`**: Source documents and raw data used for ingestion.
*   **`ingest.py`**: Script to process data from the `data/` directory, generate embeddings, and store them in ChromaDB.
*   **`rag.py`**: Contains the core Retrieval-Augmented Generation logic (LLM integration and vector search).
*   **`fly.toml` & `Dockerfile`**: Configuration files for containerizing the app and deploying it to Fly.io.
*   **`.github/workflows/`**: CI/CD pipelines for automated testing and deployment.

## 🚀 Getting Started

### Prerequisites
*   Python 3.9+
*   Docker (optional, for containerized local testing)
*   Fly.io CLI (for deployment)

## 🚀 Setup & Run Instructions

To run this application locally, follow these steps:

1.  **Clone the Repository**
    ```bash
    git clone https://github.com/Merajalam74/Meridian_RAG-System.git
    cd Meridian_RAG-System
    ```

2.  **Create and Activate a Virtual Environment**
    *   **macOS / Linux:**
        ```bash
        python3 -m venv venv
        source venv/bin/activate
        ```
    *   **Windows:**
        ```bash
        python -m venv venv
        venv\Scripts\activate
        ```

3.  **Install Dependencies**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Set Up API Key**
    Create a file named `.env` in the root of the project directory and add your OpenAI API key:
    ```
    # .env
    OPENAI_API_KEY="your_actual_key_here"
    ```
    The application will automatically load this key.

5.  **Run the Streamlit Application**
    ```bash
    streamlit run app.py
    ```
    Open your browser and navigate to the local URL provided by Streamlit (usually `http://localhost:8501`).

6.  **Index Documents**
    Once the app is running, use the sidebar to click the **"Index Built-in Documents"** button to process the PDFs in the `/data` folder and populate the vector database. You can then start asking questions.

## 🧪 Example Queries & Responses

1.  **Which supplier had the highest spend in Q1, and what was its on-time delivery percentage?**
    *   **Answer:** Shenzhen Rui Electronics had the highest spend at ₹21.9 crore, with an on-time delivery percentage of 79.5%.

2.  **How many line stoppages happened in Q1, what was the total downtime, and what caused them?**
    *   **Answer:** There were seven line stoppages totaling 41 hours of downtime. Causes included microcontroller shortages (vessel roll-over, 9-day customs hold, partial shipments, and an allocation shortfall), PCB lots rejected at incoming inspection, and a transporter strike.

3.  **What is the approval authority for a purchase order worth ₹1.4 crore?**
    *   **Answer:** The Chief Operating Officer.

4.  **Kaveri Metals recorded 88.1% on-time delivery and 1,150 defects per million in Q1. Which policy clauses does this trigger, and what exactly must the buyer do?**
    *   **Answer:** The 88.1% on-time delivery triggers Clause 6.1, requiring the buyer to issue a written warning within 10 working days of quarter close and move the supplier to a weekly delivery review call. The 1,150 defects per million triggers Clause 6.3, meaning the supplier bears the cost of rework at ₹120 per unit, and 100% incoming inspection is imposed at the supplier's cost.

5.  **The microcontroller supplier is single-source. What does the sourcing policy require in this situation, and what is the company already doing about it?**
    *   **Answer:** Clause 7.1 requires a qualified second source to be in place within 12 months for any Critical (single-source) supplier. The company is currently qualifying Anh Long Semiconductors as a second source, targeting completion by September 30, 2025.

6.  **Microcontrollers are imported with a 46-day lead time. Using the safety-stock policy, how many days of stock should be held for this part?**
    *   **Answer:** While the formula calculation (46 days × 0.25) equals 11.5 days, the policy mandates a minimum floor of 30 days for imported parts supplied by a Critical supplier. Since the higher value applies, 30 days of safety stock must be held.

7.  **What is the annual salary of the Head of Procurement? (Trap Question)**
    *   **Answer:** The information is not available in the uploaded documents.

## ⚠️ Limitations

While the system handles policy retrieval and explicit textual references effectively, PDF-to-text extraction inherently strips spatial alignment from tables. For complex multi-column sections (such as logistics lane costs), the model can occasionally confuse row entries if the chunk boundaries split the table. Increasing `top_k` retrieved chunks to 5 or 6 helps mitigate this by providing more context for cross-document lookups.
