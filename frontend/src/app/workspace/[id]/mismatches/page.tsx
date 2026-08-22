"use client";
import { use, useEffect, useState } from "react";
import { AlertTriangle, Loader2 } from "lucide-react";
import { api } from "@/lib/api";
import type { Mismatch } from "@/lib/types";

export default function MismatchesPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  const [items, setItems] = useState<Mismatch[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api.getWorkspaceMismatches(id).then(setItems).catch((err) => setError(err.message)).finally(() => setLoading(false));
  }, [id]);

  return (
    <main className="max-w-7xl mx-auto px-4 py-8">
      <div className="mb-8 flex items-center gap-3">
        <AlertTriangle className="w-7 h-7 text-rose-400" />
        <div><h1 className="text-2xl font-bold text-white">Mismatch Investigation</h1><p className="text-sm text-gray-400">Evidence-backed differences between supported reality, beliefs, and actions.</p></div>
      </div>
      {loading && <Loader2 className="w-6 h-6 animate-spin text-indigo-400" />}
      {error && <p className="text-sm text-rose-300">{error}</p>}
      {!loading && !error && items.length === 0 && <p className="text-sm text-gray-400">No mismatch candidates have been detected.</p>}
      <div className="space-y-3">
        {items.map((item) => (
          <article key={item.id} className="p-5 rounded-xl bg-[#12121a] border border-[#1e1e2e]">
            <div className="flex flex-wrap justify-between gap-3"><h2 className="font-semibold text-white">{item.entity}</h2><span className="text-xs text-amber-300">{item.verification_status}</span></div>
            <p className="mt-2 text-sm text-gray-300">{item.mismatch_type} involving {item.person}</p>
            <div className="mt-4 grid md:grid-cols-3 gap-3 text-sm"><div><span className="text-xs text-gray-500">Reality</span><p className="text-cyan-300">{item.reality_state}</p></div><div><span className="text-xs text-gray-500">Belief</span><p className="text-rose-300">{item.belief_state}</p></div><div><span className="text-xs text-gray-500">Evidence</span><p className="text-gray-300">{item.reality_evidence_ids.length + item.belief_evidence_ids.length} references</p></div></div>
          </article>
        ))}
      </div>
    </main>
  );
}
