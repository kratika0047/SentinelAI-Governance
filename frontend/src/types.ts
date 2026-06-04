export interface AuditEvent {
  event_id: string;
  agent_id: string;
  tool_name: string;
  decision: string;
  risk_score: number;
  reason: string;
  timestamp: string;
}

export interface DashboardMetrics {
  currentRisk: number;
  blockedEvents: number;
  injectionAlerts: number;
  trends: Array<{ timestamp: string; riskScore: number }>;
  summary: { blocked: number; allowed: number; flagged: number };
}
