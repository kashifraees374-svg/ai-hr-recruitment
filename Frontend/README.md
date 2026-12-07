# AI Resume Screening - Frontend

React + Vite + Tailwind CSS frontend for the AI Resume Screening & HR Recruitment System.

## Setup

cd frontend
npm install
cp .env.example .env

.env should contain: VITE_API_BASE_URL=http://127.0.0.1:8000

## Run

Make sure the backend is running first, then: npm run dev
Visit http://localhost:5173/

## App flow

1. Home (/) - upload a job description and one or more resumes.
2. Results (/results) - ranked candidate cards, highest match first, with an Export CSV button.
3. Candidate (/candidate/:id) - full candidate detail: name, email, contact, address, summary, skills.

## Backend endpoints used

POST /upload/job-description - upload a JD file, get extracted text
POST /upload/resumes - upload multiple resumes, get extracted text for each
POST /screening/rank - rank resumes against a job description
GET /candidates/{id} - full structured detail for one candidate
GET /export/shortlist - download the current shortlist as CSV

## Known limitations

No authentication. Shortlist is not persisted client-side. Tested primarily on desktop viewport widths.
