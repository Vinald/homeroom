"use client";

import { use, useState } from "react";
import Link from "next/link";
import { useMutation, useQuery } from "@tanstack/react-query";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { errorMessage } from "@/lib/api-client";
import { getPublicSite, submitContactMessage } from "@/lib/api/website";

export default function SchoolSiteContactPage({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = use(params);
  const { data: site } = useQuery({ queryKey: ["public-site", slug], queryFn: () => getPublicSite(slug) });

  const [form, setForm] = useState({ name: "", email: "", subject: "", message: "" });
  const [validationError, setValidationError] = useState<string | null>(null);

  const mutation = useMutation({
    mutationFn: () => submitContactMessage(slug, form),
    onSuccess: () => {
      setValidationError(null);
      setForm({ name: "", email: "", subject: "", message: "" });
    },
    onError: (err) => setValidationError(errorMessage(err)),
  });

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!form.name.trim() || !/\S+@\S+\.\S+/.test(form.email) || !form.message.trim()) {
      setValidationError("Please fill in your name, a valid email, and a message.");
      return;
    }
    mutation.mutate();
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
      <main className="mx-auto max-w-2xl px-6 py-16">
        <h1 className="text-3xl font-bold">Contact us</h1>
        {site?.contact_email && (
          <p className="mt-2 text-muted-foreground">
            Or reach us directly at <a href={`mailto:${site.contact_email}`}>{site.contact_email}</a>
            {site.contact_phone && ` / ${site.contact_phone}`}.
          </p>
        )}

        {mutation.isSuccess ? (
          <p className="mt-8 rounded-md bg-muted p-4">
            Thanks — your message has been sent. We&apos;ll get back to you soon.
          </p>
        ) : (
          <form className="mt-8 flex flex-col gap-4" onSubmit={handleSubmit}>
            <div className="flex flex-col gap-2">
              <Label htmlFor="contact-name">Name</Label>
              <Input
                id="contact-name"
                required
                value={form.name}
                onChange={(e) => setForm({ ...form, name: e.target.value })}
              />
            </div>
            <div className="flex flex-col gap-2">
              <Label htmlFor="contact-email">Email</Label>
              <Input
                id="contact-email"
                type="email"
                required
                value={form.email}
                onChange={(e) => setForm({ ...form, email: e.target.value })}
              />
            </div>
            <div className="flex flex-col gap-2">
              <Label htmlFor="contact-subject">Subject</Label>
              <Input
                id="contact-subject"
                value={form.subject}
                onChange={(e) => setForm({ ...form, subject: e.target.value })}
              />
            </div>
            <div className="flex flex-col gap-2">
              <Label htmlFor="contact-message">Message</Label>
              <textarea
                id="contact-message"
                required
                rows={5}
                className="rounded-md border px-3 py-2 text-sm"
                value={form.message}
                onChange={(e) => setForm({ ...form, message: e.target.value })}
              />
            </div>
            <div className="flex items-center gap-4">
              <Button type="submit" disabled={mutation.isPending}>
                {mutation.isPending ? "Sending..." : "Send message"}
              </Button>
              {validationError && <p className="text-sm text-destructive">{validationError}</p>}
            </div>
          </form>
        )}
      </main>
    </div>
  );
}
