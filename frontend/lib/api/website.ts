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

export interface MediaItem {
  id: number;
  school: number;
  image: string;
  caption: string;
  gallery_category: string;
  is_published: boolean;
}

export interface HeroSlide {
  id: number;
  school: number;
  image: string;
  title: string;
  description: string;
  order: number;
  is_published: boolean;
}

export interface StaffMember {
  id: number;
  school: number;
  name: string;
  title: string;
  photo: string | null;
  order: number;
  is_published: boolean;
}

export interface ContactMessage {
  id: number;
  school: number;
  name: string;
  email: string;
  subject: string;
  message: string;
  submitted_at: string;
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

export const updateSiteBannerImage = (banner_image: File) => {
  const formData = new FormData();
  formData.append("banner_image", banner_image);
  return apiClient.request<SiteSettings>("/website/settings/", { method: "PATCH", body: formData });
};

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

export const deletePage = (id: number) => apiClient.request<void>(`/website/pages/${id}/`, { method: "DELETE" });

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

export const deleteAnnouncement = (id: number) =>
  apiClient.request<void>(`/website/announcements/${id}/`, { method: "DELETE" });

export const listAdminMedia = () => apiClient.request<MediaItem[]>("/website/media/");

export const createMediaItem = (data: { image: File; caption?: string; gallery_category?: string }) => {
  const formData = new FormData();
  formData.append("image", data.image);
  if (data.caption) formData.append("caption", data.caption);
  if (data.gallery_category) formData.append("gallery_category", data.gallery_category);
  return apiClient.request<MediaItem>("/website/media/", { method: "POST", body: formData });
};

export const updateMediaItem = (id: number, data: Partial<MediaItem>) =>
  apiClient.request<MediaItem>(`/website/media/${id}/`, { method: "PATCH", body: JSON.stringify(data) });

export const deleteMediaItem = (id: number) =>
  apiClient.request<void>(`/website/media/${id}/`, { method: "DELETE" });

export const listAdminHeroSlides = () => apiClient.request<HeroSlide[]>("/website/hero-slides/");

export const createHeroSlide = (data: {
  image: File;
  title?: string;
  description?: string;
  order?: number;
}) => {
  const formData = new FormData();
  formData.append("image", data.image);
  if (data.title) formData.append("title", data.title);
  if (data.description) formData.append("description", data.description);
  if (data.order !== undefined) formData.append("order", String(data.order));
  return apiClient.request<HeroSlide>("/website/hero-slides/", { method: "POST", body: formData });
};

export const updateHeroSlide = (id: number, data: Partial<HeroSlide>) =>
  apiClient.request<HeroSlide>(`/website/hero-slides/${id}/`, { method: "PATCH", body: JSON.stringify(data) });

export const deleteHeroSlide = (id: number) =>
  apiClient.request<void>(`/website/hero-slides/${id}/`, { method: "DELETE" });

export const listAdminStaff = () => apiClient.request<StaffMember[]>("/website/staff/");

export const createStaffMember = (data: { name: string; title?: string; photo?: File; order?: number }) => {
  const formData = new FormData();
  formData.append("name", data.name);
  if (data.title) formData.append("title", data.title);
  if (data.photo) formData.append("photo", data.photo);
  if (data.order !== undefined) formData.append("order", String(data.order));
  return apiClient.request<StaffMember>("/website/staff/", { method: "POST", body: formData });
};

export const updateStaffMember = (id: number, data: Partial<StaffMember>) =>
  apiClient.request<StaffMember>(`/website/staff/${id}/`, { method: "PATCH", body: JSON.stringify(data) });

export const deleteStaffMember = (id: number) =>
  apiClient.request<void>(`/website/staff/${id}/`, { method: "DELETE" });

export const listContactMessages = () => apiClient.request<ContactMessage[]>("/website/contact-messages/");

export const deleteContactMessage = (id: number) =>
  apiClient.request<void>(`/website/contact-messages/${id}/`, { method: "DELETE" });

// --- Public (unauthenticated, resolved by school slug) ---

export const getPublicSite = (slug: string) =>
  apiClient.request<PublicSite>(`/public/${slug}/site/`, { auth: false });

export const getPublicPages = (slug: string) =>
  apiClient.request<Page[]>(`/public/${slug}/pages/`, { auth: false });

export const getPublicPage = (slug: string, pageSlug: string) =>
  apiClient.request<Page>(`/public/${slug}/pages/${pageSlug}/`, { auth: false });

export const getPublicAnnouncements = (slug: string) =>
  apiClient.request<Announcement[]>(`/public/${slug}/announcements/`, { auth: false });

export const getPublicMedia = (slug: string) =>
  apiClient.request<MediaItem[]>(`/public/${slug}/media/`, { auth: false });

export const getPublicHeroSlides = (slug: string) =>
  apiClient.request<HeroSlide[]>(`/public/${slug}/hero-slides/`, { auth: false });

export const getPublicStaff = (slug: string) =>
  apiClient.request<StaffMember[]>(`/public/${slug}/staff/`, { auth: false });

export const submitContactMessage = (
  slug: string,
  data: { name: string; email: string; subject?: string; message: string }
) =>
  apiClient.request<void>(`/public/${slug}/contact/`, {
    method: "POST",
    body: JSON.stringify(data),
    auth: false,
  });
