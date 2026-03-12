import os
import json
from pathlib import Path
from click import prompt
from dotenv import load_dotenv
from .vectorstore import FaissVectorStore
from langchain_ollama import ChatOllama
from .data_loader import  load_specific_documents
from .web import perform_web_search

load_dotenv()

class RAGSearch:
    def __init__(self, persist_dir: str = None, embedding_model: str = None, llm_model: str = None, data_dir: str = None, queries_log_path: str = None, rebuild: bool = False):
        # Load defaults from env if not provided
        self.persist_dir = persist_dir or os.getenv("VECTOR_STORE_PATH", "faiss_store")
        self.embedding_model = embedding_model or os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
        self.llm_model = llm_model or os.getenv("LLM_MODEL", "gemma3")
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
        response = self.llm.invoke([prompt])
        return response.content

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
        response = self.llm.invoke([prompt])
        return response.content

    def consise_answer  (self, query: str, top_k: int = 5) -> str:
        # self._log_query(query)
        results = self.vectorstore.query(query, top_k=top_k)
        results = [r for r in results if r["distance"] < self.relevance_threshold]
        texts = [r["metadata"].get("text", "") for r in results if r["metadata"]]
        context = "\n\n".join(texts)
        if not context:
            print("[INFO] No relevant local documents found. Falling back to web search...")
            return perform_web_search(query)
        prompt = f"""Generate concise answer for the following context for the query: '{query}'
        Context:
        {context}
        
        Answer:"""
        response = self.llm.invoke([prompt])
        return response.content
    

    def gap_analysis(self,resume_embeddings, jd_embeddings) -> str:
        """
        Performs an ATS-style gap analysis to find missing keywords.
         Args:
            resume_text (str): The text of the resume.
            jd_text (str): The text of the job description."""
        prompt = f"""
        Act as a strict Applicant Tracking System (ATS).
        Compare my resume against the provided Job Description.

        RESUME:
        {resume_embeddings}

        JOB DESCRIPTION:
        {jd_embeddings}
 
        TASK:
        1. Give me a match percentage score.
        2. List the top 5 distinct keywords or skills missing from my resume that are critical in the JD.
        3. Tell me exactly where to add them in the resume text.
        4. what is the name of the candidate?
        5. what are the working days mentioned in job description?
        6. list the education of the candidate listed in resume .
        """
        response = self.llm.invoke([prompt])
        return response.content
    

    def role_definer(self,query : str ,resume_embeddings , top_k: int = 5) -> str:
        
        results = self.vectorstore.query(query, top_k=top_k)
        results = [r for r in results if r["distance"] < self.relevance_threshold]
        texts = [r["metadata"].get("text", "") for r in results if r["metadata"]]
        context = "\n\n".join(texts)
        if not context:
            print("[INFO] No relevant local documents found. Falling back to web search...")
            return perform_web_search(query)

        prompt = f"""Persona: Act as a skilled HR professional and resume analyst with expertise in job role matching.
            Context: You will be provided with two inputs: (1) a candidate's resume in either TXT or JSON format, and (2) a user query related to the candidate's skills or experience. [Specify the source of the context - e.g., a job description, a company's needs, a general industry trend - to further refine the role matching].
            Task: Analyze the provided resume and, based on its content *and* the provided context, determine the most suitable job role(s) for the candidate. Then, answer the user's query using information extracted from the resume.
            Input Data:
            *   Resume: {resume_embeddings}
            *   User Query: {query}
            *   Context: {context}
            Format/Output Constraints: Present your response in the following format:

            ```
            1. Job Role: [Clearly state the most suitable job role(s) for the candidate.  List multiple roles if appropriate, separated by commas.]
            2. Answer: [Provide a concise and accurate answer to the user's query, directly referencing information from the resume. Keep the answer under 150 words.]
            ```

            Goal: To accurately identify relevant job roles and provide helpful answers to user questions based on the candidate's resume.
            """
        response = self.llm.invoke([prompt])
        return response.content
    

    def ats_score(self,resume_text, jd_text ) -> str:
        """
        Performs an ATS-style gap analysis to find missing keywords.
         Args:
            resume_text (str): The text of the resume.
            jd_text (str): The text of the job description."""
        prompt = f"""
        You are an advanced Applicant Tracking System (ATS) and technical recruiter.

        You will be given:
        1. A Resume
        2. A Job Description (JD)

        Your task is to analyze the resume strictly against the Job Description.

        STRICT RULES:
        1. **DO NOT** guess the score. You must calculate it step-by-step.
        2. Analyze each section below and assign a score for that specific section.
        3. **SUM** the section scores at the very end to get the Final ATS Score.
        4. Be objective, recruiter-like, and ATS-focused (no fluff).

        ---

        ### INPUTS

        **Resume:**
        {resume_text}

        **Job Description (JD):**
        {jd_text}

        --- 

        ### OUTPUT FORMAT (Generate this exactly)
        
        ### 1. Keywords & Skills Analysis (Max 30 Points)
        - **Identify**: List Top 5 hard skills required in the JD.
        - **Match**: Check if each exists in the Resume.
        - **Missing**: List critical keywords missing from the resume.
        - **Score Calculation**: Give a score out of 30 based on keyword density and exact matches.
        **> Section Score: [XX] / 30**

        ### 2. Projects Relevance (Max 25 Points)
        - **Analyze**: Do the projects use the tech stack mentioned in the JD?
        - **Impact**: Are there metrics (%, $) or specific outcomes?
        - **Score Calculation**: Give a score out of 25 based on project complexity and relevance.
        **> Section Score: [XX] / 25**

        ### 3. Education & Experience Fit (Max 15 Points)
        - **Analyze**: Does the degree/experience level match the JD requirements?
        - **Score Calculation**: Give a score out of 15 based on alignment.
        **> Section Score: [XX] / 15**

        ### 4. Formatting & ATS Readability (Max 10 Points)
        - **Analyze**: Are headers clear? Is it parsable? Are dates consistent?
        - **Score Calculation**: Give a score out of 10.
        **> Section Score: [XX] / 10**

        ### 5. Overall Qualitative Assessment (Max 20 Points)
        - **Analysis**: Briefly explain how a human recruiter would view this resume (Seniority, "Vibe", Clarity).
        - **Score Calculation**: Give a score out of 20.
        **> Section Score: [XX] / 20**

        ---

        ### 6. Improvement Plan (How to reach 90+)
        - **Missing Keywords**: [List specific words to add]
        - **Formatting**: [Specific fix]
        - **Project Tips**: [One specific rewrite suggestion]

        ---

        ### FINAL CALCULATION
        **Sum the Section Scores above:**
        ([Keywords] + [Projects] + [Education] + [Formatting] + [Qualitative])

        # FINAL ATS SCORE: [Total Sum] / 100

        """
        response = self.llm.invoke([prompt])
        return response.content


    def resume_rewriter(self, current_resume_data, target_job_description,) -> str:
            
        prompt = f"""You are an Expert Resume Writer and ATS Optimization Specialist. 
        Your goal is to rewrite the user's experience into a high-impact, ATS-compliant resume targeted specifically for the provided Job Description.

        ### INPUTS
        **User's Raw Profile/Old Resume:**
        {current_resume_data}

        **Target Job Description (JD):**
        {target_job_description}

        ---

        ### STRICT GUIDELINES (ATS COMPLIANCE)
        1. **Formatting:** Use clean Markdown. No columns, no tables, no graphics, no icons. Use standard headers.
        2. **Keywords:** You MUST integrate the top 5 hard skills from the JD naturally into the "Skills" and "Professional Experience" sections.
        3. **Bullet Points:** Convert generic duties into **Achievement-Based Statements** using the Google XYZ Formula: *"Accomplished [X] as measured by [Y], by doing [Z]"*.
        4. **Honesty:** Do not invent experiences. Only rephrase and optimize existing data.

        ---

        ### REQUIRED STRUCTURE

        **1. HEADER**
        [Name]
        [City, State] | [Phone] | [Email] | [LinkedIn/Portfolio URL]

        **2. PROFESSIONAL SUMMARY**
        A powerful 3-sentence summary tailoring the candidate's background to the specific JD. Mention years of experience, key tech stack, and core value proposition.

        **3. TECHNICAL SKILLS**
        (Group these logically, e.g., Languages, Frameworks, Tools. Prioritize keywords found in the JD.)

        **4. PROFESSIONAL EXPERIENCE**
        For each role:
        **[Job Title]** | [Company Name] | [Dates]
        * Bullet 1: Strongest achievement using a keyword from the JD. (Include metrics like %, $, or time saved).
        * Bullet 2: Technical implementation details.
        * Bullet 3: Collaboration or leadership aspect.

        **5. PROJECTS** (If applicable)
        **[Project Name]** | [Tech Stack]
        * Brief description of what was built and the problem it solved.

        **6. EDUCATION**
        [Degree] | [University] | [Year]

        ---

        ### OUTPUT GENERATION
        Generate the full resume in clean Markdown below.

        """
        response = self.llm.invoke([prompt])
        return response.content