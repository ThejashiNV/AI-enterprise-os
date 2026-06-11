// Maps a mission/agent status to the shared status-color vocabulary.

const COLOR: Record<string, string> = {
  DRAFT: "bg-slate-700 text-slate-200",
  PLANNING: "bg-status-running/20 text-status-running",
  RUNNING: "bg-status-running/20 text-status-running",
  AWAITING_APPROVAL: "bg-status-waiting/20 text-status-waiting",
  REVIEWING: "bg-status-running/20 text-status-running",
  COMPLETED: "bg-status-done/20 text-status-done",
  FAILED: "bg-status-failed/20 text-status-failed",
  CANCELLED: "bg-slate-700 text-slate-400",
};

export function StatusBadge({ status }: { status: string }) {
  const cls = COLOR[status] ?? "bg-slate-700 text-slate-200";
  return (
    <span className={`rounded px-2 py-0.5 text-xs font-medium ${cls}`}>
      {status.replace(/_/g, " ")}
    </span>
  );
}
