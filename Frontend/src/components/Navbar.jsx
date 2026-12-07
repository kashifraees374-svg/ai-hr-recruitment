import { NavLink } from "react-router-dom";
import { Plus } from "lucide-react";

function Logomark() {
  return (
    <svg width="34" height="34" viewBox="0 0 30 30" fill="none">
      <rect x="4" y="2" width="18" height="24" rx="3" fill="#1E1B4B" />
      <rect x="8" y="7" width="10" height="1.6" rx="0.8" fill="#C7D2FE" />
      <rect x="8" y="11" width="10" height="1.6" rx="0.8" fill="#C7D2FE" />
      <rect x="8" y="15" width="6" height="1.6" rx="0.8" fill="#C7D2FE" />
      <line
        x1="2"
        y1="20"
        x2="24"
        y2="4"
        stroke="#6D28D9"
        strokeWidth="2"
        strokeLinecap="round"
      />
      <circle cx="23" cy="21" r="6" fill="#5B21B6" />
      <path
        d="M20.3 21.2l1.8 1.8 3.2-3.6"
        stroke="white"
        strokeWidth="1.6"
        strokeLinecap="round"
        strokeLinejoin="round"
        fill="none"
      />
    </svg>
  );
}

function Navbar() {
  return (
    <nav className="sticky top-0 z-50 border-b border-slate-100 bg-white/90 backdrop-blur-md">
      <div className="flex h-[68px] items-center justify-between px-6">
        <NavLink to="/" className="flex items-center gap-3 shrink-0 group">
          <div className="transition-transform duration-200 group-hover:scale-105">
            <Logomark />
          </div>
          <div className="leading-none">
            <p className="font-[family-name:var(--font-display)] font-bold text-[15px] tracking-tight text-slate-900">
              AI Resume Screening
            </p>
            <p className="text-[11px] text-slate-400 font-medium mt-0.5">
              Screening assistant
            </p>
          </div>
        </NavLink>

        <div className="flex items-center gap-6">
          <NavLink
            to="/candidates"
            className={({ isActive }) =>
              `text-sm font-medium transition-colors ${
                isActive
                  ? "text-slate-900"
                  : "text-slate-500 hover:text-slate-900"
              }`
            }
          >
            Candidates
          </NavLink>

          <NavLink
            to="/"
            className="flex items-center gap-1.5 px-4 py-2.5 rounded-xl bg-[#6D28D9] text-white text-sm font-medium transition-all duration-200 hover:bg-[#5B21B6] hover:shadow-[0_4px_14px_rgba(55,48,163,0.35)]"
          >
            <Plus className="w-4 h-4" strokeWidth={2.5} />
            New search
          </NavLink>
        </div>
      </div>
    </nav>
  );
}

export default Navbar;