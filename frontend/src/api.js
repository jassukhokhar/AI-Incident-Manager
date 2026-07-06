const API = import.meta.env.VITE_API_URL;   // your FastAPI backend

// Log in: backend wants FORM data with "username" (= email) + "password"
export async function login(email, password) {
  const body = new URLSearchParams();
  body.append("username", email);        // OAuth2 form field is literally "username"
  body.append("password", password);

  const res = await fetch(`${API}/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body,
  });
  if (!res.ok) throw new Error("Login failed");

  const data = await res.json();               // { access_token, token_type }
  localStorage.setItem("token", data.access_token);   // remember it in the browser
  return data.access_token;
}

export function getToken() {
  return localStorage.getItem("token");
}

export function logout() {
  localStorage.removeItem("token");
}

// --- shared auth header for every protected call ---
function authHeaders(extra = {}) {
  return { Authorization: `Bearer ${getToken()}`, ...extra };
}

// POST /incidents  (JSON body, protected)
export async function createIncident(service, rawLog) {
  const res = await fetch(`${API}/incidents`, {
    method: "POST",
    headers: authHeaders({ "Content-Type": "application/json" }),
    body: JSON.stringify({ service, raw_log: rawLog }),
  });
  if (!res.ok) throw new Error(`Create failed (${res.status})`);
  return res.json();
}

// GET /incidents  (protected)
export async function listIncidents() {
  const res = await fetch(`${API}/incidents`, { headers: authHeaders() });
  if (!res.ok) throw new Error(`List failed (${res.status})`);
  return res.json();
}

// GET /incidents/{id}  (full detail, protected)
export async function getIncident(id) {
  const res = await fetch(`${API}/incidents/${id}`, { headers: authHeaders() });
  if (!res.ok) throw new Error(`Load failed (${res.status})`);
  return res.json();
}


export async function updateIncidentStatus(id, status) {
  const res = await fetch(`${API}/incidents/${id}`, {
    method: "PATCH",
    headers: { ...authHeaders(), "Content-Type": "application/json" },
    body: JSON.stringify({ status }),
  });
  if (!res.ok) throw new Error(`Update failed (${res.status})`);
  return res.json();
}

