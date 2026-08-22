"use client";

import { use, useEffect, useState, useCallback, useRef } from "react";
import Link from "next/link";
import { api } from "@/lib/api";
import { useSSE } from "@/hooks/useSSE";
import type { AnalysisJob, JobStatus, PipelineStage, SSEJobEvent, Source } from "@/lib/types";
import { ExtractionResults } from "@/components/ExtractionResults";
import {
  Activity,
  ArrowLeft,
  CheckCircle2,
  Clock,
  Play,
  XCircle,
  AlertTriangle,
  Loader2,
  RefreshCw,
  Info,
  ShieldCheck,
  Ban,
} from "lucide-react";

const PIPELINE_STAGES: { stage: PipelineStage; label: string; phase: string }[] = [
  { stage: "QUEUED", label: "Queued", phase: "Infrastructure" },
  { stage: "PREPARING", label: "Preparing Workspace", phase: "Infrastructure" },
  { stage: "VALIDATING_SOURCES", label: "Validating Evidence", phase: "Infrastructure" },
  { stage: "TRANSCRIBING", label: "Audio Transcription", phase: "Phase 4 (Listener)" },
  { stage: "ANALYZING_IMAGES", label: "Vision Processing", phase: "Phase 4 (Observer)" },
  { stage: "EXTRACTING_CLAIMS", label: "Claim Extraction", phase: "Phase 4 (Interpreter)" },
  { stage: "RECONSTRUCTING_STATES", label: "State Reasoning", phase: "Phase 7 (Reasoner)" },
  { stage: "DETECTING_MISMATCHES", label: "Mismatch Engine", phase: "Phase 8 (Detector)" },
  { stage: "VERIFYING", label: "Independent Verification", phase: "Phase 9 (Skeptic)" },
  { stage: "COMPUTING_INTERVENTIONS", label: "Intervention Engine", phase: "Phase 10" },
  { stage: "COMPLETED", label: "Pipeline Finished", phase: "Infrastructure Ready" },
];

