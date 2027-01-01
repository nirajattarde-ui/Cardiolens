export const ECHO = import.meta.env.VITE_ECHO_URL || "http://127.0.0.1:8001";

export function wakeEcho() {
  fetch(`${ECHO}/health`, { mode: "no-cors" }).catch(() => {});
}

export async function echoApi(path, options = {}) {
  const token = sessionStorage.getItem("token");
  const res = await fetch(ECHO + path, {
    ...options,
    headers: token ? { Authorization: `Bearer ${token}` } : {},
  });
  if (res.status === 401 && token) {
    sessionStorage.removeItem("token");
    location.reload();
  }
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(typeof data.detail === "string" ? data.detail : "The ultrasound server could not do this. Try again.");
  }
  return data;
}