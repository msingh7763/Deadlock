import type { Workspace, Source, AnalysisJob } from "./types";

const API_BASE = "/api";

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json", ...options?.headers },
    ...options,
  });
  if (!res.ok) {
    const error = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(error.detail || "API request failed");
  }
  return res.json();
}

export const api = {
  // Workspaces
  listWorkspaces: async (): Promise<Workspace[]> => {
    const data = await request<{ workspaces: Workspace[] }>("/workspaces/");
    return data.workspaces;
  },

  createWorkspace: (data: { name: string; description?: string }) =>
    request<Workspace>("/workspaces/", {
      method: "POST",
      body: JSON.stringify(data),
    }),

  getWorkspace: (id: string) => request<Workspace>(`/workspaces/${id}`),

  // Sources (Ingestion)
  uploadSourceFile: async (workspaceId: string, file: File): Promise<Source> => {
    const formData = new FormData();
    formData.append("file", file);

    const res = await fetch(`${API_BASE}/workspaces/${workspaceId}/sources/upload`, {
      method: "POST",
      body: formData,
    });
    if (!res.ok) {
      const error = await res.json().catch(() => ({ detail: res.statusText }));
      throw new Error(error.detail || "File upload failed");
    }
    return res.json();
  },

  submitPastedText: async (workspaceId: string, text: string, title?: string): Promise<Source> => {
    return request<Source>(`/workspaces/${workspaceId}/sources/text`, {
      method: "POST",
      body: JSON.stringify({ text, title }),
    });
  },

  listWorkspaceSources: async (workspaceId: string): Promise<Source[]> => {
    const res = await fetch(`${API_BASE}/workspaces/${workspaceId}/sources`);
    if (!res.ok) throw new Error("Failed to list sources");
    const data = await res.json();
    return data.sources || [];
  },

  deleteSource: async (sourceId: string): Promise<void> => {
    const res = await fetch(`${API_BASE}/sources/${sourceId}`, {
      method: "DELETE",
    });
    if (!res.ok) throw new Error("Failed to delete source");
  },

  getSourceDetails: (sourceId: string) => request<Source>(`/sources/${sourceId}`),

  // Analysis Jobs (Pipeline)
  createAnalysisJob: async (workspaceId: string, sourceIds: string[]): Promise<AnalysisJob> => {
    return request<AnalysisJob>(`/workspaces/${workspaceId}/analysis`, {
      method: "POST",
      body: JSON.stringify({ source_ids: sourceIds }),
    });
  },

  getAnalysisJob: (jobId: string) => request<AnalysisJob>(`/analysis/${jobId}`),

  cancelAnalysisJob: (jobId: string) =>
    request<{ job_id: string; status: string; message: string }>(`/analysis/${jobId}/cancel`, {
      method: "POST",
    }),

  // Extracted Evidence (Phase 4)
  getWorkspaceEvidence: (workspaceId: string, jobId?: string) =>
    request<import('./types').ExtractedEvidence[]>(
      `/workspaces/${workspaceId}/evidence${jobId ? `?job_id=${jobId}` : ''}`
    ),
    
  getSourceEvidence: (sourceId: string) => 
    request<import('./types').ExtractedEvidence[]>(`/sources/${sourceId}/evidence`),

  getWorkspaceClaims: (workspaceId: string, jobId?: string) =>
    request<import('./types').Claim[]>(
      `/workspaces/${workspaceId}/claims${jobId ? `?job_id=${jobId}` : ''}`
    ),

  getClaimEvidence: (claimId: string) =>
    request<import('./types').ClaimEvidence[]>(`/claims/${claimId}/evidence`),

  getWorkspaceMismatches: (workspaceId: string) =>
    request<import('./types').Mismatch[]>(`/mismatches/workspaces/${workspaceId}`),

  getReviewQueue: (workspaceId: string) =>
    request<import('./types').Mismatch[]>(`/review/queue?workspace_id=${workspaceId}`),

  getWorkspaceInterventions: (workspaceId: string) =>
    request<import('./types').Intervention[]>(`/interventions/workspaces/${workspaceId}`),

  getWorkspaceGraphs: (workspaceId: string) =>
    request<import('./types').StateGraphs>(`/graphs/workspaces/${workspaceId}`),

  reviewMismatch: (mismatchId: string, action: import('./types').ReviewAction, reviewer?: string, notes?: string) =>
    request<{ mismatch_id: string; human_review_status: string }>(`/review/mismatches/${mismatchId}`, {
      method: "POST",
      body: JSON.stringify({ action, reviewer, notes }),
    }),
};
