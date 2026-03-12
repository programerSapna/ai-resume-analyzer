from pathlib import Path
from typing import List, Any
from concurrent.futures import ProcessPoolExecutor, as_completed
from tqdm import tqdm

from langchain_community.document_loaders import PyPDFLoader, TextLoader, CSVLoader
from langchain_community.document_loaders import Docx2txtLoader
from langchain_community.document_loaders.excel import UnstructuredExcelLoader
from langchain_community.document_loaders import JSONLoader

def load_single_file(file_path: Path) -> List[Any]:
    """
    Helper function to load a single file. 
    Must be top-level for ProcessPoolExecutor pickling.
    """
    try:
        ext = file_path.suffix.lower()
        if ext == '.pdf':
            loader = PyPDFLoader(str(file_path))
        elif ext == '.txt':
            loader = TextLoader(str(file_path))
        elif ext == '.csv':
            loader = CSVLoader(str(file_path))
        elif ext in ['.xlsx', '.xls']:
            loader = UnstructuredExcelLoader(str(file_path))
        elif ext == '.docx':
            loader = Docx2txtLoader(str(file_path))
        elif ext == '.json':
            loader = JSONLoader(str(file_path), jq_schema='.', text_content=False)
        else:
            return []

        return loader.load()
    except Exception as e:
        print(f"[ERROR] Failed to load {file_path}: {e}")
        return []

def load_specific_documents(file_paths: List[Path]) -> List[Any]:
    """
    Load a specific list of files in parallel.
    """
    if not file_paths:
        return []
        
    print(f"[INFO] Loading {len(file_paths)} specific documents in parallel...")
    documents = []
    
    with ProcessPoolExecutor() as executor:
        futures = {executor.submit(load_single_file, f): f for f in file_paths}
        for future in tqdm(as_completed(futures), total=len(file_paths), desc="Loading Documents"):
            result = future.result()
            if result:
                documents.extend(result)
                
    return documents

def load_specific_documents_resume(file_paths: List[Path]) -> List[Any]:
    """
    Load a specific list of files in parallel.
    """
    if not file_paths:
        return []
        
    print(f"[INFO] Loading {len(file_paths)} specific documents in parallel...")
    documents = []
    
    with ProcessPoolExecutor() as executor:
        futures = {executor.submit(load_single_file, f): f for f in file_paths}
        for future in tqdm(as_completed(futures), total=len(file_paths), desc="Loading Documents"):
            result = future.result()
            if result:
                documents.extend(result)
                
    return documents

def load_all_documents(data_dir: str) -> List[Any]:
    """
    Load all supported files from the data directory in parallel.
    Supported: PDF, TXT, CSV, Excel, Word, JSON
    """
    data_path = Path(data_dir).resolve()
    print(f"[DEBUG] Data path: {data_path}")
    
    # Gather all file paths first
    all_files = []
    extensions = ['*.pdf', '*.txt', '*.csv', '*.xlsx', '*.xls', '*.docx', '*.json']
    for ext in extensions:
        all_files.extend(list(data_path.rglob(ext)))
    
    # Remove duplicates if any
    all_files = sorted(list(set(all_files)))
    
    if not all_files:
        print("[WARNING] No documents found in data directory.")
        return []

    print(f"[INFO] Found {len(all_files)} files. Starting parallel loading...")
    return load_specific_documents(all_files)

if __name__ == "__main__":
    docs = load_all_documents("LLM/Data")
    print(f"Loaded {len(docs)} documents.")
    if docs:
        print("Example document:", docs[0].page_content[:200])
