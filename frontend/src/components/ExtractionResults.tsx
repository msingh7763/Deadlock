import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import type { Claim, ExtractedEvidence, Source } from "@/lib/types";
import { FileAudio, FileImage, FileText, File, Loader2 } from "lucide-react";

export function ExtractionResults({ workspaceId, jobId, sources }: { workspaceId: string, jobId: string, sources: Source[] }) {
  const [evidence, setEvidence] = useState<ExtractedEvidence[]>([]);
  const [loading, setLoading] = useState(true);
  const [claims, setClaims] = useState<Claim[]>([]);

  useEffect(() => {
    Promise.all([api.getWorkspaceEvidence(workspaceId, jobId), api.getWorkspaceClaims(workspaceId, jobId)])
      .then(([evidenceResult, claimsResult]) => {
        setEvidence(evidenceResult);
        setClaims(claimsResult);
      })
      .catch(console.error)
      .finally(() => setLoading(false));
  }, [workspaceId, jobId]);

  if (loading) return <div className="p-8 text-center flex items-center justify-center space-x-2"><Loader2 className="w-5 h-5 animate-spin"/><span>Loading extraction results...</span></div>;
  if (evidence.length === 0) return <div className="p-8 text-center text-gray-500">No evidence extracted yet.</div>;

  return (
    <div className="space-y-6 mt-8">
      <h3 className="text-xl font-bold">Extraction Results</h3>
      <section className="border rounded-lg p-4 bg-slate-950 text-white">
        <h4 className="font-semibold mb-4">Atomic Claims</h4>
        {claims.length === 0 ? <p className="text-sm text-gray-400">No evidence-grounded claims were accepted.</p> : (
          <div className="space-y-3">
            {claims.map((claim) => (
              <article key={claim.id} className="rounded border border-slate-700 p-3">
                <p className="font-medium">{claim.claim_text}</p>
                <p className="mt-1 text-xs text-cyan-300">
                  {claim.subject} / {claim.predicate} / {claim.object} · {claim.claim_type} · {claim.polarity} · {claim.certainty}
                </p>
                <p className="mt-2 text-xs text-gray-300">Confidence: {(claim.confidence * 100).toFixed(0)}%</p>
                {claim.provenance.map((link) => (
                  <div key={link.id} className="mt-2 border-l-2 border-emerald-500 pl-2 text-xs text-gray-300">
                    <span className="text-emerald-300">{link.support_type} · {link.source_location}</span>
                    <p>"{link.evidence_quote}"</p>
                  </div>
                ))}
              </article>
            ))}
          </div>
        )}
      </section>
      {sources.map(source => {
        const sourceEvidence = evidence.filter(e => e.source_id === source.id);
        if (sourceEvidence.length === 0) return null;

        let Icon = File;
        if (source.source_type === "AUDIO") Icon = FileAudio;
        if (source.source_type === "IMAGE") Icon = FileImage;
        if (source.source_type === "TEXT") Icon = FileText;

        return (
          <div key={source.id} className="border rounded-lg p-4 bg-white shadow-sm">
            <div className="flex items-center space-x-3 mb-4 border-b pb-3">
              <Icon className="w-5 h-5 text-indigo-500" />
              <div>
                <h4 className="font-semibold text-gray-900">{source.original_filename}</h4>
                <div className="text-xs text-gray-500 uppercase tracking-wide flex space-x-3 mt-1">
                  <span>{source.source_type}</span>
                  <span>{sourceEvidence.length} Evidence Records</span>
                </div>
              </div>
            </div>

            <div className="space-y-3">
              {sourceEvidence.map(ev => (
                <div key={ev.id} className="bg-gray-50 rounded p-3 text-sm border border-gray-100 flex flex-col space-y-2">
                  <div className="flex justify-between items-start">
                    <span className="inline-block px-2 py-1 bg-indigo-100 text-indigo-800 rounded text-xs font-medium">
                      {ev.evidence_type}
                    </span>
                    {ev.provider && (
                      <span className="text-xs text-gray-400">
                        {ev.provider} {ev.model_name ? `(${ev.model_name})` : ''}
                      </span>
                    )}
                  </div>
                  
                  <div className="text-gray-800 font-medium whitespace-pre-wrap">
                    {ev.content}
                  </div>
                  
                  {ev.normalized_content && (
                    <div className="text-gray-600 border-t pt-2 mt-2">
                      <span className="text-xs text-gray-400 uppercase">Normalized:</span>
                      <p>{ev.normalized_content}</p>
                    </div>
                  )}

                  {ev.metadata_json && Object.keys(ev.metadata_json).length > 0 && (
                    <div className="text-xs text-gray-500 pt-1 flex flex-wrap gap-3">
                      {Object.entries(ev.metadata_json).map(([k, v]) => (
                        <span key={k}><strong>{k}:</strong> {JSON.stringify(v)}</span>
                      ))}
                    </div>
                  )}
                  
                  {ev.confidence && (
                    <div className="text-xs text-green-600">
                      Confidence: {(ev.confidence * 100).toFixed(1)}%
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
        );
      })}
    </div>
  );
}
