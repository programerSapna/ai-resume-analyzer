import { useState } from "react";
import type { FormEvent } from "react";
import { useAppDispatch } from "../app/hooks";
import { runAnalyze } from "../features/candidate/analyzeThunks";

const CandidateForm = () => {
  const dispatch = useAppDispatch();

  const [query, setQuery] = useState("");
  const [mode, setMode] = useState("ats");
  const [resumeFile, setResumeFile] = useState<File | null>(null);
  const [jdFile, setJdFile] = useState<File | null>(null);

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();

    const formData = new FormData();
    formData.append("query", query || "Analyze");
    formData.append("mode", mode);

    if (resumeFile) formData.append("resume", resumeFile);
    if (jdFile) formData.append("jd", jdFile);

    dispatch(runAnalyze(formData));
  };

  return (
    <div className="bg-white rounded-2xl shadow-xl p-10 mt-10">

      <h1 className="text-3xl font-bold text-center text-gray-800 mb-8">
        AI Resume Analyzer
      </h1>

      <form onSubmit={handleSubmit} className="space-y-6">

        {/* Query Input */}
        <div>
          <label className="block text-sm font-semibold text-gray-700 mb-2">
            Query
          </label>

          <input
            type="text"
            placeholder="Ask something about the resume..."
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            className="w-full border border-gray-300 rounded-lg px-4 py-3 focus:ring-2 focus:ring-blue-500 outline-none"
          />

          {query && (
            <p className="text-sm text-green-600 mt-1">
              Typed: {query}
            </p>
          )}
        </div>

        {/* Mode Selection */}
        <div>
          <label className="block text-sm font-semibold text-gray-700 mb-2">
            Analysis Mode
          </label>

          <select
            value={mode}
            onChange={(e) => setMode(e.target.value)}
            className="w-full border border-gray-300 rounded-lg px-4 py-3"
          >
            <option value="ats">ATS Score</option>
            <option value="gap">Skill Gap Analysis</option>
            <option value="rewrite">Resume Rewrite</option>
            <option value="concise">Concise Answer</option>
            <option value="role">Role Prediction</option>
          </select>
        </div>

        {/* Resume Upload */}
        <div>
          <label className="block text-sm font-semibold text-gray-700 mb-2">
            Upload Resume
          </label>

          <input
            type="file"
            onChange={(e) => setResumeFile(e.target.files?.[0] || null)}
            className="w-full border border-gray-300 rounded-lg p-2"
          />

          {resumeFile && (
            <p className="text-sm text-blue-600 mt-1">
              Selected Resume: {resumeFile.name}
            </p>
          )}
        </div>

        {/* JD Upload */}
        <div>
          <label className="block text-sm font-semibold text-gray-700 mb-2">
            Upload Job Description
          </label>

          <input
            type="file"
            onChange={(e) => setJdFile(e.target.files?.[0] || null)}
            className="w-full border border-gray-300 rounded-lg p-2"
          />

          {jdFile && (
            <p className="text-sm text-blue-600 mt-1">
              Selected JD: {jdFile.name}
            </p>
          )}
        </div>

        {/* Submit Button */}
        <div className="text-center pt-4">
          <button
            type="submit"
            className="px-8 py-3 bg-black text-white rounded-lg hover:bg-gray-800 transition"
          >
            Analyze Resume
          </button>
        </div>

      </form>
    </div>
  );
};

export default CandidateForm;