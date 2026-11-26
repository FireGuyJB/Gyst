// Gyst's palette (ADR 0007). Each goal stores one of these names; the API picks
// a random one and checks it, so keep the names in sync with
// backend/app/palette.py.
//
// `tile` is the goal's own color. `soft` is the muted shade its tasks use.
// Full class names are written out because Tailwind only generates classes it
// can find as complete strings in the code.
// shortcut: Tailwind shades close to the Figma names, swap in exact Figma values in the styling pass.

export const COLORS = {
  yellow: { tile: "bg-yellow-300", soft: "bg-yellow-100" },
  rose: { tile: "bg-rose-300", soft: "bg-rose-100" },
  mint: { tile: "bg-teal-200", soft: "bg-teal-50" },
  blue: { tile: "bg-sky-300", soft: "bg-sky-100" },
  peach: { tile: "bg-orange-200", soft: "bg-orange-50" },
  taupe: { tile: "bg-stone-300", soft: "bg-stone-100" },
  indigo: { tile: "bg-indigo-300", soft: "bg-indigo-100" },
  pink: { tile: "bg-pink-300", soft: "bg-pink-100" },
  sage: { tile: "bg-lime-200", soft: "bg-lime-50" },
  coral: { tile: "bg-red-300", soft: "bg-red-100" },
  apricot: { tile: "bg-amber-200", soft: "bg-amber-50" },
  fern: { tile: "bg-green-200", soft: "bg-green-50" },
  jade: { tile: "bg-emerald-200", soft: "bg-emerald-50" },
  aqua: { tile: "bg-cyan-200", soft: "bg-cyan-50" },
  periwinkle: { tile: "bg-blue-300", soft: "bg-blue-100" },
  lavender: { tile: "bg-violet-300", soft: "bg-violet-100" },
  lilac: { tile: "bg-purple-200", soft: "bg-purple-50" },
  orchid: { tile: "bg-fuchsia-200", soft: "bg-fuchsia-50" },
  slate: { tile: "bg-slate-300", soft: "bg-slate-100" },
  cloud: { tile: "bg-zinc-300", soft: "bg-zinc-100" },
};

export type Color = keyof typeof COLORS;

/** The shades for a stored color name. Unknown names fall back to cloud. */
export function shades(name: string) {
  return COLORS[name as Color] ?? COLORS.cloud;
}
