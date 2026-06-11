import Link from "next/link";

import { getHealth, type HealthResponse } from "@/lib/api";

function StatusDot({ value }: { value: string }) {
  const color =
    value === "ok"
      ? "bg-status-done"
      : value === "down"
        ? "bg-status-failed"
        : "bg-status-pending";
  return <span className={`inline-block h-2.5 w-2.5 rounded-full ${color}`} />;
}

export default async function HomePage() {
  let health: HealthResponse | null = null;
  let error: string | null = null;
  try {
    health = await getHealth();
  } catch (e) {
    error = e instanceof Error ? e.message : "unknown error";
  }

  return (
    <div className="max-w-2xl">
      <h1 className="mb-1 text-2xl font-semibold">Command Center</h1>
      <p className="mb-6 text-sm text-slate-400">
        Workforce console for AI employees.
      </p>

      <Link
        href="/missions"
        className="mb-8 inline-block rounded bg-status-running px-3 py-1.5 text-sm font-medium text-white"
      >
        View Missions →
      </Link>

      <div className="rounded-lg border border-slate-800 p-5">
        <div className="mb-3 text-sm font-medium text-slate-300">
          System Health
        </div>
        {error && (
          <div className="text-sm text-status-failed">
            API unreachable: {error}
          </div>
        )}
        {health && (
          <ul className="space-y-2 text-sm">
            <li className="flex items-center gap-2">
              <StatusDot value={health.status} />
              <span className="text-slate-300">API</span>
              <span className="text-slate-500">{health.status}</span>
            </li>
            {Object.entries(health.checks).map(([name, value]) => (
              <li key={name} className="flex items-center gap-2">
                <StatusDot value={value} />
                <span className="text-slate-300 capitalize">{name}</span>
                <span className="text-slate-500">{value}</span>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}
