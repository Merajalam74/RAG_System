# 🏭 Meridian Supply Chain & Procurement RAG System

<!-- Badges -->
[![Python Version](https://img.shields.io/badge/python-3.10-blue.svg)](https://www.python.org/downloads/release/python-3100/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## 🚀 Description

This project implements a Retrieval Augmented Generation (RAG) pipeline designed to query internal supply chain documents for Meridian Components Pvt. Ltd. It enables users to ask questions and receive synthesized answers based on information found in the Procurement Policy Handbook and Quarterly Supply Chain Performance Review documents.

The system processes these documents by chunking them into manageable pieces, generating embeddings, and storing them in a ChromaDB vector store. When a user asks a question, the system retrieves relevant document chunks and uses a large language model (LLM) to generate an informed answer, citing the sources used.

## 📜 Table of Contents

- [🚀 Description](#-description)
- [📜 Table of Contents](#-table-of-contents)
- ✨ [Key Features](#-key-features)
- 🛠️ [Tech Stack](#️-tech-stack)
- 📦 [Installation](#-installation)
- ▶️ [Usage](#-usage)
- 📂 [Project Structure](#-project-structure)
- 📚 [How to Use](#-how-to-use)
- ⚠️ [Known Limitations](#-known-limitations)
- 🤝 [Contributing](#-contributing)
- 📜 [License](#-license)
- 🔗 [Important Links](#-important-links)
- 📝 [Footer](#-footer)

## ✨ Key Features

- 📚 **Document Ingestion & Indexing**: Processes local PDF documents (e.g., policy handbooks, performance reviews) into a searchable vector database.
- 🧠 **RAG Pipeline**: Utilizes Retrieval Augmented Generation for accurate question answering.
- 💬 **Interactive Chat Interface**: Provides a Streamlit-based UI for users to ask questions and view answers with sources.
- 📄 **Source Citation**: Clearly cites which documents and pages were used to generate an answer.
- ⚙️ **Configurable Chunking**: Allows adjustment of document chunking size and overlap for optimized retrieval.
- 🗄️ **Vector Database Management**: Supports clearing and managing the ChromaDB vector store.
- 🎯 **Cross-Document Analysis**: Specifically designed to cross-reference information between different document types (e.g., performance metrics vs. policy rules).

## 🛠️ Tech Stack

- **Language**: Python
- **Frameworks/Libraries**:
  - Streamlit (for UI)
  - OpenAI (for LLM and Embeddings)
  - ChromaDB (for Vector Store)
  - PyPDF (for PDF processing)
  - Python-dotenv (for environment variables)
  - Tiktoken

## 📦 Installation

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/Merajalam74/Meridian_RAG-System.git
    cd Meridian_RAG-System
    ```

2.  **Create and activate a virtual environment:**
    ```bash
    # On Windows
    python -m venv venv
    venv\Scripts\activate

    # On macOS/Linux
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Set up environment variables:**
    Create a `.env` file in the root directory of the project and add your OpenAI API key:
    ```
    OPENAI_API_KEY=your_openai_api_key_here
    ```

5.  **Prepare Data Directory:**
    Create a directory named `data` in the root of the project and place your PDF documents (e.g., `Procurement Policy Handbook.pdf`, `Q1 Supplier Performance Review.pdf`) inside it.

## ▶️ Usage

To run the application:

```bash
streamlit run app.py
```

This will launch a Streamlit web application in your browser. Follow the steps in the sidebar:

1.  **Document Ingestion**: The application will automatically detect `.pdf` files in the `./data` directory. Click "Index Built-in Documents" to process them.
    *   You can adjust `Chunk Size` and `Overlap` for document processing.
    *   The `Top-K Chunks Retrieved` slider controls how many document chunks are passed to the LLM for context.
2.  **Ask Questions**: Enter your queries in the chat input field. The system will retrieve relevant information and provide an answer along with the consulted source documents.

**Example Workflow:**

- Ensure your PDF documents are in the `./data` folder.
- Run `streamlit run app.py`.
- Click "Index Built-in Documents" in the sidebar.
- Once indexed, ask a question like: "What is the approval authority for a purchase order worth ₹1.4 crore?"
- The system will respond with the answer and cite the relevant section from the policy handbook.

## 📂 Project Structure

```
Meridian_RAG-System/
├── .env                 # Environment variables (API Key)
├── README.md            # Project README file
├── app.py               # Streamlit application entry point
├── config.py            # Configuration settings (API keys, directories, models)
├── requirements.txt     # Project dependencies
├── data/                # Directory for PDF documents to be indexed
│   └── *.pdf
├── pdf_processor.py     # Module for processing PDF files and chunking text
├── rag_engine.py        # Module for RAG query processing and LLM interaction
├── vector_store.py      # Module for ChromaDB vector store management
├── venv/                # Virtual environment (if created)
└── chroma_db/           # Directory for ChromaDB persistent storage (created on first run)
```

## 📚 How to Use

This RAG system is designed to help users quickly find information within Meridian Components' internal supply chain and procurement documents. It's particularly useful for:

- **Procurement Officers**: Quickly looking up policy clauses, approval limits, and supplier requirements.
- **Supply Chain Analysts**: Analyzing supplier performance against policy and identifying root causes for issues.
- **Management**: Getting synthesized answers on policy implications or supplier status without manually sifting through large documents.

**Example Use Cases:**

1.  **Policy Compliance Check**: Querying "What are the consequences if a supplier has a defect rate over 500 PPM?" will provide the specific clause and associated costs.
2.  **Supplier Performance Analysis**: Asking "Which supplier had the lowest on-time delivery in Q1 and what action is required?" will identify the supplier, their performance metric, and the policy-driven response.
3.  **Operational Queries**: Inquiring about "What is the safety stock requirement for imported parts with a 46-day lead time?" will yield the calculated stock level and any overriding policy conditions.

## ⚠️ Known Limitations

- **`top_k` Sensitivity**: Cross-document retrieval accuracy is heavily dependent on the `top_k` setting. A low `top_k` value might lead to incomplete context for complex queries requiring information from multiple documents, potentially causing the LLM to fail.
- **Complex Multi-Step Queries**: While the system performs well on many queries, extremely complex, multi-step questions can still occasionally confuse the retriever and LLM, leading to suboptimal or incorrect answers.

## 🤝 Contributing

Contributions are welcome! Please feel free to:

- **Fork** the repository.
- **Create a new branch** for your feature (`git checkout -b feature/YourFeature`).
- **Commit** your changes (`git commit -m 'Add some YourFeature'`).
- **Push** to the branch (`git push origin feature/YourFeature`).
- **Open a Pull Request**.

Please ensure your code adheres to the project's style and includes necessary tests if applicable.

## 📜 License

This project is licensed under the MIT License. See the `LICENSE` file for more details.

## 🔗 Important Links

- **Project Repository**: [https://github.com/Merajalam74/Meridian_RAG-System](https://github.com/Merajalam74/Meridian_RAG-System)

## 📝 Footer

<p align="center">
  Developed with ❤️ by Merajalam74
</p>
<p align="center">
  <a href="https://github.com/Merajalam74/Meridian_RAG-System/stargazers">⭐ Star</a>
  ·
  <a href="https://github.com/Merajalam74/Meridian_RAG-System/forks">🍴 Fork</a>
  ·
  <a href="https://github.com/Merajalam74/Meridian_RAG-System/issues">🐛 Issues</a>
</p>


---
**<p align="center">Generated by [ReadmeCodeGen](https://www.readmecodegen.com/)</p>**