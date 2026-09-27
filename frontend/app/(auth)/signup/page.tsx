"use client";

import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useMutation, useQuery } from "@tanstack/react-query";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { PasswordInput } from "@/components/ui/password-input";
import { Label } from "@/components/ui/label";
import { ThemeToggle } from "@/components/theme-toggle";
import { errorMessage } from "@/lib/api-client";
import { getPlans, signup, type SignupPayload } from "@/lib/api/billing";
import { cn } from "@/lib/utils";

const EMPTY_FORM = {
  school_name: "",
  subdomain: "",
  admin_first_name: "",
  admin_last_name: "",
  admin_email: "",
  admin_password: "",
};

export default function SignupPage() {
  const router = useRouter();
  const { data: plans, isLoading: plansLoading } = useQuery({ queryKey: ["plans"], queryFn: getPlans });
  const [selectedPlan, setSelectedPlan] = useState<string | null>(null);
  const [form, setForm] = useState(EMPTY_FORM);
  const [error, setError] = useState<string | null>(null);

  const signupMutation = useMutation({
    mutationFn: (payload: SignupPayload) => signup(payload),
    onSuccess: (result) => {
      if (result.checkout_url) {
        window.location.href = result.checkout_url;
      } else {
        router.push("/signup/success");
      }
    },
    onError: (err) => setError(errorMessage(err)),
  });

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!selectedPlan) {
      setError("Pick a plan to continue.");
      return;
    }
    setError(null);
    signupMutation.mutate({ ...form, plan: selectedPlan });
  }

  return (
    <main className="relative mx-auto flex max-w-3xl flex-1 flex-col gap-6 p-6">
      <div className="absolute right-6 top-6">
        <ThemeToggle />
      </div>
      <div className="text-center">
        <h1 className="text-2xl font-semibold">Set up your school on Homeroom</h1>
        <p className="text-sm text-muted-foreground">
          Already have an account? <Link href="/login" className="underline">Sign in</Link>
        </p>
      </div>

      <div className="grid gap-4 sm:grid-cols-3">
        {plansLoading && <p className="col-span-full text-center text-muted-foreground">Loading plans...</p>}
        {plans?.map((plan) => (
          <Card
            key={plan.slug}
            className={cn(
              "cursor-pointer transition-colors",
              selectedPlan === plan.slug ? "border-primary ring-1 ring-primary" : ""
            )}
            onClick={() => setSelectedPlan(plan.slug)}
          >
            <CardHeader>
              <CardTitle>{plan.name}</CardTitle>
              <p className="text-2xl font-semibold">
                ${plan.price}
                <span className="text-sm font-normal text-muted-foreground">/{plan.billing_interval === "monthly" ? "mo" : "yr"}</span>
              </p>
            </CardHeader>
            <CardContent>
              <ul className="flex flex-col gap-1 text-sm text-muted-foreground">
                {plan.features.map((f) => (
                  <li key={f}>• {f}</li>
                ))}
              </ul>
            </CardContent>
          </Card>
        ))}
      </div>

      <Card>
        <CardHeader>
          <CardTitle>School & admin details</CardTitle>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSubmit} className="grid gap-4 sm:grid-cols-2">
            <div className="flex flex-col gap-2">
              <Label htmlFor="school_name">School name</Label>
              <Input
                id="school_name"
                required
                value={form.school_name}
                onChange={(e) => setForm({ ...form, school_name: e.target.value })}
              />
            </div>
            <div className="flex flex-col gap-2">
              <Label htmlFor="subdomain">Subdomain</Label>
              <Input
                id="subdomain"
                required
                placeholder="yourschool"
                value={form.subdomain}
                onChange={(e) => setForm({ ...form, subdomain: e.target.value.toLowerCase() })}
              />
            </div>
            <div className="flex flex-col gap-2">
              <Label htmlFor="admin_first_name">Your first name</Label>
              <Input
                id="admin_first_name"
                required
                value={form.admin_first_name}
                onChange={(e) => setForm({ ...form, admin_first_name: e.target.value })}
              />
            </div>
            <div className="flex flex-col gap-2">
              <Label htmlFor="admin_last_name">Your last name</Label>
              <Input
                id="admin_last_name"
                value={form.admin_last_name}
                onChange={(e) => setForm({ ...form, admin_last_name: e.target.value })}
              />
            </div>
            <div className="flex flex-col gap-2">
              <Label htmlFor="admin_email">Your email</Label>
              <Input
                id="admin_email"
                type="email"
                required
                value={form.admin_email}
                onChange={(e) => setForm({ ...form, admin_email: e.target.value })}
              />
            </div>
            <div className="flex flex-col gap-2">
              <Label htmlFor="admin_password">Password</Label>
              <PasswordInput
                id="admin_password"
                required
                value={form.admin_password}
                onChange={(e) => setForm({ ...form, admin_password: e.target.value })}
              />
            </div>
            {error && <p className="col-span-full text-sm text-destructive">{error}</p>}
            <div className="col-span-full">
              <Button type="submit" disabled={signupMutation.isPending} className="w-full">
                {signupMutation.isPending ? "Setting up your school..." : "Create school"}
              </Button>
            </div>
          </form>
        </CardContent>
      </Card>
    </main>
  );
}
