from pydantic import BaseModel, EmailStr
from typing import Optional


class CandidateDetails(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    phone: str
    location: str
    linkedin_url: Optional[str]
    github_url: Optional[str]
    expected_salary: int
    currency: str


class FileUpload(BaseModel):
    file_name: str
    file_size_bytes: int
    file_type: str
    content: Optional[str] = None
    parsed_text: Optional[str] = None


class CandidateEvaluationInput(BaseModel):
    candidate_details: CandidateDetails
    job_description_upload: FileUpload
    resume_upload: FileUpload


class CandidateEvaluationOutput(BaseModel):
    full_name: str
    skill_match_score: int
    experience_match: str
    salary_fit: str
    final_decision: str
