"use client";

import { useQuery } from "@tanstack/react-query";
import { SiteTopBar } from "@/components/site-topbar";
import { SiteHeader } from "@/components/site-header";
import { SiteFooter } from "@/components/site-footer";
import { PageBanner } from "@/components/page-banner";
import { getPublicMedia, getPublicPages, getPublicSite } from "@/lib/api/website";

export default function SchoolSiteGalleryPage() {
  const { data: site } = useQuery({ queryKey: ["public-site"], queryFn: () => getPublicSite() });
  const { data: pages } = useQuery({
    queryKey: ["public-pages"],
    queryFn: () => getPublicPages(),
  });
  const { data: media, isLoading } = useQuery({
    queryKey: ["public-media"],
    queryFn: () => getPublicMedia(),
  });

  return (
    <div className="min-h-screen bg-background">
      <SiteTopBar site={site} />
      <SiteHeader site={site} pages={pages} />
      <PageBanner site={site} title="Gallery" />
      <main className="mx-auto max-w-5xl px-6 py-16">
        {isLoading ? (
          <p className="mt-6 text-muted-foreground">Loading...</p>
        ) : !media || media.length === 0 ? (
          <p className="mt-6 text-muted-foreground">No photos yet.</p>
        ) : (
          <div className="mt-6 grid grid-cols-2 gap-4 sm:grid-cols-3 md:grid-cols-4">
            {media.map((item) => (
              <figure key={item.id} className="flex flex-col gap-2">
                {/* eslint-disable-next-line @next/next/no-img-element */}
                <img
                  src={item.image}
                  alt={item.caption || "School gallery photo"}
                  className="aspect-square w-full rounded-md object-cover"
                />
                {item.caption && (
                  <figcaption className="text-sm text-muted-foreground">{item.caption}</figcaption>
                )}
              </figure>
            ))}
          </div>
        )}
      </main>
      <SiteFooter site={site} pages={pages} />
    </div>
  );
}
