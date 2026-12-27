// The Today tab ("/today", feature 005): today's tasks from every goal, grouped
// by goal and supporting goal, with this week's progress bars.
"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import {
  type Checklist,
  type ChecklistItem,
  describeError,
  getChecklist,
  setCompletion,
} from "@/lib/api";
import { shades } from "@/lib/colors";

const describe = (error: unknown) =>
  describeError(error, "That didn't save. Try reloading the page.");

/**
 * Today's date in the browser's own timezone, as "YYYY-MM-DD".
 * (Not toISOString(): that's in UTC, which can be a different day from the
 * user's, e.g. a US evening is already tomorrow in UTC.)
 */
function localDate(): string {
  const now = new Date();
  const pad = (n: number) => String(n).padStart(2, "0");
  return `${now.getFullYear()}-${pad(now.getMonth() + 1)}-${pad(now.getDate())}`;
}

/** "2026-12-28" -> "Monday, December 28" in the user's language. */
function formatDay(date: string): string {
  // "T00:00" makes the browser read it as local midnight, not UTC.
  return new Date(`${date}T00:00`).toLocaleDateString(undefined, {
    weekday: "long",
    month: "long",
    day: "numeric",
  });
}

export default function TodayPage() {
  const [checklist, setChecklist] = useState<Checklist | null>(null);
  const [loadError, setLoadError] = useState<string | null>(null);
  // Bumping this number re-runs the effect below (used by "Try again").
  const [loadAttempt, setLoadAttempt] = useState(0);
  const [savingId, setSavingId] = useState<number | null>(null); // task being saved
  const [saveError, setSaveError] = useState<string | null>(null);

  // The date is read here, in the browser, not while the page is pre-built on
  // the server (which may be in another timezone, or another day).
  useEffect(() => {
    let ignore = false;
    getChecklist(localDate()) // GET /checklist?date=...
      .then((loaded) => {
        if (ignore) return;
        setChecklist(loaded);
        setLoadError(null);
      })
      .catch((error) => {
        if (!ignore) setLoadError(describe(error));
      });
    return () => {
      ignore = true;
    };
  }, [loadAttempt]);

  async function handleCount(item: ChecklistItem, count: number) {
    if (!checklist) return;
    setSavingId(item.task_id);
    setSaveError(null);
    try {
      await setCompletion(item.task_id, checklist.date, count); // PUT .../completions/{date}
      const fresh = await getChecklist(checklist.date);
      // Keep the list we already show and only update counts and progress.
      // Un-ticking a weekly task can move it to a later day, and it would be
      // confusing if it vanished from under your cursor. A reload shows the new list.
      setChecklist((current) =>
        current && {
          ...current,
          items: current.items.map((i) => (i.task_id === item.task_id ? { ...i, done: count } : i)),
          progress: fresh.progress,
        },
      );
    } catch (error) {
      setSaveError(describe(error));
    } finally {
      setSavingId(null);
    }
  }

  return (
    <main className="mx-auto flex w-full max-w-3xl flex-1 flex-col gap-8 px-10 py-12">
      <header>
        <h1 className="text-5xl font-black tracking-tight">Today</h1>
        {checklist && <p className="mt-1 text-lg text-zinc-500">{formatDay(checklist.date)}</p>}
      </header>

      {saveError && (
        <p role="alert" className="text-sm text-red-600">
          {saveError}
        </p>
      )}

      {loadError ? (
        <div role="alert" className="flex items-center gap-4 rounded-xl bg-red-50 p-4 text-red-700">
          <p>{loadError}</p>
          <button
            onClick={() => {
              setLoadError(null);
              setLoadAttempt((n) => n + 1);
            }}
            className="rounded-lg border border-red-300 px-3 py-1 text-sm hover:bg-red-100"
          >
            Try again
          </button>
        </div>
      ) : !checklist ? (
        <p className="text-zinc-500">Loading today&apos;s tasks…</p>
      ) : (
        <>
          {checklist.items.length === 0 && (
            <div className="flex flex-col items-start gap-3 rounded-3xl bg-zinc-100 p-6">
              <p className="text-lg">Nothing on your list today.</p>
              <Link
                href="/"
                className="rounded-full bg-zinc-900 px-5 py-2 text-sm font-semibold text-white hover:bg-zinc-700"
              >
                Go to your goals
              </Link>
            </div>
          )}

          {/* One section per goal. The progress list has every goal and
              supporting goal with tasks this week, in chart order. */}
          {checklist.progress.map((goal) => (
            <section key={goal.goal_id} aria-label={goal.title} className="flex flex-col gap-4">
              <div className="flex flex-col gap-2">
                <h2 className="text-2xl font-bold">{goal.title}</h2>
                <ProgressBar label={`${goal.title} this week`} {...goal} />
              </div>

              {goal.supporting_goals.map((sg) => {
                const items = checklist.items.filter((i) => i.supporting_goal_id === sg.id);
                return (
                  <div key={sg.id} className="flex flex-col gap-2 pl-4">
                    <h3 className="font-semibold">{sg.title}</h3>
                    <ProgressBar label={`${sg.title} this week`} {...sg} />
                    {items.length === 0 ? (
                      <p className="text-sm text-zinc-500">Nothing today.</p>
                    ) : (
                      <ul className="flex flex-col gap-2">
                        {items.map((item) => (
                          <ChecklistRow
                            key={item.task_id}
                            item={item}
                            saving={savingId === item.task_id}
                            onCount={(count) => handleCount(item, count)}
                          />
                        ))}
                      </ul>
                    )}
                  </div>
                );
              })}
            </section>
          ))}
        </>
      )}
    </main>
  );
}

