
import sys
import os
import sys

LLM_PROJECT_PATH = r"D:\ai-agents-rjf-main\ai-agents-rjf-main\ai-job-funnel-llm\LLM\LLM"
sys.path.insert(0, LLM_PROJECT_PATH)
import json
from fastapi import FastAPI, UploadFile, File,Form
from src.search import RAGSearch
from src.web import perform_web_search
from pathlib import Path
from fastapi import FastAPI, Request
from fastapi import Depends, HTTPException,FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer
from fastapi.security import OAuth2PasswordRequestForm
from app.schema.candidate import (
    CandidateEvaluationInput,
    CandidateEvaluationOutput
)
from app.service.auth_service import authenticate_user,send_otp, verify_otp
from app.schema.auth import LoginRequest, TokenResponse, SendOTPRequest, VerifyOTPRequest, MobileOTPRequest,VerifyMobileOTPRequest
from app.core.security import create_access_token, get_current_user, hash_password
from jose import jwt
from dotenv import load_dotenv
from app.service.candidate_service import evaluate_candidate
from app.core.google_oauth import oauth
from fastapi.responses import HTMLResponse, RedirectResponse 
from app.core.google_oauth import oauth
from starlette.middleware.sessions import SessionMiddleware
from app.service.auth_service import send_mobile_otp, verify_mobile_otp


app = FastAPI()

rag = RAGSearch()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.add_middleware(
    SessionMiddleware,
    secret_key="SUPER_SECRET_SESSION_KEY_123",
    same_site="lax",
    https_only=False
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "mock_candidate_payload.json"

print(hash_password("admin123"))  # Example usage of hash_password

@app.get("/mock-candidate")
def get_mock_candidate():
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


@app.post("/evaluate-candidate", response_model=CandidateEvaluationOutput)
def evaluate_candidate_api(payload: CandidateEvaluationInput):
    print("New hit")
    result = evaluate_candidate(payload.model_dump())
    return result

@app.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    if not authenticate_user(form_data.username, form_data.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_access_token({"sub": form_data.username})
    return {
        "access_token": token,
        "token_type": "bearer"
    }


@app.get("/candidate-details")
def get_candidate_details(user: str = Depends(get_current_user)):
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)
    

@app.get("/auth/google/login")
async def google_login(request: Request):
    return await oauth.google.authorize_redirect(
        request,
        redirect_uri="http://127.0.0.1:8000/auth/google/callback"
    )



@app.get("/auth/google/callback")
async def google_callback(request: Request):
    token = await oauth.google.authorize_access_token(request)
    resp = await oauth.google.get(
        "https://www.googleapis.com/oauth2/v2/userinfo",
        token=token
    )
    user_info = resp.json()

    access_token = create_access_token(
        data={"sub": user_info["email"]}
    )

    return RedirectResponse(url="http://127.0.0.1:8000/hello")
# {
#         "access_token": access_token,
#         "token_type": "bearer",
#         "user": user_info
# }

@app.post("/auth/send-otp")
def send_email_otp(payload: SendOTPRequest):
    send_otp(payload.email)
    return {"message": "OTP sent to email"}

@app.post("/auth/verify-otp")
def verify_email_otp(payload: VerifyOTPRequest):
    if not verify_otp(payload.email, payload.otp):
        raise HTTPException(status_code=400, detail="Invalid or expired OTP")

    token = create_access_token(
        data={"sub": payload.email}
    )

    return {
        "access_token": token,
        "token_type": "bearer"
    }

@app.post("/auth/send-mobile-otp")
def send_mobile(payload: MobileOTPRequest):
    send_mobile_otp(payload.mobile)
    return {"message": "OTP sent to mobile"}

@app.post("/auth/verify-mobile-otp")
def verify_mobile(payload: VerifyMobileOTPRequest):
    if not verify_mobile_otp(payload.mobile, payload.otp):
        return {"success": False, "message": "Invalid or expired OTP"}
    return {"success": True}

@app.get("/hello", response_class=HTMLResponse)
def hello_page():
    file_path = Path("frontend/hello.html")
    return file_path.read_text(encoding="utf-8")

def is_resume_related(query: str) -> bool:
    resume_keywords = [
        "resume", "cv", "candidate", "skills", "experience",
        "education", "ats", "job", "role", "rewrite", "summary"
    ]
    query_lower = query.lower()
    return any(word in query_lower for word in resume_keywords)

@app.post("/analyze")
async def analyze(
    query: str = Form(...),
    resume: UploadFile | None = File(None),
    jd: UploadFile | None = File(None),
    mode: str = Form("auto")  # auto / ats / rewrite / concise / role / gap
):
    resume_text = ""
    jd_text = ""

    if resume:
        resume_text = (await resume.read()).decode("utf-8", errors="ignore")

    if jd:
        jd_text = (await jd.read()).decode("utf-8", errors="ignore")

    

    if mode == "auto":
        if resume_text:
            result = rag.consise_answer(query, top_k=5)
        else:
            result = perform_web_search(query)

    elif mode == "ats":
        result = rag.ats_score(resume_text, jd_text)

    elif mode == "gap":
        result = rag.gap_analysis(resume_text, jd_text)

    elif mode == "rewrite":
        result = rag.resume_rewriter(resume_text, jd_text)

    
    elif mode == "concise":
        if not resume_text:
            return {
                "status": "error",
                "message": "Resume file is required for concise mode"
            }

        result = rag.consise_answer(query, resume_text)

    elif mode == "role":
        if not resume_text:
            return {
                "status": "error",
                "message": "Resume is required for role mode"
            }

        result = rag.role_definer(query, resume_text)

    else:
        return {
            "status": "error",
            "message": "Invalid mode selected"
        }

    return {
        "status": "success",
        "mode": mode,
        "result": result
    }