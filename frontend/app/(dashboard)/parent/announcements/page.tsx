"use client";

import { useQuery } from "@tanstack/react-query";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { getPublicAnnouncements } from "@/lib/api/website";
import { useCurrentUser } from "@/lib/hooks";

export default function ParentAnnouncementsPage() {
  const { data: user } = useCurrentUser();
  const slug = user?.school_subdomain ?? null;

  const { data: announcements, isLoading, isError } = useQuery({
    queryKey: ["school-announcements", slug],
    queryFn: () => getPublicAnnouncements(slug as string),
    enabled: !!slug,
  });

  return (
    <div className="flex flex-col gap-6">
      <h1 className="text-2xl font-semibold">School announcements</h1>

      {isLoading ? (
        <p className="text-muted-foreground">Loading...</p>
      ) : isError ? (
        <p className="text-muted-foreground">Couldn&apos;t load announcements.</p>
      ) : !announcements || announcements.length === 0 ? (
        <p className="text-muted-foreground">No announcements yet.</p>
      ) : (
        announcements.map((a) => (
          <Card key={a.id}>
            <CardHeader>
              <CardTitle>{a.title}</CardTitle>
              {a.published_at && (
                <p className="text-sm text-muted-foreground">
                  {new Date(a.published_at).toLocaleDateString()}
                </p>
              )}
            </CardHeader>
            <CardContent>
              <p className="whitespace-pre-wrap">{a.body}</p>
            </CardContent>
          </Card>
        ))
      )}
    </div>
  );
}
