"use client";

import { useCallback, useEffect, useState } from "react";
import type { FormEvent } from "react";
import { Bot, BookOpen, CheckCircle2, Clock3, FlaskConical, LoaderCircle, Play, RefreshCw, Search, ShieldCheck, XCircle } from "lucide-react";
import { api } from "@/lib/api";
import type { AgentRun, AgentWorker, MCPToolSummary } from "@/lib/types";

const WORKERS: { id: AgentWorker; label: string; description: string }[] = [
  { id: "task", label: "Task agent", description: "Review your tasks and propose new actions." },
  { id: "knowledge", label: "Knowledge agent", description: "Search your private uploaded documents." },
  { id: "research", label: "Research agent", description: "Build a cited brief from private knowledge and approved MCP tools." },
];

function statusTone(status: AgentRun["status"]) {
  if (status === "COMPLETED") return "text-emerald-300";
  if (status === "WAITING_APPROVAL") return "text-amber-200";
  if (status === "FAILED" || status === "REJECTED") return "text-rose-300";
  return "text-sky-200";
}

export default function AgentsPage() {
  const [runs, setRuns] = useState<AgentRun[]>([]);
  const [selected, setSelected] = useState<AgentRun | null>(null);
  const [mcpTools, setMcpTools] = useState<MCPToolSummary[]>([]);
  const [goal, setGoal] = useState("");
  const [workers, setWorkers] = useState<AgentWorker[]>(["task", "knowledge", "research"]);
  const [reason, setReason] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const refresh = useCallback(async () => {
    try {
      const [items, tools] = await Promise.all([api.listAgentRuns(), api.mcpTools()]);
      setRuns(items);
      setMcpTools(tools);
      if (selected) {
        const current = items.find(item => item.id === selected.id);
        if (current) setSelected(current);
      }
    } catch (value) {
      setError(value instanceof Error ? value.message : "Unable to load agent workspace.");
    }
  }, [selected]);

  useEffect(() => {
    const handle = window.setTimeout(() => { void refresh(); }, 0);
    return () => window.clearTimeout(handle);
  }, [refresh]);

  function toggleWorker(worker: AgentWorker) {
    setWorkers(current => current.includes(worker)
      ? current.filter(item => item !== worker)
      : [...current, worker]);
  }

  async function startRun(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (goal.trim().length < 5 || workers.length === 0) return;
    setBusy(true);
    setError("");
    setNotice("");
    try {
      const run = await api.startAgentRun(goal.trim(), workers);
      setSelected(run);
      setGoal("");
      await refresh();
      setNotice(run.status === "WAITING_APPROVAL"
        ? "The workflow is paused. Review the proposed actions before approving."
        : "Agent workflow started and completed its current steps.");
    } catch (value) {
      setError(value instanceof Error ? value.message : "Unable to start the agent workflow.");
    } finally { setBusy(false); }
  }

  async function selectRun(run: AgentRun) {
    setSelected(run);
    setError("");
    try { setSelected(await api.getAgentRun(run.id)); }
    catch (value) { setError(value instanceof Error ? value.message : "Unable to load this run."); }
  }

  async function decide(approved: boolean) {
    if (!selected) return;
    setBusy(true);
    setError("");
    setNotice("");
    try {
      const updated = await api.approveAgentRun(selected.id, approved, reason.trim() || undefined);
      setSelected(updated);
      setReason("");
      await refresh();
      setNotice(approved ? "Approval recorded. Approved task actions have been executed." : "Proposed actions were rejected. No tasks were created.");
    } catch (value) {
      setError(value instanceof Error ? value.message : "Unable to process approval.");
    } finally { setBusy(false); }
  }

  const actions = selected?.pending_approval?.actions ?? [];
  const result = selected?.result;

  return (
    <div className="mx-auto max-w-6xl space-y-7">
      <div>
        <div className="eyebrow mb-2">Supervisor · Specialist workers · Human control</div>
        <h1 className="text-3xl font-semibold">AI agents and research assistant</h1>
        <p className="mt-2 max-w-3xl text-sm leading-6 text-slate-400">
          Delegate a goal to the supervisor. It routes work to task, knowledge and research specialists,
          records each step, and pauses before executing proposed task changes. Agent execution is persisted
          in PostgreSQL so approval can resume from a saved checkpoint.
        </p>
      </div>

      <section className="panel p-5">
        <div className="flex items-center gap-2"><Bot size={18} className="text-violet-200"/><h2 className="font-semibold">Start an agent workflow</h2></div>
        <form onSubmit={startRun} className="mt-4 space-y-4">
          <textarea className="field min-h-28 w-full resize-y" value={goal} onChange={event => setGoal(event.target.value)}
            minLength={5} maxLength={6000} placeholder="Example: Review my open tasks, find relevant project notes, and prepare a research summary with any new action items." required/>
          <div className="grid gap-2 md:grid-cols-3">
            {WORKERS.map(worker => (
              <label key={worker.id} className={"flex cursor-pointer gap-3 rounded-xl border p-3 " + (workers.includes(worker.id) ? "border-violet-300/30 bg-violet-400/[.07]" : "border-white/10")}>
                <input type="checkbox" checked={workers.includes(worker.id)} onChange={() => toggleWorker(worker.id)} className="mt-1 accent-violet-400"/>
                <span><span className="block text-sm font-medium">{worker.label}</span><span className="mt-1 block text-xs leading-5 text-slate-500">{worker.description}</span></span>
              </label>
            ))}
          </div>
          <div className="flex flex-wrap items-center justify-between gap-3">
            <p className="text-xs text-slate-500">The supervisor orders the selected workers. Actions are not executed without your approval.</p>
            <button className="btn-primary" disabled={busy || goal.trim().length < 5 || workers.length === 0}>
              {busy ? <LoaderCircle size={15} className="animate-spin"/> : <Play size={15}/>}Run agents
            </button>
          </div>
        </form>
      </section>

      <div className="grid gap-6 lg:grid-cols-[320px_1fr]">
        <section className="panel p-4">
          <div className="flex items-center justify-between">
            <h2 className="font-semibold">Execution history</h2>
            <button type="button" onClick={() => void refresh()} className="rounded-lg p-2 text-slate-400 hover:bg-white/5" aria-label="Refresh history"><RefreshCw size={15}/></button>
          </div>
          <div className="mt-4 space-y-2">
            {runs.map(run => (
              <button key={run.id} type="button" onClick={() => void selectRun(run)}
                className={"w-full rounded-xl border p-3 text-left " + (selected?.id === run.id ? "border-violet-300/30 bg-violet-400/[.07]" : "border-white/10 hover:bg-white/[.03]")}>
                <span className="line-clamp-2 block text-sm">{run.goal}</span>
                <span className={"mt-2 flex items-center gap-2 text-[10px] font-semibold " + statusTone(run.status)}>
                  <span className="h-1.5 w-1.5 rounded-full bg-current"/>{run.status.replaceAll("_", " ")}
                </span>
                <span className="mt-1 block text-[10px] text-slate-500">{new Date(run.created_at).toLocaleString()}</span>
              </button>
            ))}
            {!runs.length && <p className="py-6 text-xs text-slate-500">No agent workflows yet. Start one above.</p>}
          </div>
        </section>

        <section className="panel min-h-[440px] p-5">
          {!selected ? (
            <div className="flex min-h-[390px] flex-col items-center justify-center text-center">
              <Bot size={30} className="text-violet-200"/>
              <p className="mt-3 text-sm text-slate-400">Select a workflow to inspect its execution trace.</p>
            </div>
          ) : (
            <div className="space-y-5">
              <div className="flex flex-wrap items-start justify-between gap-3">
                <div className="min-w-0"><div className="eyebrow">Agent run · {selected.id.slice(0, 8)}</div><h2 className="mt-1 text-lg font-semibold">{selected.goal}</h2></div>
                <span className={"text-xs font-semibold " + statusTone(selected.status)}>{selected.status.replaceAll("_", " ")}</span>
              </div>

              {selected.status === "WAITING_APPROVAL" && (
                <div className="rounded-xl border border-amber-300/20 bg-amber-300/[.05] p-4">
                  <div className="flex items-center gap-2 text-sm font-semibold text-amber-100"><ShieldCheck size={17}/>Human approval required</div>
                  <p className="mt-1 text-xs leading-5 text-slate-400">Review every proposed task below. Nothing has been created yet.</p>
                  <div className="mt-3 space-y-2">
                    {actions.map(action => (
                      <article key={action.action_key} className="rounded-lg border border-white/10 bg-black/10 p-3">
                        <p className="text-sm font-medium">{String(action.payload.title ?? "Proposed action")}</p>
                        <p className="mt-1 text-xs text-slate-400">{String(action.payload.description ?? "")}</p>
                        <p className="mt-1 text-[10px] text-slate-500">Priority: {String(action.payload.priority ?? "MEDIUM")} · Type: {action.action_type}</p>
                      </article>
                    ))}
                  </div>
                  <input className="field mt-3 w-full" value={reason} onChange={event => setReason(event.target.value)} maxLength={1000} placeholder="Optional approval/rejection note"/>
                  <div className="mt-3 flex flex-wrap gap-2">
                    <button type="button" onClick={() => void decide(true)} disabled={busy} className="btn-primary"><CheckCircle2 size={15}/>Approve and execute</button>
                    <button type="button" onClick={() => void decide(false)} disabled={busy} className="btn-secondary"><XCircle size={15}/>Reject actions</button>
                  </div>
                </div>
              )}

              {result && (
                <div className="space-y-3">
                  <div className="rounded-xl border border-white/10 p-4">
                    <h3 className="text-sm font-semibold">Supervisor summary</h3>
                    <p className="mt-2 whitespace-pre-wrap text-sm leading-6 text-slate-300">{String(result.summary ?? "No summary returned.")}</p>
                  </div>
                  {result.workers && typeof result.workers === "object" && Object.entries(result.workers as Record<string, unknown>).map(([worker, output]) => (
                    <details key={worker} className="rounded-xl border border-white/10 p-4" open>
                      <summary className="cursor-pointer text-sm font-semibold capitalize">{worker} agent output</summary>
                      <pre className="mt-3 max-h-80 overflow-auto whitespace-pre-wrap break-words text-xs leading-5 text-slate-400">{JSON.stringify(output, null, 2)}</pre>
                    </details>
                  ))}
                  {Array.isArray(result.actions) && result.actions.length > 0 && (
                    <div className="rounded-xl border border-emerald-300/20 p-4">
                      <h3 className="text-sm font-semibold text-emerald-200">Executed actions</h3>
                      <pre className="mt-2 overflow-auto whitespace-pre-wrap text-xs text-slate-400">{JSON.stringify(result.actions, null, 2)}</pre>
                    </div>
                  )}
                </div>
              )}

              <div>
                <h3 className="flex items-center gap-2 text-sm font-semibold"><Clock3 size={15}/>Execution trace</h3>
                <div className="mt-3 space-y-3 border-l border-white/10 pl-4">
                  {selected.events.map(event => (
                    <div key={event.id} className="relative">
                      <span className="absolute -left-[21px] top-1.5 h-2 w-2 rounded-full bg-violet-300"/>
                      <p className="text-xs font-medium">{event.node_name} · {event.event_type}</p>
                      <p className="mt-1 text-xs text-slate-400">{event.message}</p>
                      <p className="mt-1 text-[10px] text-slate-600">{new Date(event.created_at).toLocaleString()}</p>
                    </div>
                  ))}
                  {!selected.events.length && <p className="text-xs text-slate-500">No events recorded.</p>}
                </div>
              </div>
            </div>
          )}
        </section>
      </div>

      <section className="panel p-5">
        <div className="flex items-center gap-2"><Search size={17} className="text-violet-200"/><h2 className="font-semibold">MCP integrations</h2></div>
        <p className="mt-1 text-xs leading-5 text-slate-500">Only explicitly configured and allowlisted read-only tools are exposed to the research agent. Write-capable MCP tools are not invoked automatically.</p>
        <div className="mt-4 grid gap-2 md:grid-cols-2">
          {mcpTools.map(item => (
            <div key={item.server + ":" + item.tool} className="rounded-xl border border-white/10 p-3">
              <div className="flex items-center gap-2"><FlaskConical size={14} className="text-violet-200"/><span className="text-sm font-medium">{item.tool}</span></div>
              <p className="mt-1 text-xs text-slate-500">Server: {item.server}</p>
              <p className="mt-2 text-xs leading-5 text-slate-400">{item.description || "No tool description supplied."}</p>
            </div>
          ))}
        </div>
        {!mcpTools.length && <p className="mt-3 text-xs text-slate-500">No MCP servers configured yet. Local task, knowledge and research agents work without MCP; configure an allowlisted Streamable HTTP server in LIFEOS_MCP_SERVERS_JSON to add external read-only tools.</p>}
      </section>

      {notice && <p role="status" className="text-sm text-emerald-300">{notice}</p>}
      {error && <p role="alert" className="text-sm text-amber-200">{error}</p>}
    </div>
  );
}
