from fastapi import APIRouter, HTTPException

from app.schemas.response import CandidateDetailResponse
from app.services.candidate_store import get_candidate_by_id, delete_candidate

router = APIRouter(prefix="/candidates", tags=["candidates"])


@router.get("/{candidate_id}", response_model=CandidateDetailResponse)
async def get_candidate_detail(candidate_id: int):
    """
    Ek specific candidate ka poora detail deta hai —
    jab HR results table mein kisi candidate pe click kare.
    """
    candidate = get_candidate_by_id(candidate_id)

    if candidate is None:
        raise HTTPException(
            status_code=404,
            detail=f"Candidate with id {candidate_id} not found. Run /screening/rank first."
        )

    return CandidateDetailResponse(**candidate)


@router.delete("/{candidate_id}")
async def remove_candidate(candidate_id: int):
    """
    Ek candidate ko store se delete karta hai — jab HR unhe shortlist se hataye.
    """
    deleted = delete_candidate(candidate_id)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail=f"Candidate with id {candidate_id} not found."
        )

    return {"status": "success", "message": f"Candidate {candidate_id} deleted."}