"use client";

import { use } from "react";
import { useQuery } from "@tanstack/react-query";
import { SiteTopBar } from "@/components/site-topbar";
import { SiteHeader } from "@/components/site-header";
import { SiteFooter } from "@/components/site-footer";
import { PageBanner } from "@/components/page-banner";
import { getPublicPage, getPublicPages, getPublicSite } from "@/lib/api/website";

export default function SchoolSiteSubPage({
  params,
}: {
  params: Promise<{ pageSlug: string }>;
}) {
  const { pageSlug } = use(params);
  const { data: site } = useQuery({ queryKey: ["public-site"], queryFn: () => getPublicSite() });
  const { data: pages } = useQuery({
    queryKey: ["public-pages"],
    queryFn: () => getPublicPages(),
  });
  const { data: page, isLoading, isError } = useQuery({
    queryKey: ["public-page", pageSlug],
    queryFn: () => getPublicPage(pageSlug),
  });

  if (isLoading) {
    return <div className="p-12 text-center text-muted-foreground">Loading...</div>;
  }
  if (isError || !page) {
    return <div className="p-12 text-center text-muted-foreground">Page not found.</div>;
  }

  return (
    <div className="min-h-screen bg-background">
      <SiteTopBar site={site} />
      <SiteHeader site={site} pages={pages} />
      <PageBanner site={site} title={page.title} />
      <main className="mx-auto max-w-3xl px-6 py-16">
        <p className="whitespace-pre-wrap text-muted-foreground">{page.content}</p>
      </main>
      <SiteFooter site={site} pages={pages} />
    </div>
  );
}
