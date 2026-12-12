"use client";

import { useCallback, useEffect, useState } from "react";
import type { FormEvent } from "react";
import { Brain, MessageCircle, Plus, Send, Trash2, LoaderCircle, RefreshCw, Pencil, Search } from "lucide-react";
import { api } from "@/lib/api";
import type { Conversation, ChatMessage, Memory } from "@/lib/types";

export default function MemoryPage() {
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [memories, setMemories] = useState<Memory[]>([]);
  const [activeId, setActiveId] = useState<number | null>(null);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [draft, setDraft] = useState("");
  const [memoryDraft, setMemoryDraft] = useState("");
  const [memoryType, setMemoryType] = useState<Memory["memory_type"]>("SEMANTIC");
  const [category, setCategory] = useState("preference");
  const [search, setSearch] = useState("");
  const [searchResults, setSearchResults] = useState<Memory[] | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const refresh = useCallback(async () => {
    try {
      const [conversationRows, memoryRows] = await Promise.all([api.listConversations(), api.listMemories()]);
      setConversations(conversationRows);
      setMemories(memoryRows);
    } catch (value) {
      setError(value instanceof Error ? value.message : "Unable to load your personal memory.");
    }
  }, []);

  useEffect(() => {\n    const handle = window.setTimeout(() => { void refresh(); }, 0);\n    return () => window.clearTimeout(handle);\n  }, [refresh]);

  async function openConversation(id: number) {
    setActiveId(id);
    setError("");
    try { setMessages(await api.conversationMessages(id)); }
    catch (value) { setError(value instanceof Error ? value.message : "Unable to load conversation."); }
  }

  async function createConversation() {
    setBusy(true);
    setError("");
    try {
      const created = await api.createConversation("New conversation");
      await refresh();
      await openConversation(created.id);
    } catch (value) {
      setError(value instanceof Error ? value.message : "Unable to create conversation.");
    } finally { setBusy(false); }
  }

  async function sendMessage(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (activeId === null || !draft.trim()) return;
    const content = draft.trim();
    setDraft("");
    setBusy(true);
    setError("");
    setNotice("");
    try {
      const saved = await api.sendMemoryMessage(activeId, content);
      setMessages(current => [...current, ...saved]);
      await refresh();
      setNotice("Message saved. Any extracted memories are listed below for your review.");
    } catch (value) {
      setDraft(content);
      setError(value instanceof Error ? value.message : "Unable to send message. Check that Ollama is running.");
    } finally { setBusy(false); }
  }

  async function addMemory(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (memoryDraft.trim().length < 3) return;
    setBusy(true);
    setError("");
    try {
      await api.createMemory(memoryDraft.trim(), memoryType, category.trim() || "general");
      setMemoryDraft("");
      await refresh();
      setNotice("Memory saved.");
    } catch (value) {
      setError(value instanceof Error ? value.message : "Unable to save memory.");
    } finally { setBusy(false); }
  }

  async function editMemory(memory: Memory) {
    const content = window.prompt("Edit this memory", memory.content);
    if (content === null || content.trim().length < 3) return;
    try {
      await api.updateMemory(memory.id, { content: content.trim() });
      await refresh();
      setNotice("Memory updated and its embedding refreshed.");
    } catch (value) { setError(value instanceof Error ? value.message : "Unable to update memory."); }
  }

  async function removeMemory(id: number) {
    if (!window.confirm("Permanently delete this memory?")) return;
    try {
      await api.deleteMemory(id);
      await refresh();
      setNotice("Memory permanently deleted.");
    } catch (value) { setError(value instanceof Error ? value.message : "Unable to delete memory."); }
  }

  async function removeConversation(id: number) {
    if (!window.confirm("Delete this conversation, its messages and memories extracted from it?")) return;
    try {
      await api.deleteConversation(id);
      if (activeId === id) { setActiveId(null); setMessages([]); }
      await refresh();
      setNotice("Conversation and its dependent history were deleted.");
    } catch (value) { setError(value instanceof Error ? value.message : "Unable to delete conversation."); }
  }

  async function searchSavedMemories(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (search.trim().length < 2) return;
    try {
      const result = await api.searchMemories(search.trim());
      setSearchResults(result.memories);
    } catch (value) { setError(value instanceof Error ? value.message : "Memory search failed."); }
  }

  const shownMemories = searchResults ?? memories;

  return (
    <div className="mx-auto max-w-6xl space-y-7">
      <div>
        <div className="eyebrow mb-2">Context that stays useful</div>
        <h1 className="text-3xl font-semibold">Personal AI memory</h1>
        <p className="mt-2 max-w-3xl text-sm leading-6 text-slate-400">
          Conversations are saved to your account. LifeOS can extract useful preferences, goals and events,
          retrieve relevant memories, and use them as context. You can inspect, edit or permanently delete them.
        </p>
      </div>

      <div className="grid gap-6 lg:grid-cols-[280px_1fr]">
        <section className="panel p-4">
          <div className="flex items-center justify-between">
            <h2 className="font-semibold">Conversations</h2>
            <button type="button" onClick={() => void createConversation()} disabled={busy}
              className="rounded-lg p-2 text-violet-200 hover:bg-white/5" aria-label="New conversation"><Plus size={17}/></button>
          </div>
          <div className="mt-4 space-y-2">
            {conversations.map(conversation => (
              <div key={conversation.id} className={"flex items-center gap-1 rounded-xl " + (activeId === conversation.id ? "bg-violet-400/10" : "hover:bg-white/[.03]")}>
                <button type="button" onClick={() => void openConversation(conversation.id)} className="min-w-0 flex-1 p-3 text-left">
                  <p className="truncate text-sm">{conversation.title}</p>
                  <p className="mt-1 text-[10px] text-slate-500">{new Date(conversation.updated_at).toLocaleString()}</p>
                </button>
                <button type="button" onClick={() => void removeConversation(conversation.id)}
                  aria-label={"Delete " + conversation.title} className="p-2 text-slate-500 hover:text-red-300"><Trash2 size={13}/></button>
              </div>
            ))}
            {!conversations.length && <p className="py-5 text-xs text-slate-500">Start a conversation to build useful context.</p>}
          </div>
        </section>

        <section className="panel flex min-h-[500px] flex-col p-5">
          <div className="flex items-center gap-2 border-b border-white/10 pb-4">
            <MessageCircle size={17} className="text-violet-200"/><h2 className="font-semibold">Assistant conversation</h2>
          </div>
          {activeId === null ? (
            <div className="flex flex-1 flex-col items-center justify-center text-center">
              <Brain size={28} className="text-violet-200"/>
              <p className="mt-3 text-sm text-slate-400">Choose a conversation or create a new one.</p>
              <button type="button" onClick={() => void createConversation()} className="btn-primary mt-4"><Plus size={15}/>New conversation</button>
            </div>
          ) : (
            <>
              <div className="flex-1 space-y-3 overflow-y-auto py-4">
                {messages.map(message => (
                  <div key={message.id} className={"max-w-[90%] rounded-xl p-3 text-sm leading-6 " + (message.role === "USER" ? "ml-auto bg-violet-500/15" : "bg-white/[.04]")}>
                    <p className="mb-1 text-[10px] uppercase tracking-wider text-slate-500">{message.role}</p>
                    <p className="whitespace-pre-wrap">{message.content}</p>
                  </div>
                ))}
                {!messages.length && <p className="py-8 text-center text-xs text-slate-500">Send a message to begin.</p>}
              </div>
              <form onSubmit={sendMessage} className="flex gap-2 border-t border-white/10 pt-4">
                <input className="field min-w-0 flex-1" value={draft} onChange={event => setDraft(event.target.value)}
                  maxLength={12000} placeholder="Tell LifeOS what you're working on…" required/>
                <button className="btn-primary" disabled={busy || !draft.trim()} aria-label="Send message">
                  {busy ? <LoaderCircle size={16} className="animate-spin"/> : <Send size={16}/>}
                </button>
              </form>
            </>
          )}
        </section>
      </div>

      <section className="panel p-5">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div><h2 className="flex items-center gap-2 font-semibold"><Brain size={17}/>Saved memories</h2>
            <p className="mt-1 text-xs text-slate-500">Automatically extracted memories are best-effort. Review before relying on them.</p></div>
          <button type="button" onClick={() => void refresh()} className="rounded-lg p-2 text-slate-400 hover:bg-white/5" aria-label="Refresh memories"><RefreshCw size={15}/></button>
        </div>
        <form onSubmit={searchSavedMemories} className="mt-4 flex gap-2">
          <input className="field min-w-0 flex-1" value={search} onChange={event => setSearch(event.target.value)} placeholder="Search relevant memories…"/>
          <button className="btn-secondary" disabled={search.trim().length < 2}><Search size={14}/>Search</button>
          {searchResults && <button type="button" className="btn-secondary" onClick={() => setSearchResults(null)}>Show all</button>}
        </form>
        <div className="mt-4 grid gap-2 md:grid-cols-2">
          {shownMemories.map(memory => (
            <article key={memory.id} className="rounded-xl border border-white/10 p-3">
              <div className="flex items-center justify-between gap-2">
                <span className="text-[10px] font-semibold tracking-wider text-violet-200">{memory.memory_type} · {memory.category}</span>
                <div className="flex gap-3">
                  <button type="button" onClick={() => void editMemory(memory)} className="text-slate-500 hover:text-violet-200" aria-label="Edit memory"><Pencil size={14}/></button>
                  <button type="button" onClick={() => void removeMemory(memory.id)} className="text-slate-500 hover:text-red-300" aria-label="Delete memory"><Trash2 size={14}/></button>
                </div>
              </div>
              <p className="mt-2 text-sm leading-6">{memory.content}</p>
              <p className="mt-2 text-[10px] text-slate-500">Confidence {Math.round(memory.confidence * 100)}%</p>
            </article>
          ))}
        </div>
        {!shownMemories.length && <p className="mt-4 text-sm text-slate-500">No memories found. Share a stable preference or add one manually.</p>}
        <form onSubmit={addMemory} className="mt-5 grid gap-3 border-t border-white/10 pt-5 md:grid-cols-[1fr_150px_140px_auto]">
          <input className="field" value={memoryDraft} onChange={event => setMemoryDraft(event.target.value)} minLength={3} maxLength={2000} placeholder="Add a memory you want LifeOS to remember…"/>
          <select className="field" value={memoryType} onChange={event => setMemoryType(event.target.value as Memory["memory_type"])}>
            <option value="SEMANTIC">Semantic</option><option value="EPISODIC">Episodic</option><option value="LONG_TERM">Long term</option><option value="SHORT_TERM">Short term</option>
          </select>
          <input className="field" value={category} onChange={event => setCategory(event.target.value)} maxLength={80} placeholder="Category"/>
          <button className="btn-primary" disabled={busy || memoryDraft.trim().length < 3}><Plus size={14}/>Save memory</button>
        </form>
      </section>

      {notice && <p role="status" className="text-sm text-emerald-300">{notice}</p>}
      {error && <p role="alert" className="text-sm text-amber-200">{error}</p>}
    </div>
  );
}
