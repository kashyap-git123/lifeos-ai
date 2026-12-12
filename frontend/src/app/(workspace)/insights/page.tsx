"use client";

import { useCallback, useEffect, useState } from "react";
import type { FormEvent } from "react";
import { Activity, BrainCircuit, LoaderCircle, RefreshCw, TrendingUp } from "lucide-react";
import { api } from "@/lib/api";
import type {
  ProductivityClusters, ProductivityDatasetSummary, ProductivityExplanation,
  ProductivityFeatures, ProductivityPrediction, MlMetrics,
} from "@/lib/ml-types";

const initial: ProductivityFeatures = {
  tasksPlanned: 6,
  focusHours: 4.5,
  interruptions: 3,
  overdueTasks: 1,
  estimatedMinutes: 240,
  previousCompletionRate: 0.75,
};

const fields: Array<{
  key: keyof ProductivityFeatures; label: string; min: number; max: number; step: number;
}> = [
  { key: "tasksPlanned", label: "Tasks planned", min: 2, max: 12, step: 1 },
  { key: "focusHours", label: "Focus hours", min: 0.5, max: 8, step: 0.5 },
  { key: "interruptions", label: "Interruptions", min: 0, max: 18, step: 1 },
  { key: "overdueTasks", label: "Overdue tasks", min: 0, max: 8, step: 1 },
  { key: "estimatedMinutes", label: "Estimated work minutes", min: 30, max: 480, step: 5 },
  { key: "previousCompletionRate", label: "Previous completion rate", min: 0, max: 1, step: 0.05 },
];

