"use client";

import { useEffect, useState, use } from "react";
import Link from "next/link";
import { api } from "@/lib/api";
import type { Workspace } from "@/lib/types";
import {
  Upload,
  Activity,
  GitBranch,
  AlertTriangle,
  Lightbulb,
  CheckCircle,
  Loader2,
} from "lucide-react";

export default function WorkspaceDetailPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = use(params);
  const [workspace, setWorkspace] = useState<Workspace | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .getWorkspace(id)
      .then(setWorkspace)
      .catch(console.error)
      .finally(() => setLoading(false));
  }, [id]);

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[50vh]">
        <Loader2 className="w-8 h-8 animate-spin text-indigo-500" />
      </div>
    );
  }

  if (!workspace) {
    return (
      <div className="max-w-7xl mx-auto px-4 py-16 text-center">
        <h2 className="text-2xl font-bold text-white mb-2">Workspace Not Found</h2>
        <Link href="/workspace" className="text-indigo-400 hover:underline text-sm">
          Return to Workspaces
        </Link>
      </div>
    );
  }

  const navCards = [
    {
      title: "Multimodal Upload",
      description: "Upload audio notes, screenshots, documents, and messages.",
      href: `/workspace/${id}/upload`,
      icon: Upload,
      color: "text-indigo-400",
    },
    {
      title: "Live Pipeline Progress",
      description: "Monitor real-time 5-stage AI analysis pipeline execution.",
      href: `/workspace/${id}/pipeline`,
      icon: Activity,
      color: "text-cyan-400",
    },
    {
      title: "Coordination Graph",
      description: "Visualize Reality Graph, Belief Graph, and Action state.",
      href: `/workspace/${id}/graph`,
      icon: GitBranch,
      color: "text-purple-400",
    },
    {
      title: "Mismatch Investigation",
      description: "Explore false blockers, stale beliefs, and contradictory facts.",
      href: `/workspace/${id}/mismatches`,
      icon: AlertTriangle,
      color: "text-rose-400",
    },
    {
      title: "Minimum Information Interventions",
      description: "View prioritized micro-interventions to unblock high-impact work.",
      href: `/workspace/${id}/interventions`,
      icon: Lightbulb,
      color: "text-amber-400",
    },
    {
      title: "Human Review",
      description: "Confirm, reject, or correct AI-detected state mismatches.",
      href: `/workspace/${id}/review`,
      icon: CheckCircle,
      color: "text-emerald-400",
    },
  ];

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      <div className="mb-8">
        <div className="text-xs text-gray-500 uppercase tracking-wider mb-1">Workspace</div>
        <h1 className="text-3xl font-bold text-white">{workspace.name}</h1>
        {workspace.description && (
          <p className="text-sm text-gray-400 mt-2 max-w-2xl">{workspace.description}</p>
        )}
      </div>

      <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
        {navCards.map((card) => {
          const Icon = card.icon;
          return (
            <Link
              key={card.href}
              href={card.href}
              className="p-6 rounded-xl bg-[#12121a] border border-[#1e1e2e] hover:border-indigo-500/50 transition-all flex flex-col justify-between group"
            >
              <div>
                <Icon className={`w-8 h-8 ${card.color} mb-4`} />
                <h3 className="text-lg font-semibold text-white group-hover:text-indigo-400 transition-colors mb-2">
                  {card.title}
                </h3>
                <p className="text-sm text-gray-400 leading-relaxed">{card.description}</p>
              </div>
            </Link>
          );
        })}
      </div>
    </div>
  );
}
