import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { FileText, Users, Trophy, Sparkles } from "lucide-react";
import {
  uploadJobDescription,
  uploadResumes,
  rankResumes,
} from "../services/api";
import UploadJob from "../components/UploadJob";
import UploadResume from "../components/UploadResume";
import Loader from "../components/Loader";

const steps = [
  { icon: FileText, label: "Upload job description", desc: "PDF or DOCX, one file" },
  { icon: Users, label: "Upload resumes", desc: "Multiple files or a ZIP" },
  { icon: Trophy, label: "Get ranked shortlist", desc: "Scored and sorted instantly" },
];

function Home() {
  const navigate = useNavigate();
  const [status, setStatus] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [jobFileName, setJobFileName] = useState("");
  const [resumeCount, setResumeCount] = useState(0);

  async function handleSubmit(event) {
    event.preventDefault();

    const jobFile = event.target.jobFile.files[0];
    const resumeFiles = event.target.resumeFiles.files;

    setIsLoading(true);
    setStatus("Reading job description...");

    try {
      const jobResult = await uploadJobDescription(jobFile);

      setStatus("Reading resumes...");
      const resumeResult = await uploadResumes(Array.from(resumeFiles));

      if (resumeResult.results.length === 0) {
        throw new Error(
          "None of the uploaded resumes could be read. " +
            resumeResult.failed.map((f) => `${f.filename}: ${f.reason}`).join("; "),
        );
      }

      setStatus("Scoring candidates...");
      const resumesForRanking = resumeResult.results.map((r) => ({
        filename: r.filename,
        text: r.text,
      }));
      const ranked = await rankResumes(jobResult.text, resumesForRanking);

      navigate("/results", {
        state: {
          rankedData: ranked,
          resumeTexts: resumeResult.results,
          failedUploads: resumeResult.failed,
        },
      });
    } catch (err) {
      let friendlyMessage = err.message;

      if (err.message.includes("Failed to fetch")) {
        friendlyMessage = "Could not reach the server. Make sure the backend is running.";
      } else if (err.message.includes("400")) {
        friendlyMessage = "One of the files may be an unsupported type. Please use PDF or DOCX.";
      } else if (err.message.includes("422")) {
        friendlyMessage = "A file couldn't be read. It may be corrupted or password-protected.";
      }

      setStatus(friendlyMessage);
      setIsLoading(false);
    }
  }

  return (
    <div className="min-h-screen bg-[#F7F7F6] grid md:grid-cols-2">
      {/* Left panel */}
      <div className="flex flex-col justify-center px-8 py-16 md:px-16 md:min-h-screen">
        <div className="max-w-md animate-fade-in-up">
          <div className="inline-flex items-center gap-2 text-xs font-semibold tracking-widest text-[#6D28D9] uppercase mb-4">
            <Sparkles className="w-4 h-4 animate-float" />
            Screening assistant
          </div>
          <h1 className="font-[family-name:var(--font-display)] text-5xl font-bold text-slate-900 leading-[1.1] mb-4">
            Rank candidates in seconds
          </h1>
          <p className="text-slate-500 mb-10 leading-relaxed">
            Upload a job description and a batch of resumes. Get a scored, ranked shortlist with matching and missing skills for every candidate.
          </p>

          <div className="space-y-5">
            {steps.map((step, i) => {
              const Icon = step.icon;
              return (
                <div
                  key={step.label}
                  className="flex items-center gap-4 animate-fade-in-up"
                  style={{ animationDelay: `${150 + i * 120}ms` }}
                >
                  <div className="w-11 h-11 rounded-xl bg-white border border-slate-100 shadow-[0_1px_3px_rgba(0,0,0,0.04)] flex items-center justify-center shrink-0">
                    <Icon className="w-5 h-5 text-[#6D28D9]" strokeWidth={1.8} />
                  </div>
                  <div>
                    <p className="text-sm font-semibold text-slate-800">{step.label}</p>
                    <p className="text-xs text-slate-400">{step.desc}</p>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </div>

      {/* Right panel */}
      <div className="flex items-center justify-center px-8 py-16 md:px-16 bg-white md:min-h-screen">
        <div
          className="w-full max-w-md animate-fade-in-up"
          style={{ animationDelay: "200ms" }}
        >
          <form onSubmit={handleSubmit} className="space-y-6">
            <UploadJob fileName={jobFileName} onFileChange={setJobFileName} />
            <UploadResume count={resumeCount} onFilesChange={setResumeCount} />

            <button
              type="submit"
              disabled={isLoading}
              className="w-full bg-[#6D28D9] text-white py-3.5 rounded-xl font-semibold text-sm tracking-wide transition-all duration-200 hover:bg-[#5B21B6] hover:shadow-[0_4px_14px_rgba(55,48,163,0.35)] disabled:bg-slate-300 disabled:cursor-not-allowed disabled:shadow-none"
            >
              {isLoading ? <Loader label={status || "Processing..."} /> : "Rank candidates"}
            </button>
          </form>

          {status && !isLoading && (
            <p className="mt-4 text-sm text-red-600 text-center">{status}</p>
          )}
        </div>
      </div>
    </div>
  );
}

export default Home;