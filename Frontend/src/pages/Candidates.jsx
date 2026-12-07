import { useEffect, useState } from "react";
import { Users, TrendingUp, Award } from "lucide-react";
import CandidateCard from "../components/CandidateCard";
import { getTopCandidates } from "../services/api";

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

function Candidates() {
  const [candidates, setCandidates] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function fetchCandidates() {
      try {
        const data = await getTopCandidates(50);
        setCandidates(data);
      } catch (err) {
        setError(err.message);
      } finally {
        setIsLoading(false);
      }
    }
    fetchCandidates();
  }, []);

  const stats = computeStats(candidates);

  if (isLoading) {
    return (
      <div className="min-h-screen bg-[#F7F7F6] flex items-center justify-center">
        <p className="text-slate-400 text-sm">Loading candidates...</p>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-[#F7F7F6] p-6">
      <div className="max-w-4xl mx-auto">
        <div className="mb-6 animate-fade-in-up">
          <p className="text-xs font-semibold tracking-widest text-[#6D28D9] uppercase mb-1">
            Database
          </p>
          <h1 className="font-[family-name:var(--font-display)] text-3xl font-bold text-slate-900">
            All candidates
          </h1>
          <p className="text-slate-500 mt-1 text-sm">
            Everyone currently stored from your last screening run.
          </p>
        </div>

        {error && <p className="text-sm text-red-600 mb-6">{error}</p>}

        {stats && (
          <div className="grid grid-cols-3 gap-4 mb-6">
            <StatCard icon={Users} label="Candidates" value={candidates.length} delay={80} />
            <StatCard icon={TrendingUp} label="Average score" value={`${stats.avgScore}%`} delay={140} />
            <StatCard icon={Award} label="Top skill" value={stats.topSkill} delay={200} />
          </div>
        )}

        {!error && candidates.length === 0 && (
          <div className="bg-white rounded-2xl border border-slate-100 shadow-sm p-10 text-center">
            <p className="text-slate-500 text-sm">
              No candidates yet. Run a screening from the Home page first.
            </p>
          </div>
        )}

        <div className="space-y-3">
          {candidates.map((candidate, index) => (
            <div
              key={candidate.id}
              className="animate-fade-in-up"
              style={{ animationDelay: `${260 + index * 60}ms` }}
            >
              <CandidateCard
                candidate={candidate}
                rank={index + 1}
                onDelete={(deletedId) =>
                  setCandidates((prev) => prev.filter((c) => c.id !== deletedId))
                }
              />
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

export default Candidates;