from typing import Optional
import io

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import StreamingResponse

from app.services.csv_export import build_csv
from app.services.candidate_store import get_all_candidates, get_candidates_by_ids

router = APIRouter(prefix="/export", tags=["export"])


@router.get("/shortlist")
async def export_shortlist(
    ids: Optional[str] = Query(
        None,
        description="Comma-separated candidate IDs to export (e.g. '1,2,5'). "
                    "Agar diya na jaye, store mein maujood SAB candidates export ho jayenge."
    ),
    top_n: Optional[int] = Query(
        None,
        description="Sirf top N candidates export karo (best-match-first)."
    ),
):
    """
    Pehle se ranked candidates ko (candidate_store se) CSV mein export karta hai.
    Koi dobara scoring/embedding NAHI hoti — jo screen pe /screening/rank se
    dikh chuka hai, wahi data yahan se seedha CSV ban jata hai.
    """
    if ids:
        try:
            candidate_ids = [int(cid.strip()) for cid in ids.split(",") if cid.strip()]
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail="Invalid 'ids' format. Use comma-separated integers, e.g. ids=1,2,5"
            )

        candidates = get_candidates_by_ids(candidate_ids)

        if not candidates:
            raise HTTPException(
                status_code=404,
                detail="None of the given candidate IDs were found. Run /screening/rank first."
            )
    else:
        candidates = get_all_candidates()

        if not candidates:
            raise HTTPException(
                status_code=404,
                detail="No candidates found. Run /screening/rank first to generate results."
            )

    if top_n is not None:
        if top_n <= 0:
            raise HTTPException(status_code=400, detail="top_n must be a positive number.")
        candidates = candidates[:top_n]

    csv_text = build_csv(candidates)

    return StreamingResponse(
        io.StringIO('\ufeff' + csv_text),   # BOM — Excel mein UTF-8 special characters sahi dikhne ke liye
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=shortlist.csv"}
    )