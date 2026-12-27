// A grid of palette swatches that covers its tile. Put it inside an element
// with `relative` positioning. Picking a swatch or pressing Escape closes it.
"use client";

import { COLORS, type Color } from "@/lib/colors";

type ColorPickerProps = {
  current: string;
  onPick: (color: Color) => void;
  onClose: () => void;
};

export function ColorPicker({ current, onPick, onClose }: ColorPickerProps) {
  return (
    <div
      role="group"
      aria-label="Pick a color"
      onKeyDown={(event) => event.key === "Escape" && onClose()}
      className="absolute inset-0 z-10 grid animate-pop grid-cols-6 content-center gap-2 rounded-3xl bg-white/95 p-3 shadow-lg"
    >
      {(Object.keys(COLORS) as Color[]).map((name, index) => (
        <button
          key={name}
          autoFocus={index === 0}
          onClick={() => onPick(name)}
          aria-label={name}
          aria-pressed={name === current}
          title={name}
          className={`aspect-square rounded-full ${COLORS[name].tile} transition hover:scale-110 ${
            name === current ? "ring-2 ring-zinc-900 ring-offset-2" : ""
          }`}
        />
      ))}
    </div>
  );
}
