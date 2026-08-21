"use client";

import { use } from "react";
import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import { HeroSlider } from "@/components/hero-slider";
import {
  getPublicAnnouncements,
  getPublicHeroSlides,
  getPublicPages,
  getPublicSite,
  getPublicStaff,
} from "@/lib/api/website";

export default function SchoolSiteHomePage({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = use(params);
  const { data: site, isLoading, isError } = useQuery({
    queryKey: ["public-site", slug],
    queryFn: () => getPublicSite(slug),
  });
  const { data: pages } = useQuery({
    queryKey: ["public-pages", slug],
    queryFn: () => getPublicPages(slug),
    enabled: !!site,
  });
  const { data: announcements } = useQuery({
    queryKey: ["public-announcements", slug],
    queryFn: () => getPublicAnnouncements(slug),
    enabled: !!site,
  });
  const { data: heroSlides } = useQuery({
    queryKey: ["public-hero-slides", slug],
    queryFn: () => getPublicHeroSlides(slug),
    enabled: !!site,
  });
  const { data: staff } = useQuery({
    queryKey: ["public-staff", slug],
    queryFn: () => getPublicStaff(slug),
    enabled: !!site,
  });

  if (isLoading) {
    return <div className="p-12 text-center text-muted-foreground">Loading...</div>;
  }
  if (isError || !site) {
    return <div className="p-12 text-center text-muted-foreground">School not found.</div>;
  }

  return (
    <div className="min-h-screen bg-background">
      <header className="border-b">
        <div className="mx-auto flex max-w-5xl items-center justify-between px-6 py-4">
          <div className="flex items-center gap-3">
            {site.logo && (
              // eslint-disable-next-line @next/next/no-img-element
              <img src={site.logo} alt={site.name} className="h-10 w-10 rounded object-cover" />
            )}
            <span className="text-lg font-semibold">{site.name}</span>
          </div>
          <nav className="flex gap-6 text-sm">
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
      </header>

      {heroSlides && heroSlides.length > 0 ? (
        <HeroSlider slides={heroSlides} />
      ) : (
        <section className="border-b bg-muted/30">
          <div className="mx-auto max-w-5xl px-6 py-24 text-center">
            <h1 className="text-4xl font-bold tracking-tight">{site.name}</h1>
            {site.tagline && <p className="mt-4 text-lg text-muted-foreground">{site.tagline}</p>}
          </div>
        </section>
      )}

      {announcements && announcements.length > 0 && (
        <section className="mx-auto max-w-5xl px-6 py-16">
          <h2 className="text-2xl font-semibold">Announcements</h2>
          <div className="mt-6 flex flex-col gap-6">
            {announcements.slice(0, 5).map((a) => (
              <div key={a.id} className="border-b pb-6 last:border-none">
                <h3 className="font-medium">{a.title}</h3>
                {a.published_at && (
                  <p className="text-xs text-muted-foreground">
                    {new Date(a.published_at).toLocaleDateString()}
                  </p>
                )}
                {a.body && <p className="mt-2 text-sm text-muted-foreground">{a.body}</p>}
              </div>
            ))}
          </div>
        </section>
      )}

      {staff && staff.length > 0 && (
        <section className="mx-auto max-w-5xl px-6 py-16">
          <h2 className="text-2xl font-semibold">Our staff</h2>
          <div className="mt-6 grid grid-cols-2 gap-6 sm:grid-cols-3 md:grid-cols-4">
            {staff.map((member) => (
              <div key={member.id} className="flex flex-col items-center text-center">
                {member.photo ? (
                  // eslint-disable-next-line @next/next/no-img-element
                  <img
                    src={member.photo}
                    alt={member.name}
                    className="h-24 w-24 rounded-full object-cover"
                  />
                ) : (
                  <div className="flex h-24 w-24 items-center justify-center rounded-full bg-muted text-lg font-semibold">
                    {member.name
                      .split(" ")
                      .map((n) => n[0])
                      .join("")
                      .slice(0, 2)
                      .toUpperCase()}
                  </div>
                )}
                <p className="mt-3 font-medium">{member.name}</p>
                {member.title && <p className="text-sm text-muted-foreground">{member.title}</p>}
              </div>
            ))}
          </div>
        </section>
      )}

      <footer className="border-t">
        <div className="mx-auto max-w-5xl px-6 py-10 text-sm text-muted-foreground">
          {site.address && <p>{site.address}</p>}
          <div className="mt-2 flex gap-4">
            {site.contact_email && <a href={`mailto:${site.contact_email}`}>{site.contact_email}</a>}
            {site.contact_phone && <span>{site.contact_phone}</span>}
          </div>
          {(site.social_links.facebook || site.social_links.instagram) && (
            <div className="mt-2 flex gap-4">
              {site.social_links.facebook && (
                <a href={site.social_links.facebook} target="_blank" rel="noreferrer">
                  Facebook
                </a>
              )}
              {site.social_links.instagram && (
                <a href={site.social_links.instagram} target="_blank" rel="noreferrer">
                  Instagram
                </a>
              )}
            </div>
          )}
        </div>
      </footer>
    </div>
  );
}
