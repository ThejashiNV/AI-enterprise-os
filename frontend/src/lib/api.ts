// Thin typed client for the control-plane API. All server calls funnel
// through here so contract changes surface in one place.

const BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

const TOKEN_KEY = "aeos_token";

export interface HealthResponse {
  status: string;
  service: string;
  checks: Record<string, string>;
}

export interface Mission {
  id: string;
  org_id: string;
  title: string;
  prompt: string;
  status: string;
  created_at: string;
  updated_at: string;
}

// ── Server-safe (no auth) ────────────────────────────────
export async function getHealth(): Promise<HealthResponse> {
  const res = await fetch(`${BASE_URL}/health`, { cache: "no-store" });
  if (!res.ok) throw new Error(`API /health → ${res.status}`);
  return (await res.json()) as HealthResponse;
}

// ── Dev auth (client-side) ───────────────────────────────
// Minimal: obtain and cache a dev token. Replaced by OIDC later.
async function ensureToken(): Promise<string> {
  if (typeof window === "undefined") throw new Error("client-only");
  const cached = window.localStorage.getItem(TOKEN_KEY);
  if (cached) return cached;
  const res = await fetch(`${BASE_URL}/auth/dev-login`, { method: "POST" });
  if (!res.ok) throw new Error(`dev-login → ${res.status}`);
  const token = (await res.json()).token as string;
  window.localStorage.setItem(TOKEN_KEY, token);
  return token;
}

async function authFetch(path: string, init: RequestInit = {}): Promise<Response> {
  const token = await ensureToken();
  return fetch(`${BASE_URL}${path}`, {
    ...init,
    cache: "no-store",
    headers: {
      ...(init.headers ?? {}),
      "Content-Type": "application/json",
      Authorization: `Bearer ${token}`,
    },
  });
}

export const missionsApi = {
  async list(): Promise<Mission[]> {
    const res = await authFetch("/missions");
    if (!res.ok) throw new Error(`list missions → ${res.status}`);
    return res.json();
  },
  async get(id: string): Promise<Mission> {
    const res = await authFetch(`/missions/${id}`);
    if (!res.ok) throw new Error(`get mission → ${res.status}`);
    return res.json();
  },
  async create(title: string, prompt: string): Promise<Mission> {
    const res = await authFetch("/missions", {
      method: "POST",
      body: JSON.stringify({ title, prompt }),
    });
    if (!res.ok) throw new Error(`create mission → ${res.status}`);
    return res.json();
  },
};
