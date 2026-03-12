import json
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import ChatOllama
from langchain_classic.prompts import ChatPromptTemplate


print("RUNNING UPDATED RESUME PARSER v2")


# -------------------- CONFIG --------------------
PDF_PATH = "FILES\\resumes\\Ritik_resume.pdf"
OUTPUT_JSON = "resume.json"

llm = ChatOllama(
    model="gemma3",   
    temperature=0
)

# -------------------- LOAD PDF --------------------
loader = PyPDFLoader(PDF_PATH)
documents = loader.load()

# -------------------- CHUNK TEXT --------------------
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1200,
    chunk_overlap=150
)

chunks = text_splitter.split_documents(documents)
resume_text = "\n".join(chunk.page_content for chunk in chunks)

# -------------------- JSON SCHEMA --------------------
schema = {
    "basics": {
        "name": "",
        "email": "",
        "phone": "",
        "location": "",
        "profiles": []
    },
    "summary": "",
    "skills": [],
    "education": [],
    "projects": [],
    "certifications": [],
    "research_interests": []
}

# -------------------- PROMPT --------------------
prompt = ChatPromptTemplate.from_template(
"""
You are a strict JSON generator.

Your task:
Extract the resume information and return ONLY valid JSON.

ABSOLUTE RULES:
- Output ONLY JSON
- No markdown
- No explanations
- No leading or trailing text
- If a field is missing, use empty string "" or empty list []
- If you are unsure, still return valid JSON

JSON FORMAT (must match exactly):
{schema}

RESUME TEXT:
{resume_text}

REMEMBER:
Output ONLY JSON.
"""
)

# -------------------- PIPELINE --------------------
chain = prompt | llm

response = chain.invoke({
    "resume_text": resume_text,
    "schema": json.dumps(schema, indent=2)
})

raw_output = response.content.strip()

# -------------------- DEBUG (IMPORTANT) --------------------
if not raw_output:
    raise RuntimeError("❌ Model returned EMPTY output")

# -------------------- SAFE JSON PARSE --------------------
# FIX: Clean potential Markdown formatting
clean_output = raw_output.replace("```json", "").replace("```", "").strip()

try:
    parsed_json = json.loads(clean_output)
except json.JSONDecodeError as e:
    print("⚠️ Raw model output:")
    print(raw_output)
    print(f"❌ JSON Error: {e}")
    raise RuntimeError("❌ Model output is not valid JSON")

# -------------------- SAVE --------------------
with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
    json.dump(parsed_json, f, indent=4)

print(f"✅ Resume successfully converted → {OUTPUT_JSON}")
print(json.dumps(parsed_json, indent=4))