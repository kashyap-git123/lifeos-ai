"use client";

import { useCallback, useEffect, useState } from "react";
import type { ReactNode } from "react";
import { Activity, BarChart3, Clock3, RefreshCw, Zap, Search } from "lucide-react";
import { api } from "@/lib/api";

type Summary = {
  event_count: number;
  model_call_count: number;
  http_request_count: number;\n  retrieval_call_count: number;\n  retrieved_chunk_count: number;
  model_latency_ms: { p50: number; p95: number; average: number };
  estimated_input_tokens: number;
  estimated_output_tokens: number;
  provider_input_tokens: number;
  provider_output_tokens: number;
  models: string[];
  langfuse_configured: boolean;
  retention: string;
};

export default function EvaluationPage() {
  const [summary, setSummary] = useState<Summary | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  const load = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      setSummary(await api.observabilitySummary());
    } catch (value) {
      setError(value instanceof Error ? value.message : "Unable to load observability data.");
    } finally {
      setLoading(false);
    }
  }, []);
  useEffect(() => {
    const timer = window.setTimeout(() => { void load(); }, 0);
    return () => window.clearTimeout(timer);
  }, [load]);

  return <div className="mx-auto max-w-6xl space-y-7">
    <header className="flex flex-wrap items-end justify-between gap-4">
      <div>
        <div className="eyebrow mb-2">Phase 14 · AI evaluation and observability</div>
        <h1 className="text-3xl font-semibold">AI quality & performance</h1>
        <p className="mt-2 max-w-3xl text-sm leading-6 text-slate-400">
          Inspect model-call volume, latency, token usage and configured tracing. Quality scores come from labelled evaluation runs, not fabricated live estimates.
        </p>
      </div>
      <button type="button" onClick={() => void load()} disabled={loading} className="btn-secondary"><RefreshCw size={15}/>Refresh</button>
    </header>
    {summary && <>
      <section className="grid gap-3 sm:grid-cols-2 xl:grid-cols-5">
        <Metric icon={<Activity size={17}/>} label="Model calls" value={summary.model_call_count.toLocaleString()} detail="Recorded in this service process"/>
        <Metric icon={<Clock3 size={17}/>} label="Average model latency" value={summary.model_latency_ms.average.toFixed(1)+" ms"} detail={"P95 "+summary.model_latency_ms.p95.toFixed(1)+" ms"}/>
        <Metric icon={<Zap size={17}/>} label="Estimated tokens" value={(summary.estimated_input_tokens+summary.estimated_output_tokens).toLocaleString()} detail={summary.estimated_input_tokens.toLocaleString()+" input · "+summary.estimated_output_tokens.toLocaleString()+" output"}/>
        <Metric icon={<BarChart3 size={17}/>} label="HTTP requests" value={summary.http_request_count.toLocaleString()} detail="Captured by AI service middleware"/>\n        <Metric icon={<Search size={17}/>} label="RAG retrievals" value={summary.retrieval_call_count.toLocaleString()} detail={summary.retrieved_chunk_count.toLocaleString()+" chunks returned"}/>
      </section>
      <section className="panel p-5 md:p-6 space-y-4">
        <h2 className="font-semibold">Model and provider status</h2>
        <div className="grid gap-3 sm:grid-cols-2">
          <div className="rounded-xl border border-white/10 p-4"><p className="text-xs text-slate-400">Models observed</p><p className="mt-2 text-sm font-medium">{summary.models.length ? summary.models.join(", ") : "No model calls recorded yet"}</p></div>
          <div className="rounded-xl border border-white/10 p-4"><p className="text-xs text-slate-400">Langfuse tracing</p><p className="mt-2 text-sm font-medium">{summary.langfuse_configured ? "Configured" : "Not configured"}</p></div>
          <div className="rounded-xl border border-white/10 p-4"><p className="text-xs text-slate-400">Provider-reported tokens</p><p className="mt-2 text-sm font-medium">{(summary.provider_input_tokens+summary.provider_output_tokens).toLocaleString()}</p></div>
          <div className="rounded-xl border border-white/10 p-4"><p className="text-xs text-slate-400">Latency percentiles</p><p className="mt-2 text-sm font-medium">P50 {summary.model_latency_ms.p50.toFixed(1)} ms · P95 {summary.model_latency_ms.p95.toFixed(1)} ms</p></div>
        </div>
        <p className="text-xs leading-5 text-slate-500">{summary.retention}</p>
      </section>
    </>}
    {loading && <p className="text-sm text-slate-400">Loading AI telemetry…</p>}
    {error && <div role="alert" className="rounded-xl border border-amber-300/20 bg-amber-300/[.04] p-4 text-sm text-amber-100">{error}<p className="mt-1 text-xs text-slate-400">Ensure Spring Boot and FastAPI are running and the internal AI token is configured.</p></div>}
    {!loading && !error && summary && summary.model_call_count === 0 && <p className="text-sm text-slate-400">No model calls have been recorded since the AI service last started. Use the planner or Knowledge Brain, then refresh.</p>}
    <section className="panel p-5 md:p-6">
      <h2 className="font-semibold">Evaluation workflow</h2>
      <p className="mt-2 text-sm leading-6 text-slate-400">Run the committed golden dataset from ai-engine-python with <code>python scripts/evaluate_phase14.py</code>. The report contains Recall@K, Precision@K, MRR, nDCG, citation precision/recall, answer support and agent workflow pass rate. Optional RAGAS and DeepEval runs require their provider packages and model credentials.</p>
      <p className="mt-2 text-xs leading-5 text-slate-500">The telemetry buffer is process-local and bounded. Use Langfuse for durable trace history and cross-restart analysis.</p>
    </section>
  </div>;
}

function Metric({icon,label,value,detail}:{icon:ReactNode;label:string;value:string;detail:string}) {
  return <article className="panel p-4"><div className="flex items-center gap-2 text-violet-200">{icon}<span className="text-xs text-slate-400">{label}</span></div><p className="mt-3 text-2xl font-semibold tabular-nums">{value}</p><p className="mt-1 text-xs text-slate-500">{detail}</p></article>;
}
