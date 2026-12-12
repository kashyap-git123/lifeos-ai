"use client";

import { useEffect, useState } from "react";
import { Activity, FileAudio, Image, LoaderCircle, ScanText } from "lucide-react";
import { api } from "@/lib/api";
import type { EvaluationDashboard } from "@/lib/types";

export default function EngineeringPage() {
  const [dashboard, setDashboard] = useState<EvaluationDashboard | null>(null);
  const [file, setFile] = useState<File | null>(null);
  const [mode, setMode] = useState<"speech" | "ocr" | "image" | "meeting">("ocr");
  const [question, setQuestion] = useState("Describe this image.");
  const [title, setTitle] = useState("Meeting");
  const [result, setResult] = useState<Record<string, unknown> | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    void api.evaluationDashboard()
      .then(setDashboard)
      .catch((e) => setError(e instanceof Error ? e.message : "Unable to load dashboard."));
  }, []);

  async function run(e: React.FormEvent) {
    e.preventDefault();
    if (!file) {
      setError("Choose a file first.");
      return;
    }
    setBusy(true);
    setError("");
    setResult(null);
    try {
      const response = mode === "speech"
        ? await api.speechToText(file)
        : mode === "ocr"
          ? await api.ocr(file)
          : mode === "image"
            ? await api.imageUnderstanding(file, question)
            : await api.meetingSummary(file, title);
      setResult(response);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Multimodal request failed.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="mx-auto max-w-6xl space-y-7">
      <div>
        <div className="eyebrow mb-2">AI engineering lab</div>
        <h1 className="text-3xl font-semibold">Multimodal and evaluation</h1>
        <p className="mt-2 text-sm leading-6 text-slate-400">
          Exercise local speech, OCR, vision and meeting tools, then inspect synthetic RAG and telemetry evidence.
        </p>
      </div>
      <section className="panel p-6">
        <h2 className="flex items-center gap-2 font-semibold"><ScanText size={17} />Run a local model</h2>
        <form onSubmit={run} className="mt-4 space-y-4">
          <div className="grid gap-3 sm:grid-cols-4">
            {([
              ["speech", "Speech", FileAudio],
              ["ocr", "OCR", ScanText],
              ["image", "Vision", Image],
              ["meeting", "Meeting", Activity],
            ] as const).map(([value, label, Icon]) => (
              <button key={value} type="button" onClick={() => setMode(value)}
                className={"btn-secondary " + (mode === value ? "!border-violet-400/50 !bg-violet-400/10" : "")}>
                <Icon size={16} />{label}
              </button>
            ))}
          </div>
          <input className="field" type="file" onChange={(e) => setFile(e.target.files?.[0] ?? null)}
            accept={mode === "ocr" || mode === "image" ? "image/*" : "audio/*"} />
          {(mode === "image" || mode === "meeting") && (
            <label className="block text-sm text-slate-300">
              {mode === "image" ? "Question" : "Meeting title"}
              <input className="field mt-2" value={mode === "image" ? question : title}
                onChange={(e) => mode === "image" ? setQuestion(e.target.value) : setTitle(e.target.value)} />
            </label>
          )}
          <button className="btn-primary" disabled={busy}>
            {busy ? <LoaderCircle size={16} className="animate-spin" /> : <Activity size={16} />}Run selected capability
          </button>
        </form>
        {result && <pre className="mt-5 max-h-[420px] overflow-auto whitespace-pre-wrap rounded-xl bg-black/20 p-4 text-xs text-slate-300">{JSON.stringify(result, null, 2)}</pre>}
      </section>
      {dashboard && (
        <section className="grid gap-3 sm:grid-cols-3">
          {Object.entries(dashboard.evaluation.metrics).map(([name, value]) => (
            <div className="panel p-4" key={name}>
              <p className="text-xs text-slate-400">{name}</p>
              <p className="mt-2 text-2xl font-semibold">{Number(value).toFixed(4)}</p>
            </div>
          ))}
          <div className="panel p-4 sm:col-span-3">
            <p className="text-sm font-semibold">Observability</p>
            <p className="mt-2 text-xs text-slate-400">
              HTTP p95: {dashboard.observability.http.p95LatencyMs} ms | Model p95: {dashboard.observability.models.p95LatencyMs} ms
            </p>
            <p className="mt-1 text-xs text-slate-500">{dashboard.observability.retention}</p>
            <p className="mt-2 text-xs text-slate-500">
              RAGAS: {dashboard.integrations.ragas} | DeepEval: {dashboard.integrations.deepeval} | Langfuse: {dashboard.integrations.langfuse}
            </p>
          </div>
        </section>
      )}
      {error && <p role="alert" className="text-sm text-amber-200">{error}</p>}
    </div>
  );
}