/** A bar showing done / total, in the goal's own color. */
function ProgressBar({
  label,
  color,
  done,
  total,
}: {
  label: string;
  color: string;
  done: number;
  total: number;
}) {
  const percent = total === 0 ? 0 : Math.round((done / total) * 100);
  return (
    <div className="flex items-center gap-3">
      <div
        role="progressbar"
        aria-label={label}
        aria-valuemin={0}
        aria-valuemax={total}
        aria-valuenow={done}
        className="h-2 flex-1 overflow-hidden rounded-full bg-zinc-200"
      >
        <div
          className={`h-full rounded-full ${shades(color).tile} transition-[width] duration-300 motion-reduce:transition-none`}
          style={{ width: `${percent}%` }}
        />
      </div>
      <span className="w-16 text-right text-sm text-zinc-500 tabular-nums">
        {done} / {total}
      </span>
    </div>
  );
}

/** One task: a checkbox, or a counter for "× per day" tasks. */
function ChecklistRow({
  item,
  saving,
  onCount,
}: {
  item: ChecklistItem;
  saving: boolean;
  onCount: (count: number) => void;
}) {
  const finished = item.done >= item.target;
  return (
    <li
      className={`flex items-center gap-3 rounded-2xl px-4 py-3 text-zinc-900 ${shades(item.color).soft}`}
    >
      {item.target === 1 ? (
        <label className="flex flex-1 cursor-pointer items-center gap-3">
          <input
            type="checkbox"
            checked={finished}
            disabled={saving}
            onChange={(event) => onCount(event.target.checked ? 1 : 0)}
            className="h-5 w-5 accent-zinc-900"
          />
          <span className={finished ? "line-through opacity-60" : ""}>{item.title}</span>
        </label>
      ) : (
        <>
          <span className={`flex-1 ${finished ? "line-through opacity-60" : ""}`}>
            {item.title}
          </span>
          <button
            onClick={() => onCount(item.done - 1)}
            disabled={saving || item.done === 0}
            aria-label={`Undo one: ${item.title}`}
            className="h-8 w-8 rounded-full bg-white/70 font-semibold hover:bg-white disabled:opacity-40"
          >
            −
          </button>
          <span className="w-12 text-center tabular-nums" aria-live="polite">
            {item.done} / {item.target}
          </span>
          <button
            onClick={() => onCount(item.done + 1)}
            disabled={saving || finished}
            aria-label={`Done one more: ${item.title}`}
            className="h-8 w-8 rounded-full bg-white/70 font-semibold hover:bg-white disabled:opacity-40"
          >
            +
          </button>
        </>
      )}
      <span className="text-sm text-zinc-600">{item.duration_minutes} min</span>
    </li>
  );
}
