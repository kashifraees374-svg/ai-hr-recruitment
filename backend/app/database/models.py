from sqlalchemy import Column, Integer, String, Float, Text, JSON
from app.database.database import Base

class Candidate(Base):
    __tablename__ = "candidates"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String)
    candidate_name = Column(String, default="Unknown")
    email = Column(String, default="Not found")
    contact = Column(String, default="Not found")
    address = Column(String, default="Not found")
    summary = Column(Text, default="Not available")
    matching_skills = Column(JSON, default=list)
    missing_skills = Column(JSON, default=list)
    match_score = Column(Float, default=0.0)