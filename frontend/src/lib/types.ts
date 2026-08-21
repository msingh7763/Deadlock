export type ClaimType = 'FACT' | 'BELIEF' | 'DECISION' | 'WAITING' | 'COMMITMENT' | 'CONTRADICTION' | 'UNKNOWN';
export type SourceType = 'AUDIO' | 'IMAGE' | 'TEXT' | 'DOCUMENT';
export type JobStatus = 'QUEUED' | 'RUNNING' | 'PARTIAL_FAILURE' | 'COMPLETED' | 'FAILED' | 'CANCELLED';

export type PipelineStage = 
  | 'QUEUED'
  | 'PREPARING'
  | 'VALIDATING_SOURCES'
  | 'TRANSCRIBING'
  | 'ANALYZING_IMAGES'
  | 'PROCESSING_DOCUMENTS'
  | 'EXTRACTING_CLAIMS'
  | 'STORING_EVIDENCE'
  | 'RETRIEVING_CONTEXT'
  | 'RECONSTRUCTING_STATES'
  | 'DETECTING_MISMATCHES'
  | 'VERIFYING'
  | 'COMPUTING_INTERVENTIONS'
  | 'COMPLETED';

export interface AnalysisJob {
  id: string;
  workspace_id: string;
  status: JobStatus;
  current_stage: PipelineStage;
  progress_pct: number;
  source_ids: string[];
  config?: Record<string, unknown>;
  started_at?: string;
  completed_at?: string;
  failed_at?: string;
  error_code?: string;
  error_message?: string;
  retry_count: number;
  created_at: string;
  updated_at: string;
}

export interface SSEJobEvent {
  job_id: string;
  status: JobStatus;
  current_stage: PipelineStage;
  progress_pct: number;
  message: string;
  timestamp: string;
}
export type MismatchType = 'FALSE_BLOCKER' | 'FALSE_COMPLETION' | 'STALE_BELIEF' | 'CONTRADICTORY_EVIDENCE';
export type VerificationStatus = 'PENDING' | 'SUPPORTED' | 'CONTRADICTED' | 'UNCERTAIN' | 'INSUFFICIENT_EVIDENCE';
export type HumanReviewStatus = 'PENDING' | 'CONFIRMED' | 'REJECTED' | 'EDITED';
export type ReviewAction = 'CONFIRM' | 'REJECT' | 'EDIT';

export interface Workspace {
  id: string;
  name: string;
  description?: string;
  settings_json?: Record<string, unknown>;
  created_at: string;
  updated_at: string;
}

export type SourceStatus = 'UPLOADING' | 'UPLOADED' | 'VALIDATION_FAILED' | 'PROCESSING_PENDING' | 'FAILED';

export interface Source {
  id: string;
  workspace_id: string;
  source_type: SourceType;
  original_filename: string;
  storage_key: string;
  mime_type: string;
  size_bytes: number;
  raw_text?: string;
  status: SourceStatus;
  created_at: string;
  updated_at: string;
}

export interface Evidence {
  id: string;
  workspace_id: string;
  source_id?: string;
  job_id?: string;
  entity: string;
  normalized_entity: string;
  claim_type: ClaimType;
  person?: string;
  state?: string;
  action?: string;
  verbatim_evidence: string;
  confidence: number;
  evidence_timestamp?: string;
  created_at: string;
}

export interface Mismatch {
  id: string;
  workspace_id: string;
  job_id?: string;
  entity: string;
  person: string;
  reality_state: string;
  belief_state: string;
  action?: string;
  mismatch_type: MismatchType;
  confidence: number;
  verification_status: VerificationStatus;
  human_review_status: HumanReviewStatus;
  reality_evidence_ids: string[];
  belief_evidence_ids: string[];
  created_at: string;
}

export interface Intervention {
  id: string;
  mismatch_id: string;
  workspace_id: string;
  target_person: string;
  information_needed: string;
  supporting_evidence_summary: string;
  unblocked_work?: string;
  impact_score: number;
  confidence: number;
  priority_rank: number;
  created_at: string;
}

export interface StageProgress {
  id: string;
  job_id: string;
  stage_name: string;
  status: string;
  provider_used?: string;
  model_used?: string;
  retry_count: number;
  fallback_used: boolean;
  latency_ms?: number;
  confidence?: number;
}

export interface AnalysisJob {
  id: string;
  workspace_id: string;
  status: JobStatus;
  source_ids: string[];
  started_at?: string;
  completed_at?: string;
  error_message?: string;
  stages: StageProgress[];
}

export interface PipelineProgress {
  job_id: string;
  status: JobStatus;
  current_stage: string;
  stages: StageProgress[];
  progress_pct: number;
}

export interface GraphNode {
  id: string;
  entity: string;
  state: string;
  confidence: number;
  person?: string;
  evidence_ids: string[];
}

export interface GraphEdge {
  source: string;
  target: string;
  relationship: string;
  confidence: number;
}
