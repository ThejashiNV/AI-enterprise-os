"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import { StatusBadge } from "@/components/StatusBadge";
import { missionsApi, type Mission } from "@/lib/api";

export default function MissionsPage() {
  const [missions, setMissions] = useState<Mission[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    missionsApi
      .list()
      .then(setMissions)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="max-w-3xl">
      <div className="mb-6 flex items-center justify-between">
        <h1 className="text-2xl font-semibold">Missions</h1>
        <Link
          href="/missions/new"
          className="rounded bg-status-running px-3 py-1.5 text-sm font-medium text-white"
        >
          + Start Mission
        </Link>
      </div>

      {loading && <p className="text-sm text-slate-400">Loading…</p>}
      {error && <p className="text-sm text-status-failed">{error}</p>}
      {!loading && !error && missions.length === 0 && (
        <p className="text-sm text-slate-400">
          No missions yet. Start one to delegate work to your AI workforce.
        </p>
      )}

      <ul className="divide-y divide-slate-800 rounded-lg border border-slate-800">
        {missions.map((m) => (
          <li key={m.id}>
            <Link
              href={`/missions/${m.id}`}
              className="flex items-center justify-between px-4 py-3 hover:bg-slate-800/40"
            >
              <span className="text-sm text-slate-200">{m.title}</span>
              <StatusBadge status={m.status} />
            </Link>
          </li>
        ))}
      </ul>
    </div>
  );
}
