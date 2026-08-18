"use client";

import { use } from "react";
import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import { getPublicPage, getPublicSite } from "@/lib/api/website";

export default function SchoolSiteSubPage({
  params,
}: {
  params: Promise<{ slug: string; pageSlug: string }>;
}) {
  const { slug, pageSlug } = use(params);
  const { data: site } = useQuery({ queryKey: ["public-site", slug], queryFn: () => getPublicSite(slug) });
  const { data: page, isLoading, isError } = useQuery({
    queryKey: ["public-page", slug, pageSlug],
    queryFn: () => getPublicPage(slug, pageSlug),
  });

  if (isLoading) {
    return <div className="p-12 text-center text-muted-foreground">Loading...</div>;
  }
  if (isError || !page) {
    return <div className="p-12 text-center text-muted-foreground">Page not found.</div>;
  }

  return (
    <div className="min-h-screen bg-background">
      <header className="border-b">
        <div className="mx-auto flex max-w-5xl items-center justify-between px-6 py-4">
          <Link href={`/site/${slug}`} className="text-lg font-semibold hover:underline">
            {site?.name ?? "…"}
          </Link>
        </div>
      </header>
      <main className="mx-auto max-w-3xl px-6 py-16">
        <h1 className="text-3xl font-bold">{page.title}</h1>
        <p className="mt-6 whitespace-pre-wrap text-muted-foreground">{page.content}</p>
      </main>
    </div>
  );
}
