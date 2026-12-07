function UploadJob({ fileName, onFileChange }) {
  return (
    <div>
      <label className="block mb-2 text-sm font-semibold text-slate-700">
        Job description
      </label>
      <label className="flex items-center justify-center gap-2 border-2 border-dashed border-slate-200 rounded-xl p-6 cursor-pointer transition-all duration-200 hover:border-[#6D28D9] hover:bg-[#6D28D9]/[0.03]">
        <input
          type="file"
          name="jobFile"
          accept=".pdf,.docx"
          required
          className="hidden"
          onChange={(e) => onFileChange(e.target.files[0]?.name || "")}
        />
        <span className={`text-sm ${fileName ? "text-slate-700 font-medium" : "text-slate-400"}`}>
          {fileName || "Click to choose a PDF or DOCX file"}
        </span>
      </label>
    </div>
  );
}

export default UploadJob;