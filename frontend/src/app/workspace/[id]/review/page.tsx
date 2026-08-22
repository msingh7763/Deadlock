"use client";
import { use, useEffect, useState } from "react";
import Link from "next/link";
import { AlertCircle, ArrowLeft, CheckCircle2, Loader2, XCircle, Pencil } from "lucide-react";
import { api } from "@/lib/api";
import type { Mismatch, ReviewAction } from "@/lib/types";
export default function ReviewPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
    const [items, setItems] = useState<Mismatch[]>([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);
    const [busyId, setBusyId] = useState<string | null>(null);

    const loadItems = async () => {
      try {
        setError(null);
        setItems(await api.getReviewQueue(id));
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to load review queue");
      } finally {
        setLoading(false);
      }
    };

    useEffect(() => { loadItems(); }, [id]);

    const review = async (mismatchId: string, action: ReviewAction) => {
      setBusyId(mismatchId);
      try {
        await api.reviewMismatch(mismatchId, action);
        setItems((current) => current.map((item) => item.id === mismatchId ? { ...item, human_review_status: action === "CONFIRM" ? "CONFIRMED" : action === "REJECT" ? "REJECTED" : "EDITED" } : item));
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to save review");
      } finally {
        setBusyId(null);
      }
    };

    return <div className="mx-auto max-w-7xl px-4 py-8">
      <Link href={`/workspace/${id}`} className="mb-3 inline-flex items-center gap-1 text-xs text-indigo-400 hover:underline"><ArrowLeft className="h-3 w-3" /> Back to Workspace</Link>
      <div className="mb-8 flex items-center gap-3"><CheckCircle2 className="h-7 w-7 text-emerald-400" /><div><h1 className="text-2xl font-bold text-white">Human Review Queue</h1><p className="text-sm text-gray-400">Confirm or reject evidence-supported mismatch candidates.</p></div></div>
      {error && <div className="mb-6 flex items-center gap-2 rounded-lg border border-rose-500/30 bg-rose-500/10 p-3 text-sm text-rose-300"><AlertCircle className="h-4 w-4" />{error}</div>}
      {loading ? <div className="flex justify-center py-16"><Loader2 className="h-7 w-7 animate-spin text-emerald-400" /></div> : items.length === 0 ? <div className="rounded-xl border border-[#1e1e2e] bg-[#12121a] px-6 py-16 text-center"><CheckCircle2 className="mx-auto mb-3 h-10 w-10 text-emerald-400" /><h2 className="text-lg font-semibold text-white">No mismatches need review</h2><p className="mt-2 text-sm text-gray-400">Run the pipeline with evidence containing conflicting states or actor beliefs.</p></div> : <div className="space-y-4">{items.map((item) => <article key={item.id} className="rounded-xl border border-[#1e1e2e] bg-[#12121a] p-5"><div className="flex flex-wrap items-start justify-between gap-4"><div><div className="flex flex-wrap items-center gap-2"><h2 className="text-lg font-semibold text-white">{item.entity}</h2><span className="rounded bg-amber-500/10 px-2 py-1 text-[11px] text-amber-300">{item.mismatch_type}</span><span className="rounded bg-slate-500/10 px-2 py-1 text-[11px] text-slate-300">{item.human_review_status}</span></div><p className="mt-2 text-sm text-gray-400">Actor: {item.person} | Verification: {item.verification_status} | Confidence: {Math.round(item.confidence * 100)}%</p></div><div className="flex gap-2">{(["CONFIRM", "REJECT", "EDIT"] as ReviewAction[]).map((action) => <button key={action} disabled={busyId === item.id} onClick={() => review(item.id, action)} className={`inline-flex items-center gap-1 rounded-lg border px-3 py-2 text-xs font-medium ${action === "CONFIRM" ? "border-emerald-500/30 text-emerald-300 hover:bg-emerald-500/10" : action === "REJECT" ? "border-rose-500/30 text-rose-300 hover:bg-rose-500/10" : "border-indigo-500/30 text-indigo-300 hover:bg-indigo-500/10"}`}>{busyId === item.id ? <Loader2 className="h-3 w-3 animate-spin" /> : action === "CONFIRM" ? <CheckCircle2 className="h-3 w-3" /> : action === "REJECT" ? <XCircle className="h-3 w-3" /> : <Pencil className="h-3 w-3" />}{action}</button>)}</div></div><div className="mt-4 grid gap-3 md:grid-cols-2"><div className="rounded-lg bg-[#0a0a0f] p-3"><p className="text-[11px] uppercase text-gray-500">Reality</p><p className="mt-1 text-sm text-gray-200">{item.reality_state}</p></div><div className="rounded-lg bg-[#0a0a0f] p-3"><p className="text-[11px] uppercase text-gray-500">Belief or action</p><p className="mt-1 text-sm text-gray-200">{item.belief_state}</p></div></div></article>)}</div>}
    </div>;
}
