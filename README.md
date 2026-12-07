# AI Resume Screening & HR Recruitment System

AI-powered backend that lets an HR person upload a job description and a batch of resumes (individually or as a ZIP), and get back a ranked, database-backed shortlist automatically — complete with extracted candidate info, matching/missing skills, and CSV export.

## Tech Stack

- **Backend:** Python (FastAPI)
- **Database:** SQLite (SQLAlchemy)
- **PDF extraction:** PyMuPDF (`fitz`)
- **DOCX extraction:** python-docx
- **Matching engine:** Groq LLM (`llama-3.3-70b-versatile`) for skill extraction & candidate-info extraction, `sentence-transformers` (`all-MiniLM-L6-v2`) for semantic similarity
- **Data validation:** Pydantic

## Project Structure

```
backend/
├── app/
│   ├── config.py                  # upload paths, allowed file types, size limits, DB URL, Groq key
│   ├── main.py                    # FastAPI app entry point (lifespan: creates DB tables, resets uploads dir)
│   ├── database/
│   │   ├── database.py            # SQLAlchemy engine, session, Base
│   │   └── models.py              # Candidate table model
│   ├── routes/
│   │   ├── upload.py              # JD + resume (incl. ZIP) upload endpoints
│   │   ├── screening.py           # matching/ranking + top-N endpoint
│   │   ├── candidate.py           # candidate detail view
│   │   └── export.py              # CSV export endpoint
│   ├── schemas/
│   │   ├── request.py             # request body models
│   │   └── response.py            # response body models
│   ├── services/
│   │   ├── pdf_reader.py          # PDF text extraction
│   │   ├── docx_reader.py         # DOCX text extraction (paragraphs + tables)
│   │   ├── extractor.py           # dispatches file to the correct reader
│   │   ├── section_extractor.py   # pulls Skills/Experience/Projects sections from resume text
│   │   ├── embedding.py           # text → vector embeddings + cosine similarity
│   │   ├── candidate_info.py      # Groq LLM: extracts name/email/contact/address/summary
│   │   ├── matcher.py             # Groq LLM skill extraction + scoring/ranking logic
│   │   ├── candidate_store.py     # DB read/write helpers for candidates
│   │   └── csv_export.py          # builds CSV text from ranked candidates
├── uploads/                       # runtime-uploaded files (gitignored, wiped on server startup)
├── .env.example                   # Example environment variables file
└── requirements.txt
```

## Setup

1. Clone the repository and go to the `backend` folder:

   ```bash
   cd backend
   ```

2. Create and activate a virtual environment:

   ```bash
   python -m venv backendenv
   backendenv\Scripts\activate        # Windows
   source backendenv/bin/activate     # macOS/Linux
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Environment variables (`.env`) setup — copy the `.env.example` file and create a new file named `.env`:

   ```bash
   copy .env.example .env     # Windows
   cp .env.example .env       # macOS/Linux
   ```

   Go to the [Groq Console](https://console.groq.com) and generate your **free** API key. Open your new `.env` file and paste your key:

   ```
   GROQ_API_KEY=gsk_your_actual_api_key_here
   ```

   > This key powers skill extraction, candidate-info extraction, and part of the matching logic — without it, those routes fall back to empty/placeholder results instead of crashing.

5. Run the server:

   ```bash
   uvicorn app.main:app --reload
   ```

   > **Note:** The SQLite database `recruitment.db` will be auto-created when the server starts, and the `uploads/` folder is wiped clean on every startup (it's just temporary scratch space).
   >
   > On Windows, if `uvicorn` picks up the wrong Python install, use:
   > ```bash
   > backendenv\Scripts\python.exe -m uvicorn app.main:app --reload
   > ```

6. Open the interactive API docs: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

## API Endpoints

### Upload

| Endpoint | Method | Description |
|---|---|---|
| `/upload/job-description` | POST | Accepts a job description as either a file (PDF/DOCX/TXT) or pasted text — not both |
| `/upload/resumes` | POST | Accepts multiple resume files (PDF/DOCX) **and/or ZIP archives** in one request. ZIPs are extracted automatically (junk files like `__MACOSX/`, `.DS_Store`, `Thumbs.db`, and nested ZIPs are skipped/rejected); limited to 200 files and 200MB uncompressed per ZIP |

### Screening

| Endpoint | Method | Description |
|---|---|---|
| `/screening/rank` | POST | Takes a job description and a list of resumes (filename + extracted text), scores and ranks them, saves results to the database (clearing the previous batch first), and returns the ranked list |
| `/screening/top/{limit}` | GET | Fetches the top N candidates already stored in the database, ordered by match score |

### Candidate

| Endpoint | Method | Description |
|---|---|---|
| `/candidates/{candidate_id}` | GET | Returns full detail for a single candidate by ID (for a detail view when HR clicks a row in the results table) |

### Export

| Endpoint | Method | Description |
|---|---|---|
| `/export/shortlist` | GET | Exports stored candidates as a CSV file. Optional `ids` query param (comma-separated IDs) to export specific candidates, or `top_n` to limit to the top N by score. Exports all stored candidates if neither is given |

### Health Check

| Endpoint | Method | Description |
|---|---|---|
| `/` | GET | Returns `{"status": "running"}` to confirm the server is up |

## How Matching Works

1. **Skill extraction (Groq LLM):** The job description's skills are extracted once via Groq (`llama-3.3-70b-versatile`), instructed to pull only skills explicitly present in the text (no guessing/hallucinating). Each resume's skills are extracted the same way.
2. **Skill overlap:** JD skills are compared against resume skills using exact match plus word-boundary regex matching (e.g. `sql` won't falsely match inside `postgresql`), producing matching and missing skill lists and a skill score.
3. **Candidate info (Groq LLM):** Name, email, contact, address, and a short summary are extracted from each resume via Groq, with safe fallbacks if the API key is missing or extraction fails.
4. **Semantic similarity:** Resume text is first passed through a section extractor that isolates the Skills/Experience/Projects sections (falls back to full text if no headings are detected). Both JD and resume text are embedded with `all-MiniLM-L6-v2`, and cosine similarity is calculated, then rescaled to a more HR-readable 0–1 range.
5. **Final score:** `0.5 × semantic score + 0.5 × skill score`, converted to a percentage.
6. Resumes are sorted best-match-first (optionally limited to `top_n`) and saved to the database.

## Status

- **Week 1 (Upload & Extraction):** Complete — JD and resume upload endpoints working, PDF/DOCX text extraction tested and verified clean; ZIP archive upload support added.
- **Week 2 (Matching Engine & DB Integration):** Complete — Groq-powered skill/candidate-info extraction, semantic + skill scoring, and SQLite persistence implemented.
- **Week 3 (Detail view, export, polish):** Complete — candidate detail endpoint, CSV export endpoint, and top-N lookup endpoint implemented.

## Known Limitations (current)

- Skill extraction and candidate-info extraction depend on the Groq API — if `GROQ_API_KEY` is missing/invalid, skill lists come back empty and candidate info falls back to placeholder values instead of failing the request.