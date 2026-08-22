"use client";

import Link from "next/link";
import { usePathname, useParams } from "next/navigation";
import { ArrowLeft, Upload, Activity, GitBranch, Lightbulb, AlertTriangle } from "lucide-react";

export default function WorkspaceLayout({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const params = useParams() as { id: string };
  const workspaceId = params.id;

  const tabs = [
    { href: `/workspace/${workspaceId}/upload`, label: "Upload", icon: <Upload className="w-4 h-4" /> },
    { href: `/workspace/${workspaceId}/pipeline`, label: "Pipeline", icon: <Activity className="w-4 h-4" /> },
    { href: `/workspace/${workspaceId}/graph`, label: "Graph", icon: <GitBranch className="w-4 h-4" /> },
    { href: `/workspace/${workspaceId}/mismatches`, label: "Mismatches", icon: <AlertTriangle className="w-4 h-4" /> },
    { href: `/workspace/${workspaceId}/interventions`, label: "Interventions", icon: <Lightbulb className="w-4 h-4" /> },
    { href: `/workspace/${workspaceId}/review`, label: "Human Review", icon: <AlertTriangle className="w-4 h-4" /> },
  ];

  return (
    <div className="max-w-7xl mx-auto px-4 py-4">
      {/* Back link */}
      <div className="mb-4 flex items-center gap-2">
        <Link href="/" className="inline-flex items-center gap-1 text-xs text-indigo-400 hover:underline">
          <ArrowLeft className="w-3 h-3" /> Back to Home
        </Link>
        <h1 className="text-2xl font-bold text-white">Workspace {workspaceId}</h1>
      </div>

      {/* Tab navigation */}
      <nav className="mb-6 flex flex-wrap gap-2">
        {tabs.map((tab) => (
          <Link
            key={tab.href}
            href={tab.href}
            className={`inline-flex items-center gap-1 rounded-md px-3 py-1.5 text-sm font-medium transition-colors 
              ${pathname?.startsWith(tab.href) ? "bg-indigo-600 text-white" : "bg-[#1e1e2e] text-gray-400 hover:bg-[#2e2e42]"}`}
          >
            {tab.icon}
            {tab.label}
          </Link>
        ))}
      </nav>

      {/* Page content */}
      <section>{children}</section>
    </div>
  );
}
