from pydantic import BaseModel
from typing import List


class ExtractedDocument(BaseModel):
    filename: str
    text: str
    char_count: int


class FailedDocument(BaseModel):
    filename: str
    reason: str


class UploadResumesResponse(BaseModel):
    total_uploaded: int
    results: List[ExtractedDocument]
    failed: List[FailedDocument]


class RankedResult(BaseModel):
    """Ek resume ka final ranked result."""
    id: int
    filename: str
    candidate_name: str
    email: str
    contact: str
    address: str
    summary: str
    matching_skills: List[str]
    missing_skills: List[str]
    match_score: float


class ScreeningResponse(BaseModel):
    """Screening endpoint ka poora response."""
    total_resumes: int
    ranked_results: List[RankedResult]


class CandidateDetailResponse(BaseModel):
    """Candidate detail-view endpoint ka response."""
    id: int
    filename: str
    candidate_name: str
    email: str
    contact: str
    address: str
    summary: str
    matching_skills: List[str]
    missing_skills: List[str]
    match_score: float