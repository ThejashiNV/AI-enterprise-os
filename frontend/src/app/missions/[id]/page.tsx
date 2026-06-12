"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useCallback, useEffect, useRef, useState } from "react";

import { StatusBadge } from "@/components/StatusBadge";
import {
  approvalsApi,
  missionsApi,
  type Approval,
  type Mission,
  type MissionEvent,
  type RunState,
} from "@/lib/api";

const TERMINAL = ["COMPLETED", "FAILED", "CANCELLED"];

const NODE_COLOR: Record<string, string> = {
  pending: "border-slate-700 text-slate-500",
  running: "border-status-running text-status-running animate-pulse",
  done: "border-status-done text-status-done",
  failed: "border-status-failed text-status-failed",
};

export default function MissionLiveView() {
  const { id } = useParams<{ id: string }>();
  const [mission, setMission] = useState<Mission | null>(null);
  const [runId, setRunId] = useState<string | null>(null);
  const [state, setState] = useState<RunState | null>(null);
  const [events, setEvents] = useState<MissionEvent[]>([]);
  const [approval, setApproval] = useState<Approval | null>(null);
  const [report, setReport] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const timer = useRef<ReturnType<typeof setInterval> | null>(null);

  // Initial load: mission + latest run (if any).
  useEffect(() => {
    if (!id) return;
    missionsApi.get(id).then(setMission).catch(console.error);
    missionsApi
      .listRuns(id)
      .then((runs) => runs[0] && setRunId(runs[0].run_id))
      .catch(console.error);
  }, [id]);

  const poll = useCallback(async () => {
    if (!id || !runId) return;
    const [s, ev] = await Promise.all([
      missionsApi.state(id, runId),
      missionsApi.events(id, runId),
    ]);
    setState(s);
    setEvents(ev);
    if (s.status === "AWAITING_APPROVAL") {
      const pending = await approvalsApi.list();
      setApproval(pending.find((a) => a.run_id === runId) ?? null);
    }
    if (TERMINAL.includes(s.status)) {
      missionsApi.get(id).then(setMission).catch(console.error);
      missionsApi.result(id, runId).then((r) => setReport(r.result_text)).catch(() => {});
      if (timer.current) clearInterval(timer.current);
    }
  }, [id, runId]);

  // Poll while a run is active.
  useEffect(() => {
    if (!runId) return;
    poll();
    timer.current = setInterval(poll, 1500);
    return () => {
      if (timer.current) clearInterval(timer.current);
    };
  }, [runId, poll]);

  async function startRun() {
    if (!id) return;
    setBusy(true);
    try {
      const ref = await missionsApi.run(id);
      setRunId(ref.run_id);
    } finally {
      setBusy(false);
    }
  }

  async function decide(decision: "approve" | "reject") {
    if (!approval) return;
    setBusy(true);
    try {
      await approvalsApi.decide(approval.approval_id, decision);
      setApproval(null);
    } finally {
      setBusy(false);
    }
  }

  if (!mission) return <p className="text-sm text-slate-400">Loading…</p>;

  return (
    <div className="max-w-3xl">
      <Link href="/missions" className="text-sm text-slate-400 hover:text-slate-200">
        ← Missions
      </Link>
      <div className="mt-3 mb-6 flex items-center gap-3">
        <h1 className="text-2xl font-semibold">{mission.title}</h1>
        <StatusBadge status={state?.status ?? mission.status} />
      </div>

      {mission.status === "DRAFT" && !runId && (
        <button
          onClick={startRun}
          disabled={busy}
          className="mb-6 rounded bg-status-running px-4 py-2 text-sm font-medium text-white disabled:opacity-50"
        >
          {busy ? "Starting…" : "▶ Run Mission"}
        </button>
      )}

      {/* Live DAG */}
      {state && (
        <div className="mb-6 flex flex-wrap items-center gap-2">
          {state.nodes.map((n, i) => (
            <div key={n.agent} className="flex items-center gap-2">
              <span
                className={`rounded border px-3 py-1.5 text-xs font-medium capitalize ${
                  NODE_COLOR[n.status] ?? NODE_COLOR.pending
                }`}
              >
                {n.agent}
              </span>
              {i < state.nodes.length - 1 && <span className="text-slate-600">→</span>}
            </div>
          ))}
        </div>
      )}

      {/* Approval drawer */}
      {approval && state?.status === "AWAITING_APPROVAL" && (
        <div className="mb-6 rounded-lg border border-status-waiting/50 bg-status-waiting/10 p-4">
          <div className="mb-2 text-sm font-medium text-status-waiting">
            ⚠ Approval required before publish
          </div>
          <div className="flex gap-2">
            <button
              onClick={() => decide("approve")}
              disabled={busy}
              className="rounded bg-status-done px-3 py-1.5 text-sm font-medium text-white disabled:opacity-50"
            >
              Approve & Publish
            </button>
            <button
              onClick={() => decide("reject")}
              disabled={busy}
              className="rounded bg-status-failed px-3 py-1.5 text-sm font-medium text-white disabled:opacity-50"
            >
              Reject
            </button>
          </div>
        </div>
      )}

      <div className="grid grid-cols-2 gap-4">
        {/* Event stream */}
        <section className="rounded-lg border border-slate-800 p-4">
          <div className="mb-2 text-sm font-medium text-slate-300">Event stream</div>
          {events.length === 0 && <p className="text-xs text-slate-500">No events yet.</p>}
          <ul className="space-y-1 text-xs text-slate-400">
            {[...events].reverse().map((e, i) => (
              <li key={i}>
                <span className="text-slate-600">{e.type}</span> — {e.message}
              </li>
            ))}
          </ul>
        </section>

        {/* Prompt / report */}
        <section className="rounded-lg border border-slate-800 p-4">
          <div className="mb-2 text-sm font-medium text-slate-300">
            {report ? "Report" : "Prompt"}
          </div>
          <pre className="whitespace-pre-wrap text-xs text-slate-400">
            {report ?? mission.prompt}
          </pre>
        </section>
      </div>
    </div>
  );
}
