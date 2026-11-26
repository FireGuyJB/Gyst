// Gyst's palette (ADR 0007). Each goal stores one of these names; the API picks
// a random one and checks it, so keep the names in sync with
// backend/app/palette.py.
//
// `tile` is the goal's own color. `soft` is the muted shade its tasks use.
// Full class names are written out because Tailwind only generates classes it
// can find as complete strings in the code.
// shortcut: Tailwind shades close to the Figma names, swap in exact Figma values in the styling pass.

export const COLORS = {
  yellow: { tile: "bg-yellow-300", soft: "bg-yellow-200" },
  apricot: { tile: "bg-amber-400", soft: "bg-amber-200" },
  peach: { tile: "bg-orange-300", soft: "bg-orange-200" },
  coral: { tile: "bg-red-400", soft: "bg-red-200" },
  rose: { tile: "bg-rose-300", soft: "bg-rose-200" },
  pink: { tile: "bg-pink-300", soft: "bg-pink-200" },
  orchid: { tile: "bg-fuchsia-300", soft: "bg-fuchsia-200" },
  plum: { tile: "bg-purple-400", soft: "bg-purple-200" },
  lavender: { tile: "bg-violet-300", soft: "bg-violet-200" },
  indigo: { tile: "bg-indigo-300", soft: "bg-indigo-200" },
  periwinkle: { tile: "bg-blue-400", soft: "bg-blue-200" },
  blue: { tile: "bg-sky-300", soft: "bg-sky-200" },
  aqua: { tile: "bg-cyan-300", soft: "bg-cyan-200" },
  mint: { tile: "bg-teal-300", soft: "bg-teal-200" },
  jade: { tile: "bg-emerald-400", soft: "bg-emerald-200" },
  fern: { tile: "bg-green-300", soft: "bg-green-200" },
  sage: { tile: "bg-lime-300", soft: "bg-lime-200" },
  taupe: { tile: "bg-stone-300", soft: "bg-stone-200" },
};

export type Color = keyof typeof COLORS;

/** The shades for a stored color name. Unknown names fall back to taupe. */
export function shades(name: string) {
  return COLORS[name as Color] ?? COLORS.taupe;
}
