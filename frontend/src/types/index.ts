// frontend/src/types/index.ts

export type ScanStatus = "PENDING" | "RECON" | "RUNNING" | "TRIAGING" | "COMPLETED" | "FAILED";
export type SeverityLevel = "CRITICAL" | "HIGH" | "MEDIUM" | "LOW" | "INFO";

export interface Finding {
  id: string;
  endpoint: string;
  http_method: string;
  owasp_category: string;
  severity: SeverityLevel;
  cvss_score: number;
  cvss_vector: string | null;
  title: string;
  description: string;
  reproduction_curl: string;
  remediation_advice: string;
  remediation_code: string | null;
  created_at: string;
}

export interface Scan {
  id: string;
  target_url: string;
  status: ScanStatus;
  created_at: string;
  completed_at: string | null;
  summary: string | null;
  findings: Finding[];
}

export interface AgentTelemetryEvent {
  event_type: "LOG" | "RECON" | "EXPLOIT" | "CRITIC" | "REMEDIATION" | "COMPLETED" | "ERROR";
  agent_name: string;
  scan_id: string;
  endpoint?: string;
  message: string;
  payload?: Record<string, unknown>;
  timestamp: string;
}

export interface ScanCreatePayload {
  target_url: string;
  spec_source: string;
  auth_headers?: Record<string, string>;
}