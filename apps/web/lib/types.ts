/**
 * Type definitions for Auctor-lite
 */

export interface RetrievedChunk {
  text: string;
  source: string;
  score: number;
  label: number;
  page: number | null;
}

export interface Answer {
  answer: string;
  citations: number[];
  latency_ms: number;
  retrieved_chunks?: RetrievedChunk[];
}

export interface IngestResponse {
  ingested: number;
  source: string;
  chunks: number;
}

export interface QueryPayload {
  question: string;
  top_k?: number;
}

// DiscoveryBot types
export interface Requirement {
  text: string;
  rationale: string;
  priority: "must" | "should" | "nice";
}

export interface Risk {
  text: string;
  impact: "low" | "med" | "high";
  likelihood: "low" | "med" | "high";
  mitigation: string;
}

export interface OpenQuestion {
  text: string;
  owner?: string | null;
  due_date?: string | null;
}

export interface DiscoveryResult {
  requirements: Requirement[];
  risks: Risk[];
  open_questions: OpenQuestion[];
  latency_ms: number;
}

