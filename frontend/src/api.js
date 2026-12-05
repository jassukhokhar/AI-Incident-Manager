import { auth } from './firebase';

export const API = import.meta.env.VITE_API_URL;

// --- Async Auth Header Generator ---
// Instead of reading from localStorage, we ask Firebase for a fresh, secure ID Token
export async function authHeaders(extra = {}) {
  const user = auth.currentUser;
  if (!user) {
    throw new Error("No user logged in");
  }

  // Gets the current token, or automatically refreshes it if it expired!
  const token = await user.getIdToken();

  return {
    Authorization: `Bearer ${token}`,
    ...extra
  };
}

export async function createIncident(service, rawLog) {
  const headers = await authHeaders({ "Content-Type": "application/json" });
  const res = await fetch(`${API}/incidents`, {
    method: "POST",
    headers,
    body: JSON.stringify({ service, raw_log: rawLog }),
  });
  if (!res.ok) throw new Error(`Create failed (${res.status})`);
  return res.json();
}

export async function listIncidents() {
  const headers = await authHeaders();
  const res = await fetch(`${API}/incidents`, { headers });
  if (!res.ok) throw new Error(`List failed (${res.status})`);
  return res.json();
}

export async function getIncident(id) {
  const headers = await authHeaders();
  const res = await fetch(`${API}/incidents/${id}`, { headers });
  if (!res.ok) throw new Error(`Load failed (${res.status})`);
  return res.json();
}

export async function reviewMemory(id, approved) {
  const headers = await authHeaders({ "Content-Type": "application/json" });
  const response = await fetch(`${API}/incidents/${id}/memory`, {
    method: 'PUT', headers, body: JSON.stringify({ approved }),
  });
  if (!response.ok) throw new Error('Could not update report approval. Please retry.');
  return response.json();
}

export async function updateIncidentStatus(id, status) {
  const headers = await authHeaders({ "Content-Type": "application/json" });
  const res = await fetch(`${API}/incidents/${id}`, {
    method: "PATCH",
    headers,
    body: JSON.stringify({ status }),
  });
  if (!res.ok) throw new Error(`Update failed (${res.status})`);
  return res.json();
}

export async function deleteIncident(id) {
  const headers = await authHeaders();
  const res = await fetch(`${API}/incidents/${id}`, {
    method: "DELETE",
    headers,
  });
  if (!res.ok) {
    const errorData = await res.json().catch(() => ({}));
    throw new Error(errorData.detail || `Delete failed (${res.status})`);
  }
  // 204 No Content has no JSON body to return!
  return true;
}

export async function getAnalytics() {
  const headers = await authHeaders();
  const res = await fetch(`${API}/analytics`, { headers });
  if (!res.ok) throw new Error(`Analytics failed (${res.status})`);
  return res.json();
}

export async function getChatHistory(id) {
  const headers = await authHeaders();
  const res = await fetch(`${API}/incidents/${id}/chat`, { headers });
  if (!res.ok) throw new Error(`Chat history failed (${res.status})`);
  return res.json();
}

export async function sendChatMessage(id, text) {
  const headers = await authHeaders({ "Content-Type": "application/json" });
  const res = await fetch(`${API}/incidents/${id}/chat`, {
    method: "POST",
    headers,
    body: JSON.stringify({ text }),
  });
  if (!res.ok) throw new Error(`Send chat failed (${res.status})`);
  return res.json();
}

export async function getMe() {
  const headers = await authHeaders();
  const res = await fetch(`${API}/users/me`, { headers });
  if (!res.ok) throw new Error(`Fetch /users/me failed (${res.status})`);
  return res.json();
}
