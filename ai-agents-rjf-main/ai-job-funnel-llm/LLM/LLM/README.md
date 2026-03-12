# Local RAG Search Module

This module implements a Retrieval-Augmented Generation (RAG) system using local LLMs and vector stores. It allows you to search and summarize content from your local documents (PDFs, Word docs, Text files, etc.) using a completely offline-capable stack.

## Approach & Design Decisions

### Architecture
The system follows a standard RAG architecture designed for privacy and local execution:

1.  **Ingestion & Chunking**: 
    - Documents are loaded from a localized `Data` directory.
    - Support for multiple formats: **PDF, DOCX, TXT, CSV, Excel, JSON**.
    - `RecursiveCharacterTextSplitter` is used to break documents into manageable chunks (1000 chars with 200 overlap) to preserve context.

2.  **Embeddings**:
    - Uses **SentenceTransformers** (`all-MiniLM-L6-v2`) to generate vector embeddings locally. 
    - This model provides a good balance between speed and semantic search quality for general English text.

3.  **Vector Store**:
    - **FAISS (Facebook AI Similarity Search)** is used for efficient similarity search.
    - The index is persisted to disk (`faiss_store/`) so embeddings don't need to be recomputed on every run.

4.  **LLM (Generation)**:
    - Integrates with **Ollama** to run Large Language Models locally.
    - Default model: `gemma3`. 
    - The system constructs a prompt with the retrieved context and asks the LLM to generate a summary.

### Design Principles
- **Offline-First**: No dependency on external APIs (OpenAI, Anthropic, etc.). Data stays on your machine.
- **Modularity**: Components (Loading, Embedding, Storage, Search) are separated into different modules in `src/`, making it easy to swap out parts (e.g., changing the vector store to ChromaDB).
- **Efficiency**: Checks for an existing FAISS index before rebuilding, saving time on subsequent runs.

## How to Run

### Prerequisites
1.  **Python 3.8+**
2.  **Ollama**: Install [Ollama](https://ollama.com/) and ensure it is running (`ollama serve`).
3.  **Pull Model**: Run the following command in your terminal to download the Llama model:
    ```bash
    ollama pull gemma3
    ```

### Installation
Install the required Python dependencies:
```bash
pip install -r requirement.txt
```

### Usage
1.  **Prepare Data**: Place your documents inside the `LLM/Data` directory. The system will recursively search for supported file types.
2.  **Run the script**:
    ```bash
    python main.py
    ```
3.  **Customize Query**: Open `main.py` and modify the `query` variable to ask different questions about your documents.

## Branch

├── Data/
├── faiss_store/
├── main.py
├── README.md
├── requirement.txt
├── src/
│   ├── data_loader.py
│   ├── embedding.py
│   ├── search.py
│   ├── vectorstore.py
│   ├── __init__.py
│   └── __pycache__/
│       ├── data_loader.cpython-313.pyc
│       ├── embedding.cpython-313.pyc
│       ├── search.cpython-313.pyc
│       ├── vectorstore.cpython-313.pyc
│       └── __init__.cpython-313.pyc
├── __init__.py
└── __pycache__/
    └── __init__.cpython-313.pyc

## Limitations & Improvements

### Limitations
- **Incremental Updates**: Currently, the system builds the index once. If you add new files, you must manually delete the `faiss_store` directory to force a rebuild. It does not automatically detect new files.
- **Single Turn**: The current implementation is designed for single-shot Q&A (Search -> Summarize), not a conversational chat with history.
- **Hardware Dependent**: Performance (especially ingestion and inference) depends heavily on your local CPU/GPU resources.
- **Fixed Model Config**: While parameters exist, changing the embedding model requires deleting the existing vector store, which isn't automatically handled.

### Future Improvements
- **Incremental Indexing**: Implement a mechanism to hash files and only embed new or modified documents.
- **Configuration Management**: Move hardcoded paths and model names to a `config.yaml` or `.env` file.
- **User Interface**: Build a web UI (using Streamlit or FastAPI) to allow easier file uploading and interactive chatting.
- **Hybrid Search**: Combine dense vector search with keyword search (BM25) for better retrieval accuracy.
- **Chat History**: Update the `RAGSearch` class to maintain conversation history for context-aware follow-up questions.