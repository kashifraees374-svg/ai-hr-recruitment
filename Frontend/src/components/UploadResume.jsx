function UploadResume({ count, onFilesChange }) {
  return (
    <div>
      <label className="block mb-2 text-sm font-semibold text-slate-700">
        Resumes
      </label>
      <label className="flex items-center justify-center gap-2 border-2 border-dashed border-slate-200 rounded-xl p-6 cursor-pointer transition-all duration-200 hover:border-[#6D28D9] hover:bg-[#6D28D9]/[0.03]">
        <input
          type="file"
          name="resumeFiles"
          accept=".pdf,.docx,.zip"
          multiple
          required
          className="hidden"
          onChange={(e) => onFilesChange(e.target.files.length)}
        />
        <span className={`text-sm ${count > 0 ? "text-slate-700 font-medium" : "text-slate-400"}`}>
          {count > 0
            ? `${count} file${count > 1 ? "s" : ""} selected`
            : "Click to choose PDF, DOCX, or a ZIP of resumes"}
        </span>
      </label>
    </div>
  );
}

export default UploadResume;