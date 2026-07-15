import axios from "axios";

const BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

export const api = axios.create({ baseURL: `${BASE_URL}/api/v1` });

export interface Evidence {
  source: string;
  snippet: string;
  relevance?: number;
}

export interface RemediationOption {
  id: number;
  strategy: string;
  description?: string;
  risk: "low" | "medium" | "high";
  estimated_recovery_minutes: number;
  recommended: boolean;
}

export interface Incident {
  id: number;
  title: string;
  summary?: string;
  root_cause?: string;
  confidence?: number;
  severity: "low" | "medium" | "high" | "critical";
  status: string;
  affected_users?: number;
  affected_services: string[];
  estimated_revenue_at_risk?: number;
  evidence: Evidence[];
  postmortem?: string;
  remediation_options: RemediationOption[];
  created_at: string;
  updated_at: string;
  resolved_at?: string;
}

export interface DashboardSummary {
  open_incidents: number;
  critical_incidents: number;
  total_affected_users: number;
  avg_mttr_minutes: number;
  incidents_last_24h: number;
}

export interface GraphData {
  nodes: { id: string; kind?: string }[];
  edges: { source: string; target: string; relation?: string }[];
}

export interface AlertInput {
  source: string;
  service: string;
  message: string;
  raw_payload?: Record<string, unknown>;
  severity: "low" | "medium" | "high" | "critical";
}

export const fetchIncidents = () => api.get<Incident[]>("/incidents").then((r) => r.data);

export const fetchIncident = (id: number) =>
  api.get<Incident>(`/incidents/${id}`).then((r) => r.data);

export const fetchDashboardSummary = () =>
  api.get<DashboardSummary>("/dashboard/summary").then((r) => r.data);

export const fetchGraph = () => api.get<GraphData>("/graph").then((r) => r.data);

export const ingestAlerts = (alerts: AlertInput[]) =>
  api.post<Incident>("/incidents/ingest", alerts).then((r) => r.data);

export const submitFeedback = (
  incidentId: number,
  payload: {
    was_diagnosis_correct: boolean;
    corrected_root_cause?: string;
    chosen_remediation_id?: number;
    comment?: string;
  }
) => api.post(`/incidents/${incidentId}/feedback`, payload).then((r) => r.data);
