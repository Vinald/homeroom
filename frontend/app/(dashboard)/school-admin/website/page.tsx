"use client";

import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { useCurrentUser } from "@/lib/hooks";
import { errorMessage } from "@/lib/api-client";
import {
  createAnnouncement,
  createPage,
  getSiteSettings,
  listAdminAnnouncements,
  listAdminPages,
  updateAnnouncement,
  updatePage,
  updateSiteSettings,
} from "@/lib/api/website";

function todayIsoDateTime() {
  return new Date().toISOString();
}

export default function WebsitePage() {
  const queryClient = useQueryClient();
  const { data: user } = useCurrentUser();
  const { data: settings } = useQuery({ queryKey: ["site-settings"], queryFn: getSiteSettings });
  const { data: pages } = useQuery({ queryKey: ["admin-pages"], queryFn: listAdminPages });
  const { data: announcements } = useQuery({
    queryKey: ["admin-announcements"],
    queryFn: listAdminAnnouncements,
  });

  const [settingsSaved, setSettingsSaved] = useState(false);

  const settingsMutation = useMutation({
    mutationFn: updateSiteSettings,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["site-settings"] });
      setSettingsSaved(true);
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
          <CardTitle>Site settings</CardTitle>
        </CardHeader>
        <CardContent>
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
                  <TableCell>{page.is_published ? "Yes" : "No"}</TableCell>
                  <TableCell>
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={() =>
                        togglePageMutation.mutate({ id: page.id, is_published: !page.is_published })
                      }
                    >
                      {page.is_published ? "Unpublish" : "Publish"}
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
                  <TableCell>{a.is_published ? "Yes" : "No"}</TableCell>
                  <TableCell>
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={() =>
                        toggleAnnouncementMutation.mutate({ id: a.id, is_published: !a.is_published })
                      }
                    >
                      {a.is_published ? "Unpublish" : "Publish"}
                    </Button>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>
    </div>
  );
}
