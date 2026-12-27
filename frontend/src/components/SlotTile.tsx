// One of the 8 slots around the center of a grid. An empty slot shows "+";
// clicking it lets you type the name right on the tile. A filled slot opens its
// page, or, in edit mode, renames on click and shows color and clear buttons.
"use client";

import Link from "next/link";
import { type KeyboardEvent, useState } from "react";

import { ColorPicker } from "@/components/ColorPicker";
import { type Color, shades } from "@/lib/colors";

type SlotTileProps = {
  /** A palette name from src/lib/colors.ts (empty slots are gray until named). */
  color?: string;
  /** Used for screen readers, e.g. "Supporting goal 3". */
  label: string;
  /** The saved title, or undefined for an empty slot. */
  title?: string;
  /** Show the rename, color and clear controls (the page's Edit button). */
  editMode: boolean;
  /** Save a title. Resolves true if it saved (false keeps editing). */
  onSave: (title: string) => Promise<boolean>;
  onClear: () => Promise<void>;
  onColor: (color: Color) => Promise<void>;
  /** If set, clicking a filled tile (outside edit mode) opens this page. */
  href?: string;
};

export function SlotTile({
  color,
  label,
  title,
  editMode,
  onSave,
  onClear,
  onColor,
  href,
}: SlotTileProps) {
  const [editing, setEditing] = useState(false);
  const [picking, setPicking] = useState(false);
  const [draft, setDraft] = useState("");
  const [busy, setBusy] = useState(false);

  function startEditing() {
    setDraft(title ?? "");
    setEditing(true);
  }

  async function save() {
    if (busy) return;
    // Nothing typed, or nothing changed: just stop editing.
    if (draft.trim() === "" && title === undefined) return setEditing(false);
    if (draft === title) return setEditing(false);
    setBusy(true);
    const saved = await onSave(draft);
    setBusy(false);
    if (saved) setEditing(false);
  }

  async function clear() {
    if (!window.confirm(`Clear "${title}"?`)) return;
    setBusy(true);
    await onClear();
    setBusy(false);
  }

  async function pick(next: Color) {
    setPicking(false);
    if (next !== color) await onColor(next);
  }

  function handleKeyDown(event: KeyboardEvent<HTMLTextAreaElement>) {
    if (event.key === "Enter") {
      event.preventDefault(); // Enter saves instead of adding a new line
      void save();
    } else if (event.key === "Escape") {
      setEditing(false);
    }
  }

  const base = "relative flex h-full w-full items-center justify-center rounded-3xl text-center";
  // The API picks the color when the slot is saved, so until then it's gray.
  const tile = `${base} ${color ? shades(color).tile : "bg-zinc-100"}`;
  const text = "text-lg font-semibold break-words text-zinc-900";
  // Clickable tiles grow a little on hover and sink when pressed. (Scale, not a
  // move up: moving would slide the tile out from under a cursor near its edge.)
  const lift = "transition duration-200 ease-out hover:scale-[1.03] hover:shadow-md active:scale-[0.97]";

  if (editing) {
    return (
      <div className={`${tile} p-4`}>
        {/* Styled like the saved title, so typing looks like writing on the tile. */}
        <textarea
          autoFocus
          value={draft}
          disabled={busy}
          onChange={(event) => setDraft(event.target.value)}
          onKeyDown={handleKeyDown}
          onBlur={() => void save()}
          onFocus={(event) => event.target.select()}
          maxLength={200}
          rows={1}
          aria-label={label}
          placeholder="Name it"
          className={`${text} field-sizing-content max-h-full w-full resize-none bg-transparent text-center outline-none placeholder:text-zinc-900/40`}
        />
      </div>
    );
  }

  if (title === undefined) {
    return (
      <button
        onClick={startEditing}
        aria-label={`Add ${label.toLowerCase()}`}
        className={`${tile} ${lift} p-4 text-7xl font-light text-zinc-400 hover:brightness-95`}
      >
        +
      </button>
    );
  }

  const content = <span className={text}>{title}</span>;
  return (
    // In edit mode, a dashed outline and a gentle wiggle show the tile can be renamed.
    <div
      className={`${tile} ${lift} ${editMode ? "animate-wiggle outline-2 outline-offset-2 outline-zinc-900/30 outline-dashed" : ""}`}
    >
      {/* The padding is on the link or button, not the tile, so the whole tile is clickable. */}
      {href && !editMode ? (
        <Link href={href} className="flex h-full w-full items-center justify-center p-4">
          {content}
        </Link>
      ) : (
        <button
          onClick={startEditing}
          aria-label={`Rename ${title}`}
          className="flex h-full w-full items-center justify-center p-4"
        >
          {content}
        </button>
      )}
      {editMode && (
        <div className="absolute top-2 right-2 flex animate-fade-in gap-1">
          <button
            onClick={() => setPicking(true)}
            aria-label={`Change color of ${title}`}
            title="Color"
            className={badge}
          >
            ●
          </button>
          <button
            onClick={() => void clear()}
            disabled={busy}
            aria-label={`Clear ${title}`}
            title="Clear"
            className={badge}
          >
            ✕
          </button>
        </div>
      )}
      {picking && color && <ColorPicker current={color} onPick={(c) => void pick(c)} onClose={() => setPicking(false)} />}
    </div>
  );
}

/** The small round buttons in a tile's corner. */
export const badge =
  "rounded-full bg-white/80 px-2 py-0.5 text-sm text-zinc-800 shadow-sm transition hover:bg-white active:scale-90";
