"use client";

import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { StatusBadge } from "@/components/status-badge";
import { useCurrentUser } from "@/lib/hooks";
import { errorMessage } from "@/lib/api-client";
import { getMySchool, updateMySchool } from "@/lib/api/schools";
import {
  createAnnouncement,
  createHeroSlide,
  createMediaItem,
  createPage,
  createStaffMember,
  deleteAnnouncement,
  deleteContactMessage,
  deleteHeroSlide,
  deleteMediaItem,
  deletePage,
  deleteStaffMember,
  getSiteSettings,
  listAdminAnnouncements,
  listAdminHeroSlides,
  listAdminMedia,
  listAdminPages,
  listAdminStaff,
  listContactMessages,
  updateAnnouncement,
  updateHeroSlide,
  updateMediaItem,
  updatePage,
  updateSiteBannerImage,
  updateSiteSettings,
  updateStaffMember,
} from "@/lib/api/website";

function todayIsoDateTime() {
  return new Date().toISOString();
}

export default function WebsitePage() {
  const queryClient = useQueryClient();
  const { data: user } = useCurrentUser();
  const { data: settings } = useQuery({ queryKey: ["site-settings"], queryFn: getSiteSettings });
  const { data: mySchool } = useQuery({ queryKey: ["my-school"], queryFn: getMySchool });
  const { data: pages } = useQuery({ queryKey: ["admin-pages"], queryFn: listAdminPages });
  const { data: announcements } = useQuery({
    queryKey: ["admin-announcements"],
    queryFn: listAdminAnnouncements,
  });
  const { data: heroSlides } = useQuery({ queryKey: ["admin-hero-slides"], queryFn: listAdminHeroSlides });
  const { data: staff } = useQuery({ queryKey: ["admin-staff"], queryFn: listAdminStaff });
  const { data: media } = useQuery({ queryKey: ["admin-media"], queryFn: listAdminMedia });
  const { data: contactMessages } = useQuery({
    queryKey: ["admin-contact-messages"],
    queryFn: listContactMessages,
  });
  const deleteMessageMutation = useMutation({
    mutationFn: deleteContactMessage,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["admin-contact-messages"] }),
  });

  const [settingsSaved, setSettingsSaved] = useState(false);

  const settingsMutation = useMutation({
    mutationFn: updateSiteSettings,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["site-settings"] });
      setSettingsSaved(true);
    },
  });

  const bannerMutation = useMutation({
    mutationFn: updateSiteBannerImage,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["site-settings"] }),
  });

  const [brandingLogo, setBrandingLogo] = useState<File | null>(null);
  const brandingMutation = useMutation({
    mutationFn: updateMySchool,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["my-school"] });
      setBrandingLogo(null);
    },
  });

  const [pageForm, setPageForm] = useState({ slug: "", title: "", content: "", order: "0" });
  const [pageError, setPageError] = useState<string | null>(null);
  const createPageMutation = useMutation({
    mutationFn: createPage,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["admin-pages"] });
      setPageForm({ slug: "", title: "", content: "", order: "0" });
      setPageError(null);
    },
    onError: (err) => setPageError(errorMessage(err)),
  });
  const togglePageMutation = useMutation({
    mutationFn: ({ id, is_published }: { id: number; is_published: boolean }) =>
      updatePage(id, { is_published }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["admin-pages"] }),
  });
  const deletePageMutation = useMutation({
    mutationFn: deletePage,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["admin-pages"] }),
  });

  const [announcementForm, setAnnouncementForm] = useState({ title: "", body: "" });
  const [announcementError, setAnnouncementError] = useState<string | null>(null);
  const createAnnouncementMutation = useMutation({
    mutationFn: createAnnouncement,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["admin-announcements"] });
      setAnnouncementForm({ title: "", body: "" });
      setAnnouncementError(null);
    },
    onError: (err) => setAnnouncementError(errorMessage(err)),
  });
  const toggleAnnouncementMutation = useMutation({
    mutationFn: ({ id, is_published }: { id: number; is_published: boolean }) =>
      updateAnnouncement(id, { is_published, published_at: todayIsoDateTime() }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["admin-announcements"] }),
  });
  const deleteAnnouncementMutation = useMutation({
    mutationFn: deleteAnnouncement,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["admin-announcements"] }),
  });

  const [heroForm, setHeroForm] = useState<{
    image: File | null;
    title: string;
    description: string;
    order: string;
  }>({ image: null, title: "", description: "", order: "0" });
  const [heroError, setHeroError] = useState<string | null>(null);
  const createHeroMutation = useMutation({
    mutationFn: createHeroSlide,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["admin-hero-slides"] });
      setHeroForm({ image: null, title: "", description: "", order: "0" });
      setHeroError(null);
    },
    onError: (err) => setHeroError(errorMessage(err)),
  });
  const toggleHeroMutation = useMutation({
    mutationFn: ({ id, is_published }: { id: number; is_published: boolean }) =>
      updateHeroSlide(id, { is_published }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["admin-hero-slides"] }),
  });
  const deleteHeroMutation = useMutation({
    mutationFn: deleteHeroSlide,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["admin-hero-slides"] }),
  });

  const [staffForm, setStaffForm] = useState<{
    name: string;
    title: string;
    photo: File | null;
    order: string;
  }>({ name: "", title: "", photo: null, order: "0" });
  const [staffError, setStaffError] = useState<string | null>(null);
  const createStaffMutation = useMutation({
    mutationFn: createStaffMember,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["admin-staff"] });
      setStaffForm({ name: "", title: "", photo: null, order: "0" });
      setStaffError(null);
    },
    onError: (err) => setStaffError(errorMessage(err)),
  });
  const toggleStaffMutation = useMutation({
    mutationFn: ({ id, is_published }: { id: number; is_published: boolean }) =>
      updateStaffMember(id, { is_published }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["admin-staff"] }),
  });
  const deleteStaffMutation = useMutation({
    mutationFn: deleteStaffMember,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["admin-staff"] }),
  });

  const [mediaForm, setMediaForm] = useState<{ image: File | null; caption: string; gallery_category: string }>({
    image: null,
    caption: "",
    gallery_category: "",
  });
  const [mediaError, setMediaError] = useState<string | null>(null);
  const createMediaMutation = useMutation({
    mutationFn: createMediaItem,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["admin-media"] });
      setMediaForm({ image: null, caption: "", gallery_category: "" });
      setMediaError(null);
    },
    onError: (err) => setMediaError(errorMessage(err)),
  });
  const toggleMediaMutation = useMutation({
    mutationFn: ({ id, is_published }: { id: number; is_published: boolean }) =>
      updateMediaItem(id, { is_published }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["admin-media"] }),
  });
  const deleteMediaMutation = useMutation({
    mutationFn: deleteMediaItem,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["admin-media"] }),
  });

  const previewUrl = user?.school_subdomain ? `/site/${user.school_subdomain}` : null;

  return (
    <div className="flex flex-col gap-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-semibold">School website</h1>
        {previewUrl && (
          <a href={previewUrl} target="_blank" rel="noreferrer" className="text-sm underline">
            Preview public site
          </a>
        )}
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Branding</CardTitle>
        </CardHeader>
        <CardContent className="flex flex-col gap-4">
          <form
            key={mySchool?.id ?? "loading"}
            className="grid grid-cols-2 gap-4 md:grid-cols-4"
            onSubmit={(e) => {
              e.preventDefault();
              const data = new FormData(e.currentTarget);
              brandingMutation.mutate({
                logo: brandingLogo ?? undefined,
                theme_primary_color: data.get("theme_primary_color") as string,
                theme_secondary_color: data.get("theme_secondary_color") as string,
              });
            }}
          >
            <div className="flex flex-col gap-2">
              <Label htmlFor="logo">Logo</Label>
              {mySchool?.logo && (
                // eslint-disable-next-line @next/next/no-img-element
                <img src={mySchool.logo} alt="Current logo" className="h-10 w-10 rounded object-cover" />
              )}
              <input
                id="logo"
                type="file"
                accept="image/*"
                className="text-sm"
                onChange={(e) => setBrandingLogo(e.target.files?.[0] ?? null)}
              />
            </div>
            <div className="flex flex-col gap-2">
              <Label htmlFor="theme_primary_color">Primary color</Label>
              <input
                id="theme_primary_color"
                name="theme_primary_color"
                type="color"
                defaultValue={mySchool?.theme_primary_color || "#000000"}
                className="h-10 w-16"
              />
            </div>
            <div className="flex flex-col gap-2">
              <Label htmlFor="theme_secondary_color">Secondary color</Label>
              <input
                id="theme_secondary_color"
                name="theme_secondary_color"
                type="color"
                defaultValue={mySchool?.theme_secondary_color || "#000000"}
                className="h-10 w-16"
              />
            </div>
            <div className="col-span-full flex items-center gap-4">
              <Button type="submit" disabled={brandingMutation.isPending}>
                Save branding
              </Button>
              {brandingMutation.isSuccess && !brandingMutation.isPending && (
                <p className="text-sm text-muted-foreground">Saved.</p>
              )}
            </div>
          </form>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Site settings</CardTitle>
        </CardHeader>
        <CardContent className="flex flex-col gap-4">
          <form
            key={settings?.id ?? "loading"}
            className="grid grid-cols-2 gap-4 md:grid-cols-3"
            onSubmit={(e) => {
              e.preventDefault();
              const data = new FormData(e.currentTarget);
              settingsMutation.mutate({
                tagline: data.get("tagline") as string,
                contact_email: data.get("contact_email") as string,
                contact_phone: data.get("contact_phone") as string,
                address: data.get("address") as string,
                social_links: {
                  facebook: data.get("facebook") as string,
                  instagram: data.get("instagram") as string,
                },
              });
            }}
          >
            <div className="flex flex-col gap-2">
              <Label htmlFor="tagline">Tagline</Label>
              <Input id="tagline" name="tagline" defaultValue={settings?.tagline} />
            </div>
            <div className="flex flex-col gap-2">
              <Label htmlFor="contact_email">Contact email</Label>
              <Input
                id="contact_email"
                name="contact_email"
                type="email"
                defaultValue={settings?.contact_email}
              />
            </div>
            <div className="flex flex-col gap-2">
              <Label htmlFor="contact_phone">Contact phone</Label>
              <Input id="contact_phone" name="contact_phone" defaultValue={settings?.contact_phone} />
            </div>
            <div className="flex flex-col gap-2">
              <Label htmlFor="address">Address</Label>
              <Input id="address" name="address" defaultValue={settings?.address} />
            </div>
            <div className="flex flex-col gap-2">
              <Label htmlFor="facebook">Facebook URL</Label>
              <Input id="facebook" name="facebook" defaultValue={settings?.social_links.facebook} />
            </div>
            <div className="flex flex-col gap-2">
              <Label htmlFor="instagram">Instagram URL</Label>
              <Input id="instagram" name="instagram" defaultValue={settings?.social_links.instagram} />
            </div>
            <div className="col-span-full flex items-center gap-4">
              <Button type="submit" disabled={settingsMutation.isPending}>
                Save settings
              </Button>
              {settingsSaved && !settingsMutation.isPending && (
                <p className="text-sm text-muted-foreground">Saved.</p>
              )}
            </div>
          </form>

          <div className="flex flex-col gap-2 border-t pt-4">
            <Label htmlFor="banner_image">Banner image</Label>
            <p className="text-sm text-muted-foreground">
              A single fallback banner shown on your homepage only when no hero slides are
              published. Want multiple rotating photos instead? Use the Hero slides section below.
            </p>
            {settings?.banner_image && (
              // eslint-disable-next-line @next/next/no-img-element
              <img src={settings.banner_image} alt="Current banner" className="h-24 w-full max-w-md rounded object-cover" />
            )}
            <input
              id="banner_image"
              type="file"
              accept="image/*"
              className="text-sm"
              onChange={(e) => {
                const file = e.target.files?.[0];
                if (file) bannerMutation.mutate(file);
              }}
            />
            {bannerMutation.isPending && <p className="text-sm text-muted-foreground">Uploading...</p>}
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Pages</CardTitle>
        </CardHeader>
        <CardContent className="flex flex-col gap-4">
          <form
            className="grid grid-cols-2 gap-4 md:grid-cols-4"
            onSubmit={(e) => {
              e.preventDefault();
              createPageMutation.mutate({ ...pageForm, order: Number(pageForm.order) });
            }}
          >
            <div className="flex flex-col gap-2">
              <Label htmlFor="page-slug">Slug</Label>
              <Input
                id="page-slug"
                placeholder="about"
                required
                value={pageForm.slug}
                onChange={(e) => setPageForm({ ...pageForm, slug: e.target.value })}
              />
            </div>
            <div className="flex flex-col gap-2">
              <Label htmlFor="page-title">Title</Label>
              <Input
                id="page-title"
                placeholder="About Us"
                required
                value={pageForm.title}
                onChange={(e) => setPageForm({ ...pageForm, title: e.target.value })}
              />
            </div>
            <div className="col-span-2 flex flex-col gap-2">
              <Label htmlFor="page-content">Content</Label>
              <Input
                id="page-content"
                value={pageForm.content}
                onChange={(e) => setPageForm({ ...pageForm, content: e.target.value })}
              />
            </div>
            <div className="col-span-full flex items-center gap-4">
              <Button type="submit" disabled={createPageMutation.isPending}>
                Add page
              </Button>
              {pageError && <p className="text-sm text-destructive">{pageError}</p>}
            </div>
          </form>

          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Title</TableHead>
                <TableHead>Slug</TableHead>
                <TableHead>Published</TableHead>
                <TableHead></TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {pages?.map((page) => (
                <TableRow key={page.id}>
                  <TableCell>{page.title}</TableCell>
                  <TableCell>{page.slug}</TableCell>
                  <TableCell>
                    <StatusBadge tone={page.is_published ? "success" : "neutral"}>
                      {page.is_published ? "Published" : "Draft"}
                    </StatusBadge>
                  </TableCell>
                  <TableCell className="flex gap-2">
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={() =>
                        togglePageMutation.mutate({ id: page.id, is_published: !page.is_published })
                      }
                    >
                      {page.is_published ? "Unpublish" : "Publish"}
                    </Button>
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={() => {
                        if (confirm(`Delete "${page.title}"?`)) deletePageMutation.mutate(page.id);
                      }}
                    >
                      Delete
                    </Button>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Announcements</CardTitle>
        </CardHeader>
        <CardContent className="flex flex-col gap-4">
          <form
            className="grid grid-cols-2 gap-4"
            onSubmit={(e) => {
              e.preventDefault();
              createAnnouncementMutation.mutate({
                ...announcementForm,
                is_published: false,
              });
            }}
          >
            <div className="flex flex-col gap-2">
              <Label htmlFor="ann-title">Title</Label>
              <Input
                id="ann-title"
                required
                value={announcementForm.title}
                onChange={(e) => setAnnouncementForm({ ...announcementForm, title: e.target.value })}
              />
            </div>
            <div className="flex flex-col gap-2">
              <Label htmlFor="ann-body">Body</Label>
              <Input
                id="ann-body"
                value={announcementForm.body}
                onChange={(e) => setAnnouncementForm({ ...announcementForm, body: e.target.value })}
              />
            </div>
            <div className="col-span-full flex items-center gap-4">
              <Button type="submit" disabled={createAnnouncementMutation.isPending}>
                Add announcement
              </Button>
              {announcementError && <p className="text-sm text-destructive">{announcementError}</p>}
            </div>
          </form>

          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Title</TableHead>
                <TableHead>Published</TableHead>
                <TableHead></TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {announcements?.map((a) => (
                <TableRow key={a.id}>
                  <TableCell>{a.title}</TableCell>
                  <TableCell>
                    <StatusBadge tone={a.is_published ? "success" : "neutral"}>
                      {a.is_published ? "Published" : "Draft"}
                    </StatusBadge>
                  </TableCell>
                  <TableCell className="flex gap-2">
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={() =>
                        toggleAnnouncementMutation.mutate({ id: a.id, is_published: !a.is_published })
                      }
                    >
                      {a.is_published ? "Unpublish" : "Publish"}
                    </Button>
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={() => {
                        if (confirm(`Delete "${a.title}"?`)) deleteAnnouncementMutation.mutate(a.id);
                      }}
                    >
                      Delete
                    </Button>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Hero slides</CardTitle>
        </CardHeader>
        <CardContent className="flex flex-col gap-4">
          <form
            className="grid grid-cols-2 gap-4 md:grid-cols-4"
            onSubmit={(e) => {
              e.preventDefault();
              if (!heroForm.image) {
                setHeroError("Choose an image.");
                return;
              }
              createHeroMutation.mutate({
                image: heroForm.image,
                title: heroForm.title,
                description: heroForm.description,
                order: Number(heroForm.order),
              });
            }}
          >
            <div className="flex flex-col gap-2">
              <Label htmlFor="hero-image">Image</Label>
              <input
                id="hero-image"
                type="file"
                accept="image/*"
                className="text-sm"
                onChange={(e) => setHeroForm({ ...heroForm, image: e.target.files?.[0] ?? null })}
              />
            </div>
            <div className="flex flex-col gap-2">
              <Label htmlFor="hero-title">Title</Label>
              <Input
                id="hero-title"
                value={heroForm.title}
                onChange={(e) => setHeroForm({ ...heroForm, title: e.target.value })}
              />
            </div>
            <div className="flex flex-col gap-2">
              <Label htmlFor="hero-description">Description</Label>
              <Input
                id="hero-description"
                value={heroForm.description}
                onChange={(e) => setHeroForm({ ...heroForm, description: e.target.value })}
              />
            </div>
            <div className="flex flex-col gap-2">
              <Label htmlFor="hero-order">Order</Label>
              <Input
                id="hero-order"
                type="number"
                value={heroForm.order}
                onChange={(e) => setHeroForm({ ...heroForm, order: e.target.value })}
              />
            </div>
            <div className="col-span-full flex items-center gap-4">
              <Button type="submit" disabled={createHeroMutation.isPending}>
                Add hero slide
              </Button>
              {heroError && <p className="text-sm text-destructive">{heroError}</p>}
            </div>
          </form>

          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Title</TableHead>
                <TableHead>Order</TableHead>
                <TableHead>Published</TableHead>
                <TableHead></TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {heroSlides?.map((slide) => (
                <TableRow key={slide.id}>
                  <TableCell>{slide.title || "—"}</TableCell>
                  <TableCell>{slide.order}</TableCell>
                  <TableCell>
                    <StatusBadge tone={slide.is_published ? "success" : "neutral"}>
                      {slide.is_published ? "Published" : "Draft"}
                    </StatusBadge>
                  </TableCell>
                  <TableCell className="flex gap-2">
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={() =>
                        toggleHeroMutation.mutate({ id: slide.id, is_published: !slide.is_published })
                      }
                    >
                      {slide.is_published ? "Unpublish" : "Publish"}
                    </Button>
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={() => {
                        if (confirm("Delete this hero slide?")) deleteHeroMutation.mutate(slide.id);
                      }}
                    >
                      Delete
                    </Button>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Staff</CardTitle>
        </CardHeader>
        <CardContent className="flex flex-col gap-4">
          <form
            className="grid grid-cols-2 gap-4 md:grid-cols-4"
            onSubmit={(e) => {
              e.preventDefault();
              createStaffMutation.mutate({
                name: staffForm.name,
                title: staffForm.title,
                photo: staffForm.photo ?? undefined,
                order: Number(staffForm.order),
              });
            }}
          >
            <div className="flex flex-col gap-2">
              <Label htmlFor="staff-name">Name</Label>
              <Input
                id="staff-name"
                required
                value={staffForm.name}
                onChange={(e) => setStaffForm({ ...staffForm, name: e.target.value })}
              />
            </div>
            <div className="flex flex-col gap-2">
              <Label htmlFor="staff-title">Title</Label>
              <Input
                id="staff-title"
                value={staffForm.title}
                onChange={(e) => setStaffForm({ ...staffForm, title: e.target.value })}
              />
            </div>
            <div className="flex flex-col gap-2">
              <Label htmlFor="staff-photo">Photo</Label>
              <input
                id="staff-photo"
                type="file"
                accept="image/*"
                className="text-sm"
                onChange={(e) => setStaffForm({ ...staffForm, photo: e.target.files?.[0] ?? null })}
              />
            </div>
            <div className="flex flex-col gap-2">
              <Label htmlFor="staff-order">Order</Label>
              <Input
                id="staff-order"
                type="number"
                value={staffForm.order}
                onChange={(e) => setStaffForm({ ...staffForm, order: e.target.value })}
              />
            </div>
            <div className="col-span-full flex items-center gap-4">
              <Button type="submit" disabled={createStaffMutation.isPending}>
                Add staff member
              </Button>
              {staffError && <p className="text-sm text-destructive">{staffError}</p>}
            </div>
          </form>

          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Name</TableHead>
                <TableHead>Title</TableHead>
                <TableHead>Order</TableHead>
                <TableHead>Published</TableHead>
                <TableHead></TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {staff?.map((member) => (
                <TableRow key={member.id}>
                  <TableCell>{member.name}</TableCell>
                  <TableCell>{member.title}</TableCell>
                  <TableCell>{member.order}</TableCell>
                  <TableCell>
                    <StatusBadge tone={member.is_published ? "success" : "neutral"}>
                      {member.is_published ? "Published" : "Draft"}
                    </StatusBadge>
                  </TableCell>
                  <TableCell className="flex gap-2">
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={() =>
                        toggleStaffMutation.mutate({ id: member.id, is_published: !member.is_published })
                      }
                    >
                      {member.is_published ? "Unpublish" : "Publish"}
                    </Button>
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={() => {
                        if (confirm(`Delete "${member.name}"?`)) deleteStaffMutation.mutate(member.id);
                      }}
                    >
                      Delete
                    </Button>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Gallery</CardTitle>
        </CardHeader>
        <CardContent className="flex flex-col gap-4">
          <form
            className="grid grid-cols-2 gap-4 md:grid-cols-4"
            onSubmit={(e) => {
              e.preventDefault();
              if (!mediaForm.image) {
                setMediaError("Choose an image.");
                return;
              }
              createMediaMutation.mutate({
                image: mediaForm.image,
                caption: mediaForm.caption,
                gallery_category: mediaForm.gallery_category,
              });
            }}
          >
            <div className="flex flex-col gap-2">
              <Label htmlFor="media-image">Image</Label>
              <input
                id="media-image"
                type="file"
                accept="image/*"
                className="text-sm"
                onChange={(e) => setMediaForm({ ...mediaForm, image: e.target.files?.[0] ?? null })}
              />
            </div>
            <div className="flex flex-col gap-2">
              <Label htmlFor="media-caption">Caption</Label>
              <Input
                id="media-caption"
                value={mediaForm.caption}
                onChange={(e) => setMediaForm({ ...mediaForm, caption: e.target.value })}
              />
            </div>
            <div className="flex flex-col gap-2">
              <Label htmlFor="media-category">Category</Label>
              <Input
                id="media-category"
                placeholder="events"
                value={mediaForm.gallery_category}
                onChange={(e) => setMediaForm({ ...mediaForm, gallery_category: e.target.value })}
              />
            </div>
            <div className="col-span-full flex items-center gap-4">
              <Button type="submit" disabled={createMediaMutation.isPending}>
                Add gallery image
              </Button>
              {mediaError && <p className="text-sm text-destructive">{mediaError}</p>}
            </div>
          </form>

          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Caption</TableHead>
                <TableHead>Category</TableHead>
                <TableHead>Published</TableHead>
                <TableHead></TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {media?.map((item) => (
                <TableRow key={item.id}>
                  <TableCell>{item.caption || "—"}</TableCell>
                  <TableCell>{item.gallery_category || "—"}</TableCell>
                  <TableCell>
                    <StatusBadge tone={item.is_published ? "success" : "neutral"}>
                      {item.is_published ? "Published" : "Draft"}
                    </StatusBadge>
                  </TableCell>
                  <TableCell className="flex gap-2">
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={() =>
                        toggleMediaMutation.mutate({ id: item.id, is_published: !item.is_published })
                      }
                    >
                      {item.is_published ? "Unpublish" : "Publish"}
                    </Button>
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={() => {
                        if (confirm(`Delete "${item.caption || "this image"}"?`)) deleteMediaMutation.mutate(item.id);
                      }}
                    >
                      Delete
                    </Button>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Messages</CardTitle>
        </CardHeader>
        <CardContent>
          {contactMessages?.length === 0 ? (
            <p className="text-muted-foreground">No messages yet.</p>
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>From</TableHead>
                  <TableHead>Subject</TableHead>
                  <TableHead>Message</TableHead>
                  <TableHead>Received</TableHead>
                  <TableHead></TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {contactMessages?.map((msg) => (
                  <TableRow key={msg.id}>
                    <TableCell>
                      {msg.name} ({msg.email})
                    </TableCell>
                    <TableCell>{msg.subject || "—"}</TableCell>
                    <TableCell>{msg.message}</TableCell>
                    <TableCell>{new Date(msg.submitted_at).toLocaleString()}</TableCell>
                    <TableCell>
                      <Button
                        size="sm"
                        variant="outline"
                        onClick={() => {
                          if (confirm("Delete this message?")) deleteMessageMutation.mutate(msg.id);
                        }}
                      >
                        Delete
                      </Button>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
