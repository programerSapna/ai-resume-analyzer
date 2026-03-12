from src.search import RAGSearch
import argparse
from src.resume_loader import extract_text_from_folder

if __name__ == "__main__":

    parser = argparse.ArgumentParser(description="AI Job Funnel RAG System")
    parser.add_argument("--rebuild", action="store_true", help="Update/Rebuild the vector store with new documents")
    parser.add_argument("--query", type=str, help="Query to ask the RAG system")
    parser.add_argument("--files", nargs='+', help="List of files to be used as context for the query")
    args = parser.parse_args()
    rag_search = RAGSearch(rebuild=args.rebuild)
    jd_file_path = "D:\\ai-agents-rjf-main\\ai-agents-rjf-main\\ai-job-funnel-llm\\LLM\\LLM\\JD"
    resume_file_paths = "D:\\ai-agents-rjf-main\\ai-agents-rjf-main\\ai-job-funnel-llm\\LLM\\LLM\\resumes"
    # query = "who is the president of pakistan?"
    query = "What is the most suitable job role for this candidate?"
    res_text = extract_text_from_folder(resume_file_paths)
    jd_text = extract_text_from_folder(jd_file_path)

    #analysis = rag_search.search_and_summarize(query, top_k=5)
    #analysis = rag_search.consise_answer(query, top_k=5)
    #analysis = rag_search.gap_analysis(res_text , jd_text)
    #analysis = rag_search.ats_score(res_text,jd_text)
    analysis = rag_search.resume_rewriter(res_text,jd_text)
    #analysis = rag_search.role_definer(query,resume_embeddings=res_text,top_k=5)
    
    print(analysis)