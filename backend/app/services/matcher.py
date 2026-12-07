import re # Yeh line file ke sabse upar imports mein add karein
import json
from groq import Groq
from app.config import GROQ_API_KEY
from app.services.embedding import get_embedding, calculate_similarity
from app.services.section_extractor import extract_important_sections
from app.services.candidate_info import extract_candidate_info

# Purani hardcoded SKILLS_LIST ko humne permanently delete kar diya hai!

def extract_skills_from_text(text: str, is_jd: bool = False) -> list:
    """Groq LLM ka use karke text se dynamically skills extract karta hai."""
    if not GROQ_API_KEY or GROQ_API_KEY == "apni_groq_api_key_yahan_dalein":
        return []

    client = Groq(api_key=GROQ_API_KEY)
    role_context = "Job Description" if is_jd else "Candidate Resume"
    
    prompt = f"""
    Extract all technical skills, programming languages, frameworks, and tools from the following {role_context}.
    
    CRITICAL INSTRUCTIONS:
    1. DO NOT guess, infer, or hallucinate any skills.
    2. ONLY extract skills that are EXPLICITLY written word-for-word in the text.
    3. If the text says "SQL", extract "SQL", DO NOT change it to "PostgreSQL" or "MySQL".
    4. If the text says "ML", DO NOT extract "MLOps" or "MLflow".
    
    Return ONLY a valid JSON object with a single key "skills" containing a list of strings.
    Example: {{"skills": ["React", "Python", "SQL"]}}
    
    Text:
    {text[:4000]}
    """
    
    try:
        response = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model="llama-3.3-70b-versatile",
            response_format={"type": "json_object"},
            temperature=0.1
        )
        data = json.loads(response.choices[0].message.content)
        # Matching behtar karne ke liye sab skills ko lowercase kar dete hain
        return [skill.strip().lower() for skill in data.get("skills", [])]
    except Exception as e:
        print(f"Skill extraction failed: {e}")
        return []


def calculate_skill_overlap(jd_skills: list, resume_text: str) -> dict:
    """JD ki skills ko Resume ki AI-extracted skills se compare karta hai using Exact Word Boundaries."""
    resume_skills = extract_skills_from_text(resume_text, is_jd=False)
    
    matching_skills = []
    missing_skills = []
    
    for jd_skill in jd_skills:
        match_found = False
        for r_skill in resume_skills:
            # 1. Exact match (e.g., 'python' == 'python')
            if jd_skill == r_skill:
                match_found = True
                break
            
            # 2. Word boundary match using Regex to prevent substring bugs
            # Is se 'sql' ab 'postgresql' se match nahi hoga, aur 'ml' ab 'mlops' se match nahi hoga.
            try:
                # Check if resume skill exists inside JD skill as a standalone word (e.g., 'react' in 'react.js')
                if re.search(rf'\b{re.escape(r_skill)}\b', jd_skill):
                    match_found = True
                    break
                # Check if JD skill exists inside resume skill as a standalone word
                if re.search(rf'\b{re.escape(jd_skill)}\b', r_skill):
                    match_found = True
                    break
            except re.error:
                pass
                
        if match_found:
            matching_skills.append(jd_skill)
        else:
            missing_skills.append(jd_skill)
            
    skill_score = len(matching_skills) / len(jd_skills) if jd_skills else 0
    
    return {
        "matching_skills": matching_skills,
        "missing_skills": missing_skills,
        "skill_score": skill_score,
    }
def scale_similarity(raw_score: float) -> float:
    """Cosine similarity ko scale karta hai taake numbers HR ke liye readable hon."""
    stretched = (raw_score - 0.2) / (0.75 - 0.2)
    return max(0.0, min(1.0, stretched))

def calculate_semantic_score(jd_text: str, resume_text: str) -> float:
    """Overall context match calculate karta hai (Sentence Transformers ke zariye)."""
    important_text = extract_important_sections(resume_text)
    jd_embedding = get_embedding(jd_text)
    resume_embedding = get_embedding(important_text)
    
    raw_score = calculate_similarity(jd_embedding, resume_embedding)
    return scale_similarity(raw_score)

def score_one_resume(job_description_text: str, resume_text: str, jd_skills: list) -> dict:
    """Ek resume ka final result banata hai."""
    candidate_info = extract_candidate_info(resume_text)
    semantic_score = calculate_semantic_score(job_description_text, resume_text)
    skill_result = calculate_skill_overlap(jd_skills, resume_text)

    # Naya Scoring Formula: 50% Context + 50% Skills
    final_score = (0.5 * semantic_score) + (0.5 * skill_result["skill_score"])
    final_score_percent = round(final_score * 100, 2)

    return {
        **candidate_info,
        "matching_skills": skill_result["matching_skills"],
        "missing_skills": skill_result["missing_skills"],
        "match_score": final_score_percent,
    }

def rank_all_resumes(job_description_text: str, resumes: list, top_n: int = None) -> list:
    """Sab resumes ko JD ke sath compare karke ranked list return karta hai."""
    scored_resumes = []
    
    # JD ki skills ko sirf EK BAAR extract kiya jayega speed badhane ke liye
    jd_skills = extract_skills_from_text(job_description_text, is_jd=True)

    for resume in resumes:
        result = score_one_resume(job_description_text, resume["text"], jd_skills)
        scored_resumes.append({
            "filename": resume["filename"],
            **result,
        })

    # Highest score wale ko top par rakho
    scored_resumes.sort(key=lambda item: item["match_score"], reverse=True)

    if top_n is not None and top_n > 0:
        scored_resumes = scored_resumes[:top_n]

    return scored_resumes