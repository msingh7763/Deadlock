"use client";
import { use, useEffect, useState } from "react";
import { Lightbulb, Loader2 } from "lucide-react";
import { api } from "@/lib/api";
import type { Intervention } from "@/lib/types";

export default function InterventionsPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  const [items, setItems] = useState<Intervention[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api.getWorkspaceInterventions(id).then(setItems).catch((err) => setError(err.message)).finally(() => setLoading(false));
  }, [id]);

  return (
    <main className="max-w-7xl mx-auto px-4 py-8">
      <div className="mb-8 flex items-center gap-3"><Lightbulb className="w-7 h-7 text-amber-400" /><div><h1 className="text-2xl font-bold text-white">Minimum Information Interventions</h1><p className="text-sm text-gray-400">Small, evidence-grounded actions for verified coordination blockers.</p></div></div>
      {loading && <Loader2 className="w-6 h-6 animate-spin text-indigo-400" />}
      {error && <p className="text-sm text-rose-300">{error}</p>}
      {!loading && !error && items.length === 0 && <p className="text-sm text-gray-400">No interventions are ready.</p>}
      <div className="space-y-3">{items.map((item) => <article key={item.id} className="p-5 rounded-xl bg-[#12121a] border border-[#1e1e2e]"><div className="flex flex-wrap justify-between gap-3"><h2 className="font-semibold text-white">To {item.target_person}</h2><span className="text-xs text-amber-300">Priority {item.priority_rank}</span></div><p className="mt-3 text-sm text-gray-200">{item.information_needed}</p><p className="mt-3 text-xs text-gray-500">{item.supporting_evidence_summary}</p></article>)}</div>
    </main>
  );
}