export default function PipelinePage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id: workspaceId } = use(params);

  const [sources, setSources] = useState<Source[]>([]);
  const [selectedSourceIds, setSelectedSourceIds] = useState<string[]>([]);
  const [loadingSources, setLoadingSources] = useState(true);

  // Active Job State
  const [activeJob, setActiveJob] = useState<AnalysisJob | null>(null);
  const [startingJob, setStartingJob] = useState(false);
  const logEndRef = useRef<HTMLDivElement>(null);
  const [cancellingJob, setCancellingJob] = useState(false);
  const [eventLog, setEventLog] = useState<SSEJobEvent[]>([]);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  // Load sources for workspace
  const fetchSources = useCallback(async () => {
    try {
      setLoadingSources(true);
      const list = await api.listWorkspaceSources(workspaceId);
      setSources(list);
      // Default select all sources
      setSelectedSourceIds(list.map((s) => s.id));
    } catch (err: any) {
      console.error("Failed to load sources", err);
    } finally {
      setLoadingSources(false);
    }
  }, [workspaceId]);

  useEffect(() => {
    fetchSources();
  }, [fetchSources]);

  // Connect to SSE event stream if active job is running/queued
  const sseUrl =
    activeJob && (activeJob.status === "QUEUED" || activeJob.status === "RUNNING")
      ? `/api/analysis/${activeJob.id}/events`
      : null;

  const { data: sseData } = useSSE<SSEJobEvent>(sseUrl);

  // Handle SSE live progress update
  useEffect(() => {
    if (sseData && activeJob) {
      setActiveJob((prev) =>
        prev
          ? {
              ...prev,
              status: sseData.status,
              current_stage: sseData.current_stage,
              progress_pct: sseData.progress_pct,
            }
          : null
      );
      setEventLog((prev) => [
        ...prev,
        sseData,
      ]);
    }
  }, [sseData]);

  // Poll persisted state as a fallback when a fast job finishes before SSE connects.
  useEffect(() => {
    if (!activeJob || !["QUEUED", "RUNNING"].includes(activeJob.status)) return;

    const refreshJob = async () => {
      try {
        const latestJob = await api.getAnalysisJob(activeJob.id);
        setActiveJob(latestJob);
      } catch (err) {
        console.error("Failed to refresh analysis job", err);
      }
    };

    const intervalId = window.setInterval(refreshJob, 1000);
    return () => window.clearInterval(intervalId);
  }, [activeJob?.id, activeJob?.status]);

  // Start new Analysis Job
  const handleStartAnalysis = async () => {
    if (selectedSourceIds.length === 0) {
      setErrorMsg("Please select at least one uploaded source for analysis.");
      return;
    }
    setStartingJob(true);
    setErrorMsg(null);
    setEventLog([]);

    try {
      const job = await api.createAnalysisJob(workspaceId, selectedSourceIds);
      setActiveJob(job);
      setEventLog([{ job_id: job.id, status: job.status, current_stage: job.current_stage, progress_pct: job.progress_pct, message: `AnalysisJob ${job.id} created and queued.`, timestamp: new Date().toISOString() } as SSEJobEvent]);
    } catch (err: any) {
      setErrorMsg(err.message || "Failed to start analysis job.");
    } finally {
      setStartingJob(false);
    }
  };

  // Cancel Job
  const handleCancelJob = async () => {
    if (!activeJob) return;
    setCancellingJob(true);
    try {
      await api.cancelAnalysisJob(activeJob.id);
      setActiveJob((prev) => (prev ? { ...prev, status: "CANCELLED" } : null));
    } catch (err: any) {
      alert("Failed to cancel job: " + err.message);
    } finally {
      setCancellingJob(false);
    }
  };

  const toggleSourceSelect = (id: string) => {
    setSelectedSourceIds((prev) =>
      prev.includes(id) ? prev.filter((item) => item !== id) : [...prev, id]
    );
  };

  const getStatusBadge = (status: JobStatus) => {
    switch (status) {
      case "QUEUED":
        return (
          <span className="px-2.5 py-1 rounded-full bg-amber-500/20 text-amber-400 text-xs font-semibold flex items-center gap-1">
            <Clock className="w-3.5 h-3.5" /> QUEUED
          </span>
        );
      case "RUNNING":
        return (
          <span className="px-2.5 py-1 rounded-full bg-indigo-500/20 text-indigo-400 text-xs font-semibold flex items-center gap-1">
            <Loader2 className="w-3.5 h-3.5 animate-spin" /> RUNNING
          </span>
        );
      case "COMPLETED":
        return (
          <span className="px-2.5 py-1 rounded-full bg-emerald-500/20 text-emerald-400 text-xs font-semibold flex items-center gap-1">
            <CheckCircle2 className="w-3.5 h-3.5" /> COMPLETED
          </span>
        );
      case "FAILED":
        return (
          <span className="px-2.5 py-1 rounded-full bg-rose-500/20 text-rose-400 text-xs font-semibold flex items-center gap-1">
            <XCircle className="w-3.5 h-3.5" /> FAILED
          </span>
        );
      case "CANCELLED":
        return (
          <span className="px-2.5 py-1 rounded-full bg-gray-500/20 text-gray-400 text-xs font-semibold flex items-center gap-1">
            <Ban className="w-3.5 h-3.5" /> CANCELLED
          </span>
        );
      default:
        return null;
    }
  };

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      {/* Header */}
      <div className="mb-6 flex items-center justify-between">
        <div>
          <Link
            href={`/workspace/${workspaceId}`}
            className="inline-flex items-center gap-1 text-xs text-indigo-400 hover:underline mb-2"
          >
            <ArrowLeft className="w-3 h-3" /> Back to Workspace
          </Link>
          <h1 className="text-3xl font-bold text-white flex items-center gap-3">
            <Activity className="w-7 h-7 text-indigo-400" />
            Live Pipeline Progress
          </h1>
          <p className="text-sm text-gray-400 mt-1">
            Asynchronous analysis execution system and real-time SSE progress streaming.
          </p>
        </div>
      </div>

      {/* Info Banner */}
      <div className="mb-8 p-4 rounded-xl bg-cyan-500/10 border border-cyan-500/20 text-cyan-300 text-xs flex items-start gap-3">
        <ShieldCheck className="w-5 h-5 shrink-0 text-cyan-400 mt-0.5" />
        <div>
          <strong className="block text-white font-medium text-sm mb-0.5">
            Phase 3 Analysis Pipeline Infrastructure Ready
          </strong>
          Select uploaded evidence sources below and launch an asynchronous analysis job. Job state is persisted in PostgreSQL, enqueued in Redis, processed by background workers, and streamed live via SSE.
        </div>
      </div>

      <div className="grid lg:grid-cols-12 gap-8">
        {/* Left Column: Source Selection & Trigger */}
        <div className="lg:col-span-5 space-y-6">
          <div className="p-6 rounded-xl bg-[#12121a] border border-[#1e1e2e]">
            <h3 className="text-lg font-semibold text-white mb-3 flex items-center justify-between">
              <span>Select Evidence Sources</span>
              <span className="text-xs font-mono text-gray-400">
                {selectedSourceIds.length} / {sources.length} selected
              </span>
            </h3>

            {loadingSources ? (
              <div className="py-8 text-center text-gray-500">
                <Loader2 className="w-6 h-6 animate-spin mx-auto text-indigo-500" />
              </div>
            ) : sources.length === 0 ? (
              <div className="text-center py-6 text-xs text-gray-400">
                No uploaded evidence sources found.{" "}
                <Link
                  href={`/workspace/${workspaceId}/upload`}
                  className="text-indigo-400 underline"
                >
                  Upload evidence first
                </Link>
                .
              </div>
            ) : (
              <div className="space-y-2 max-h-60 overflow-y-auto pr-1">
                {sources.map((src) => (
                  <label
                    key={src.id}
                    className={`flex items-center justify-between p-3 rounded-lg border text-xs cursor-pointer transition-colors ${
                      selectedSourceIds.includes(src.id)
                        ? "border-indigo-500/50 bg-indigo-500/10 text-white"
                        : "border-[#1e1e2e] bg-[#0a0a0f] text-gray-400 hover:border-gray-700"
                    }`}
                  >
                    <div className="flex items-center gap-2.5 truncate">
                      <input
                        type="checkbox"
                        checked={selectedSourceIds.includes(src.id)}
                        onChange={() => toggleSourceSelect(src.id)}
                        className="rounded border-gray-700 bg-gray-900 text-indigo-600 focus:ring-0"
                      />
                      <span className="font-mono text-[10px] px-1.5 py-0.5 rounded bg-[#1e1e2e] text-gray-300">
                        {src.source_type}
                      </span>
                      <span className="truncate">{src.original_filename}</span>
                    </div>
                  </label>
                ))}
              </div>
            )}

            {errorMsg && (
              <div className="mt-4 p-3 rounded-lg bg-rose-500/10 border border-rose-500/30 text-rose-400 text-xs flex items-center gap-2">
                <AlertTriangle className="w-4 h-4 shrink-0" />
                <span>{errorMsg}</span>
              </div>
            )}

            <button
              onClick={handleStartAnalysis}
              disabled={startingJob || sources.length === 0}
              className="w-full mt-6 py-3 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white font-medium text-sm transition-all shadow-lg shadow-indigo-600/20 flex items-center justify-center gap-2 disabled:opacity-50"
            >
              {startingJob ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin" /> Enqueueing Job...
                </>
              ) : (
                <>
                  <Play className="w-4 h-4" /> Start Asynchronous Pipeline Job
                </>
              )}
            </button>
          </div>
        </div>

        {/* Right Column: Live Job Execution & Progress */}
        <div className="lg:col-span-7 space-y-6">
          {!activeJob ? (
            <div className="p-12 text-center bg-[#12121a] rounded-xl border border-[#1e1e2e] text-gray-500">
              <Activity className="w-10 h-10 mx-auto mb-3 text-gray-600" />
              <h3 className="text-sm font-medium text-white mb-1">No Active Pipeline Job</h3>
              <p className="text-xs text-gray-400">
                Select evidence sources on the left and click "Start Asynchronous Pipeline Job" to execute.
              </p>
            </div>
          ) : (
            <div className="p-6 rounded-xl bg-[#12121a] border border-[#1e1e2e] space-y-6">
              {/* Job Header */}
              <div className="flex items-center justify-between border-b border-[#1e1e2e] pb-4">
                <div>
                  <div className="text-[11px] font-mono text-gray-400 uppercase tracking-wider">
                    Analysis Job ID: {activeJob.id.substring(0, 8)}...
                  </div>
                  <h3 className="text-lg font-bold text-white mt-0.5">
                    Stage: <span className="text-indigo-400">{activeJob.current_stage}</span>
                  </h3>
                </div>

                <div className="flex items-center gap-3">
                  {getStatusBadge(activeJob.status)}
                  {(activeJob.status === "QUEUED" || activeJob.status === "RUNNING") && (
                    <button
                      onClick={handleCancelJob}
                      disabled={cancellingJob}
                      className="px-3 py-1 rounded-lg bg-rose-500/10 hover:bg-rose-500/20 text-rose-400 text-xs font-medium border border-rose-500/20 transition-colors"
                    >
                      {cancellingJob ? "Cancelling..." : "Cancel Job"}
                    </button>
                  )}
                </div>
              </div>

              {/* Progress Bar */}
              <div>
                <div className="flex items-center justify-between text-xs mb-1.5 font-mono">
                  <span className="text-gray-400">Pipeline Execution Progress</span>
                  <span className="text-indigo-400 font-bold">
                    {Math.round(activeJob.progress_pct)}%
                  </span>
                </div>
                <div className="w-full bg-[#0a0a0f] rounded-full h-3 p-0.5 border border-[#1e1e2e]">
                  <div
                    className="bg-gradient-to-r from-indigo-500 to-cyan-400 h-full rounded-full transition-all duration-500"
                    style={{ width: `${Math.max(activeJob.progress_pct, 5)}%` }}
                  />
                </div>
              </div>

              {/* Error Output if Failed */}
              {activeJob.status === "FAILED" && (
                <div className="p-4 rounded-lg bg-rose-500/10 border border-rose-500/30 text-rose-300 text-xs space-y-1">
                  <strong className="block text-rose-400 font-semibold">
                    Job Execution Error ({activeJob.error_code || "FAILED"})
                  </strong>
                  <p>{activeJob.error_message || "An error occurred during pipeline execution."}</p>
                </div>
              )}

              {/* Stage Map Timeline */}
              <div>
                <h4 className="text-xs font-semibold text-gray-300 uppercase tracking-wider mb-3">
                  Pipeline Stage Sequence
                </h4>
                <div className="grid grid-cols-2 sm:grid-cols-3 gap-2 text-xs">
                  {PIPELINE_STAGES.slice(0, 3).map((item) => {
                    const isCompleted = activeJob.progress_pct >= 100 || activeJob.status === "COMPLETED";
                    const isCurrent = activeJob.current_stage === item.stage && activeJob.status === "RUNNING";
                    return (
                      <div
                        key={item.stage}
                        className={`p-2.5 rounded-lg border flex flex-col justify-between ${
                          isCompleted
                            ? "border-emerald-500/30 bg-emerald-500/5 text-emerald-300"
                            : isCurrent
                            ? "border-indigo-500 bg-indigo-500/10 text-indigo-300 animate-pulse"
                            : "border-[#1e1e2e] bg-[#0a0a0f] text-gray-500"
                        }`}
                      >
                        <span className="font-medium">{item.label}</span>
                        <span className="text-[10px] text-gray-500 mt-1 font-mono">{item.phase}</span>
                      </div>
                    );
                  })}
                </div>
              </div>

                            {/* Live SSE Event Log */}
              <div>
                <h4 className="text-xs font-semibold text-gray-300 uppercase tracking-wider mb-2 flex items-center justify-between">
                  <span>Live SSE Event Stream</span>
                  <span className="text-[10px] text-gray-500 font-mono">
                    {eventLog.length} events received
                  </span>
                </h4>
                <div className="bg-gray-900 rounded-lg p-4 font-mono text-xs overflow-y-auto max-h-[300px] border border-gray-800 shadow-inner">
                  {eventLog.length === 0 ? (
                    <div className="text-gray-500 italic">Waiting for pipeline events...</div>
                  ) : (
                    eventLog.map((evt, idx) => (
                      <div key={idx} className="mb-1 text-gray-300">
                        <span className="text-indigo-400">[{new Date(evt.timestamp).toLocaleTimeString()}]</span>{" "}
                        <span className="text-gray-400 mr-2">{evt.current_stage}:</span>
                        {evt.message}
                      </div>
                    ))
                  )}
                  <div ref={logEndRef} />
                </div>
              </div>

              {/* Show Extraction Results if extraction is complete or partial failure */}
              {(activeJob.status === "COMPLETED" || activeJob.status === "PARTIAL_FAILURE") && (
                <ExtractionResults workspaceId={workspaceId} jobId={activeJob.id} sources={sources} />
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}




