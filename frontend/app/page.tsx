"use client";

import { ChangeEvent, useState } from "react";

import {
  API_BASE,
  MAX_FILE_SIZE_MB,
  MAX_UPLOAD_FILES,
  downloadBlob,
  requestJson,
  type GenerationSummary,
  type Question,
} from "@/lib/api";

type UploadPayload = {
  session_id?: string;
  documents?: { filename: string; status: string; message?: string }[];
};

type AnalysisPayload = {
  subject?: string;
  specialization?: string | null;
  subject_source?: string;
  warnings?: string[];
};

type GenerationPayload = GenerationSummary & {
  generated_count?: number;
  questions?: Question[];
  subject?: string;
  specialization?: string;
  warnings?: string[];
};

export default function Home() {
  // Empty by design: subject/specialization are auto-detected from the
  // uploaded PDF (analysis) unless the user types them manually.
  const [subject, setSubject] = useState("");
  const [academicLevel, setAcademicLevel] = useState("undergraduate");
  const [specialization, setSpecialization] = useState("");
  const [detectedInfo, setDetectedInfo] = useState<{ subject?: string; specialization?: string | null; subject_source?: string } | null>(null);
  const [difficultyLevel, setDifficultyLevel] = useState(3);
  const [questionType, setQuestionType] = useState("both");
  const [generationMode, setGenerationMode] = useState("both");
  const [questionCount, setQuestionCount] = useState(10);
  const [documents, setDocuments] = useState<File[]>([]);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [questions, setQuestions] = useState<Question[]>([]);
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");
  const [summary, setSummary] = useState<GenerationSummary>({});

  // Examination Format & University Paper Settings
  const [examType, setExamType] = useState<"standard" | "major" | "minor">("major");
  const [courseWork, setCourseWork] = useState("B.Tech.");
  const [branch, setBranch] = useState("Computer Science and Engineering");
  const [subjectCode, setSubjectCode] = useState("BCS 101");
  const [semester, setSemester] = useState("Even Semester 2026-2027");
  const [year, setYear] = useState("II");
  const [academicSession, setAcademicSession] = useState("2026-2027");
  const [credits, setCredits] = useState("");

  const COURSES_WITHOUT_BRANCH = [
    "BBA", "BCA", "MBA", "MCA", "B.Com.", "B.Com", "BA", "B.A.", "B.Sc.", "B.Sc", "B.Ed.", "LLB", "LL.B."
  ];

  const checkCourseHasBranch = (course: string): boolean => {
    if (!course) return true;
    const clean = course.trim().toUpperCase().replace(/\./g, "").replace(/\s+/g, "");
    return !COURSES_WITHOUT_BRANCH.some((nb) => {
      const norm = nb.toUpperCase().replace(/\./g, "").replace(/\s+/g, "");
      return clean === norm || clean.startsWith(norm);
    });
  };

  const handleCourseWorkChange = (newCourse: string) => {
    setCourseWork(newCourse);
    if (!checkCourseHasBranch(newCourse)) {
      setBranch("");
    } else if (!branch) {
      setBranch("Computer Science and Engineering");
    }
  };

  const applyExamPreset = (presetType: "standard" | "major" | "minor") => {
    setExamType(presetType);
    if (presetType === "major") {
      setQuestionCount(19);
      setQuestionType("descriptive");
      setDifficultyLevel(3);
      setGenerationMode("both");
      if (!subjectCode || subjectCode === "BCS 101" || subjectCode === "MCS 160A" || subjectCode === "BBA 101") {
        setSubjectCode(courseWork.includes("M.Tech") ? "MCS 160A" : courseWork.includes("BBA") ? "BBA 101" : "BCS 101");
      }
      setMessage("Configured settings for Major Examination: 19 questions (Units I-IV), Descriptive format, 50 Marks structure.");
    } else if (presetType === "minor") {
      setQuestionCount(12);
      setQuestionType("descriptive");
      setDifficultyLevel(3);
      setGenerationMode("both");
      if (!subjectCode || subjectCode === "BCS 101" || subjectCode === "MCS 160A" || subjectCode === "BBA 101") {
        setSubjectCode(courseWork.includes("M.Tech") ? "MCS 160A" : courseWork.includes("BBA") ? "BBA 101" : "BCS 101");
      }
      setMessage("Configured settings for Minor Examination: 12 questions (Q1-Q3 with Compulsory Part A), 30 Marks structure.");
    } else {
      setQuestionCount(10);
      setQuestionType("both");
      setMessage("Reset to Standard Practice Bank settings.");
    }
  };

  const handleFiles = (event: ChangeEvent<HTMLInputElement>) => {
    const files = Array.from(event.target.files ?? []);
    setDocuments(files.slice(0, MAX_UPLOAD_FILES));
  };

  const uploadDocuments = async () => {
    if (!documents.length) {
      setMessage("Please select at least one PDF or DOCX file.");
      return;
    }
    const oversize = documents.filter((file) => file.size > MAX_FILE_SIZE_MB * 1024 * 1024);
    if (oversize.length) {
      setMessage(
        `${oversize.map((file) => file.name).join(", ")} exceeds the ${MAX_FILE_SIZE_MB} MB per-file limit.`,
      );
      return;
    }

    setLoading(true);
    setMessage("");
    try {
      const formData = new FormData();
      documents.forEach((file) => formData.append("files", file, file.name));
      const payload = await requestJson<UploadPayload>("/documents/upload", {
        method: "POST",
        body: formData,
      });
      const results = payload.documents ?? [];
      const succeeded = results.filter((d) => d.status === "uploaded");
      const failed = results.filter((d) => d.status !== "uploaded");
      if (succeeded.length) {
        setSessionId(payload.session_id ?? null);
        setDetectedInfo(null);
        setQuestions([]);
        setSummary({});
      }
      if (!succeeded.length) {
        const reasons = failed.map((d) => `${d.filename}: ${d.message ?? "rejected"}`).join("; ");
        throw new Error(reasons || "All files were rejected by the server.");
      }
      setMessage(
        `Uploaded ${succeeded.length} document(s).` +
          (failed.length ? ` Skipped ${failed.length}: ${failed.map((d) => `${d.filename} (${d.message ?? "rejected"})`).join("; ")}` : "")
      );
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Upload failed.");
    } finally {
      setLoading(false);
    }
  };

  const analyzeDocuments = async () => {
    if (!sessionId) {
      setMessage("Upload documents before analysis.");
      return;
    }

    setLoading(true);
    try {
      // Send trimmed human entry only; empty strings are omitted so the
      // backend auto-detects subject/specialization from the PDF text.
      const body: Record<string, string> = { academic_level: academicLevel };
      if (subject.trim()) body.subject = subject.trim();
      if (specialization.trim()) body.specialization = specialization.trim();
      const payload = await requestJson<AnalysisPayload>(`/sessions/${sessionId}/analyze`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });
      // Auto-fill empty fields from PDF detection; never overwrite human entry.
      if (!subject.trim() && payload.subject) setSubject(payload.subject);
      if (!specialization.trim() && payload.specialization) setSpecialization(payload.specialization);
      setDetectedInfo({
        subject: payload.subject,
        specialization: payload.specialization ?? null,
        subject_source: payload.subject_source,
      });
      const specText = payload.specialization ? ` · Specialization: ${payload.specialization}` : "";
      const sourceText =
        payload.subject_source === "manual"
          ? " (manual entry)"
          : payload.subject_source === "auto_detected"
            ? " (auto-detected from PDF)"
            : payload.subject_source === "filename"
              ? " (auto-detected from filename)"
              : " (no subject detected — type one manually)";
      const warnings: string[] = Array.isArray(payload.warnings)
        ? payload.warnings.filter((w: unknown): w is string => Boolean(w))
        : [];
      setMessage(
        `Analysis complete: ${payload.subject}${specText}${sourceText}.` +
          (warnings.length ? ` Warning: ${warnings.join(" ")}` : "")
      );
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Analysis failed.");
    } finally {
      setLoading(false);
    }
  };

  const generateQuestions = async () => {
    if (!sessionId) {
      setMessage("Create a session via upload first.");
      return;
    }

    setLoading(true);
    try {
      // Conditions sent to the backend — backend blueprints enforce them:
      // difficulty_levels -> exact difficulty per question,
      // question_types -> only these types are generated,
      // generation_mode -> similar / conceptual / both.
      const trimmedSubject = subject.trim();
      const trimmedSpec = specialization.trim();
      const payload = await requestJson<GenerationPayload>(`/sessions/${sessionId}/generate`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          academic_level: academicLevel,
          ...(trimmedSubject ? { subject: trimmedSubject } : {}),
          ...(trimmedSpec ? { specialization: trimmedSpec } : {}),
          difficulty_levels: [difficultyLevel],
          question_types: questionType === "both" ? ["mcq", "descriptive"] : [questionType],
          generation_mode: generationMode,
          question_count: Number(questionCount),
        }),
      });
      const generated: Question[] = payload.questions ?? [];
      setQuestions(generated);
      setSummary(payload);
      // Keep empty fields in sync with what the backend resolved (PDF detect).
      if (!trimmedSubject && payload.subject) setSubject(payload.subject);
      if (!trimmedSpec && payload.specialization) setSpecialization(payload.specialization);
      // Verify conditions client-side so mismatches are visible immediately.
      const badDifficulty = generated.filter((q) => q.difficulty !== difficultyLevel);
      const expectedTypes = questionType === "both" ? ["mcq", "descriptive"] : [questionType];
      const badType = generated.filter((q) => !expectedTypes.includes(q.question_type));
      const warnings: string[] = [];
      if (badDifficulty.length) warnings.push(`${badDifficulty.length} question(s) differ from difficulty ${difficultyLevel}`);
      if (badType.length) warnings.push(`${badType.length} question(s) differ from type ${questionType}`);
      const serverWarnings = (payload.warnings ?? []).filter(Boolean);
      if (serverWarnings.length) warnings.push(...serverWarnings);
      const resolvedText = `Subject: ${payload.subject ?? trimmedSubject ?? "auto"}${payload.specialization ? ` · Specialization: ${payload.specialization}` : ""}`;
      setMessage(
        `Generated ${payload.generated_count ?? 0} questions (${resolvedText}; difficulty ${difficultyLevel}; type ${questionType}; mode ${generationMode}).` +
          (warnings.length ? ` Warning: ${warnings.join("; ")}.` : "")
      );
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Generation failed.");
    } finally {
      setLoading(false);
    }
  };

  const downloadPdf = async (includeAnswers: boolean, includeExplanations = false) => {
    if (!sessionId) {
      setMessage("Please upload documents and generate questions first.");
      return;
    }
    setLoading(true);
    try {
      const trimmedSubject = subject.trim();
      const response = await fetch(`${API_BASE}/sessions/${sessionId}/export-pdf`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          include_answers: includeAnswers,
          include_explanations: includeExplanations,
          show_difficulty: true,
          group_by_topic: true,
          exam_type: examType,
          course_work: courseWork.trim(),
          branch: branch.trim(),
          subject_name: trimmedSubject || "Subject",
          subject_code: subjectCode.trim(),
          semester: semester.trim(),
          year: year.trim(),
          academic_session: academicSession.trim(),
          credits: credits.trim(),
        }),
      });
      if (!response.ok) {
        let errDetail = "PDF export failed.";
        try {
          const errJson = await response.json();
          if (errJson?.detail) errDetail = String(errJson.detail);
        } catch {
          // ignore
        }
        setMessage(`PDF export failed: ${errDetail}`);
        return;
      }
      const blob = await response.blob();
      let defaultFilename = includeAnswers ? "QGENIX-questions-and-answers.pdf" : "QGENIX-questions.pdf";
      const cleanCourse = courseWork.replace(/[^a-zA-Z0-9_-]/g, "") || "Course";
      if (examType === "major") {
        defaultFilename = includeAnswers
          ? `${cleanCourse}-Major-Exam-with-Evaluation-Scheme.pdf`
          : `${cleanCourse}-Major-Exam-Question-Paper.pdf`;
      } else if (examType === "minor") {
        defaultFilename = includeAnswers
          ? `${cleanCourse}-Minor-Exam-with-Solutions.pdf`
          : `${cleanCourse}-Minor-Exam-Question-Paper.pdf`;
      }
      downloadBlob(blob, defaultFilename);
      setMessage(`Successfully downloaded ${defaultFilename}`);
    } catch (err) {
      setMessage(err instanceof Error ? err.message : "PDF download failed.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="min-h-screen bg-slate-100 p-6 text-slate-900">
      <div className="mx-auto max-w-6xl space-y-6">
        <header className="rounded-2xl bg-white p-6 shadow-sm ring-1 ring-slate-200">
          <p className="text-sm font-semibold uppercase tracking-[0.2em] text-emerald-700">QGENIX</p>
          <h1 className="mt-3 text-3xl font-bold">Question Bank Generator</h1>
        </header>

        <section className="grid gap-6 lg:grid-cols-2">
          <div className="rounded-2xl bg-white p-6 shadow-sm ring-1 ring-slate-200">
            <h2 className="text-xl font-semibold">Upload documents</h2>
            <label htmlFor="doc-upload" className="mt-4 flex cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed border-slate-300 bg-slate-50 p-8 text-center">
              <span className="text-sm font-medium text-slate-700">Choose up to {MAX_UPLOAD_FILES} PDF or DOCX files</span>
              <span className="mt-1 text-xs text-slate-500">Click here to browse files</span>
              <input id="doc-upload" type="file" accept=".pdf,.docx" multiple className="sr-only" onChange={handleFiles} />
            </label>
            <div className="mt-4 space-y-2 text-sm text-slate-600">
              {documents.length ? documents.map((file, index) => <div key={`${file.name}-${file.size}-${index}`}>{file.name}</div>) : <div>No files selected</div>}
            </div>
            <div className="mt-4 flex flex-wrap items-center gap-4">
              <button
                className="rounded-lg bg-emerald-600 px-4 py-2 font-medium text-white hover:bg-emerald-700 disabled:opacity-60"
                onClick={uploadDocuments}
                disabled={loading}
              >
                {loading ? "Working..." : "Upload documents"}
              </button>
              <span className="text-xs text-slate-500">Max {MAX_FILE_SIZE_MB} MB per file</span>
            </div>
          </div>

          <div className="rounded-2xl bg-white p-6 shadow-sm ring-1 ring-slate-200">
            <h2 className="text-xl font-semibold">Configuration</h2>
            <div className="mt-4 grid gap-4 sm:grid-cols-2">
              <label className="flex flex-col gap-2 text-sm font-medium">
                Subject <span className="text-xs font-normal text-slate-500">(leave empty to auto-detect from PDF)</span>
                <input
                  value={subject}
                  onChange={(e) => setSubject(e.target.value)}
                  placeholder="e.g. Thermodynamics — auto-detected if empty"
                  className="rounded-lg border border-slate-300 px-3 py-2"
                />
              </label>
              <label className="flex flex-col gap-2 text-sm font-medium">
                Academic level
                <select value={academicLevel} onChange={(e) => setAcademicLevel(e.target.value)} className="rounded-lg border border-slate-300 px-3 py-2">
                  <option value="undergraduate">Undergraduate</option>
                  <option value="postgraduate">Postgraduate</option>
                  <option value="mixed">Mixed</option>
                </select>
              </label>
              <label className="flex flex-col gap-2 text-sm font-medium sm:col-span-2">
                Specialization <span className="text-xs font-normal text-slate-500">(leave empty to auto-detect from PDF)</span>
                <input
                  value={specialization}
                  onChange={(e) => setSpecialization(e.target.value)}
                  placeholder="e.g. Heat Transfer — auto-detected if empty"
                  className="rounded-lg border border-slate-300 px-3 py-2"
                />
              </label>
              {detectedInfo?.subject ? (
                <div className="rounded-lg bg-emerald-50 px-3 py-2 text-xs text-emerald-800 sm:col-span-2">
                  Detected from PDF — Subject: {detectedInfo.subject}
                  {detectedInfo.specialization ? ` · Specialization: ${detectedInfo.specialization}` : " · Specialization: (none detected — you can type one)"}
                </div>
              ) : null}
              <label className="flex flex-col gap-2 text-sm font-medium">
                Difficulty level <span className="text-xs font-normal text-slate-500">(all questions use this level)</span>
                <select value={difficultyLevel} onChange={(e) => setDifficultyLevel(Number(e.target.value))} className="rounded-lg border border-slate-300 px-3 py-2">
                  <option value={1}>1 - Very Easy</option>
                  <option value={2}>2 - Easy</option>
                  <option value={3}>3 - Medium</option>
                  <option value={4}>4 - Hard</option>
                  <option value={5}>5 - Very Hard</option>
                </select>
              </label>
              <label className="flex flex-col gap-2 text-sm font-medium">
                Question count
                <input type="number" min={1} max={200} value={questionCount} onChange={(e) => setQuestionCount(Math.min(200, Math.max(1, Number(e.target.value))))} className="rounded-lg border border-slate-300 px-3 py-2" />
              </label>
              <div className="flex flex-wrap gap-2 sm:col-span-2">
                {[10, 25, 50, 100, 150, 200].map((count) => <button key={count} type="button" className="rounded border border-slate-300 px-2 py-1 text-xs" onClick={() => setQuestionCount(count)}>{count}</button>)}
              </div>
              <label className="flex flex-col gap-2 text-sm font-medium sm:col-span-2">
                Question type <span className="text-xs font-normal text-slate-500">(only these types are generated)</span>
                <select value={questionType} onChange={(e) => setQuestionType(e.target.value)} className="rounded-lg border border-slate-300 px-3 py-2">
                  <option value="mcq">MCQ</option>
                  <option value="descriptive">Descriptive</option>
                  <option value="multiple_select">Multiple select</option>
                  <option value="true_false">True / False</option>
                  <option value="short_answer">Short answer</option>
                  <option value="numerical">Numerical</option>
                  <option value="scenario_based">Scenario based</option>
                  <option value="coding">Coding</option>
                  <option value="both">Both (MCQ + Descriptive)</option>
                </select>
              </label>
              <label className="flex flex-col gap-2 text-sm font-medium sm:col-span-2">
                Generation mode <span className="text-xs font-normal text-slate-500">(similar = from source, conceptual = new situation)</span>
                <select value={generationMode} onChange={(e) => setGenerationMode(e.target.value)} className="rounded-lg border border-slate-300 px-3 py-2">
                  <option value="similar">Similar</option>
                  <option value="conceptual">Conceptual</option>
                  <option value="both">Both</option>
                </select>
              </label>
            </div>
          </div>
        </section>

        {/* University Examination & Paper Format Settings */}
        <section className="rounded-2xl bg-white p-6 shadow-sm ring-1 ring-slate-200">
          <div className="flex flex-wrap items-center justify-between gap-4 border-b border-slate-100 pb-4">
            <div>
              <div className="flex items-center gap-2">
                <span className="flex h-7 w-7 items-center justify-center rounded-lg bg-indigo-100 text-sm font-bold text-indigo-700">
                  🏛️
                </span>
                <h2 className="text-xl font-semibold text-slate-900">University Examination Paper Format</h2>
              </div>
              <p className="mt-1 text-xs text-slate-500">
                Generate official examination papers with Roll Number boxes, course work, subject code, and branch in university formats.
              </p>
            </div>

            {/* Exam Mode Segmented Toggle */}
            <div className="inline-flex rounded-xl bg-slate-100 p-1 text-xs sm:text-sm font-medium">
              <button
                type="button"
                onClick={() => applyExamPreset("major")}
                className={`rounded-lg px-3.5 py-1.5 transition ${
                  examType === "major"
                    ? "bg-white text-indigo-700 shadow-sm font-semibold"
                    : "text-slate-600 hover:text-slate-900"
                }`}
              >
                🎓 Major Exam (50M / 3Hr)
              </button>
              <button
                type="button"
                onClick={() => applyExamPreset("minor")}
                className={`rounded-lg px-3.5 py-1.5 transition ${
                  examType === "minor"
                    ? "bg-white text-emerald-700 shadow-sm font-semibold"
                    : "text-slate-600 hover:text-slate-900"
                }`}
              >
                📋 Minor Exam (30M / 2Hr)
              </button>
              <button
                type="button"
                onClick={() => applyExamPreset("standard")}
                className={`rounded-lg px-3.5 py-1.5 transition ${
                  examType === "standard"
                    ? "bg-white text-slate-900 shadow-sm font-semibold"
                    : "text-slate-600 hover:text-slate-900"
                }`}
              >
                📄 Standard Practice Bank
              </button>
            </div>
          </div>

          {examType !== "standard" ? (
            <div className="mt-5 space-y-5">
              {/* Exam Format Highlight Banner */}
              <div
                className={`rounded-xl p-4 text-xs leading-relaxed ${
                  examType === "major"
                    ? "bg-indigo-50/80 border border-indigo-100 text-indigo-950"
                    : "bg-emerald-50/80 border border-emerald-100 text-emerald-950"
                }`}
              >
                {examType === "major" ? (
                  <div>
                    <span className="font-bold text-indigo-900">Major Exam Format (Outcome-Based Education / OBE):</span>{" "}
                    Produces the official examination paper with Roll Number boxes <span className="font-mono bg-white px-1.5 py-0.5 rounded border border-indigo-200">[ ][ ][ ][ ][ ][ ][ ][ ][ ][ ]</span>, Sub Code, Course Work (Credits), Year/Sem, and a 7-column OBE Table (<em>Q. No., Questions, Marks, CO, BL, PO, PI Code</em>).
                    Sections include <strong>Q1</strong>: 7 parts @ 2 Marks (Attempt any 5 = 10M), and <strong>Q2–Q5</strong>: 3 parts @ 5 Marks each (Attempt any 2 = 10M each). Total = <strong>50 Marks, 3 Hours</strong>.
                  </div>
                ) : (
                  <div>
                    <span className="font-bold text-emerald-900">Minor Exam Format (Continuous Evaluation):</span>{" "}
                    Produces the official test format with Subject Code on the top left, Roll No boxes <span className="font-mono bg-white px-1.5 py-0.5 rounded border border-emerald-200">[ ][ ][ ][ ][ ][ ][ ][ ][ ][ ]</span> on top right, centered Course Work, Semester, Session, and Bold Subject Title.
                    Sections include <strong>Q1, Q2, Q3</strong> each with <strong>Part (A) compulsory (4 Marks)</strong> and 3 optional parts @ 3 Marks (Attempt any 2 = 6 Marks). Total = <strong>30 Marks, 2 Hours</strong>.
                  </div>
                )}
              </div>

              {/* Form Input Grid */}
              <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
                {/* Course Work */}
                <div className={`flex flex-col gap-1.5 text-sm font-medium ${!checkCourseHasBranch(courseWork) ? "sm:col-span-2" : ""}`}>
                  <label className="text-slate-700">Course Work / Degree</label>
                  <input
                    value={courseWork}
                    onChange={(e) => handleCourseWorkChange(e.target.value)}
                    placeholder="e.g. B.Tech., M.Tech., BBA, BCA, MBA"
                    className="rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none"
                  />
                  <div className="flex flex-wrap gap-1 text-[11px]">
                    {["B.Tech.", "M.Tech.", "BBA", "BCA", "MBA", "MCA", "B.Com.", "B.Sc."].map((cw) => (
                      <button
                        key={cw}
                        type="button"
                        onClick={() => {
                          handleCourseWorkChange(cw);
                          if (cw === "M.Tech." && (!subjectCode || subjectCode === "BCS 101" || subjectCode === "BBA 101")) setSubjectCode("MCS 160A");
                          if (cw === "B.Tech." && (!subjectCode || subjectCode === "MCS 160A" || subjectCode === "BBA 101")) setSubjectCode("BCS 101");
                          if (cw === "BBA" && (!subjectCode || subjectCode === "BCS 101" || subjectCode === "MCS 160A")) setSubjectCode("BBA 101");
                          if (cw === "BCA" && (!subjectCode || subjectCode === "BCS 101" || subjectCode === "MCS 160A")) setSubjectCode("BCA 101");
                          if (cw === "MBA" && (!subjectCode || subjectCode === "BCS 101" || subjectCode === "MCS 160A")) setSubjectCode("MBA 101");
                        }}
                        className={`rounded px-1.5 py-0.5 transition ${
                          courseWork === cw
                            ? "bg-indigo-600 text-white font-medium"
                            : "bg-slate-100 text-slate-600 hover:bg-slate-200"
                        }`}
                      >
                        {cw}
                      </button>
                    ))}
                  </div>
                </div>

                {/* Subject Code */}
                <div className={`flex flex-col gap-1.5 text-sm font-medium ${!checkCourseHasBranch(courseWork) ? "sm:col-span-2" : ""}`}>
                  <label className="text-slate-700">Subject Code</label>
                  <input
                    value={subjectCode}
                    onChange={(e) => setSubjectCode(e.target.value)}
                    placeholder="e.g. BCS 101, MCS 160A, BBA 101, KCS 501"
                    className="rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none"
                  />
                  <div className="flex flex-wrap gap-1 text-[11px]">
                    {["BCS 101", "MCS 160A", "BBA 101", "BCA 101", "MBA 101", "BCS 201"].map((sc) => (
                      <button
                        key={sc}
                        type="button"
                        onClick={() => setSubjectCode(sc)}
                        className={`rounded px-1.5 py-0.5 transition ${
                          subjectCode === sc
                            ? "bg-indigo-600 text-white font-medium"
                            : "bg-slate-100 text-slate-600 hover:bg-slate-200"
                        }`}
                      >
                        {sc}
                      </button>
                    ))}
                  </div>
                </div>

                {/* Branch / Department (Only shown when applicable for the course) */}
                {checkCourseHasBranch(courseWork) ? (
                  <div className="flex flex-col gap-1.5 text-sm font-medium sm:col-span-2">
                    <label className="text-slate-700">Branch / Department</label>
                    <input
                      value={branch}
                      onChange={(e) => setBranch(e.target.value)}
                      placeholder="e.g. Computer Science and Engineering"
                      className="rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none"
                    />
                    <div className="flex flex-wrap gap-1 text-[11px]">
                      {[
                        "Computer Science and Engineering",
                        "Information Technology",
                        "Electronics & Comm. Engg.",
                        "Mechanical Engineering",
                        "Civil Engineering",
                      ].map((br) => (
                        <button
                          key={br}
                          type="button"
                          onClick={() => setBranch(br)}
                          className={`rounded px-1.5 py-0.5 transition ${
                            branch === br
                              ? "bg-indigo-600 text-white font-medium"
                              : "bg-slate-100 text-slate-600 hover:bg-slate-200"
                          }`}
                        >
                          {br}
                        </button>
                      ))}
                    </div>
                  </div>
                ) : null}

                {/* Semester */}
                <div className="flex flex-col gap-1.5 text-sm font-medium">
                  <label className="text-slate-700">Semester</label>
                  <input
                    value={semester}
                    onChange={(e) => setSemester(e.target.value)}
                    placeholder="e.g. Even Semester 2026-2027, SEM II"
                    className="rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none"
                  />
                  <div className="flex flex-wrap gap-1 text-[11px]">
                    {["Even Semester 2026-2027", "Odd Semester 2026-2027", "SEM II", "SEM IV", "SEM VI"].map((sem) => (
                      <button
                        key={sem}
                        type="button"
                        onClick={() => setSemester(sem)}
                        className={`rounded px-1.5 py-0.5 transition ${
                          semester === sem
                            ? "bg-indigo-600 text-white font-medium"
                            : "bg-slate-100 text-slate-600 hover:bg-slate-200"
                        }`}
                      >
                        {sem}
                      </button>
                    ))}
                  </div>
                </div>

                {/* Year */}
                <div className="flex flex-col gap-1.5 text-sm font-medium">
                  <label className="text-slate-700">Year</label>
                  <input
                    value={year}
                    onChange={(e) => setYear(e.target.value)}
                    placeholder="e.g. II, First Year, Second Year"
                    className="rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none"
                  />
                  <div className="flex flex-wrap gap-1 text-[11px]">
                    {["I", "II", "III", "IV", "First Year", "Second Year", "Third Year"].map((yr) => (
                      <button
                        key={yr}
                        type="button"
                        onClick={() => setYear(yr)}
                        className={`rounded px-1.5 py-0.5 transition ${
                          year === yr
                            ? "bg-indigo-600 text-white font-medium"
                            : "bg-slate-100 text-slate-600 hover:bg-slate-200"
                        }`}
                      >
                        {yr}
                      </button>
                    ))}
                  </div>
                </div>

                {/* Academic Session */}
                <div className="flex flex-col gap-1.5 text-sm font-medium">
                  <label className="text-slate-700">Academic Session</label>
                  <input
                    value={academicSession}
                    onChange={(e) => setAcademicSession(e.target.value)}
                    placeholder="e.g. 2026-2027, 2022-23"
                    className="rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none"
                  />
                  <div className="flex flex-wrap gap-1 text-[11px]">
                    {["2026-2027", "2025-2026", "2024-2025", "2022-23"].map((ses) => (
                      <button
                        key={ses}
                        type="button"
                        onClick={() => setAcademicSession(ses)}
                        className={`rounded px-1.5 py-0.5 transition ${
                          academicSession === ses
                            ? "bg-indigo-600 text-white font-medium"
                            : "bg-slate-100 text-slate-600 hover:bg-slate-200"
                        }`}
                      >
                        {ses}
                      </button>
                    ))}
                  </div>
                </div>

                {/* Credits (Major only — Optional) */}
                {examType === "major" ? (
                  <div className="flex flex-col gap-1.5 text-sm font-medium">
                    <div className="flex items-center justify-between">
                      <label className="text-slate-700">Course Credits</label>
                      <span className="text-[11px] font-normal text-slate-400">Optional</span>
                    </div>
                    <input
                      value={credits}
                      onChange={(e) => setCredits(e.target.value)}
                      placeholder="e.g. 4 (leave empty for none)"
                      className="rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none"
                    />
                    <div className="flex flex-wrap gap-1 text-[11px]">
                      {["No Credits", "4 Credits", "3 Credits", "5 Credits", "2 Credits"].map((cr) => (
                        <button
                          key={cr}
                          type="button"
                          onClick={() => setCredits(cr === "No Credits" ? "" : cr)}
                          className={`rounded px-1.5 py-0.5 transition ${
                            (cr === "No Credits" && !credits) || credits === cr
                              ? "bg-indigo-600 text-white font-medium"
                              : "bg-slate-100 text-slate-600 hover:bg-slate-200"
                          }`}
                        >
                          {cr}
                        </button>
                      ))}
                    </div>
                  </div>
                ) : null}
              </div>

              {/* Quick Action Preset */}
              <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl bg-slate-50 p-3.5 text-xs text-slate-600 border border-slate-200">
                <div className="flex items-center gap-2">
                  <span className="font-semibold text-slate-800">Auto Blueprint:</span>
                  <span>
                    {examType === "major"
                      ? "Major exam papers structure 19 questions across Units I–IV (Q1: 7 parts @ 2M, Q2–Q5: 3 parts @ 5M each)."
                      : "Minor exam papers structure 12 questions (Q1–Q3: 4 parts each, Part A compulsory @ 4M, parts b/c/d @ 3M)."}
                  </span>
                </div>
                <button
                  type="button"
                  onClick={() => applyExamPreset(examType)}
                  className="rounded-lg bg-slate-900 px-3 py-1.5 text-xs font-medium text-white hover:bg-slate-800 transition"
                >
                  ⚡ Configure Generator for {examType === "major" ? "Major Exam (19 Qs)" : "Minor Exam (12 Qs)"}
                </button>
              </div>
            </div>
          ) : (
            <div className="mt-4 rounded-xl bg-slate-50 p-4 text-xs text-slate-600 border border-slate-200">
              Standard practice bank mode generates general question sets with topic & difficulty groupings. Switch to <strong>Major Exam</strong> or <strong>Minor Exam</strong> above to produce official university examination papers with Roll Number boxes and OBE grading schemes.
            </div>
          )}
        </section>

        {/* Generation & Analysis Action Bar (Positioned at Bottom After Course Work & Exam Selection) */}
        <section className="rounded-2xl bg-white p-6 shadow-sm ring-1 ring-slate-200">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div>
              <div className="flex items-center gap-2">
                <span className="flex h-7 w-7 items-center justify-center rounded-lg bg-emerald-100 text-sm font-bold text-emerald-700">
                  ⚡
                </span>
                <h2 className="text-xl font-semibold text-slate-900">Run Generation</h2>
              </div>
              <p className="mt-1 text-xs text-slate-500">
                Mode: <span className="font-semibold text-slate-800">{examType === "major" ? "Major Exam (50M / 3Hr OBE)" : examType === "minor" ? "Minor Exam (30M / 2Hr)" : "Standard Practice"}</span>
                {" · "}Course: <span className="font-semibold text-slate-800">{courseWork || "Not specified"}</span>
                {checkCourseHasBranch(courseWork) && branch ? <> · Branch: <span className="font-semibold text-slate-800">{branch}</span></> : null}
                {" · "}Subject: <span className="font-semibold text-slate-800">{subject || "(Auto-detect from PDF)"}</span>
                {" · "}Count: <span className="font-semibold text-slate-800">{questionCount}</span>
              </p>
            </div>

            <div className="flex flex-wrap items-center gap-3">
              <button
                type="button"
                className="rounded-xl border border-slate-300 bg-white px-5 py-2.5 font-medium text-slate-800 hover:bg-slate-50 transition shadow-sm disabled:opacity-60"
                onClick={analyzeDocuments}
                disabled={loading}
              >
                {loading ? "Working..." : "🔍 Analyze Documents"}
              </button>
              <button
                type="button"
                className="rounded-xl bg-emerald-600 px-6 py-2.5 font-semibold text-white hover:bg-emerald-700 transition shadow-sm disabled:opacity-60 flex items-center gap-2"
                onClick={generateQuestions}
                disabled={loading}
              >
                {loading ? (
                  <>
                    <span className="animate-spin text-base">⏳</span>
                    <span>Generating Questions...</span>
                  </>
                ) : (
                  <>
                    <span>✨</span>
                    <span>Generate {examType === "major" ? "Major Exam Paper" : examType === "minor" ? "Minor Exam Paper" : "Questions"}</span>
                  </>
                )}
              </button>
            </div>
          </div>

          {/* Live Message Status & Batch Distribution */}
          <div className="mt-4 min-h-10" role="status" aria-live="polite">
            {message ? (
              <div className="rounded-xl bg-slate-50 border border-slate-200 px-4 py-2.5 text-sm text-slate-800 flex items-start gap-2">
                <span className="text-emerald-600 mt-0.5">ℹ️</span>
                <span className="leading-relaxed">{message}</span>
              </div>
            ) : null}
          </div>
          {summary.valid_count ? (
            <div className="mt-3 flex flex-wrap items-center gap-2 text-xs text-slate-600">
              <span className="rounded-md bg-slate-100 px-2 py-1 font-medium">Batches: {summary.batch_count}</span>
              <span className="rounded-md bg-emerald-100 px-2 py-1 font-semibold text-emerald-800">Valid: {summary.valid_count}</span>
              <span className="rounded-md bg-slate-100 px-2 py-1">
                Difficulty: {Object.entries(summary.difficulty_distribution ?? {}).map(([level, count]) => `Level ${level}: ${count}`).join(", ")}
              </span>
            </div>
          ) : null}
        </section>

        <section className="rounded-2xl bg-white p-6 shadow-sm ring-1 ring-slate-200">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <h2 className="text-xl font-semibold">Generated questions</h2>
              <p className="mt-0.5 text-xs text-slate-500">
                Active Paper Format:{" "}
                <span className="font-semibold text-slate-800">
                  {examType === "major"
                    ? "🎓 Major Examination (50M / 3Hr OBE Format)"
                    : examType === "minor"
                      ? "📋 Minor Examination (30M / 2Hr MMMUT Format)"
                      : "📄 Standard Practice Question Bank"}
                </span>
              </p>
            </div>
            {questions.length ? (
              <div className="flex flex-wrap items-center gap-2">
                {examType === "major" ? (
                  <>
                    <button
                      className="flex items-center gap-1.5 rounded-lg border border-indigo-200 bg-indigo-50 px-3.5 py-2 text-sm font-medium text-indigo-700 hover:bg-indigo-100 transition shadow-sm disabled:opacity-60"
                      onClick={() => downloadPdf(false, false)}
                      disabled={loading}
                      title="Download Major Exam Paper in OBE Tabular Format (Roll No boxes, Q1-Q5, CO/BL/PO/PI codes)"
                    >
                      <span>📄</span> Download Major Exam Paper (PDF)
                    </button>
                    <button
                      className="flex items-center gap-1.5 rounded-lg bg-indigo-600 px-3.5 py-2 text-sm font-medium text-white hover:bg-indigo-700 transition shadow-sm disabled:opacity-60"
                      onClick={() => downloadPdf(true, true)}
                      disabled={loading}
                      title="Download Major Exam Paper with Detailed Evaluation Scheme & Step-by-Step Marking Rubrics"
                    >
                      <span>📝</span> Major Paper + Evaluation Scheme (PDF)
                    </button>
                  </>
                ) : examType === "minor" ? (
                  <>
                    <button
                      className="flex items-center gap-1.5 rounded-lg border border-emerald-200 bg-emerald-50 px-3.5 py-2 text-sm font-medium text-emerald-700 hover:bg-emerald-100 transition shadow-sm disabled:opacity-60"
                      onClick={() => downloadPdf(false, false)}
                      disabled={loading}
                      title="Download Minor Exam Paper (Roll No boxes, Q1-Q3 with Compulsory Part A, 30 Marks / 2 Hours)"
                    >
                      <span>📄</span> Download Minor Exam Paper (PDF)
                    </button>
                    <button
                      className="flex items-center gap-1.5 rounded-lg bg-emerald-600 px-3.5 py-2 text-sm font-medium text-white hover:bg-emerald-700 transition shadow-sm disabled:opacity-60"
                      onClick={() => downloadPdf(true, true)}
                      disabled={loading}
                      title="Download Minor Exam Paper with Complete Model Faculty Solutions"
                    >
                      <span>📝</span> Minor Paper + Solutions (PDF)
                    </button>
                  </>
                ) : (
                  <>
                    <button
                      className="rounded-lg border border-slate-300 px-3.5 py-2 text-sm font-medium hover:bg-slate-50 transition disabled:opacity-60"
                      onClick={() => downloadPdf(false, false)}
                      disabled={loading}
                    >
                      Questions PDF
                    </button>
                    <button
                      className="rounded-lg bg-slate-900 px-3.5 py-2 text-sm font-medium text-white hover:bg-slate-800 transition disabled:opacity-60"
                      onClick={() => downloadPdf(true, true)}
                      disabled={loading}
                    >
                      Questions + Answers PDF
                    </button>
                  </>
                )}
              </div>
            ) : null}
          </div>
          <div className="mt-4 space-y-4">
            {questions.length ? (
              questions.map((question, index) => (
                <article key={`${question.id}-${index}`} className="rounded-xl border border-slate-200 p-4">
                  <div className="flex flex-wrap items-center gap-2 text-xs font-medium text-slate-500">
                    <span className="rounded-full bg-slate-100 px-2 py-1">{question.question_type}</span>
                    <span className="rounded-full bg-slate-100 px-2 py-1">{question.difficulty}</span>
                    <span className="rounded-full bg-slate-100 px-2 py-1">{question.topic}</span>
                  </div>
                  <p className="mt-3 text-lg font-medium">{question.question}</p>
                  {question.options ? (
                    <ul className="mt-3 space-y-1 text-sm text-slate-700">
                      {question.options.map((option) => <li key={option}>• {option}</li>)}
                    </ul>
                  ) : null}
                  {question.answer ? (
                    question.question_type === "coding" ? (
                      <div className="mt-3">
                        <span className="text-sm font-semibold text-slate-800">Code Solution:</span>
                        <pre className="mt-1 overflow-x-auto rounded-lg bg-slate-900 p-3 font-mono text-xs text-emerald-400">
                          {question.answer}
                        </pre>
                      </div>
                    ) : (
                      <p className="mt-3 text-sm whitespace-pre-wrap leading-relaxed">
                        <span className="font-semibold text-slate-800">Answer:</span> {question.answer}
                      </p>
                    )
                  ) : null}
                  {question.key_evaluation_points && question.key_evaluation_points.length > 0 && question.question_type !== "descriptive" ? (
                    <div className="mt-3 rounded-lg bg-slate-50 p-2.5 text-xs text-slate-700">
                      <span className="font-semibold text-slate-800">Grading Rubric / Key Evaluation Points:</span>
                      <ul className="mt-1 list-disc list-inside space-y-0.5">
                        {question.key_evaluation_points.map((pt, i) => (
                          <li key={i}>{pt}</li>
                        ))}
                      </ul>
                    </div>
                  ) : null}
                  {question.solution_steps && question.solution_steps.length > 0 ? (
                    <div className="mt-3 rounded-lg bg-slate-50 p-2.5 text-xs text-slate-700">
                      <span className="font-semibold text-slate-800">Solution Steps:</span>
                      <ul className="mt-1 list-disc list-inside space-y-0.5">
                        {question.solution_steps.map((st, i) => (
                          <li key={i}>{st}</li>
                        ))}
                      </ul>
                    </div>
                  ) : null}
                  {question.explanation && (question.question_type === "mcq" || question.question_type === "multiple_select") ? (
                    <p className="mt-2 text-sm text-slate-600 whitespace-pre-wrap leading-relaxed">
                      <span className="font-semibold text-slate-700">Explanation:</span> {question.explanation}
                    </p>
                  ) : null}
                </article>
              ))
            ) : (
              <p className="text-slate-500">No questions generated yet.</p>
            )}
          </div>
        </section>
      </div>
    </main>
  );
}
