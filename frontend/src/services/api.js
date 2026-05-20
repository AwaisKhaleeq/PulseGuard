// Central API service — all backend calls go through here
const BASE_URL = "";

const getToken = () => localStorage.getItem("pm_token");

const headers = (extra = {}) => ({
  "Content-Type": "application/json",
  ...(getToken() ? { Authorization: `Bearer ${getToken()}` } : {}),
  ...extra,
});

const handleResponse = async (res) => {
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || "Request failed");
  }
  // 204 No Content
  if (res.status === 204) return null;
  return res.json();
};

// ── Auth ──────────────────────────────────────────────
export const loginUser = async (email, password) => {
  const form = new URLSearchParams();
  form.append("username", email);
  form.append("password", password);

  const res = await fetch(`${BASE_URL}/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: form.toString(),
  });
  return handleResponse(res);
};

export const getMe = async () => {
  const res = await fetch(`${BASE_URL}/auth/me`, { headers: headers() });
  return handleResponse(res);
};

// ── Machines ──────────────────────────────────────────
export const getMachines = async (limit = 100) => {
  const res = await fetch(`${BASE_URL}/machines/?limit=${limit}`, {
    headers: headers(),
  });
  return handleResponse(res);
};

// ── Alarms ───────────────────────────────────────────
export const getAlarms = async (params = {}) => {
  const query = new URLSearchParams(params).toString();
  const res = await fetch(`${BASE_URL}/alarms/${query ? "?" + query : ""}`, {
    headers: headers(),
  });
  return handleResponse(res);
};

export const getAlarmStatistics = async () => {
  const res = await fetch(`${BASE_URL}/alarms/statistics`, {
    headers: headers(),
  });
  return handleResponse(res);
};

export const acknowledgeAlarm = async (alarmId) => {
  const res = await fetch(`${BASE_URL}/alarms/${alarmId}/acknowledge`, {
    method: "POST",
    headers: headers(),
  });
  return handleResponse(res);
};

export const bulkAcknowledgeAlarms = async (alarmIds) => {
  const res = await fetch(`${BASE_URL}/alarms/bulk_acknowledge`, {
    method: "POST",
    headers: headers(),
    body: JSON.stringify(alarmIds),
  });
  return handleResponse(res);
};

// ── Tickets ──────────────────────────────────────────
export const getTickets = async (params = {}) => {
  const query = new URLSearchParams(params).toString();
  const res = await fetch(`${BASE_URL}/tickets/${query ? "?" + query : ""}`, {
    headers: headers(),
  });
  return handleResponse(res);
};

export const getTicketStatistics = async () => {
  const res = await fetch(`${BASE_URL}/tickets/statistics/summary`, {
    headers: headers(),
  });
  return handleResponse(res);
};

export const createTicket = async (payload) => {
  const res = await fetch(`${BASE_URL}/tickets/`, {
    method: "POST",
    headers: headers(),
    body: JSON.stringify(payload),
  });
  return handleResponse(res);
};

export const updateTicket = async (id, payload) => {
  const res = await fetch(`${BASE_URL}/tickets/${id}`, {
    method: "PUT",
    headers: headers(),
    body: JSON.stringify(payload),
  });
  return handleResponse(res);
};

// ── Health ────────────────────────────────────────────
export const getHealth = async () => {
  const res = await fetch(`${BASE_URL}/health`);
  return handleResponse(res);
};
