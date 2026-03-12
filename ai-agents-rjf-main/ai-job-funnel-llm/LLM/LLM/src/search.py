import os
import json
from pathlib import Path
from click import prompt
from dotenv import load_dotenv
from .vectorstore import FaissVectorStore
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_ollama import ChatOllama
from .data_loader import  load_specific_documents
from .web import perform_web_search
from src.constants.prompts import (
    ATS_SCORE_PROMPT,
    GAP_ANALYSIS_PROMPT,
    REWRITE_PROMPT,
    ROLE_PROMPT,
    CONCISE_PROMPT
)
load_dotenv()

class RAGSearch:
    def __init__(self, persist_dir: str = None, embedding_model: str = None, llm_model: str = None, data_dir: str = None, queries_log_path: str = None, rebuild: bool = False):
        # Load defaults from env if not provided
        self.persist_dir = persist_dir or os.getenv("VECTOR_STORE_PATH", "faiss_store")
        self.embedding_model = embedding_model or os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
        self.llm_model = llm_model or os.getenv("LLM_MODEL", "phi")
        self.data_dir = data_dir or os.getenv("DATA_PATH", "vector_db_store")
        
        self.vectorstore = FaissVectorStore(self.persist_dir, self.embedding_model)
        if queries_log_path is None:
            self.queries_log_path = os.path.join(self.persist_dir, "queries_log.json")
        else:
            self.queries_log_path = queries_log_path

        self.relevance_threshold = 1.4
    
        try:
            self.vectorstore.load()
        except Exception as e:
            print(f"[INFO] No existing vector store found or failed to load: {e}")
            if not rebuild:
                print("[WARNING] Index missing. Run with --rebuild to create it.")

        # Check for new/modified files ONLY if rebuild is requested
        if rebuild:
            self._sync_data(self.data_dir)

        print(f"[INFO] Connecting to local LLM: {self.llm_model}")
        self.llm = ChatOllama(
        model=self.llm_model,
        temperature=0,           
        base_url="http://localhost:11434" 
        )
        print(f"[INFO] Local LLM initialized.")

    def _ask_llm(self, prompt: str) -> str:
        messages = [
            SystemMessage(content="You are an ATS resume analyzer. Do not introduce yourself. Do not greet. Only follow the prompt instructions."),
            HumanMessage(content=prompt)
        ]

        response = self.llm.invoke(messages)

        if hasattr(response, "content"):
            return response.content
        return str(response)

    def _sync_data(self, data_dir: str):
        print(f"[INFO] Checking for data updates in {data_dir}...")
        data_path = Path(data_dir).resolve()
        if not data_path.exists():
            print(f"[WARNING] Data directory {data_path} does not exist.")
            return

        all_files = []
        extensions = ['*.pdf', '*.txt', '*.csv', '*.xlsx', '*.xls', '*.docx', '*.json']
        for ext in extensions:
            all_files.extend(list(data_path.rglob(ext)))

        current_states = {str(f): os.path.getmtime(f) for f in all_files}
        processed_files = self.vectorstore.processed_files
        
        files_to_process = []
        new_registry_entries = {}

        for file_path, mtime in current_states.items():
            if file_path not in processed_files or processed_files[file_path] < mtime:
                files_to_process.append(Path(file_path))
                new_registry_entries[file_path] = mtime

        if files_to_process:
            print(f"[INFO] Found {len(files_to_process)} new or modified files. Processing...")
            new_docs = load_specific_documents(files_to_process)
            self.vectorstore.add_documents(new_docs)
            self.vectorstore.update_registry(new_registry_entries)
        else:
            print("[INFO] No new documents found. Vector store is up to date.")

    def _log_query(self, query: str):
        """Logs the query to a JSON file."""
        queries = []
        if os.path.exists(self.queries_log_path):
            with open(self.queries_log_path, 'r') as f:
                queries = json.load(f)
        
        title = " ".join(query.split()[:5])
        queries.append({"title": title, "query": query})
        
        with open(self.queries_log_path, 'w') as f:
            json.dump(queries, f, indent=4)

    def search_and_summarize(self, query: str, top_k: int = 5) -> str:
        # self._log_query(query)
        results = self.vectorstore.query(query, top_k=top_k)
        results = [r for r in results if r["distance"] < self.relevance_threshold]
        texts = [r["metadata"].get("text", "") for r in results if r["metadata"]]
        context = "\n\n".join(texts)
        if not context:
            print("[INFO] No relevant local documents found. Falling back to web search...")
            return perform_web_search(query)
        prompt = f"""Summarize the following context for the query: '{query}'
        Context:
        {context}
        
        Summary:"""
        return self._ask_llm(prompt)

    def bullet_point_answer(self, query: str, top_k: int = 5) -> str:
        # self._log_query(query)
        results = self.vectorstore.query(query, top_k=top_k)
        results = [r for r in results if r["distance"] < self.relevance_threshold]
        texts = [r["metadata"].get("text", "") for r in results if r["metadata"]]
        context = "\n\n".join(texts)
        if not context:
            print("[INFO] No relevant local documents found. Falling back to web search...")
            return perform_web_search(query)
        prompt = f"""Generate bullet points for the following context for the query: '{query}'
        Context:
        {context}
        
        Bullet Points:"""
        return self._ask_llm(prompt)

    def consise_answer(self, query, context) -> str:
        prompt = CONCISE_PROMPT.format(
            query=query,
            context=context
        )
        return self._ask_llm(prompt)
    

    def gap_analysis(self, resume_embeddings, jd_embeddings) -> str:
        prompt = GAP_ANALYSIS_PROMPT.format(
            resume=resume_embeddings,
            jd=jd_embeddings
        )
        return self._ask_llm(prompt)
    

    def role_definer(self, query: str, resume_text: str) -> str:
        prompt = ROLE_PROMPT.format(
            resume=resume_text,
            query=query
        )

        return self._ask_llm(prompt)
        

    def ats_score(self, resume_text, jd_text) -> str:
        prompt = ATS_SCORE_PROMPT.format(
            resume=resume_text,
            jd=jd_text
        )
        return self._ask_llm(prompt)


    def resume_rewriter(self, current_resume_data, target_job_description) -> str:
        prompt = REWRITE_PROMPT.format(
            resume=current_resume_data,
            jd=target_job_description
        )
        return self._ask_llm(prompt)