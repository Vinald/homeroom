"use client";

import { use } from "react";
import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import { getPublicMedia, getPublicSite } from "@/lib/api/website";

export default function SchoolSiteGalleryPage({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = use(params);
  const { data: site } = useQuery({ queryKey: ["public-site", slug], queryFn: () => getPublicSite(slug) });
  const { data: media, isLoading } = useQuery({
    queryKey: ["public-media", slug],
    queryFn: () => getPublicMedia(slug),
  });

  return (
    <div className="min-h-screen bg-background">
      <header className="border-b">
        <div className="mx-auto flex max-w-5xl items-center justify-between px-6 py-4">
          <Link href={`/site/${slug}`} className="text-lg font-semibold hover:underline">
            {site?.name ?? "…"}
          </Link>
        </div>
      </header>
      <main className="mx-auto max-w-5xl px-6 py-16">
        <h1 className="text-3xl font-bold">Gallery</h1>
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
    </div>
  );
}
