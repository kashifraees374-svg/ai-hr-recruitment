from fastapi import APIRouter, HTTPException

from app.schemas.request import ScreeningRequest
from app.schemas.response import ScreeningResponse
from app.services.matcher import rank_all_resumes
# Yahan get_top_n_candidates ko import mein add kiya hai
from app.services.candidate_store import save_candidates, clear_store, get_top_n_candidates 

router = APIRouter(prefix="/screening", tags=["screening"])


@router.post("/rank", response_model=ScreeningResponse)
async def rank_candidates(payload: ScreeningRequest):
    """
    Job description aur resumes leta hai, sabko score karta hai,
    best-match-first order mein wapas bhejta hai (ya sirf top_n),
    aur har candidate ko store mein save karta hai (detail view ke liye).

    Har naya call purane store ko clear karta hai — taake ek purani
    screening ka result nayi screening ke sath mix ho kar duplicate na bane.
    """
    if payload.job_description.strip() == "":
        raise HTTPException(status_code=400, detail="Job description cannot be empty.")

    if len(payload.resumes) == 0:
        raise HTTPException(status_code=400, detail="At least one resume is required.")

    if payload.top_n is not None and payload.top_n <= 0:
        raise HTTPException(status_code=400, detail="top_n must be a positive number.")

    # Naya batch shuru — purana result clear karo
    clear_store()

    resumes_list = [{"filename": r.filename, "text": r.text} for r in payload.resumes]

    ranked_results = rank_all_resumes(payload.job_description, resumes_list, top_n=payload.top_n)
    ranked_results_with_id = save_candidates(ranked_results)

    return ScreeningResponse(
        total_resumes=len(resumes_list),
        ranked_results=ranked_results_with_id,
    )


# ==========================================
# HR KE LIYE NAYA ROUTE YAHAN ADD KIYA HAI
# ==========================================
@router.get("/top/{limit}")
async def get_top_candidates(limit: int):
    """
    HR frontend se database mein maujood top N candidates ko fetch kar sakta hai.
    Example URL: GET /screening/top/5 (Top 5 candidates ke liye)
    """
    if limit <= 0:
        raise HTTPException(status_code=400, detail="Limit must be a positive number.")
    
    top_candidates = get_top_n_candidates(limit)
    
    if not top_candidates:
        return {
            "status": "success", 
            "message": "No candidates found in the database.", 
            "data": []
        }
        
    return {
        "status": "success",
        "limit_requested": limit,
        "total_returned": len(top_candidates),
        "data": top_candidates
    }