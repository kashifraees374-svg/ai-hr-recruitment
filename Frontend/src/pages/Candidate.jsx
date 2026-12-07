import { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { Mail, Phone, MapPin, ArrowLeft } from "lucide-react";
import { getCandidateDetail } from "../services/api";

function Candidate() {
  const { id } = useParams();
  const navigate = useNavigate();

  const [candidate, setCandidate] = useState(null);
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    async function fetchDetail() {
      try {
        const data = await getCandidateDetail(id);
        setCandidate(data);
      } catch (err) {
        setError(err.message);
      } finally {
        setIsLoading(false);
      }
    }
    fetchDetail();
  }, [id]);

  if (isLoading) {
    return (
      <div className="min-h-screen bg-[#F7F7F6] flex items-center justify-center">
        <p className="text-slate-400 text-sm">Loading candidate...</p>
      </div>
    );
  }

  if (error || !candidate) {
    return (
      <div className="min-h-screen bg-[#F7F7F6] flex flex-col items-center justify-center gap-4">
        <p className="text-slate-600">{error || "Candidate not found."}</p>
        <button
          onClick={() => navigate("/")}
          className="bg-[#6D28D9] text-white px-5 py-2.5 rounded-xl text-sm font-semibold transition-all hover:bg-[#5B21B6] hover:shadow-[0_4px_14px_rgba(109,40,217,0.35)]"
        >
          Go to upload
        </button>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-[#F7F7F6] p-6">
      <div className="max-w-3xl mx-auto">
        <button
          onClick={() => navigate(-1)}
          className="text-sm text-slate-500 hover:text-slate-900 mb-6 flex items-center gap-1.5 transition-colors group animate-fade-in-up"
        >
          <ArrowLeft className="w-4 h-4 transition-transform group-hover:-translate-x-0.5" />
          Back to results
        </button>

        <div
          className="bg-white rounded-2xl border border-slate-100 shadow-[0_4px_24px_-4px_rgba(0,0,0,0.06)] p-8 mb-5 animate-fade-in-up"
          style={{ animationDelay: "80ms" }}
        >
          <div className="flex items-center justify-between mb-1">
            <h1 className="font-[family-name:var(--font-display)] text-2xl font-bold text-slate-900">
              {candidate.candidate_name || candidate.filename}
            </h1>
            <span className="font-[family-name:var(--font-display)] text-2xl font-bold text-[#6D28D9]">
              {candidate.match_score}%
            </span>
          </div>
          <p className="text-sm text-slate-400 mb-5">{candidate.filename}</p>

          <div className="grid grid-cols-3 gap-6 text-sm mb-6 pb-6 border-b border-slate-100">
            <div className="flex items-start gap-2.5">
              <Mail className="w-4 h-4 text-[#6D28D9] mt-0.5 shrink-0" strokeWidth={1.8} />
              <div>
                <p className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider mb-1">
                  Email
                </p>
                <p className="text-slate-700 break-words">{candidate.email || "—"}</p>
              </div>
            </div>
            <div className="flex items-start gap-2.5">
              <Phone className="w-4 h-4 text-[#6D28D9] mt-0.5 shrink-0" strokeWidth={1.8} />
              <div>
                <p className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider mb-1">
                  Contact
                </p>
                <p className="text-slate-700">{candidate.contact || "—"}</p>
              </div>
            </div>
            <div className="flex items-start gap-2.5">
              <MapPin className="w-4 h-4 text-[#6D28D9] mt-0.5 shrink-0" strokeWidth={1.8} />
              <div>
                <p className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider mb-1">
                  Address
                </p>
                <p className="text-slate-700">{candidate.address || "—"}</p>
              </div>
            </div>
          </div>

          <div className="grid grid-cols-2 gap-6">
            <div>
              <p className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider mb-2.5">
                Matching skills
              </p>
              <div className="flex flex-wrap gap-1.5">
                {candidate.matching_skills.length > 0 ? (
                  candidate.matching_skills.map((skill) => (
                    <span
                      key={skill}
                      className="text-xs bg-green-50 text-green-700 px-2.5 py-1 rounded-full font-medium"
                    >
                      {skill}
                    </span>
                  ))
                ) : (
                  <span className="text-sm text-slate-400">None</span>
                )}
              </div>
            </div>

            <div>
              <p className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider mb-2.5">
                Missing skills
              </p>
              <div className="flex flex-wrap gap-1.5">
                {candidate.missing_skills.length > 0 ? (
                  candidate.missing_skills.map((skill) => (
                    <span
                      key={skill}
                      className="text-xs bg-red-50 text-red-600 px-2.5 py-1 rounded-full font-medium"
                    >
                      {skill}
                    </span>
                  ))
                ) : (
                  <span className="text-sm text-slate-400">None</span>
                )}
              </div>
            </div>
          </div>
        </div>

        <div
          className="bg-white rounded-2xl border border-slate-100 shadow-[0_4px_24px_-4px_rgba(0,0,0,0.06)] p-8 animate-fade-in-up"
          style={{ animationDelay: "160ms" }}
        >
          <p className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider mb-3">
            Summary
          </p>
          <p className="text-sm text-slate-700 leading-relaxed">
            {candidate.summary || "No summary available."}
          </p>
        </div>
      </div>
    </div>
  );
}

export default Candidate;