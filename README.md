# 📊 Financial Report RAG Assistant

**Developer:** Md Meraj Alam, National Institute of Technology Nagaland

## 📋 Project Overview
This project implements a complete Retrieval Augmented Generation (RAG) system built for the research desk of an investment advisory firm. 

A large language model like GPT-4o has never seen a company's latest quarterly results. If an analyst simply asks it "what was the profit last quarter?", it will either refuse or hallucinate a fake number. This RAG system solves that problem by ingesting the official Quarterly Press Releases for **Infosys (Q1 to Q4 FY26)**.

By converting these financial documents into searchable vector embeddings, the system allows analysts to ask plain-English questions about revenue, margins, and management commentary, and receive highly accurate, context-aware answers with exact source citations.

## ⚙️ Technical Architecture
*   **Language Model:** GPT-4o (Temperature: 0.1 for strict factual consistency)
*   **Embedding Model:** OpenAI `text-embedding-3-small`
*   **Vector Database:** ChromaDB (Persisted locally to `./chroma_db`)
*   **Frontend / Backend:** FastAPI serving HTML (via Uvicorn)
*   **Core Libraries:** PyPDF, OpenAI, ChromaDB

### Chunking Strategy
*   **Chunk Size:** 1000 characters
*   **Chunk Overlap:** 150 characters

**Reasoning:** Financial press releases contain dense, structured tables such as consolidated balance sheets and income statements. A chunk size of 1000 characters ensures that complete financial table rows, footnotes, and management commentary blocks remain together within a single chunk, preserving the necessary context for accurate numerical retrieval.

## 📁 Project Structure

*   **`main.py`**: Contains the API routing, FastAPI framework logic, and the frontend HTML.
*   **`ingest.py`**: Script to process data, generate embeddings, and store them persistently in ChromaDB.
*   **`rag.py`**: Contains the core Retrieval-Augmented Generation logic (LLM integration and vector search).
*   **`data/`**: Source PDFs (Infosys Q1, Q2, Q3, and Q4 FY26 Press Releases).
*   **`chroma_db/`**: The persistent local vector database.
*   **`requirements.txt`**: Project dependencies.

## 🚀 Setup & Run Instructions

To run this application locally and test the persistence feature, follow these steps:

1.  **Clone the Repository**
    ```bash
    git clone [https://github.com/Merajalam74/RAG-System.git](https://github.com/Merajalam74/RAG-System.git)
    cd RAG-System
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
    ```dotenv
    OPENAI_API_KEY="your_actual_key_here"
    ```

5.  **Run the Application Locally**
    To start the backend and web interface on your local machine, run:
    ```bash
    uvicorn main:app --reload
    ```
    Open your web browser and navigate to `http://localhost:8000` to interact with the system.

6.  **Index Documents**
    Once the app is running in your browser, select the Infosys PDFs using the web interface and click **"Upload & Index PDFs"** to populate the persistent ChromaDB database. You can then start asking questions.

## 🧪 10 Mandatory Test Queries & Responses

Below are the 10 assignment questions answered by the system using the loaded Infosys FY26 Press Releases.

**1. What was total revenue in the most recent quarter you loaded?**
*   **Answer:** In the most recent quarter (Q4 FY26), total revenues were $5,040 million, or ₹46,402 crore.

**2. Compare net profit across all the quarters you loaded. Which was highest?**
*   **Answer:** Net profit (after non-controlling interests) was ₹6,921 crore in Q1, ₹7,364 crore in Q2, ₹6,654 crore in Q3, and ₹8,501 crore in Q4. The net profit was highest in Q4 FY26.

**3. How did revenue in the latest quarter compare with the same quarter of the previous year?**
*   **Answer:** In the latest quarter (Q4 FY26), reported revenues were ₹46,402 crore, representing a year-on-year growth of 13.4%. In constant currency terms, revenue grew by 4.1% year-on-year.

**4. What did management say about the demand outlook or business environment?**
*   **Answer:** Management noted that their resilient performance and strong large deal wins reflect the robustness of their enterprise AI value proposition and market share gains in large transformation opportunities. They highlighted that the simplicity and strength of their AI services strategy across six areas is gaining traction in the market.

**5. Which business segment or geography grew fastest, and by how much?**
*   **Answer:** The information is not available in the uploaded documents. 

**6. What was the operating margin in each quarter, and is the trend rising or falling?**
*   **Answer:** The reported operating margins were 20.8% in Q1, 21.0% in Q2, 18.4% (or 21.2% adjusted) in Q3, and 20.9% in Q4. The trend remained relatively stable around 20.8% to 21.2% when accounting for the adjusted margin in Q3.

**7. Was any dividend declared? State the amount per share and the record date.**
*   **Answer:** Yes, an interim dividend of ₹23 per share was declared in Q2, and a final dividend of ₹25 per share was proposed by the Board in Q4. The record dates are not available in the uploaded documents.

**8. What risks, headwinds, or challenges are mentioned in the documents?**
*   **Answer:** The documents mention economic uncertainties, geo-political situations, technological disruptions like Generative AI, and increased competition for talent. Other challenges include regulatory changes like the United States H-1B visa program, the McCamish cybersecurity incident, and financial impacts from The Labour Codes notified by the Government of India.

**9. Give me a three-line summary of the latest quarter for a client email.**
*   **Answer:** 
    *   For Q4 FY26, Infosys reported revenues of $5,040 million, achieving a constant currency growth of 4.1% year-on-year. 
    *   The quarter was marked by strong large deal wins totaling $3.2 billion and an operating margin of 20.9%[cite: 10]. 
    *   The Board proposed a final dividend of ₹25 per share, reflecting disciplined execution and a robust free cash flow generation of $0.8 billion for the quarter.

**10. Deliberate Trap Question: What is the CEO's personal shareholding in 2015?**
*   **Answer:** The information is not available in the uploaded documents.

## ⚠️ Limitations

While the system handles standard text retrieval exceptionally well, PDF-to-text conversion via PyPDF can sometimes disrupt the spatial alignment of complex financial tables (like the Condensed Consolidated Balance Sheet). If chunk boundaries split a table row, the LLM may temporarily struggle to align values with their correct line items. Increasing the `top_k` chunk retrieval to 5 ensures that enough surrounding context is provided to the LLM to reconstruct the table accurately.
