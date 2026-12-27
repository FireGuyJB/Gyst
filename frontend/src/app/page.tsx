// The home page ("/"). Layout loosely follows the Figma `CreationHome` screen,
// widened for a laptop (docs/product/designs.md, ADR 0004).
//
// "use client" makes this a Client Component: it runs in the browser, so it can
// keep state (useState), react to typing and clicks, and call the API directly.
"use client";

import { type FormEvent, useEffect, useRef, useState } from "react";

import Link from "next/link";

import { PresetPicker } from "@/components/PresetPicker";
import { createGoal, describeError, type Goal, listGoals } from "@/lib/api";
import { shades } from "@/lib/colors";

const describe = (error: unknown) =>
  describeError(error, "Your goal needs a title (1–200 characters).");

export default function Home() {
  const [goals, setGoals] = useState<Goal[]>([]);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);
  // Bumping this number re-runs the effect below (used by "Try again").
  const [loadAttempt, setLoadAttempt] = useState(0);

  const [title, setTitle] = useState("");
  const [saving, setSaving] = useState(false);
  const [saveError, setSaveError] = useState<string | null>(null);
  // Once you have goals, the form hides behind a small "+ New goal" button.
  const [adding, setAdding] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);

  // Load the saved goals when the page first appears in the browser (and again
  // after "Try again"). `ignore` stops an old, slow response from overwriting
  // newer state if the effect re-runs before it arrives.
  useEffect(() => {
    let ignore = false;
    listGoals() // GET /goals
      .then((loaded) => {
        if (ignore) return;
        setGoals(loaded);
        setLoadError(null);
      })
      .catch((error) => {
        if (!ignore) setLoadError(describe(error));
      })
      .finally(() => {
        if (!ignore) setLoading(false);
      });
    return () => {
      ignore = true;
    };
  }, [loadAttempt]);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); // stop the browser's default full-page form submit
    setSaving(true);
    setSaveError(null);
    try {
      const goal = await createGoal(title); // POST /goals
      setGoals((current) => [goal, ...current]); // newest first, no reload needed
      setTitle("");
      setAdding(false);
    } catch (error) {
      setSaveError(describe(error));
    } finally {
      setSaving(false);
    }
  }

  return (
    <main className="mx-auto flex w-full max-w-5xl flex-1 animate-fade-in flex-col gap-10 px-10 py-12">
      <header>
        <h1 className="text-6xl font-black tracking-tight">GYST</h1>
        <p className="mt-1 text-lg text-zinc-500">get your stuff together</p>
      </header>

      {/* While loading, `goals` is empty, so wait before choosing which to show. */}
      {loading ? null : goals.length > 0 && !adding ? (
        <button
          onClick={() => setAdding(true)}
          className="btn-primary self-start"
        >
          + New goal
        </button>
      ) : (
        <section aria-labelledby="add-goal-heading" className="flex flex-col gap-3">
          <h2 id="add-goal-heading" className="text-xl font-semibold">
            + add primary goal
          </h2>
          <form onSubmit={handleSubmit} className="flex max-w-2xl gap-3">
            <input
              ref={inputRef}
              autoFocus={adding}
              value={title}
              onChange={(event) => setTitle(event.target.value)}
              placeholder="e.g. Run a marathon"
              aria-label="Primary goal title"
              className="flex-1 rounded-full border border-zinc-300 bg-white px-5 py-3 text-zinc-900 outline-none transition focus:border-yellow-500 focus:ring-2 focus:ring-yellow-300"
            />
            <button
              type="submit"
              disabled={saving}
              className="btn-primary px-6"
            >
              {saving ? "Saving…" : "Save"}
            </button>
            {adding && (
              <button
                type="button"
                onClick={() => {
                  setAdding(false);
                  setSaveError(null);
                }}
                className="btn-secondary"
              >
                Cancel
              </button>
            )}
          </form>
          {saveError && (
            <p role="alert" className="text-sm text-red-600">
              {saveError}
            </p>
          )}
        </section>
      )}

      {/* Or skip typing and start from a ready-made chart (feature 006). */}
      {!loading && <PresetPicker />}

      <section aria-label="Your goals">
        {loading ? (
          <p className="text-zinc-500">Loading your goals…</p>
        ) : loadError ? (
          <div
            role="alert"
            className="flex items-center gap-4 rounded-xl bg-red-50 p-4 text-red-700"
          >
            <p>{loadError}</p>
            <button
              onClick={() => {
                setLoading(true);
                setLoadAttempt((n) => n + 1);
              }}
              className="rounded-full border border-red-300 px-3 py-1 text-sm transition hover:bg-red-100"
            >
              Try again
            </button>
          </div>
        ) : goals.length === 0 ? (
          // Empty state: the big yellow "+" tile from CreationHome.
          <button
            onClick={() => inputRef.current?.focus()}
            aria-label="Add your first primary goal"
            className={`flex aspect-square w-56 items-center justify-center rounded-3xl ${shades("yellow").tile} text-8xl font-light text-white transition duration-200 ease-out hover:-translate-y-1 hover:shadow-md active:scale-[0.97] hover:brightness-95`}
          >
            +
          </button>
        ) : (
          <ul className="grid grid-cols-4 gap-6">
            {goals.map((goal, index) => (
              // Staggered like the grids: each goal appears a moment after the last.
              <li
                key={goal.id}
                className="animate-fade-in-up"
                style={{ animationDelay: `${index * 30}ms` }}
              >
                {/* Each goal opens its 3x3 grid of supporting goals. */}
                <Link
                  href={`/goals/${goal.id}`}
                  className={`flex aspect-square items-center justify-center rounded-3xl ${shades(goal.color).tile} p-5 text-center text-lg font-semibold break-words text-zinc-900 transition duration-200 ease-out hover:-translate-y-1 hover:shadow-md active:scale-[0.97] hover:brightness-95`}
                >
                  {goal.title}
                </Link>
              </li>
            ))}
          </ul>
        )}
      </section>
    </main>
  );
}
