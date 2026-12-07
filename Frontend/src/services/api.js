const API_BASE_URL = import.meta.env.VITE_API_BASE_URL;

/**
 * Upload a job description file, get back extracted text.
 * Returns: { filename, text, char_count }
 */
export async function uploadJobDescription(jobFile) {
  const formData = new FormData();
  formData.append("file", jobFile);

  const response = await fetch(`${API_BASE_URL}/upload/job-description`, {
    method: "POST",
    body: formData,
  });

  if (!response.ok) {
    throw new Error(`Job description upload failed with status ${response.status}`);
  }

  return response.json();
}

/**
 * Upload multiple resume files, get back extracted text for each.
 * Returns: { total_uploaded, results: [{filename, text, char_count}], failed: [...] }
 */
export async function uploadResumes(resumeFiles) {
  const formData = new FormData();

  for (const file of resumeFiles) {
    formData.append("files", file);
  }

  const response = await fetch(`${API_BASE_URL}/upload/resumes`, {
    method: "POST",
    body: formData,
  });

  if (!response.ok) {
    throw new Error(`Resume upload failed with status ${response.status}`);
  }

  return response.json();
}

/**
 * Rank resumes against a job description.
 * jobDescriptionText: string (already-extracted JD text)
 * resumesList: [{filename, text}, ...] (already-extracted resume text)
 * Returns: { total_resumes, ranked_results: [{filename, match_score, matching_skills, missing_skills}] }
 */
export async function rankResumes(jobDescriptionText, resumesList) {
  const response = await fetch(`${API_BASE_URL}/screening/rank`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      job_description: jobDescriptionText,
      resumes: resumesList,
    }),
  });

  if (!response.ok) {
    throw new Error(`Ranking failed with status ${response.status}`);
  }

  return response.json();
}

/**
 * Fetch full structured detail for one candidate by ID.
 * Returns: { id, filename, candidate_name, email, contact, address, summary, matching_skills, missing_skills, match_score }
 */
export async function getCandidateDetail(candidateId) {
  const response = await fetch(`${API_BASE_URL}/candidates/${candidateId}`);

  if (!response.ok) {
    throw new Error(`Failed to fetch candidate detail (status ${response.status})`);
  }

  return response.json();
}

/**
 * Get the CSV export download URL for the current shortlist.
 * Pass no arguments to export everyone, or an array of candidate IDs to export a subset.
 */
export function getExportUrl(candidateIds) {
  if (candidateIds && candidateIds.length > 0) {
    return `${API_BASE_URL}/export/shortlist?ids=${candidateIds.join(",")}`;
  }
  return `${API_BASE_URL}/export/shortlist`;
}

export async function getTopCandidates(limit = 50) {
  const response = await fetch(`${API_BASE_URL}/screening/top/${limit}`);

  if (!response.ok) {
    throw new Error(`Failed to fetch candidates (status ${response.status})`);
  }

  const data = await response.json();
  return data.data;
}

/**
 * Delete a candidate from the database by ID.
 */
export async function deleteCandidate(candidateId) {
  const response = await fetch(`${API_BASE_URL}/candidates/${candidateId}`, {
    method: "DELETE",
  });

  if (!response.ok) {
    throw new Error(`Failed to delete candidate (status ${response.status})`);
  }

  return response.json();
}