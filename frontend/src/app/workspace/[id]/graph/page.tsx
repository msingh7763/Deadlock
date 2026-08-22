"use client";
import { use, useEffect, useState } from "react";
import Link from "next/link";
import { ArrowLeft, GitBranch, Loader2, AlertCircle } from "lucide-react";
import { api } from "@/lib/api";
import type { GraphNode, StateGraphs } from "@/lib/types";

function NodeList({ title, nodes, tone }: { title: string; nodes: GraphNode[]; tone: string }) {
  return <section className="rounded-xl border border-[#1e1e2e] bg-[#12121a] p-5"><div className="mb-4 flex items-center justify-between"><h2 className="text-lg font-semibold text-white">{title}</h2><span className={`rounded-full px-2 py-1 text-xs ${tone}`}>{nodes.length} nodes</span></div>{nodes.length === 0 ? <p className="text-sm text-gray-500">No supported state has been reconstructed yet.</p> : <div className="space-y-3">{nodes.map((node) => <div key={node.id} className="rounded-lg border border-[#272739] bg-[#0a0a0f] p-3"><div className="flex items-start justify-between gap-3"><div><p className="text-sm font-medium text-white">{node.entity}</p><p className="mt-1 text-sm text-gray-300">{node.state}</p>{node.person && <p className="mt-2 text-xs text-gray-500">Actor: {node.person}</p>}</div><span className="shrink-0 font-mono text-xs text-cyan-400">{Math.round(node.confidence * 100)}%</span></div><p className="mt-2 text-[11px] text-gray-600">{node.evidence_ids.length} evidence reference(s)</p></div>)}</div>}</section>;
}

export default function GraphPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  const [graphs, setGraphs] = useState<StateGraphs | null>(null);
  const [error, setError] = useState<string | null>(null);

  // Top-level imports
import { ReactFlow, Background, Controls, MiniMap } from '@xyflow/react';

// Inside component, keep useEffect as originally defined (no changes needed)

// In render, after error handling, replace NodeList for reality with ReactFlow
{!graphs && !error && (
  <div className="flex justify-center py-16">
    <Loader2 className="h-7 w-7 animate-spin text-purple-400" />
  </div>
)}
{graphs && (
  <ReactFlow
    nodes={graphs.reality.nodes.map((node, idx) => ({
      id: node.id,
      data: { label: `${node.entity}: ${node.state}` },
      position: { x: (idx % 5) * 150, y: Math.floor(idx / 5) * 100 },
    }))}
    edges={[]}
    fitView
    style={{ width: '100%', height: '500px', background: '#1e1e2e' }}
  >
    <Background variant="dots" gap={12} size={1} />
    <Controls />
    <MiniMap />
  </ReactFlow>
)}


// Inside the component render after error handling:
{!graphs && !error && (
  <div className="flex justify-center py-16">
    <Loader2 className="h-7 w-7 animate-spin text-purple-400" />
  </div>
)}
{graphs && (
  <ReactFlow
    nodes={graphs.reality.nodes.map((node, idx) => ({
      id: node.id,
      data: { label: `${node.entity}: ${node.state}` },
      position: { x: (idx % 5) * 150, y: Math.floor(idx / 5) * 100 },
    }))}
    edges={[]}
    fitView
    style={{ width: '100%', height: '500px', background: '#1e1e2e' }}
  >
    <Background variant="dots" gap={12} size={1} />
    <Controls />
    <MiniMap />
  </ReactFlow>
)}


  return (
    <div className="mx-auto max-w-7xl px-4 py-8">
      <Link href={`/workspace/${id}`} className="mb-3 inline-flex items-center gap-1 text-xs text-indigo-400 hover:underline">
        <ArrowLeft className="h-3 w-3" /> Back to Workspace
      </Link>
      <div className="mb-8 flex items-center gap-3">
        <GitBranch className="h-7 w-7 text-purple-400" />
        <div><h1 className="text-2xl font-bold text-white">Coordination Graph</h1><p className="text-sm text-gray-400">Separate reality, beliefs, and uncertainty using traceable evidence.</p></div>
      </div>
      {error && <div className="mb-6 flex items-center gap-2 rounded-lg border border-rose-500/30 bg-rose-500/10 p-3 text-sm text-rose-300"><AlertCircle className="h-4 w-4" />{error}</div>}
      {!graphs && !error ? <div className="flex justify-center py-16"><Loader2 className="h-7 w-7 animate-spin text-purple-400" /></div> : graphs && (
        <>
          <div className="grid gap-6 lg:grid-cols-2">
            <NodeList title="Reality Graph" nodes={graphs.reality.nodes} tone="bg-emerald-500/10 text-emerald-300" />
            <section className="rounded-xl border border-[#1e1e2e] bg-[#12121a] p-5">
              <h2 className="mb-4 text-lg font-semibold text-white">Belief Graphs</h2>
              {graphs.beliefs.length === 0 ? <p className="text-sm text-gray-500">No actor beliefs found.</p> : <div className="space-y-5">{graphs.beliefs.map((belief) => <div key={belief.person}><h3 className="mb-2 text-sm font-medium text-purple-300">{belief.person}</h3><div className="space-y-2">{belief.nodes.map((node) => <div key={node.id} className="rounded-lg border border-[#272739] bg-[#0a0a0f] p-3 text-sm"><div className="flex justify-between"><span className="text-white">{node.entity}: <span className="text-gray-300">{node.state}</span></span><span className="font-mono text-xs text-cyan-400">{Math.round(node.confidence * 100)}%</span></div></div>)}</div></div>)}</div>}
            </section>
          </div>
          {(graphs.conflicts.length > 0 || graphs.uncertainties.length > 0) && <section className="mt-6 rounded-xl border border-amber-500/20 bg-amber-500/5 p-5"><h2 className="mb-3 text-lg font-semibold text-white">Conflicts and Uncertainty</h2>{[...graphs.conflicts, ...graphs.uncertainties].map((item, index) => <p key={`${item}-${index}`} className="mb-2 text-sm text-amber-200">{item}</p>)}</section>}
        </>
      )}
    </div>
  );
}
