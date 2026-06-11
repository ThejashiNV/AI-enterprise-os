"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useState } from "react";

import { StatusBadge } from "@/components/StatusBadge";
import { missionsApi, type Mission } from "@/lib/api";

export default function MissionDetailPage() {
  const params = useParams<{ id: string }>();
  const [mission, setMission] = useState<Mission | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!params.id) return;
    missionsApi
      .get(params.id)
      .then(setMission)
      .catch((e) => setError(e.message));
  }, [params.id]);

  if (error) return <p className="text-sm text-status-failed">{error}</p>;
  if (!mission) return <p className="text-sm text-slate-400">Loading…</p>;

  return (
    <div className="max-w-3xl">
      <Link href="/missions" className="text-sm text-slate-400 hover:text-slate-200">
        ← Missions
      </Link>

      <div className="mt-3 mb-6 flex items-center gap-3">
        <h1 className="text-2xl font-semibold">{mission.title}</h1>
        <StatusBadge status={mission.status} />
      </div>

      <section className="mb-6 rounded-lg border border-slate-800 p-5">
        <div className="mb-2 text-sm font-medium text-slate-300">Prompt</div>
        <p className="text-sm text-slate-400">{mission.prompt}</p>
      </section>

      {/* Runs / live execution land here in M3. */}
      <section className="rounded-lg border border-dashed border-slate-800 p-5 text-sm text-slate-500">
        Execution will appear here once the mission is run (M3).
      </section>
    </div>
  );
}