export default function InsightsPage() {
  const [features, setFeatures] = useState(initial);
  const [metrics, setMetrics] = useState<MlMetrics | null>(null);
  const [dataset, setDataset] = useState<ProductivityDatasetSummary | null>(null);
  const [clusters, setClusters] = useState<ProductivityClusters | null>(null);
  const [prediction, setPrediction] = useState<ProductivityPrediction | null>(null);
  const [explanation, setExplanation] = useState<ProductivityExplanation | null>(null);
  const [busy, setBusy] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const loadInsights = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const [modelMetrics, datasetSummary, clusterProfiles] = await Promise.all([
        api.mlMetrics(), api.mlDataset(), api.mlClusters(),
      ]);
      setMetrics(modelMetrics);
      setDataset(datasetSummary);
      setClusters(clusterProfiles);
    } catch (value) {
      setError(value instanceof Error ? value.message : "Unable to load ML insights.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    const timer = window.setTimeout(() => { void loadInsights(); }, 0);
    return () => window.clearTimeout(timer);
  }, [loadInsights]);

  function change(key: keyof ProductivityFeatures, value: number) {
    setFeatures(current => ({ ...current, [key]: value }));
  }

  async function predict(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true);
    setError("");
    setExplanation(null);
    try {
      const [result, reason] = await Promise.all([
        api.mlPredict(features), api.mlExplain(features),
      ]);
      setPrediction(result);
      setExplanation(reason);
    } catch (value) {
      setError(value instanceof Error ? value.message : "Prediction failed.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="mx-auto max-w-6xl space-y-7">
      <header className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <div className="eyebrow mb-2">Phase 12 · Traditional machine learning</div>
          <h1 className="text-3xl font-semibold">Productivity insights</h1>
          <p className="mt-2 max-w-3xl text-sm leading-6 text-slate-400">
            Explore a completion classifier, duration regressor, KMeans segments and local SHAP explanations.
          </p>
        </div>
        <button type="button" onClick={() => void loadInsights()} disabled={loading}
          className="btn-secondary"><RefreshCw size={15} />Refresh metrics</button>
      </header>

      <section className="rounded-2xl border border-amber-300/20 bg-amber-300/[.04] p-4">
        <p className="text-sm font-medium text-amber-100">Synthetic-data demonstration</p>
        <p className="mt-1 text-xs leading-5 text-slate-400">
          Models train on generated examples, not your private task history. Scores are engineering
          metrics, not evidence of real-world or individual predictive accuracy.
        </p>
      </section>

      {loading && <p className="flex items-center gap-2 text-sm text-slate-400"><LoaderCircle size={16} className="animate-spin" />Training models and loading evaluation metrics…</p>}

      {metrics && (
        <section className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
          <Metric label="Classification accuracy" value={percent(metrics.classification.accuracy)} detail={`F1 ${percent(metrics.classification.f1)} · AUC ${metrics.classification.rocAuc.toFixed(3)}`} />
          <Metric label="Duration MAE" value={`${metrics.regression.maeMinutes.toFixed(1)} min`} detail={`RMSE ${metrics.regression.rmseMinutes.toFixed(1)} min`} />
          <Metric label="Regression R²" value={metrics.regression.r2.toFixed(3)} detail="Held-out duration fit" />
          <Metric label="Clustering silhouette" value={metrics.clustering.silhouette.toFixed(3)} detail={`${metrics.clustering.clusters} exploratory clusters`} />
        </section>
      )}

      <section className="panel p-5 md:p-6">
        <div className="flex items-center gap-2"><Activity size={18} className="text-violet-200" /><h2 className="font-semibold">Estimate a productivity session</h2></div>
        <p className="mt-1 text-xs text-slate-500">Inputs must stay within the synthetic training ranges.</p>
        <form onSubmit={predict} className="mt-5 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {fields.map(field => (
            <label key={field.key} className="block text-sm text-slate-300">
              {field.label}
              <input className="field mt-2" type="number" min={field.min} max={field.max} step={field.step}
                value={features[field.key]} required
                onChange={event => change(field.key, Number(event.target.value))} />
            </label>
          ))}
          <div className="flex items-end sm:col-span-2 lg:col-span-3">
            <button className="btn-primary" disabled={busy}>
              {busy ? <LoaderCircle size={15} className="animate-spin" /> : <TrendingUp size={15} />}
              Generate prediction and SHAP explanation
            </button>
          </div>
        </form>
      </section>

      {prediction && (
        <section className="panel p-5 md:p-6">
          <div className="flex items-center gap-2"><BrainCircuit size={18} className="text-violet-200" /><h2 className="font-semibold">Prediction</h2></div>
          <div className="mt-4 grid gap-3 sm:grid-cols-3">
            <Metric label="Completion likelihood" value={percent(prediction.completionProbability)} detail={prediction.completionLikely ? "Model threshold: likely" : "Model threshold: unlikely"} />
            <Metric label="Predicted actual duration" value={`${prediction.predictedActualMinutes.toFixed(0)} min`} detail="Regression estimate" />
            <Metric label="Exploratory cluster" value={String(prediction.cluster + 1)} detail="Cluster labels are arbitrary" />
          </div>
          <p className="mt-3 text-xs text-slate-500">{prediction.disclaimer} · Model {prediction.modelVersion}</p>
          {explanation && (
            <div className="mt-5">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <h3 className="text-sm font-semibold">SHAP feature impacts</h3>
                <span className="text-xs text-slate-500">Baseline: {explanation.baseMinutes.toFixed(1)} minutes</span>
              </div>
              <p className="mt-1 text-xs text-slate-500">{explanation.explanation}</p>
              <div className="mt-3 space-y-3">
                {explanation.shapValues.map(item => (
                  <div key={item.feature}>
                    <div className="mb-1 flex justify-between gap-3 text-xs">
                      <span className="text-slate-300">{item.feature.replaceAll("_", " ")}</span>
                      <span className={item.impactMinutes >= 0 ? "text-amber-200" : "text-emerald-200"}>
                        {item.impactMinutes > 0 ? "+" : ""}{item.impactMinutes.toFixed(2)} min
                      </span>
                    </div>
                    <div className="h-2 overflow-hidden rounded-full bg-white/[.06]">
                      <div className={`h-full rounded-full ${item.impactMinutes >= 0 ? "bg-amber-300/70" : "bg-emerald-300/70"}`}
                        style={{ width: `${Math.min(100, Math.abs(item.impactMinutes) / 30 * 100)}%` }} />
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </section>
      )}

      {clusters && (
        <section className="panel p-5 md:p-6">
          <h2 className="font-semibold">Exploratory cluster profiles</h2>
          <p className="mt-1 text-xs text-slate-500">{clusters.note}</p>
          <div className="mt-4 grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
            {clusters.profiles.map(profile => (
              <article key={profile.cluster} className="rounded-xl border border-white/10 p-4">
                <p className="text-sm font-semibold">Cluster {profile.cluster + 1}</p>
                <p className="mt-3 text-xs text-slate-400">Avg focus <strong className="text-slate-200">{profile.focusHours.toFixed(1)}h</strong></p>
                <p className="mt-1 text-xs text-slate-400">Avg tasks <strong className="text-slate-200">{profile.tasksPlanned.toFixed(1)}</strong></p>
                <p className="mt-1 text-xs text-slate-400">Completion <strong className="text-slate-200">{percent(profile.completionRate)}</strong></p>
                <p className="mt-1 text-xs text-slate-400">Interruptions <strong className="text-slate-200">{profile.interruptions.toFixed(1)}</strong></p>
              </article>
            ))}
          </div>
        </section>
      )}

      {dataset && <p className="text-xs text-slate-500">Dataset: {dataset.rows.toLocaleString()} synthetic rows · Seed {dataset.seed} · {dataset.columns.length} columns.</p>}
      {metrics && <p className="text-xs leading-5 text-slate-500">{metrics.validation}</p>}
      {error && <p role="alert" className="text-sm text-amber-200">{error}</p>}
    </div>
  );
}

function percent(value: number) {
  return `${(value * 100).toFixed(1)}%`;
}

function Metric({ label, value, detail }: { label: string; value: string; detail: string }) {
  return (
    <article className="panel p-4">
      <p className="text-xs text-slate-400">{label}</p>
      <p className="mt-2 text-2xl font-semibold tabular-nums">{value}</p>
      <p className="mt-1 text-xs text-slate-500">{detail}</p>
    </article>
  );
}
