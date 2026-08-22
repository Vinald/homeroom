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

  return (
    <footer className="border-t" style={accent ? { borderTopWidth: 4, borderTopColor: accent } : undefined}>
      <div className="mx-auto grid max-w-5xl gap-8 px-6 py-12 text-sm sm:grid-cols-3">
        <div>
          <p className="font-semibold" style={accent ? { color: accent } : undefined}>
            {site?.name ?? "…"}
          </p>
          {site?.tagline && <p className="mt-2 text-muted-foreground">{site.tagline}</p>}
        </div>

        <div>
          <p className="font-medium">Explore</p>
          <nav className="mt-3 flex flex-col gap-2 text-muted-foreground">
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
        </div>

        <div>
          <p className="font-medium">Get in touch</p>
          <div className="mt-3 flex flex-col gap-2 text-muted-foreground">
            {site?.address && <p>{site.address}</p>}
            {site?.contact_email && (
              <a href={`mailto:${site.contact_email}`} className="hover:underline">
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
                    className="hover:underline"
                  >
                    Facebook
                  </a>
                )}
                {site?.social_links.instagram && (
                  <a
                    href={site.social_links.instagram}
                    target="_blank"
                    rel="noreferrer"
                    className="hover:underline"
                  >
                    Instagram
                  </a>
                )}
              </div>
            )}
          </div>
        </div>
      </div>

      <div className="border-t px-6 py-4 text-center text-xs text-muted-foreground">
        &copy; {new Date().getFullYear()} {site?.name ?? "This school"}. Powered by Homeroom.
      </div>
    </footer>
  );
}
