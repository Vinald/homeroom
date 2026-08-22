import Link from "next/link";
import type { Page, PublicSite } from "@/lib/api/website";

export function SiteFooter({
  slug,
  site,
  pages,
}: {
  slug: string;
  site: PublicSite | undefined;
  pages: Page[] | undefined;
}) {
  const accent = site?.theme_primary_color || undefined;
  const hasSocial = site?.social_links.facebook || site?.social_links.instagram;
  const initial = site?.name?.trim()?.[0]?.toUpperCase() ?? "H";

  return (
    <footer
      className="bg-neutral-950 text-neutral-400"
      style={accent ? { borderTopWidth: 4, borderTopColor: accent } : undefined}
    >
      <div className="mx-auto grid max-w-5xl gap-10 px-6 py-14 sm:grid-cols-3">
        <div>
          <div
            className="mb-4 flex h-11 w-11 items-center justify-center rounded-full text-lg font-bold text-white"
            style={{ backgroundColor: accent || "var(--primary)" }}
          >
            {initial}
          </div>
          <p className="mb-3 font-serif font-bold text-white">{site?.name ?? "…"}</p>
          {site?.tagline && <p className="text-xs leading-relaxed text-neutral-500">{site.tagline}</p>}
        </div>

        <div>
          <h4 className="mb-4 border-b border-white/10 pb-2.5 text-[0.72rem] font-bold uppercase tracking-widest text-neutral-300">
            Explore
          </h4>
          <nav className="flex flex-col gap-2 text-sm">
            <Link href={`/site/${slug}`} className="transition-colors hover:text-white">
              Home
            </Link>
            {pages?.map((p) => (
              <Link key={p.slug} href={`/site/${slug}/${p.slug}`} className="transition-colors hover:text-white">
                {p.title}
              </Link>
            ))}
            <Link href={`/site/${slug}/gallery`} className="transition-colors hover:text-white">
              Gallery
            </Link>
            <Link href={`/site/${slug}/contact`} className="transition-colors hover:text-white">
              Contact
            </Link>
          </nav>
        </div>

        <div>
          <h4 className="mb-4 border-b border-white/10 pb-2.5 text-[0.72rem] font-bold uppercase tracking-widest text-neutral-300">
            Get in touch
          </h4>
          <div className="flex flex-col gap-2 text-sm">
            {site?.address && <p>{site.address}</p>}
            {site?.contact_email && (
              <a href={`mailto:${site.contact_email}`} className="transition-colors hover:text-white">
                {site.contact_email}
              </a>
            )}
            {site?.contact_phone && <p>{site.contact_phone}</p>}
            {hasSocial && (
              <div className="mt-1 flex gap-4">
                {site?.social_links.facebook && (
                  <a
                    href={site.social_links.facebook}
                    target="_blank"
                    rel="noreferrer"
                    className="transition-colors hover:text-white"
                  >
                    Facebook
                  </a>
                )}
                {site?.social_links.instagram && (
                  <a
                    href={site.social_links.instagram}
                    target="_blank"
                    rel="noreferrer"
                    className="transition-colors hover:text-white"
                  >
                    Instagram
                  </a>
                )}
              </div>
            )}
          </div>
        </div>
      </div>

      <div className="border-t border-white/[0.08] px-6 py-4 text-center text-xs text-neutral-600">
        &copy; {new Date().getFullYear()} {site?.name ?? "This school"}. Powered by Homeroom.
      </div>
    </footer>
  );
}
