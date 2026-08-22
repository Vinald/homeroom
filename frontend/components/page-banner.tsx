import Link from "next/link";
import type { PublicSite } from "@/lib/api/website";

export function PageBanner({
  slug,
  site,
  title,
}: {
  slug: string;
  site: PublicSite | undefined;
  title: string;
}) {
  const accent = site?.theme_primary_color || "var(--primary)";

  return (
    <div className="py-12 text-white" style={{ backgroundColor: accent }}>
      <div className="mx-auto max-w-5xl px-6">
        <h1 className="font-serif text-3xl font-bold md:text-4xl">{title}</h1>
        <div className="mt-2 flex items-center gap-2 text-sm text-white/70">
          <Link href={`/site/${slug}`} className="hover:text-white hover:underline">
            Home
          </Link>
          <span className="text-white/40">›</span>
          <span className="text-white">{title}</span>
        </div>
      </div>
    </div>
  );
}
