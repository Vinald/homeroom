import { apiClient } from "../api-client";

export interface SiteSettings {
  id: number;
  school: number;
  tagline: string;
  banner_image: string | null;
  contact_email: string;
  contact_phone: string;
  address: string;
  social_links: Record<string, string>;
}

export interface Page {
  id: number;
  school: number;
  slug: string;
  title: string;
  content: string;
  is_published: boolean;
  order: number;
}

export interface Announcement {
  id: number;
  school: number;
  title: string;
  body: string;
  published_at: string | null;
  is_published: boolean;
}

export interface PublicSite {
  name: string;
  subdomain: string;
  logo: string | null;
  theme_primary_color: string;
  theme_secondary_color: string;
  tagline: string;
  banner_image: string | null;
  contact_email: string;
  contact_phone: string;
  address: string;
  social_links: Record<string, string>;
}

// --- Admin management (authenticated, school-scoped) ---

export const getSiteSettings = () => apiClient.request<SiteSettings>("/website/settings/");

export const updateSiteSettings = (data: Partial<SiteSettings>) =>
  apiClient.request<SiteSettings>("/website/settings/", { method: "PATCH", body: JSON.stringify(data) });

export const listAdminPages = () => apiClient.request<Page[]>("/website/pages/");

export const createPage = (data: {
  slug: string;
  title: string;
  content: string;
  is_published?: boolean;
  order?: number;
}) => apiClient.request<Page>("/website/pages/", { method: "POST", body: JSON.stringify(data) });

export const updatePage = (id: number, data: Partial<Page>) =>
  apiClient.request<Page>(`/website/pages/${id}/`, { method: "PATCH", body: JSON.stringify(data) });

export const listAdminAnnouncements = () =>
  apiClient.request<Announcement[]>("/website/announcements/");

export const createAnnouncement = (data: {
  title: string;
  body: string;
  published_at?: string | null;
  is_published?: boolean;
}) =>
  apiClient.request<Announcement>("/website/announcements/", {
    method: "POST",
    body: JSON.stringify(data),
  });

export const updateAnnouncement = (id: number, data: Partial<Announcement>) =>
  apiClient.request<Announcement>(`/website/announcements/${id}/`, {
    method: "PATCH",
    body: JSON.stringify(data),
  });

// --- Public (unauthenticated, resolved by school slug) ---

export const getPublicSite = (slug: string) =>
  apiClient.request<PublicSite>(`/public/${slug}/site/`, { auth: false });

export const getPublicPages = (slug: string) =>
  apiClient.request<Page[]>(`/public/${slug}/pages/`, { auth: false });

export const getPublicPage = (slug: string, pageSlug: string) =>
  apiClient.request<Page>(`/public/${slug}/pages/${pageSlug}/`, { auth: false });

export const getPublicAnnouncements = (slug: string) =>
  apiClient.request<Announcement[]>(`/public/${slug}/announcements/`, { auth: false });
