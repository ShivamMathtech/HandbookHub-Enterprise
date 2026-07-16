import type { Handbook, InteractionState, LibraryDashboard, User } from "./types";

export const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000/api/v1";

export type TokenPair = {
  access_token: string;
  refresh_token: string;
  token_type: string;
  user: User;
};

type RequestOptions = RequestInit & { token?: string | null };

export async function api<T>(path: string, options: RequestOptions = {}): Promise<T> {
  const headers = new Headers(options.headers);
  if (!(options.body instanceof FormData)) headers.set("Content-Type", "application/json");
  if (options.token) headers.set("Authorization", `Bearer ${options.token}`);
  const response = await fetch(`${API_URL}${path}`, { ...options, headers, cache: "no-store" });
  if (!response.ok) {
    let detail = `Request failed (${response.status})`;
    try {
      const payload = await response.json();
      detail = payload.detail ?? detail;
    } catch {}
    throw new Error(detail);
  }
  if (response.status === 204) return undefined as T;
  return response.json() as Promise<T>;
}

export const authApi = {
  login: (email: string, password: string) =>
    api<TokenPair>("/auth/login", { method: "POST", body: JSON.stringify({ email, password }) }),
  register: (email: string, full_name: string, password: string) =>
    api<TokenPair>("/auth/register", { method: "POST", body: JSON.stringify({ email, full_name, password }) }),
};

export const catalogApi = {
  list: (q = "") => api<{ items: Handbook[]; total: number }>(`/handbooks${q ? `?q=${encodeURIComponent(q)}` : ""}`),
  get: (slug: string) => api<Handbook>(`/handbooks/${slug}`),
  fileUrl: (id: string) => `${API_URL}/handbooks/${id}/file`,
};

export const libraryApi = {
  dashboard: (token: string) => api<LibraryDashboard>("/library/me", { token }),
  state: (token: string, id: string) => api<InteractionState>(`/library/${id}`, { token }),
  progress: (token: string, id: string, current_page: number) =>
    api<InteractionState>(`/library/${id}/progress`, { method: "PUT", token, body: JSON.stringify({ current_page }) }),
  rating: (token: string, id: string, score: number) =>
    api<InteractionState>(`/library/${id}/rating`, { method: "PUT", token, body: JSON.stringify({ score }) }),
  favorite: (token: string, id: string, active: boolean) =>
    api<InteractionState>(`/library/${id}/favorite`, { method: "PUT", token, body: JSON.stringify({ active }) }),
  bookmark: (token: string, id: string, active: boolean) =>
    api<InteractionState>(`/library/${id}/bookmark`, { method: "PUT", token, body: JSON.stringify({ active }) }),
  note: (token: string, id: string, content: string) =>
    api<InteractionState>(`/library/${id}/note`, { method: "PUT", token, body: JSON.stringify({ content }) }),
};

export const adminApi = {
  list: (token: string) => api<Handbook[]>("/admin/handbooks", { token }),
  create: (token: string, payload: Record<string, unknown>) =>
    api<Handbook>("/admin/handbooks", { method: "POST", token, body: JSON.stringify(payload) }),
  upload: (token: string, id: string, file: File) => {
    const form = new FormData();
    form.append("file", file);
    return api<Handbook>(`/admin/handbooks/${id}/upload`, { method: "POST", token, body: form });
  },
  update: (token: string, id: string, payload: Record<string, unknown>) =>
    api<Handbook>(`/admin/handbooks/${id}`, { method: "PATCH", token, body: JSON.stringify(payload) }),
};
