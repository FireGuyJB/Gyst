// "Use a ready-made chart" on the home page (feature 006). Opens a list of
// preset charts; choosing one creates a full goal (8 supporting goals x 8
// tasks) through the API and opens it.
"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";

import { createGoalFromPreset, describeError, listPresets, type PresetSummary } from "@/lib/api";

const describe = (error: unknown) => describeError(error, "That chart couldn't be loaded.");

export function PresetPicker() {
  const router = useRouter();
  const [open, setOpen] = useState(false);
  // null until the list has been loaded once; then kept for the next open.
  const [presets, setPresets] = useState<PresetSummary[] | null>(null);
  // The slug being created. While set, every card is disabled, so a double
  // click can't create the same goal twice.
  const [creating, setCreating] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function openPicker() {
    setOpen(true);
    setError(null);
    if (presets) return;
    try {
      setPresets(await listPresets()); // GET /presets
    } catch (err) {
      setError(describe(err));
    }
  }

  async function choose(slug: string) {
    setCreating(slug);
    setError(null);
    try {
      const goal = await createGoalFromPreset(slug); // POST /presets/{slug}/goals
      // Stay "creating" (buttons disabled) until the goal page takes over.
      router.push(`/goals/${goal.id}`);
    } catch (err) {
      setError(describe(err));
      setCreating(null);
    }
  }

  if (!open) {
    return (
      <button
        type="button"
        onClick={() => void openPicker()}
        className="self-start rounded-full border border-zinc-300 px-5 py-2 text-sm font-semibold text-zinc-800 hover:border-zinc-500"
      >
        Use a ready-made chart
      </button>
    );
  }

  return (
    <section aria-labelledby="presets-heading" className="flex flex-col gap-4">
      <div className="flex items-center justify-between">
        <h2 id="presets-heading" className="text-xl font-semibold">
          Ready-made charts
        </h2>
        <button
          type="button"
          onClick={() => setOpen(false)}
          disabled={creating !== null}
          className="text-sm text-zinc-500 hover:text-zinc-900 disabled:opacity-40"
        >
          Close
        </button>
      </div>
      <p className="text-sm text-zinc-500">
        Each one fills in 8 supporting goals and 64 tasks. You can change anything afterwards.
      </p>

      {error && (
        <p role="alert" className="text-sm text-red-600">
          {error}
        </p>
      )}

      {presets === null ? (
        !error && <p className="text-zinc-500">Loading charts…</p>
      ) : (
        <ul className="grid grid-cols-3 gap-4">
          {presets.map((preset) => (
            <li key={preset.slug}>
              <button
                type="button"
                onClick={() => void choose(preset.slug)}
                disabled={creating !== null}
                className="flex h-full w-full flex-col gap-1 rounded-2xl border border-zinc-200 bg-white p-5 text-left hover:border-zinc-500 disabled:opacity-50"
              >
                <span className="font-semibold text-zinc-900">
                  {creating === preset.slug ? "Creating…" : preset.title}
                </span>
                <span className="text-sm text-zinc-500">{preset.description}</span>
              </button>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
