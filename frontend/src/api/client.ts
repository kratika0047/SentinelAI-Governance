import axios from 'axios';
import type { AuditEvent } from '../types';

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL ?? 'http://localhost:8000/api/v1',
  headers: { 'Content-Type': 'application/json' },
  timeout: 10000,
});

api.interceptors.response.use((response) => response, async (error) => {
  return Promise.reject(error);
});

export async function fetchDashboardMetrics() {
  const response = await api.get('/dashboard/metrics');
  return response.data;
}

export async function fetchAuditTrail() {
  const response = await api.get<{ events: AuditEvent[] }>('/audit/events');
  return response.data;
}

export async function updatePolicy(payload: { agent_id: string; policy_body: Record<string, unknown> }) {
  const response = await api.post('/agents/permission/update', payload);
  return response.data;
}

export default api;
