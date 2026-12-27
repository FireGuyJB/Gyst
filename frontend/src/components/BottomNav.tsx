// The bar fixed to the bottom of every page: Goals and Today (feature 005).
// Rendered once in the root layout (app/layout.tsx), so it stays put while
// you move between pages.
"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { Suspense } from "react";

const TABS = [
  // The goal and task pages live "inside" the Goals tab.
  { href: "/", label: "Goals", matches: ["/goals/", "/supporting-goals/"] },
  { href: "/today", label: "Today", matches: [] },
];

export function BottomNav() {
  // On pages with an id in the URL (e.g. /goals/3), the path isn't known until
  // the page is visited, so reading it must sit inside <Suspense> (required with
  // `cacheComponents` on). Until then the bar shows with no tab highlighted.
  return (
    <Suspense fallback={<NavBar pathname="" />}>
      <CurrentNavBar />
    </Suspense>
  );
}

function CurrentNavBar() {
  return <NavBar pathname={usePathname()} />;
}

function NavBar({ pathname }: { pathname: string }) {
  return (
    <nav
      aria-label="Main"
      className="fixed inset-x-0 bottom-0 z-10 border-t border-zinc-200 bg-white/95 backdrop-blur"
    >
      <ul className="mx-auto flex max-w-md justify-around py-2">
        {TABS.map((tab) => {
          const active =
            pathname === tab.href || tab.matches.some((prefix) => pathname.startsWith(prefix));
          return (
            <li key={tab.href}>
              <Link
                href={tab.href}
                // aria-current tells screen readers which tab you're on.
                aria-current={active ? "page" : undefined}
                className={`block rounded-full px-6 py-2 text-sm font-semibold transition-colors motion-reduce:transition-none ${
                  active ? "bg-zinc-900 text-white" : "text-zinc-500 hover:text-zinc-900"
                }`}
              >
                {tab.label}
              </Link>
            </li>
          );
        })}
      </ul>
    </nav>
  );
}
