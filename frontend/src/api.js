const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

export async function api(path, { method = "GET", body, json } = {}) {
  const token = sessionStorage.getItem("token");
  const headers = token ? { Authorization: `Bearer ${token}` } : {};
  if (json) headers["Content-Type"] = "application/json";
  const res = await fetch(API + path, {
    method, headers, body: json ? JSON.stringify(json) : body,
  });
  if (res.status === 401 && token) {
    sessionStorage.removeItem("token");
    location.reload();
  }
  const data = res.status === 204 ? null : await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(typeof data?.detail === "string" ? data.detail : "Please check your input");
  }
  return data;
}