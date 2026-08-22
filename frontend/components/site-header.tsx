"use client";

import Link from "next/link";
import { ThemeToggle } from "@/components/theme-toggle";
import type { Page, PublicSite } from "@/lib/api/website";

export function SiteHeader({
  slug,
  site,
  pages,
}: {
  slug: string;
  site: PublicSite | undefined;
  pages: Page[] | undefined;
}) {
  const accent = site?.theme_primary_color || "var(--primary)";

  return (
    <header className="border-b" style={{ borderTopWidth: 4, borderTopColor: accent }}>
      <div className="mx-auto flex max-w-5xl flex-wrap items-center justify-between gap-4 px-6 py-4">
        <Link href={`/site/${slug}`} className="flex items-center gap-3">
          {site?.logo && (
            // eslint-disable-next-line @next/next/no-img-element
            <img src={site.logo} alt={site.name} className="h-10 w-10 rounded object-cover" />
          )}
          <span className="font-serif text-lg font-semibold" style={{ color: accent }}>
            {site?.name ?? "…"}
          </span>
        </Link>
        <nav className="flex flex-wrap gap-6 text-sm">
          <Link href={`/site/${slug}`} className="hover:underline">
            Home
          </Link>
          {pages?.map((p) => (
            <Link key={p.slug} href={`/site/${slug}/${p.slug}`} className="hover:underline">
              {p.title}
            </Link>
          ))}
          <Link href={`/site/${slug}/gallery`} className="hover:underline">
            Gallery
          </Link>
          <Link href={`/site/${slug}/contact`} className="hover:underline">
            Contact
          </Link>
        </nav>
        <ThemeToggle />
      </div>
    </header>
  );
}
