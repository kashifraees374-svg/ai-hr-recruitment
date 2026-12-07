import { useLocation, useNavigate } from "react-router-dom";
import { Users, TrendingUp, Award } from "lucide-react";
import ResultTable from "../components/ResultTable";
import { getExportUrl } from "../services/api";

function computeStats(results) {
  if (results.length === 0) return null;
  const avgScore = results.reduce((sum, r) => sum + r.match_score, 0) / results.length;
  const skillCounts = {};
  results.forEach((r) => {
    r.matching_skills.forEach((s) => {
      skillCounts[s] = (skillCounts[s] || 0) + 1;
    });
  });
  const topSkill = Object.entries(skillCounts).sort((a, b) => b[1] - a[1])[0];
  return {
    avgScore: avgScore.toFixed(1),
    topSkill: topSkill ? topSkill[0] : "—",
  };
}

function StatCard({ icon: Icon, label, value, delay }) {
  return (
    <div
      className="bg-white rounded-2xl border border-slate-100 shadow-[0_1px_3px_rgba(0,0,0,0.04)] p-5 flex items-center gap-4 animate-fade-in-up"
      style={{ animationDelay: `${delay}ms` }}
    >
      <div className="w-10 h-10 rounded-xl bg-[#6D28D9]/10 flex items-center justify-center shrink-0">
        <Icon className="w-5 h-5 text-[#6D28D9]" strokeWidth={1.8} />
      </div>
      <div>
        <p className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider">{label}</p>
        <p className="text-lg font-bold text-slate-900">{value}</p>
      </div>
    </div>
  );
}

function Results() {
  const location = useLocation();
  const navigate = useNavigate();

  const rankedData = location.state?.rankedData;
  const failedUploads = location.state?.failedUploads || [];
  const stats = rankedData ? computeStats(rankedData.ranked_results) : null;

  if (!rankedData) {
    return (
      <div className="min-h-screen bg-[#F7F7F6] flex flex-col items-center justify-center gap-4">
        <p className="text-slate-600">No results to show. Please upload files first.</p>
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
      <div className="max-w-4xl mx-auto">
        <div className="flex justify-between items-end mb-6 animate-fade-in-up">
          <div>
            <p className="text-xs font-semibold tracking-widest text-[#6D28D9] uppercase mb-1">
              Shortlist
            </p>
            <h1 className="font-[family-name:var(--font-display)] text-3xl font-bold text-slate-900">
              {rankedData.total_resumes} candidate{rankedData.total_resumes !== 1 ? "s" : ""} ranked
            </h1>
          </div>
          <div className="flex gap-3">
            <a
              href={getExportUrl()}
              target="_blank"
              rel="noopener noreferrer"
              className="bg-[#6D28D9] text-white px-4 py-2.5 rounded-xl text-sm font-medium transition-all hover:bg-[#5B21B6] hover:shadow-[0_4px_14px_rgba(109,40,217,0.3)] flex items-center"
            >
              Export CSV
            </a>
            <button
              onClick={() => navigate("/")}
              className="bg-white border border-slate-200 px-4 py-2.5 rounded-xl text-sm font-medium text-slate-700 transition-all hover:border-slate-300 hover:shadow-[0_2px_8px_rgba(0,0,0,0.06)]"
            >
              New search
            </button>
          </div>
        </div>

        {stats && (
          <div className="grid grid-cols-3 gap-4 mb-6">
            <StatCard icon={Users} label="Candidates" value={rankedData.total_resumes} delay={80} />
            <StatCard icon={TrendingUp} label="Average score" value={`${stats.avgScore}%`} delay={140} />
            <StatCard icon={Award} label="Top skill" value={stats.topSkill} delay={200} />
          </div>
        )}

        {failedUploads.length > 0 && (
          <div className="bg-amber-50 border border-amber-100 rounded-2xl p-4 mb-6 animate-fade-in-up">
            <p className="text-sm font-semibold text-amber-800 mb-1.5">
              {failedUploads.length} file{failedUploads.length > 1 ? "s" : ""} could not be processed
            </p>
            <ul className="text-sm text-amber-700 space-y-1">
              {failedUploads.map((f) => (
                <li key={f.filename}>
                  <span className="font-medium">{f.filename}</span> — {f.reason}
                </li>
              ))}
            </ul>
          </div>
        )}

        <ResultTable rankedResults={rankedData.ranked_results} />
      </div>
    </div>
  );
}

export default Results;