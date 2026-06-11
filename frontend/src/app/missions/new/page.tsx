"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";

import { missionsApi } from "@/lib/api";

export default function NewMissionPage() {
  const router = useRouter();
  const [title, setTitle] = useState("Research Indian EV startups");
  const [prompt, setPrompt] = useState(
    "Research Indian EV startups and create a report.",
  );
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setSubmitting(true);
    setError(null);
    try {
      const mission = await missionsApi.create(title, prompt);
      router.push(`/missions/${mission.id}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "failed");
      setSubmitting(false);
    }
  }

  return (
    <div className="max-w-xl">
      <h1 className="mb-6 text-2xl font-semibold">Start Mission</h1>
      <form onSubmit={submit} className="space-y-4">
        <div>
          <label className="mb-1 block text-sm text-slate-400">Title</label>
          <input
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            className="w-full rounded border border-slate-700 bg-slate-900 px-3 py-2 text-sm"
            required
          />
        </div>
        <div>
          <label className="mb-1 block text-sm text-slate-400">
            Mission prompt
          </label>
          <textarea
            value={prompt}
            onChange={(e) => setPrompt(e.target.value)}
            rows={4}
            className="w-full rounded border border-slate-700 bg-slate-900 px-3 py-2 text-sm"
            required
          />
        </div>
        {error && <p className="text-sm text-status-failed">{error}</p>}
        <button
          type="submit"
          disabled={submitting}
          className="rounded bg-status-running px-4 py-2 text-sm font-medium text-white disabled:opacity-50"
        >
          {submitting ? "Creating…" : "Create Mission"}
        </button>
      </form>
    </div>
  );
}
