"use client";

import { useState } from "react";
import Link from "next/link";
import { Menu, X } from "lucide-react";
import { ThemeToggle } from "@/components/theme-toggle";
import { Button } from "@/components/ui/button";
import type { Page, PublicSite } from "@/lib/api/website";

export function SiteHeader({
  site,
  pages,
}: {
  site: PublicSite | undefined;
  pages: Page[] | undefined;
}) {
  const accent = site?.theme_primary_color || "var(--primary)";
  const [menuOpen, setMenuOpen] = useState(false);

  const links = [
    { href: "/site", label: "Home" },
    ...(pages ?? []).map((p) => ({ href: `/site/${p.slug}`, label: p.title })),
    { href: "/site/gallery", label: "Gallery" },
    { href: "/site/contact", label: "Contact" },
  ];

  return (
    <header className="border-b" style={{ borderTopWidth: 4, borderTopColor: accent }}>
      <div className="mx-auto flex max-w-5xl items-center justify-between gap-4 px-6 py-4">
        <Link href="/site" className="flex min-w-0 items-center gap-3" onClick={() => setMenuOpen(false)}>
          {site?.logo && (
            // eslint-disable-next-line @next/next/no-img-element
            <img src={site.logo} alt={site.name} className="h-10 w-10 shrink-0 rounded object-cover" />
          )}
          <span className="font-serif text-lg font-semibold" style={{ color: accent }}>
            {site?.name ?? "…"}
          </span>
        </Link>
        <nav aria-label="Site" className="hidden flex-wrap gap-6 text-sm md:flex">
          {links.map((l) => (
            <Link key={l.href} href={l.href} className="hover:underline">
              {l.label}
            </Link>
          ))}
        </nav>
        <div className="flex shrink-0 items-center gap-2">
          <ThemeToggle />
          {/* Below md the links collapse into this menu instead of wrapping
              onto several lines above the hero. */}
          <Button
            variant="outline"
            size="icon"
            className="md:hidden"
            aria-label={menuOpen ? "Close menu" : "Open menu"}
            aria-expanded={menuOpen}
            aria-controls="site-mobile-nav"
            onClick={() => setMenuOpen((open) => !open)}
          >
            {menuOpen ? <X className="h-4 w-4" /> : <Menu className="h-4 w-4" />}
          </Button>
        </div>
      </div>
      {menuOpen && (
        <nav id="site-mobile-nav" aria-label="Site" className="border-t md:hidden">
          <ul className="mx-auto flex max-w-5xl flex-col px-6 py-2">
            {links.map((l) => (
              <li key={l.href}>
                <Link href={l.href} className="block py-3 text-base hover:underline" onClick={() => setMenuOpen(false)}>
                  {l.label}
                </Link>
              </li>
            ))}
          </ul>
        </nav>
      )}
    </header>
  );
}
