import json
from groq import Groq
from app.config import GROQ_API_KEY

def extract_candidate_info(resume_text: str) -> dict:
    """
    Groq LLM use karke resume text se structured JSON nikalta hai.
    Regex se far better accuracy deta hai.
    """
    if not GROQ_API_KEY or GROQ_API_KEY == "apni_groq_api_key_yahan_dalein":
        # Fallback if API key is not set (so your app doesn't crash)
        return {
            "candidate_name": "API Key Missing",
            "email": "Not found",
            "contact": "Not found",
            "address": "Not found",
            "summary": "Please set GROQ_API_KEY in config.py"
        }

    client = Groq(api_key=GROQ_API_KEY)
    
    # Truncate text to avoid token limits (first 4000 chars is usually enough for info)
    truncated_text = resume_text[:4000] 

    prompt = f"""
    Extract the following information from the given resume text and output ONLY a raw JSON object.
    Do not add markdown formatting or extra text.
    Format:
    {{
      "candidate_name": "Full Name",
      "email": "Email address",
      "contact": "Phone number",
      "address": "City, Country or Full Address",
      "summary": "A short 1-2 sentence professional summary"
    }}

    Resume Text:
    {truncated_text}
    """

    try:
        response = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model="llama-3.3-70b-versatile",
            response_format={"type": "json_object"},
            temperature=0.1
        )
        
        extracted_data = json.loads(response.choices[0].message.content)
        
        # Ensure fallback values if LLM misses something
        return {
            "candidate_name": extracted_data.get("candidate_name", "Unknown") or "Unknown",
            "email": extracted_data.get("email", "Not found") or "Not found",
            "contact": extracted_data.get("contact", "Not found") or "Not found",
            "address": extracted_data.get("address", "Not found") or "Not found",
            "summary": extracted_data.get("summary", "Not available") or "Not available",
        }
    except Exception as e:
        print(f"LLM Extraction failed: {e}")
        return {
            "candidate_name": "Extraction Failed",
            "email": "Not found",
            "contact": "Not found",
            "address": "Not found",
            "summary": "Not available"
        }