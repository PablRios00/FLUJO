export const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_URL}${path}`, {
    ...init,
    headers: { "Content-Type": "application/json", ...(init?.headers || {}) },
    cache: "no-store",
  });
  if (!response.ok) throw new Error(await response.text());
  return response.json();
}

export const api = {
  getStats: () => request<DashboardStats>("/api/dashboard/stats"),
  getRecent: () => request<FeedMessage[]>("/api/dashboard/recent"),
  getMessages: (query = "") => request<MessageSummary[]>(`/api/messages${query}`),
  getMessage: (id: string) => request<MessageDetail>(`/api/messages/${id}`),
  ingest: (payload: Record<string, unknown>) => request<{ message_id: string; status: string }>("/api/messages/ingest", { method: "POST", body: JSON.stringify(payload) }),
  getRules: () => request<BusinessRule[]>("/api/rules"),
  createRule: (payload: Partial<BusinessRule>) => request<BusinessRule>("/api/rules", { method: "POST", body: JSON.stringify(payload) }),
  updateRule: (id: string, payload: Partial<BusinessRule>) => request<BusinessRule>(`/api/rules/${id}`, { method: "PUT", body: JSON.stringify(payload) }),
  deleteRule: (id: string) => request<{ deleted: boolean }>(`/api/rules/${id}`, { method: "DELETE" }),
  feedback: (id: string, payload: Record<string, unknown>) => request(`/api/feedback/${id}`, { method: "POST", body: JSON.stringify(payload) }),
};

export type DashboardStats = {
  total_today: number;
  total_week: number;
  total_month: number;
  automation_rate: number;
  pending_queue: number;
  awaiting_human: number;
  average_processing_ms: number;
  category_distribution: { category: string; count: number }[];
  hourly_volume: { hour: string; count: number }[];
  top_keywords?: { topic: string; count: number }[];
};

export type FeedMessage = {
  id: string;
  received_at: string;
  sender_email: string;
  sender_name?: string;
  subject?: string;
  status: string;
  processing_time_ms?: number;
  category?: string;
  urgency?: string;
  action?: string;
};

export type MessageSummary = FeedMessage & { source: string; raw_content: string };

export type MessageDetail = MessageSummary & {
  agent_results: AgentResult[];
  classification?: { category: string; confidence: number; secondary_category?: string };
  entities?: Record<string, unknown>;
  decision?: { action_type: string; reasoning: string; confidence: number; rule_triggered?: string };
  execution?: { action_performed: string; email_sent: boolean; slack_notified: boolean; db_updated: boolean; response_draft?: string };
};

export type AgentResult = {
  id: string;
  agent_name: string;
  input_data: Record<string, unknown>;
  output_data: Record<string, unknown>;
  reasoning: string;
  confidence: number;
  duration_ms: number;
  created_at: string;
};

export type BusinessRule = {
  id: string;
  name: string;
  description: string;
  condition_category?: string | null;
  condition_sentiment?: string | null;
  condition_urgency?: string | null;
  condition_keywords: string[];
  action_type: string;
  priority: number;
  is_active: boolean;
  created_at?: string;
};
