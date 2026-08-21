import { create } from "zustand";
import type { PipelineProgress } from "@/lib/types";

interface PipelineState {
  progress: Record<string, PipelineProgress>;
  setProgress: (jobId: string, progress: PipelineProgress) => void;
  clearProgress: (jobId: string) => void;
}

export const usePipelineStore = create<PipelineState>((set) => ({
  progress: {},
  setProgress: (jobId, progress) =>
    set((state) => ({
      progress: { ...state.progress, [jobId]: progress },
    })),
  clearProgress: (jobId) =>
    set((state) => {
      const { [jobId]: _, ...rest } = state.progress;
      return { progress: rest };
    }),
}));
