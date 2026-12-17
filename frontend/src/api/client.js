const API_URL = (import.meta.env.VITE_API_URL || "http://localhost:8000").replace(/\/$/, "");

export class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

async function request(path, options = {}) {
  let response;
  try {
    response = await fetch(`${API_URL}${path}`, options);
  } catch {
    throw new ApiError("Cannot reach the API. Is the backend running?", 0);
  }
  if (!response.ok) {
    let detail = `Request failed (${response.status})`;
    try {
      const body = await response.json();
      if (body.detail) detail = typeof body.detail === "string" ? body.detail : JSON.stringify(body.detail);
    } catch {
      // keep the generic message when the body is not JSON
    }
    throw new ApiError(detail, response.status);
  }
  if (response.status === 204) return null;
  return response.json();
}

export function getHealth() {
  return request("/api/health");
}

export function predictImage(file) {
  const form = new FormData();
  form.append("file", file);
  return request("/api/predict", { method: "POST", body: form });
}

export function getDiseases({ q, crop, type, category } = {}) {
  const params = new URLSearchParams();
  if (q) params.set("q", q);
  if (crop) params.set("crop", crop);
  if (type) params.set("type", type);
  if (category) params.set("category", category);
  const query = params.toString();
  return request(`/api/diseases${query ? `?${query}` : ""}`);
}

export function getDisease(id) {
  return request(`/api/diseases/${encodeURIComponent(id)}`);
}

export function getHistory({ limit = 20, offset = 0 } = {}) {
  return request(`/api/history?limit=${limit}&offset=${offset}`);
}

export function deleteHistory(id) {
  return request(`/api/history/${id}`, { method: "DELETE" });
}

export function mediaUrl(path) {
  if (!path) return "";
  if (/^https?:\/\//.test(path)) return path;
  return `${API_URL}${path}`;
}

export { API_URL };
