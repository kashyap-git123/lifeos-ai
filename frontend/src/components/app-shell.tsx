"use client";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { Activity, BrainCircuit, CalendarDays, CheckSquare, Command, LayoutDashboard, LogOut, PanelLeftClose, Sparkles, BookOpen, Brain, Bot, TrendingUp, Gauge } from "lucide-react";
import { useState } from "react";
import type { ReactNode } from "react";
import { api } from "@/lib/api";
const navigation=[{href:"/dashboard",label:"Overview",icon:LayoutDashboard},{href:"/tasks",label:"My tasks",icon:CheckSquare},{href:"/planner",label:"AI planner",icon:Sparkles},{href:"/knowledge",label:"Knowledge brain",icon:BookOpen},{href:"/memory",label:"Personal memory",icon:Brain},{href:"/agents",label:"AI agents",icon:Bot},{href:"/insights",label:"Productivity insights",icon:TrendingUp},{href:"/evaluation",label:"AI evaluation",icon:Gauge}];
export function AppShell({children}:{children:ReactNode}) {
 const pathname=usePathname(),router=useRouter();const [mobileOpen,setMobileOpen]=useState(false);
 async function signOut(){try{await api.logout()}catch{/* local cookie is cleared by proxy */}router.push("/login");router.refresh()}
 return <div className="min-h-screen md:flex">
 {mobileOpen&&<button aria-label="Close navigation" className="fixed inset-0 z-30 bg-black/60 md:hidden" onClick={()=>setMobileOpen(false)}/>}
 <aside className={"fixed inset-y-0 left-0 z-40 flex w-[260px] flex-col border-r border-white/10 bg-[#0c1220]/95 px-5 py-6 backdrop-blur-xl transition-transform md:translate-x-0 "+(mobileOpen?"translate-x-0":"-translate-x-full")}>
 <Link href="/dashboard" className="mb-10 flex items-center gap-3 px-2"><span className="flex h-10 w-10 items-center justify-center rounded-2xl bg-gradient-to-br from-violet-400 to-indigo-600"><BrainCircuit size={22}/></span><span><span className="block text-[17px] font-semibold">LifeOS <span className="text-violet-300">AI</span></span><span className="text-[10px] tracking-[.2em] text-slate-500">PERSONAL OPERATING SYSTEM</span></span></Link>
 <div className="eyebrow mb-3 px-3">Workspace</div><nav className="space-y-1">{navigation.map(({href,label,icon:Icon})=><Link key={href} href={href} onClick={()=>setMobileOpen(false)} className={"nav-link "+(pathname===href?"nav-link-active":"")}><Icon size={18}/>{label}</Link>)}</nav>
 <div className="mt-9 eyebrow mb-3 px-3">System</div><div className="nav-link cursor-default"><Activity size={18}/>Service status</div>
 <div className="mt-auto rounded-2xl border border-violet-300/10 bg-violet-500/10 p-4"><div className="mb-2 flex items-center gap-2 text-sm font-medium"><Command size={15}/>Your private workspace</div><p className="text-xs leading-5 text-slate-400">Your data stays in your own LifeOS environment. AI features are introduced progressively.</p><div className="mt-4 flex items-center gap-2 text-[11px] text-emerald-300"><span className="status-dot online"/>Local-first architecture</div></div>
 <button onClick={signOut} className="mt-4 flex items-center gap-3 rounded-xl px-3 py-3 text-sm text-slate-400 hover:bg-white/5"><LogOut size={17}/>Sign out</button></aside>
 <main className="min-w-0 flex-1 md:ml-[260px]"><header className="sticky top-0 z-20 flex h-[72px] items-center justify-between border-b border-white/[.07] bg-[#090d18]/75 px-5 backdrop-blur-xl md:px-9"><div className="flex items-center gap-3"><button aria-label="Open navigation" className="rounded-lg border border-white/10 p-2 md:hidden" onClick={()=>setMobileOpen(true)}><PanelLeftClose size={18}/></button><div className="hidden items-center gap-2 text-xs text-slate-500 sm:flex"><span>LifeOS</span><span>/</span><span className="text-slate-300">{navigation.find(x=>x.href===pathname)?.label??"Workspace"}</span></div></div><div className="flex items-center gap-3"><div className="hidden items-center gap-2 rounded-full border border-white/10 px-3 py-2 text-xs text-slate-400 sm:flex"><CalendarDays size={14}/>Personal workspace</div><div className="flex h-9 w-9 items-center justify-center rounded-full border border-violet-300/20 bg-violet-400/10 text-xs font-semibold">L</div></div></header><div className="mx-auto w-full max-w-[1440px] px-5 py-8 md:px-9 md:py-10">{children}</div></main>
 </div>;
}
