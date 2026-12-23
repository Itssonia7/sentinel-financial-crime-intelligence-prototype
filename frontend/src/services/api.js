const API_BASE = "http://127.0.0.1:8080";

async function request(endpoint) {
  const response = await fetch(`${API_BASE}${endpoint}`);

  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    throw new Error(
      data.detail || `Request failed: ${response.status}`
    );
  }

  return data;
}

export function getOverview() {
  return request("/api/overview");
}

export function getAlerts(limit = 20, offset = 0) {
  return request(`/api/alerts?limit=${limit}&offset=${offset}`);
}

export function getInvestigation(transactionId) {
  return request(
    `/api/investigations/${encodeURIComponent(transactionId)}`
  );
}

export function getMonitoringSummary() {
  return request("/api/monitoring/summary");
}

export { API_BASE };