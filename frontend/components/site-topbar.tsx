import Link from "next/link";
import { Mail, Phone } from "lucide-react";
import type { PublicSite } from "@/lib/api/website";

export function SiteTopBar({ slug, site }: { slug: string; site: PublicSite | undefined }) {
  if (!site || (!site.contact_phone && !site.contact_email)) return null;

  const style = site.theme_primary_color
    ? { backgroundColor: site.theme_primary_color }
    : undefined;

  return (
    <div
      className={`py-1.5 text-xs text-white ${site.theme_primary_color ? "" : "bg-foreground"}`}
      style={style}
    >
      <div className="mx-auto flex max-w-5xl flex-wrap items-center justify-between gap-2 px-6">
        <div className="flex flex-wrap items-center gap-4">
          {site.contact_phone && (
            <a
              href={`tel:${site.contact_phone.replace(/\s+/g, "")}`}
              className="flex items-center gap-1.5 text-white/85 hover:text-white"
            >
              <Phone className="h-3 w-3" aria-hidden="true" />
              {site.contact_phone}
            </a>
          )}
          {site.contact_email && (
            <a
              href={`mailto:${site.contact_email}`}
              className="flex items-center gap-1.5 text-white/85 hover:text-white"
            >
              <Mail className="h-3 w-3" aria-hidden="true" />
              {site.contact_email}
            </a>
          )}
        </div>
        <Link
          href={`/site/${slug}/contact`}
          className="rounded-sm bg-white/15 px-3 py-1 font-semibold uppercase tracking-wider text-white hover:bg-white/25"
        >
          Contact us
        </Link>
      </div>
    </div>
  );
}
