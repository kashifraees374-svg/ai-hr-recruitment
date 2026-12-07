import { useNavigate } from "react-router-dom";
import { Trash2 } from "lucide-react";
import { deleteCandidate } from "../services/api";

function CandidateCard({ candidate, rank, onDelete }) {
  const navigate = useNavigate();
  const isTop = rank === 1;

  async function handleDelete(event) {
    event.stopPropagation();
    if (
      !confirm(
        `Remove ${candidate.candidate_name || candidate.filename} from the list?`,
      )
    ) {
      return;
    }
    try {
      await deleteCandidate(candidate.id);
      if (onDelete) onDelete(candidate.id);
    } catch (err) {
      alert("Could not delete candidate: " + err.message);
    }
  }

  function handleClick() {
    navigate(`/candidate/${candidate.id}`);
  }

  return (
    <div
      onClick={handleClick}
      className={`bg-white rounded-2xl border p-5 cursor-pointer transition-all duration-200 hover:-translate-y-0.5 ${
        isTop
          ? "border-[#6D28D9]/30 shadow-[0_2px_12px_-2px_rgba(180,83,9,0.18)] hover:shadow-[0_8px_24px_-4px_rgba(180,83,9,0.25)]"
          : "border-slate-200 shadow-[0_1px_3px_rgba(0,0,0,0.04)] hover:shadow-[0_8px_20px_-6px_rgba(0,0,0,0.12)] hover:border-slate-300"
      }`}
    >
      <div className="flex items-start gap-4">
        <div
          className={`font-[family-name:var(--font-display)] font-bold text-lg w-10 h-10 rounded-full flex items-center justify-center shrink-0 transition-colors ${
            isTop ? "bg-[#6D28D9] text-white" : "bg-slate-100 text-slate-600"
          }`}
        >
          {rank}
        </div>

        <div className="flex-1 min-w-0">
          <div className="flex items-center justify-between gap-4 mb-2.5">
            <div className="flex items-center gap-2 min-w-0">
              <div className="min-w-0">
                <p className="font-semibold text-slate-900 truncate leading-snug">
                  {candidate.candidate_name || candidate.filename}
                </p>
                <p className="text-xs text-slate-400 truncate mt-0.5">
                  {candidate.filename}
                </p>
              </div>
              {isTop && (
                <span className="text-xs font-semibold text-[#6D28D9] bg-[#6D28D9]/10 px-2.5 py-1 rounded-full shrink-0">
                  Top match
                </span>
              )}
            </div>
            <div className="flex items-center gap-3 shrink-0">
              <p className="font-[family-name:var(--font-display)] font-bold text-xl text-slate-900">
                {candidate.match_score}%
              </p>
              {onDelete && (
                <button
                  onClick={handleDelete}
                  aria-label="Delete candidate"
                  className="p-1.5 rounded-lg text-slate-300 hover:text-red-600 hover:bg-red-50 transition-colors"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              )}
            </div>
          </div>

          <div className="h-2 bg-slate-100 rounded-full overflow-hidden mb-4">
            <div
              className={`h-full rounded-full transition-all duration-700 ease-out ${
                isTop ? "bg-[#6D28D9]" : "bg-[#6D28D9]"
              }`}
              style={{ width: `${Math.min(candidate.match_score, 100)}%` }}
            />
          </div>

          <div className="grid grid-cols-2 gap-4 text-sm pt-3 border-t border-slate-50">
            <div>
              <p className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider mb-1.5">
                Matching
              </p>
              <p className="text-green-700 leading-relaxed">
                {candidate.matching_skills.join(", ") || "—"}
              </p>
            </div>
            <div>
              <p className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider mb-1.5">
                Missing
              </p>
              <p className="text-red-600 leading-relaxed">
                {candidate.missing_skills.join(", ") || "—"}
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default CandidateCard;
