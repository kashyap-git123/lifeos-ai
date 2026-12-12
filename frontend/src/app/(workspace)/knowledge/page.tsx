"use client";

import { useState } from "react";
import type { FormEvent } from "react";
import { BookOpen, FileText, FileUp, LoaderCircle, MessageSquareText, RefreshCw, Search, ShieldCheck, Trash2 } from "lucide-react";
import { api, ApiError } from "@/lib/api";
import type { KnowledgeAnswer, KnowledgeDocument } from "@/lib/types";

const accepted = ".pdf,.docx,.txt";

export default function KnowledgePage() {
  const [documents, setDocuments] = useState<KnowledgeDocument[]>([]);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [query, setQuery] = useState("");
  const [multiHop, setMultiHop] = useState(false);
  const [answer, setAnswer] = useState<KnowledgeAnswer | null>(null);
  const [loading, setLoading] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  async function refreshDocuments() {
    setError("");
    try { setDocuments(await api.knowledgeDocuments()); }
    catch (value) { setError(value instanceof Error ? value.message : "Could not load your documents."); }
  }

  async function uploadDocument(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!selectedFile) { setError("Choose a PDF, DOCX or TXT file first."); return; }
    if (selectedFile.size > 10 * 1024 * 1024) { setError("Documents must be 10 MB or smaller."); return; }
    setUploading(true); setError(""); setNotice(""); setAnswer(null);
    try {
      const saved = await api.uploadKnowledgeDocument(selectedFile);
      setNotice(saved.status === "READY" ? "Document parsed, chunked and indexed successfully." : "Document upload completed.");
      setSelectedFile(null);
      const input = document.getElementById("knowledge-file") as HTMLInputElement | null;
      if (input) input.value = "";
      await refreshDocuments();
    } catch (value) {
      setError(value instanceof ApiError ? value.message : value instanceof Error ? value.message : "Document upload failed.");
    } finally { setUploading(false); }
  }

  async function ask(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (query.trim().length < 3) { setError("Enter a question with at least three characters."); return; }
    setLoading(true); setError(""); setNotice(""); setAnswer(null);
    try { setAnswer(await api.askKnowledge(query.trim(), multiHop)); }
    catch (value) { setError(value instanceof Error ? value.message : "Could not search your knowledge base."); }
    finally { setLoading(false); }
  }

  async function removeDocument(id: number) {
    setError(""); setNotice("");
    try {
      await api.deleteKnowledgeDocument(id);
      setDocuments(current => current.filter(document => document.id !== id));
      setNotice("Document and its indexed chunks were deleted.");
    } catch (value) { setError(value instanceof Error ? value.message : "Could not delete document."); }
  }

  return (
    <div className="mx-auto max-w-5xl space-y-8">
      <div>
        <div className="eyebrow mb-2">Your private document library</div>
        <h1 className="text-3xl font-semibold">Knowledge brain</h1>
        <p className="mt-2 max-w-2xl text-sm leading-6 text-slate-400">Upload your notes and documents, then ask questions across them. Retrieval combines local embeddings, BM25 keyword search and reranking, with source excerpts attached to answers.</p>
      </div>

      <section className="panel overflow-hidden">
        <div className="flex items-center gap-3 border-b border-white/[.07] bg-violet-500/10 p-5">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-violet-300/10 text-violet-200"><FileUp size={20}/></div>
          <div><h2 className="font-semibold">Add documents</h2><p className="mt-1 text-xs text-slate-400">PDF, DOCX or TXT · maximum 10 MB per file</p></div>
        </div>
        <form onSubmit={uploadDocument} className="flex flex-col gap-4 p-5 md:flex-row md:items-end">
          <label className="min-w-0 flex-1 text-sm font-medium" htmlFor="knowledge-file">
            Choose a document
            <input id="knowledge-file" type="file" accept={accepted} className="field mt-2 block w-full cursor-pointer text-sm file:mr-4 file:rounded-lg file:border-0 file:bg-violet-400/15 file:px-3 file:py-2 file:text-xs file:font-medium file:text-violet-100" onChange={event => setSelectedFile(event.target.files?.[0] ?? null)}/>
            <span className="mt-2 block text-xs text-slate-500">{selectedFile ? selectedFile.name + " · " + (selectedFile.size / 1024).toFixed(0) + " KB" : "Text-based documents only. Scanned PDFs without selectable text are not OCR-processed."}</span>
          </label>
          <button className="btn-primary shrink-0" disabled={uploading || !selectedFile}><FileUp size={15}/>{uploading ? "Indexing…" : "Upload and index"}{uploading && <LoaderCircle size={15} className="animate-spin"/>}</button>
        </form>
      </section>

      <section className="panel p-5">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-2"><BookOpen size={18} className="text-violet-200"/><h2 className="font-semibold">Your documents</h2></div>
          <button type="button" onClick={refreshDocuments} className="btn-secondary"><RefreshCw size={14}/>Refresh library</button>
        </div>
        {documents.length === 0 ? <div className="mt-5 rounded-xl border border-dashed border-white/10 p-6 text-center"><FileText size={24} className="mx-auto text-slate-500"/><p className="mt-3 text-sm text-slate-300">Your library is empty or has not been refreshed.</p><p className="mt-1 text-xs text-slate-500">Upload a document, then refresh to view your indexed files.</p></div> : <div className="mt-4 divide-y divide-white/[.06]">{documents.map(document => <div key={document.id} className="flex flex-wrap items-center justify-between gap-3 py-3"><div className="flex min-w-0 items-center gap-3"><div className="rounded-lg bg-white/5 p-2 text-slate-300"><FileText size={17}/></div><div className="min-w-0"><p className="truncate text-sm font-medium">{document.filename}</p><p className="mt-1 text-xs text-slate-500">{document.chunk_count} chunks · {document.status} · {new Date(document.created_at).toLocaleDateString()}</p></div></div><button type="button" onClick={() => removeDocument(document.id)} aria-label={"Delete " + document.filename} className="rounded-lg p-2 text-slate-500 hover:bg-red-400/10 hover:text-red-200"><Trash2 size={16}/></button></div>)}</div>}
      </section>

      <section className="panel overflow-hidden">
        <div className="border-b border-white/[.07] bg-white/[.025] p-5"><div className="flex items-center gap-2"><MessageSquareText size={18} className="text-violet-200"/><h2 className="font-semibold">Ask your knowledge base</h2></div><p className="mt-1 text-xs text-slate-400">Answers are generated only from retrieved document excerpts.</p></div>
        <form onSubmit={ask} className="space-y-4 p-5">
          <label htmlFor="knowledge-query" className="block text-sm font-medium">Your question</label>
          <textarea id="knowledge-query" className="field min-h-28 resize-y leading-6" maxLength={2000} value={query} onChange={event => setQuery(event.target.value)} placeholder="What does my project brief say about the database architecture?"/>
          <div className="flex flex-wrap items-center justify-between gap-3">
            <label className="flex items-center gap-2 text-xs text-slate-400"><input type="checkbox" checked={multiHop} onChange={event => setMultiHop(event.target.checked)} className="accent-violet-400"/>Experimental multi-hop retrieval</label>
            <button className="btn-primary" disabled={loading || query.trim().length < 3}><Search size={15}/>{loading ? "Searching…" : "Search and answer"}{loading && <LoaderCircle size={15} className="animate-spin"/>}</button>
          </div>
        </form>
      </section>

      {error && <div role="alert" className="rounded-xl border border-amber-300/15 bg-amber-300/[.06] p-4 text-sm leading-6 text-amber-100/90">{error}</div>}
      {notice && <div role="status" className="rounded-xl border border-emerald-300/15 bg-emerald-300/[.06] p-4 text-sm text-emerald-100">{notice}</div>}

      {answer && <section className="panel p-5 md:p-6">
        <div className="flex flex-wrap items-center justify-between gap-3"><div><div className="eyebrow">Grounded response</div><h2 className="mt-2 text-lg font-semibold">Answer from your documents</h2></div><span className="flex items-center gap-1 rounded-full bg-emerald-300/10 px-3 py-1 text-xs text-emerald-200"><ShieldCheck size={13}/>Review citations</span></div>
        <p className="mt-4 whitespace-pre-wrap text-sm leading-7 text-slate-200">{answer.answer}</p>
        <div className="mt-5 flex flex-wrap gap-2 text-[11px] text-slate-500">{Object.entries(answer.retrieval).map(([key, value]) => <span key={key} className="rounded-full bg-white/5 px-3 py-1">{key.replaceAll("_", " ")}: {String(value)}</span>)}</div>
        <div className="mt-6"><h3 className="text-sm font-semibold">Sources ({answer.citations.length})</h3>{answer.citations.length === 0 ? <p className="mt-2 text-xs text-amber-200">No document citations were returned. Do not rely on this answer without checking the source documents.</p> : <div className="mt-3 space-y-3">{answer.citations.map(citation => <article key={citation.chunk_id} className="rounded-xl border border-white/10 bg-white/[.025] p-4"><div className="flex flex-wrap items-center justify-between gap-2"><p className="text-sm font-medium">[{citation.chunk_index + 1}] {citation.title}</p><span className="text-[10px] text-slate-500">{citation.page ? "Page " + citation.page : "Chunk " + (citation.chunk_index + 1)}</span></div><p className="mt-2 text-xs leading-6 text-slate-400">“{citation.quote}”</p><p className="mt-2 text-[10px] text-slate-500">{citation.filename} · relevance {citation.relevance.toFixed(4)}</p></article>)}</div>}</div>
        {answer.warnings.map((warning, index) => <p key={index} className="mt-3 text-xs text-amber-200">{warning}</p>)}
        <p className="mt-5 text-xs text-slate-500">{answer.requires_review ? "AI-generated response. Verify important claims against the cited excerpts." : "Review the source excerpts."}</p>
      </section>}
    </div>
  );
}
