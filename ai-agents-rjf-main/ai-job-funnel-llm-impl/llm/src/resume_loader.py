import sys
import pathlib
import os
import json
import pypdf
from docx import Document

try:
    import docx            # Word (.docx) parsing
except ImportError as e:
    sys.exit(f"Missing dependency: {e.name}. Install with `pip install PyPDF2 python-docx`")



def extract_txt(file_path: pathlib.Path) -> str:
    """Read a plain-text file."""
    return file_path.read_text(encoding="utf-8", errors="ignore")


def extract_pdf(file_path: pathlib.Path) -> str:
    """Extract text from a PDF using PyPDF2."""
    text = []
    with file_path.open("rb") as f:
        reader = pypdf.PdfReader(f)
        for page in reader.pages:
            text.append(page.extract_text() or "")
    return "\n".join(text)


def extract_docx(file_path: pathlib.Path) -> str:
    """Extract text from a .docx file using python‑docx."""
    doc = docx.Document(str(file_path))
    return "\n".join(paragraph.text for paragraph in doc.paragraphs)


def extract_file(file_path: pathlib.Path) -> str:
    """Dispatch to the appropriate extractor based on suffix."""
    suffix = file_path.suffix.lower()
    if suffix == ".txt":
        return extract_txt(file_path)
    if suffix == ".pdf":
        return extract_pdf(file_path)
    if suffix == ".docx":
        return extract_docx(file_path)
    return ""  # unsupported type


def extract_text_from_folder(folder_path):
    query = ""
    
    # Iterate through every file in the folder
    for filename in os.listdir(folder_path):
        file_path = os.path.join(folder_path, filename)
        
        # Skip directories, process only files
        if not os.path.isfile(file_path):
            continue

        try:
            text_chunk = ""
            
            # --- Handle PDF Files ---
            if filename.lower().endswith(".pdf"):
                reader = pypdf.PdfReader(file_path)
                for page in reader.pages:
                    text = page.extract_text()
                    if text:
                        text_chunk += text + "\n"
                print(f"Processed PDF: {filename}")

            # --- Handle Word Files (.docx) ---
            elif filename.lower().endswith(".docx"):
                doc = Document(file_path)
                for para in doc.paragraphs:
                    if para.text:
                        text_chunk += para.text + "\n"
                print(f"Processed DOCX: {filename}")

            # --- Handle JSON Files (INSERTED HERE) ---
            elif filename.lower().endswith(".json"):
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    # Re-dump with indentation so the LLM can read the structure clearly
                    text_chunk = json.dumps(data, indent=2)
                print(f"Processed JSON: {filename}")

            # --- Handle Plain Text Files ---
            # (Removed .json from here since it is handled above)
            elif filename.lower().endswith((".txt", ".md", ".csv")):
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    text_chunk = f.read()
                print(f"Processed Text file: {filename}")

            # --- Append to main query ---
            if text_chunk:
                query += f"\n--- Start of {filename} ---\n" # Optional separator for clarity
                query += text_chunk
                
        except Exception as e:
            print(f"Could not read {filename}: {e}")
                
    return query


def main():
    # Convert the string to a Path object
    folder ="E:/RITIK/BPH/Code/ai-job-funnel-llm/LLM/res"  
    content = extract_text_from_folder(folder)
    print(content)
    print("Done")   
    


if __name__ == "__main__":
    main()