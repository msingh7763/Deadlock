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
    const data = await request<{ sources: Source[] }>(`/workspaces/${workspaceId}/sources`);
    return data.sources;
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
};
