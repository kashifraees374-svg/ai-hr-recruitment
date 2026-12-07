import csv
import io

# Column order — name/contact/summary/skills pehle, score sabse aakhir mein
CSV_COLUMNS = [
    "candidate_name",
    "email",
    "contact",
    "address",
    "summary",
    "matching_skills",
    "missing_skills",
    "match_score",
]


def build_csv(ranked_results: list) -> str:
    """Ranked results ko CSV text mein convert karta hai — seedha column headers se."""
    output = io.StringIO()

    writer = csv.DictWriter(output, fieldnames=CSV_COLUMNS)
    writer.writeheader()

    for result in ranked_results:
        writer.writerow({
            "candidate_name": result["candidate_name"],
            "email": result["email"],
            "contact": result["contact"],
            "address": result["address"],
            "summary": result["summary"],
            "matching_skills": ", ".join(result["matching_skills"]),
            "missing_skills": ", ".join(result["missing_skills"]),
            "match_score": result["match_score"],
        })

    return output.getvalue()