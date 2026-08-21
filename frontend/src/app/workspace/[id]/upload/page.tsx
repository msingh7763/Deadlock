"use client";

import { use, useEffect, useState, useRef, useCallback } from "react";
import Link from "next/link";
import { api } from "@/lib/api";
import type { Source, SourceType } from "@/lib/types";
import {
  Upload,
  FileText,
  Mic,
  Image as ImageIcon,
  FileCode,
  Trash2,
  AlertCircle,
  CheckCircle2,
  Loader2,
  ArrowLeft,
  Info,
  Plus,
} from "lucide-react";

export default function MultimodalUploadPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id: workspaceId } = use(params);
  const [sources, setSources] = useState<Source[]>([]);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<"file" | "text">("file");

  // File upload state
  const [uploading, setUploading] = useState(false);
  const [dragOver, setDragOver] = useState(false);
  const [uploadError, setUploadError] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  // Text paste state
  const [pastedTitle, setPastedTitle] = useState("");
  const [pastedText, setPastedText] = useState("");
  const [submittingText, setSubmittingText] = useState(false);
  const [textError, setTextError] = useState<string | null>(null);

  const fetchSources = useCallback(async () => {
    try {
      const list = await api.listWorkspaceSources(workspaceId);
      setSources(list);
    } catch (err: any) {
      console.error("Failed to load sources", err);
    } finally {
      setLoading(false);
    }
  }, [workspaceId]);

  useEffect(() => {
    fetchSources();
  }, [fetchSources]);

  // Handle file uploads
  const handleFiles = async (files: FileList | File[]) => {
    if (!files || files.length === 0) return;
    setUploading(true);
    setUploadError(null);

    for (let i = 0; i < files.length; i++) {
      const file = files[i];
      try {
        await api.uploadSourceFile(workspaceId, file);
      } catch (err: any) {
        setUploadError(err.message || `Failed to upload ${file.name}`);
        break;
      }
    }
    setUploading(false);
    fetchSources();
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setDragOver(false);
    if (e.dataTransfer.files) {
      handleFiles(e.dataTransfer.files);
    }
  };

  // Handle pasted text submission
  const handleTextSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!pastedText.trim()) {
      setTextError("Text content cannot be empty.");
      return;
    }
    setSubmittingText(true);
    setTextError(null);
    try {
      await api.submitPastedText(workspaceId, pastedText, pastedTitle.trim() || undefined);
      setPastedText("");
      setPastedTitle("");
      fetchSources();
    } catch (err: any) {
      setTextError(err.message || "Failed to submit text.");
    } finally {
      setSubmittingText(false);
    }
  };

  // Handle source deletion
  const handleDeleteSource = async (sourceId: string) => {
    try {
      await api.deleteSource(sourceId);
      setSources((prev) => prev.filter((s) => s.id !== sourceId));
    } catch (err: any) {
      alert("Failed to delete source: " + err.message);
    }
  };

  const formatFileSize = (bytes: number) => {
    if (bytes === 0) return "0 B";
    const k = 1024;
    const sizes = ["B", "KB", "MB", "GB"];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(1)) + " " + sizes[i];
  };

  const getSourceIcon = (type: SourceType) => {
    switch (type) {
      case "AUDIO":
        return <Mic className="w-5 h-5 text-indigo-400" />;
      case "IMAGE":
        return <ImageIcon className="w-5 h-5 text-cyan-400" />;
      case "TEXT":
        return <FileText className="w-5 h-5 text-purple-400" />;
      case "DOCUMENT":
        return <FileCode className="w-5 h-5 text-emerald-400" />;
      default:
        return <FileText className="w-5 h-5 text-gray-400" />;
    }
  };

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      {/* Header & Navigation */}
      <div className="mb-6 flex items-center justify-between">
        <div>
          <Link
            href={`/workspace/${workspaceId}`}
            className="inline-flex items-center gap-1 text-xs text-indigo-400 hover:underline mb-2"
          >
            <ArrowLeft className="w-3 h-3" /> Back to Workspace
          </Link>
          <h1 className="text-3xl font-bold text-white">Multimodal Evidence Upload</h1>
          <p className="text-sm text-gray-400 mt-1">
            Ingest raw voice notes, screenshots, task board captures, documents, or pasted messages.
          </p>
        </div>
      </div>

      {/* Evidence Ingestion Notice */}
      <div className="mb-8 p-4 rounded-xl bg-indigo-500/10 border border-indigo-500/20 text-indigo-300 text-xs flex items-start gap-3">
        <Info className="w-5 h-5 shrink-0 text-indigo-400 mt-0.5" />
        <div>
          <strong className="block text-white font-medium text-sm mb-0.5">
            Phase 2 Evidence Persistence Mode
          </strong>
          Uploaded evidence is validated, assigned safe storage keys, and permanently associated with this workspace. AI analysis (transcription, vision, claim extraction) will run in subsequent pipeline stages.
        </div>
      </div>

      <div className="grid lg:grid-cols-12 gap-8">
        {/* Left Column: Upload Forms */}
        <div className="lg:col-span-5 space-y-6">
          {/* Tabs */}
          <div className="flex border-b border-[#1e1e2e]">
            <button
              onClick={() => setActiveTab("file")}
              className={`flex-1 py-3 text-sm font-medium border-b-2 transition-colors flex items-center justify-center gap-2 ${
                activeTab === "file"
                  ? "border-indigo-500 text-indigo-400"
                  : "border-transparent text-gray-400 hover:text-gray-200"
              }`}
            >
              <Upload className="w-4 h-4" />
              Upload Files
            </button>
            <button
              onClick={() => setActiveTab("text")}
              className={`flex-1 py-3 text-sm font-medium border-b-2 transition-colors flex items-center justify-center gap-2 ${
                activeTab === "text"
                  ? "border-indigo-500 text-indigo-400"
                  : "border-transparent text-gray-400 hover:text-gray-200"
              }`}
            >
              <FileText className="w-4 h-4" />
              Paste Text
            </button>
          </div>

          {/* File Upload Tab */}
          {activeTab === "file" && (
            <div className="space-y-4">
              <div
                onDragOver={(e) => {
                  e.preventDefault();
                  setDragOver(true);
                }}
                onDragLeave={() => setDragOver(false)}
                onDrop={handleDrop}
                onClick={() => fileInputRef.current?.click()}
                className={`border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-all ${
                  dragOver
                    ? "border-indigo-500 bg-indigo-500/10"
                    : "border-[#1e1e2e] bg-[#12121a] hover:border-indigo-500/50"
                }`}
              >
                <input
                  type="file"
                  ref={fileInputRef}
                  onChange={(e) => e.target.files && handleFiles(e.target.files)}
                  multiple
                  accept=".mp3,.wav,.m4a,.webm,.png,.jpg,.jpeg,.webp,.pdf,.txt,.docx"
                  className="hidden"
                />
                {uploading ? (
                  <div className="flex flex-col items-center py-4 text-indigo-400">
                    <Loader2 className="w-8 h-8 animate-spin mb-2" />
                    <p className="text-sm font-medium">Validating & Persisting Evidence...</p>
                  </div>
                ) : (
                  <>
                    <Upload className="w-10 h-10 text-gray-500 mx-auto mb-3" />
                    <p className="text-sm text-white font-medium mb-1">
                      Drag & drop files here, or <span className="text-indigo-400 underline">browse</span>
                    </p>
                    <p className="text-xs text-gray-500">
                      Audio (mp3, wav, m4a), Images (png, jpg, webp), Docs (pdf, txt, docx)
                    </p>
                    <p className="text-xs text-gray-600 mt-2">Max file size: 50MB</p>
                  </>
                )}
              </div>

              {uploadError && (
                <div className="p-3 rounded-lg bg-rose-500/10 border border-rose-500/30 text-rose-400 text-xs flex items-center gap-2">
                  <AlertCircle className="w-4 h-4 shrink-0" />
                  <span>{uploadError}</span>
                </div>
              )}
            </div>
          )}

          {/* Paste Text Tab */}
          {activeTab === "text" && (
            <form onSubmit={handleTextSubmit} className="space-y-4 bg-[#12121a] p-6 rounded-xl border border-[#1e1e2e]">
              <div>
                <label className="block text-xs font-semibold text-gray-300 uppercase mb-1">
                  Title or Label (Optional)
                </label>
                <input
                  type="text"
                  placeholder="e.g. Rahul's Slack Message"
                  value={pastedTitle}
                  onChange={(e) => setPastedTitle(e.target.value)}
                  className="w-full px-3 py-2 rounded-lg bg-[#0a0a0f] border border-[#1e1e2e] text-white text-sm focus:outline-none focus:border-indigo-500"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-gray-300 uppercase mb-1">
                  Text Content
                </label>
                <textarea
                  rows={6}
                  required
                  placeholder="Paste text notes, Slack message logs, API contract notes, etc."
                  value={pastedText}
                  onChange={(e) => setPastedText(e.target.value)}
                  className="w-full px-3 py-2 rounded-lg bg-[#0a0a0f] border border-[#1e1e2e] text-white text-sm focus:outline-none focus:border-indigo-500 resize-none"
                />
              </div>

              {textError && (
                <div className="p-3 rounded-lg bg-rose-500/10 border border-rose-500/30 text-rose-400 text-xs flex items-center gap-2">
                  <AlertCircle className="w-4 h-4 shrink-0" />
                  <span>{textError}</span>
                </div>
              )}

              <button
                type="submit"
                disabled={submittingText}
                className="w-full py-2.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white font-medium text-sm transition-colors flex items-center justify-center gap-2 disabled:opacity-50"
              >
                {submittingText ? (
                  <>
                    <Loader2 className="w-4 h-4 animate-spin" /> Submitting...
                  </>
                ) : (
                  <>
                    <Plus className="w-4 h-4" /> Submit Text Note
                  </>
                )}
              </button>
            </form>
          )}
        </div>

        {/* Right Column: Ingested Evidence List */}
        <div className="lg:col-span-7">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-xl font-bold text-white flex items-center gap-2">
              Workspace Evidence Stream
              <span className="px-2 py-0.5 rounded-full bg-indigo-500/20 text-indigo-400 text-xs font-mono">
                {sources.length}
              </span>
            </h2>
          </div>

          {loading ? (
            <div className="flex items-center justify-center py-16 text-gray-500">
              <Loader2 className="w-6 h-6 animate-spin text-indigo-500" />
            </div>
          ) : sources.length === 0 ? (
            <div className="text-center py-16 px-4 bg-[#12121a] rounded-xl border border-[#1e1e2e]">
              <FileText className="w-10 h-10 text-gray-600 mx-auto mb-3" />
              <h3 className="text-sm font-medium text-white mb-1">No evidence uploaded yet</h3>
              <p className="text-xs text-gray-400">
                Upload voice notes, screenshots, or paste text messages to begin gathering evidence.
              </p>
            </div>
          ) : (
            <div className="space-y-3">
              {sources.map((src) => (
                <div
                  key={src.id}
                  className="p-4 rounded-xl bg-[#12121a] border border-[#1e1e2e] hover:border-[#2e2e42] transition-colors flex flex-col gap-2"
                >
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      <div className="p-2 rounded-lg bg-[#0a0a0f] border border-[#1e1e2e]">
                        {getSourceIcon(src.source_type)}
                      </div>
                      <div>
                        <h4 className="text-sm font-semibold text-white truncate max-w-xs">
                          {src.original_filename}
                        </h4>
                        <div className="flex items-center gap-2 text-xs text-gray-400 mt-0.5">
                          <span className="px-1.5 py-0.5 rounded bg-[#1e1e2e] text-gray-300 text-[10px] uppercase font-mono">
                            {src.source_type}
                          </span>
                          <span>{formatFileSize(src.size_bytes)}</span>
                          <span>•</span>
                          <span>{new Date(src.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</span>
                        </div>
                      </div>
                    </div>

                    <div className="flex items-center gap-3">
                      <span className="inline-flex items-center gap-1 text-[11px] font-medium text-emerald-400 bg-emerald-500/10 px-2 py-1 rounded-full border border-emerald-500/20">
                        <CheckCircle2 className="w-3 h-3" />
                        Persisted
                      </span>
                      <button
                        onClick={() => handleDeleteSource(src.id)}
                        className="p-1.5 rounded-lg text-gray-400 hover:text-rose-400 hover:bg-rose-500/10 transition-colors"
                        title="Delete Source"
                      >
                        <Trash2 className="w-4 h-4" />
                      </button>
                    </div>
                  </div>

                  {/* Raw text preview if text note */}
                  {src.raw_text && (
                    <div className="mt-2 p-2.5 rounded-lg bg-[#0a0a0f] border border-[#1e1e2e] text-xs text-gray-300 font-mono line-clamp-3 leading-relaxed whitespace-pre-wrap">
                      {src.raw_text}
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
