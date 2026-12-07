from app.database.database import SessionLocal
from app.database.models import Candidate

def clear_store():
    """Purana data truncate karta hai taake fresh screening ho."""
    with SessionLocal() as db:
        db.query(Candidate).delete()
        db.commit()

def save_candidates(ranked_results: list) -> list:
    """Database mein nayi list save karta hai."""
    results_with_id = []
    with SessionLocal() as db:
        for result in ranked_results:
            db_candidate = Candidate(
                filename=result["filename"],
                candidate_name=result.get("candidate_name", "Unknown"),
                email=result.get("email", "Not found"),
                contact=result.get("contact", "Not found"),
                address=result.get("address", "Not found"),
                summary=result.get("summary", "Not available"),
                matching_skills=result.get("matching_skills", []),
                missing_skills=result.get("missing_skills", []),
                match_score=result.get("match_score", 0.0)
            )
            db.add(db_candidate)
            db.commit()
            db.refresh(db_candidate)
            
            # Dictionary mein convert kar ke return karein
            result_dict = {column.name: getattr(db_candidate, column.name) for column in db_candidate.__table__.columns}
            results_with_id.append(result_dict)
            
    return results_with_id

def get_candidate_by_id(candidate_id: int):
    with SessionLocal() as db:
        candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
        if candidate:
            return {column.name: getattr(candidate, column.name) for column in candidate.__table__.columns}
        return None

def get_candidates_by_ids(candidate_ids: list) -> list:
    with SessionLocal() as db:
        candidates = db.query(Candidate).filter(Candidate.id.in_(candidate_ids)).all()
        return [{column.name: getattr(c, column.name) for column in c.__table__.columns} for c in candidates]

def get_all_candidates() -> list:
    with SessionLocal() as db:
        candidates = db.query(Candidate).order_by(Candidate.match_score.desc()).all()
        return [{column.name: getattr(c, column.name) for column in c.__table__.columns} for c in candidates]

def get_top_n_candidates(limit: int) -> list:
    """
    HR ke liye Top N candidates unke score ke hisaab se nikalta hai.
    Frontend se jo limit (3, 5, 10) aayegi, yeh utne hi top CVs return karega.
    """
    with SessionLocal() as db:
        candidates = db.query(Candidate).order_by(Candidate.match_score.desc()).limit(limit).all()
        return [{column.name: getattr(c, column.name) for column in c.__table__.columns} for c in candidates]

def delete_candidate(candidate_id: int) -> bool:
    """
    Ek candidate ko store se delete karta hai by ID.
    Returns True agar delete hua, False agar candidate mila hi nahi.
    """
    with SessionLocal() as db:
        candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
        if candidate is None:
            return False
        db.delete(candidate)
        db.commit()
        return True