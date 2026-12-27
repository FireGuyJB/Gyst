// "Pick from library" in the task form (feature 006). Shows common tasks,
// grouped by category, with a search box. Picking one only fills in the form:
// nothing is saved until the user presses Save.
"use client";

import { useState } from "react";

import { describeError, getTaskLibrary, type LibraryTask } from "@/lib/api";
import { describeSchedule } from "@/lib/schedule";

type TaskLibraryProps = {
  onPick: (task: LibraryTask) => void;
};

export function TaskLibrary({ onPick }: TaskLibraryProps) {
  const [open, setOpen] = useState(false);
  const [tasks, setTasks] = useState<LibraryTask[] | null>(null); // null until loaded
  const [filter, setFilter] = useState("");
  const [error, setError] = useState<string | null>(null);

  async function openLibrary() {
    setOpen(true);
    setError(null);
    if (tasks) return;
    try {
      setTasks(await getTaskLibrary()); // GET /task-library
    } catch (err) {
      setError(describeError(err, "The task library couldn't be loaded."));
    }
  }

  if (!open) {
    return (
      <button
        type="button"
        onClick={() => void openLibrary()}
        className="self-start text-sm font-medium text-zinc-600 underline-offset-2 hover:text-zinc-900 hover:underline"
      >
        Pick from library
      </button>
    );
  }

  const query = filter.trim().toLowerCase();
  const matches = (tasks ?? []).filter(
    (t) => t.title.toLowerCase().includes(query) || t.category.toLowerCase().includes(query),
  );
  // Categories in the order the API lists them.
  const categories = [...new Set(matches.map((t) => t.category))];

  return (
    <div className="flex flex-col gap-2 rounded-2xl bg-zinc-50 p-3">
      <div className="flex items-center gap-2">
        <input
          autoFocus
          value={filter}
          onChange={(event) => setFilter(event.target.value)}
          placeholder="Search the library"
          aria-label="Search the task library"
          className="flex-1 rounded-lg border border-zinc-300 bg-white px-3 py-1 text-sm outline-none focus:border-zinc-900"
        />
        <button
          type="button"
          onClick={() => setOpen(false)}
          aria-label="Close library"
          className="text-zinc-500 hover:text-zinc-900"
        >
          ✕
        </button>
      </div>

      {error && (
        <p role="alert" className="text-sm text-red-600">
          {error}
        </p>
      )}
      {tasks === null && !error && <p className="text-sm text-zinc-500">Loading…</p>}
      {tasks !== null && matches.length === 0 && (
        <p className="text-sm text-zinc-500">No tasks match.</p>
      )}

      <div className="flex max-h-64 flex-col gap-3 overflow-y-auto">
        {categories.map((category) => (
          <section key={category} aria-label={category}>
            <h3 className="mb-1 text-xs font-semibold tracking-wide text-zinc-500 uppercase">
              {category}
            </h3>
            <ul className="flex flex-col">
              {matches
                .filter((t) => t.category === category)
                .map((t) => (
                  <li key={t.title}>
                    <button
                      type="button"
                      onClick={() => {
                        onPick(t);
                        setOpen(false);
                      }}
                      className="flex w-full justify-between gap-2 rounded-lg px-2 py-1 text-left text-sm hover:bg-white"
                    >
                      <span>{t.title}</span>
                      <span className="shrink-0 text-zinc-500">{describeSchedule(t)}</span>
                    </button>
                  </li>
                ))}
            </ul>
          </section>
        ))}
      </div>
    </div>
  );
}
