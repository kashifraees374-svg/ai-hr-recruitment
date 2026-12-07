from pydantic import BaseModel
from typing import List, Optional


class ResumeInput(BaseModel):
    """Ek resume ka data jo screening ke liye bheja jayega."""
    filename: str
    text: str


class ScreeningRequest(BaseModel):
    """
    Screening endpoint ko jo input chahiye — JD text + resumes ki list.
    top_n optional hai: agar diya jaye, sirf utne best-match resumes wapas milenge.
    """
    job_description: str
    resumes: List[ResumeInput]
    top_n: Optional[int] = None