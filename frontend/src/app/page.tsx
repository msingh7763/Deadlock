import Link from "next/link";
import { ArrowRight, Layers, ShieldCheck, Zap } from "lucide-react";

export default function Home() {
  return (
    <div className="flex flex-col items-center justify-center min-h-[calc(100vh-4rem)] px-4 py-16 text-center">
      <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full border border-indigo-500/30 bg-indigo-500/10 text-indigo-400 text-xs font-semibold uppercase tracking-wider mb-8">
        Multimodal Coordination-State Intelligence
      </div>

      <h1 className="text-5xl md:text-7xl font-extrabold tracking-tight text-white max-w-4xl leading-tight mb-6">
        Detect <span className="bg-gradient-to-r from-rose-500 via-indigo-400 to-cyan-400 bg-clip-text text-transparent">False Blockers</span> Before They Delay Delivery
      </h1>

      <p className="text-lg md:text-xl text-gray-400 max-w-2xl mb-10 leading-relaxed">
        DEADLOCK distinguishes <strong className="text-blue-400">what has actually happened</strong> from <strong className="text-purple-400">what team members believe has happened</strong>. Never let a team wait for completed work again.
      </p>

      <div className="flex items-center gap-4 mb-20">
        <Link
          href="/workspace"
          className="inline-flex items-center gap-2 px-6 py-3 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white font-medium text-base transition-all shadow-lg shadow-indigo-600/20"
        >
          Open Dashboard
          <ArrowRight className="w-4 h-4" />
        </Link>
      </div>

      <div className="grid md:grid-cols-3 gap-6 max-w-5xl w-full text-left">
        <div className="p-6 rounded-xl bg-[#12121a] border border-[#1e1e2e]">
          <Layers className="w-8 h-8 text-indigo-400 mb-4" />
          <h3 className="text-lg font-semibold text-white mb-2">Multimodal Ingestion</h3>
          <p className="text-sm text-gray-400 leading-relaxed">
            Ingest voice notes, screenshots, task board captures, Slack messages, and documents into a unified evidence layer.
          </p>
        </div>

        <div className="p-6 rounded-xl bg-[#12121a] border border-[#1e1e2e]">
          <Zap className="w-8 h-8 text-rose-400 mb-4" />
          <h3 className="text-lg font-semibold text-white mb-2">Reality vs Belief Graphs</h3>
          <p className="text-sm text-gray-400 leading-relaxed">
            Independently track verifiable factual state against person-specific beliefs to pinpoint exact coordination mismatches.
          </p>
        </div>

        <div className="p-6 rounded-xl bg-[#12121a] border border-[#1e1e2e]">
          <ShieldCheck className="w-8 h-8 text-emerald-400 mb-4" />
          <h3 className="text-lg font-semibold text-white mb-2">Minimum Information Intervention</h3>
          <p className="text-sm text-gray-400 leading-relaxed">
            Generate precise, evidence-backed micro-interventions to unblock the highest-impact work instantly.
          </p>
        </div>
      </div>
    </div>
  );
}
