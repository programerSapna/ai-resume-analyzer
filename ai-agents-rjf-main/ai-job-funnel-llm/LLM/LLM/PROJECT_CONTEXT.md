# Project Context: AI Job Funnel LLM

## 1. Project Goal
The **AI Job Funnel LLM** project is a privacy-first, offline **Retrieval-Augmented Generation (RAG)** system designed to optimize the recruitment process. Its core function is acting as a specialized **Applicant Tracking System (ATS)** that evaluates candidate resumes against job descriptions (JDs) using local Large Language Models (LLMs). It aims to provide transparent, explainable scoring and actionable feedback for resume improvement without sending sensitive data to the cloud.

## 2. Current Stage
The project is in the **Advanced Prototype** phase.
-   **Core Functionality:** Robust document ingestion, vector indexing, and RAG-based retrieval are operational.
-   **Recent Updates:**
    -   **Strict ATS Scoring:** implemented a step-by-step, mathematically grounded scoring logic (Section-based scoring summing to 100).
    -   **Resume Rewriter:** Added experimental functionality to rephrase resume content for better JD alignment.
    -   **Architecture Simplification:** Flattened directory structure for easier access (`JD/`, `resumes/` vectors at root of `LLM/`).
-   **Stability:** High. Text extraction and dependency issues have been resolved.

## 3. Key Features
-   **Local RAG Pipeline:** Offline embedding (SentenceTransformers) and retrieval (FAISS) ensure total data privacy.
-   **Precision ATS Scoring:** uses a "Strict Step-by-Step" prompt to calculate scores based on Keywords (30pts), Projects (25pts), Education (15pts), Formatting (10pts), and Qualitative Assessment (20pts).
-   **Resume Rewriting:** Generates optimized, ATS-compliant resume content tailored to specific JDs using the "Google XYZ Formula" for achievements.
-   **Web Search Fallback:** Automatically queries DuckDuckGo if local context is insufficient.
-   **Multi-Format Support:** Ingests PDF, DOCX, TXT, JSON, and more.

## 4. Technical Architecture
### Components
1.  **Entry Point (`main.py`)**: CLI for executing the ATS pipeline. Handles argument parsing and orchestrates the load-search-analyze loop.
2.  **Orchestrator (`src/search.py`)**:
    -   `ats_score()`: Enforces the strict scoring rubric.
    -   `resume_rewriter()`: Generates optimized resume content.
    -   `RAGSearch`: Manages LLM interaction (Ollama/gemma3) and web fallback.
3.  **Vector Store (`src/vectorstore.py`)**: Manages the FAISS index. Persists data to `LLM/faiss_store`.
4.  **Data Loading (`src/resume_loader.py`)**: Specialized parsers for Resumes (PDF/DOCX) using `pypdf`.
5.  **External Search (`src/web.py`)**: LangChain-based agent for web queries.

### Data Flow
1.  **Input**: User places files in `LLM/resumes` and `LLM/JD`.
2.  **Extraction**: `resume_loader` extracts text (handling PDF/DOCX specificities).
3.  **Analysis**: `ats_score` prompt sends the raw text pairs to the local LLM.
4.  **Output**: Structured report with breakdown scores and a final "Out of 100" rating.

## 5. Data Sources
-   **Resumes**: `LLM/resumes` (PDF, DOCX, TXT) - Candidate profiles.
-   **Job Descriptions**: `LLM/JD` (TXT) - Target role requirements.
-   **Vector Index**: `LLM/faiss_store` - Persisted embeddings for semantic search.
-   **General Data**: `LLM/vector_db_store` - Additional context files.

## 6. Existing Codebase
-   **Language**: Python 3.8+
-   **Key Libraries**: `langchain`, `ollama` (via `langchain-ollama`), `faiss-cpu`, `sentence-transformers`, `pypdf`.
-   **Conventions**: 
    -   Modular design (`src/` decomposition).
    -   Type hinting used in newer methods.
    -   Environment variables loaded via `dotenv`.

## 7. Known Issues & Limitations
1.  **Graphical Resumes**: Heavily formatted PDFs (tables, skill bars) may still yield suboptimal text extraction, though plain text fallbacks work well.
2.  **Session State**: The system is stateless; each run is independent.
3.  **Performance**: Strict scoring prompts are token-heavy and may take longer on smaller local GPUs.

## 8. Future Plans
1.  **UI Development**: Build a Streamlit dashboard for real-time score visualization and "Chat with your Resume" features.
2.  **Vision Integration**: Use Multimodal LLMs (e.g., Llama 3.2 Vision) to parse complex PDF layouts.
3.  **Batch Processing**: Enable bulk scoring of multiple resumes against a single JD.

## 9. Key Terminology
-   **ATS**: Applicant Tracking System.
-   **RAG**: Retrieval-Augmented Generation.
-   **Ollama**: Local LLM runner.
-   **FAISS**: vector similarity search library.
-   **XYZ Formula**: Achievement writing style: "Accomplished [X] as measured by [Y], by doing [Z]".
