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

export interface RunRef {
  run_id: string;
  workflow_id: string;
  status: string;
}
export interface NodeState {
  agent: string;
  status: string;
}
export interface RunState {
  status: string;
  nodes: NodeState[];
}
export interface MissionEvent {
  type: string;
  message: string;
  at: string;
}
export interface Approval {
  approval_id: string;
  run_id: string;
  mission_id: string;
  mission_title: string;
  workflow_id: string;
  gate_id: string;
}

async function jsonOrThrow<T>(res: Response, what: string): Promise<T> {
  if (!res.ok) throw new Error(`${what} → ${res.status}`);
  return res.json();
}

export const missionsApi = {
  async list(): Promise<Mission[]> {
    return jsonOrThrow(await authFetch("/missions"), "list missions");
  },
  async get(id: string): Promise<Mission> {
    return jsonOrThrow(await authFetch(`/missions/${id}`), "get mission");
  },
  async create(title: string, prompt: string): Promise<Mission> {
    return jsonOrThrow(
      await authFetch("/missions", {
        method: "POST",
        body: JSON.stringify({ title, prompt }),
      }),
      "create mission",
    );
  },
  async run(id: string): Promise<RunRef> {
    return jsonOrThrow(
      await authFetch(`/missions/${id}/run`, { method: "POST" }),
      "run mission",
    );
  },
  async listRuns(id: string): Promise<RunRef[]> {
    return jsonOrThrow(await authFetch(`/missions/${id}/runs`), "list runs");
  },
  async state(id: string, runId: string): Promise<RunState> {
    return jsonOrThrow(
      await authFetch(`/missions/${id}/runs/${runId}/state`),
      "run state",
    );
  },
  async events(id: string, runId: string): Promise<MissionEvent[]> {
    return jsonOrThrow(
      await authFetch(`/missions/${id}/runs/${runId}/events`),
      "events",
    );
  },
  async result(id: string, runId: string): Promise<{ status: string; result_text: string | null }> {
    return jsonOrThrow(
      await authFetch(`/missions/${id}/runs/${runId}/result`),
      "result",
    );
  },
};

export const approvalsApi = {
  async list(): Promise<Approval[]> {
    return jsonOrThrow(await authFetch("/approvals"), "list approvals");
  },
  async decide(approvalId: string, decision: "approve" | "reject"): Promise<void> {
    const res = await authFetch(`/approvals/${approvalId}/decide`, {
      method: "POST",
      body: JSON.stringify({ decision, note: "" }),
    });
    if (!res.ok) throw new Error(`decide → ${res.status}`);
  },
};
