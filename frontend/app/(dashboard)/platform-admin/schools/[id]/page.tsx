"use client";

import { use, useState } from "react";
import Link from "next/link";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { errorMessage } from "@/lib/api-client";
import { getPlans, getSchoolSubscription, updateSchoolSubscription, type SubscriptionStatus } from "@/lib/api/billing";
import { getSchool } from "@/lib/api/schools";

const STATUS_OPTIONS: SubscriptionStatus[] = ["incomplete", "trialing", "active", "past_due", "cancelled"];

export default function SchoolDetailPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  const schoolId = Number(id);
  const queryClient = useQueryClient();

  const { data: school } = useQuery({ queryKey: ["school", schoolId], queryFn: () => getSchool(schoolId) });
  const { data: subscription } = useQuery({
    queryKey: ["school-subscription", schoolId],
    queryFn: () => getSchoolSubscription(schoolId),
  });
  const { data: plans } = useQuery({ queryKey: ["plans"], queryFn: getPlans });

  const [error, setError] = useState<string | null>(null);
  const updateMutation = useMutation({
    mutationFn: (data: { plan?: number; status?: SubscriptionStatus }) => updateSchoolSubscription(schoolId, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["school-subscription", schoolId] });
      setError(null);
    },
    onError: (err) => setError(errorMessage(err)),
  });

  return (
    <div className="flex flex-col gap-6">
      <div>
        <Link href="/platform-admin" className="text-sm underline">
          ← All schools
        </Link>
        <h1 className="text-2xl font-semibold">{school?.name ?? "..."}</h1>
        <p className="text-sm text-muted-foreground">
          {school?.subdomain} · {school?.student_count} students · {school?.is_active ? "Active" : "Suspended"}
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Subscription</CardTitle>
        </CardHeader>
        <CardContent className="flex flex-col gap-4">
          {subscription && (
            <div className="grid gap-4 sm:grid-cols-2">
              <div className="flex flex-col gap-2">
                <span className="text-sm text-muted-foreground">Plan</span>
                <Select
                  value={String(subscription.plan.id)}
                  onValueChange={(v) => updateMutation.mutate({ plan: Number(v) })}
                >
                  <SelectTrigger className="w-56">
                    <SelectValue placeholder="Select plan">
                      {(v: string | null) => plans?.find((p) => String(p.id) === v)?.name ?? subscription.plan.name}
                    </SelectValue>
                  </SelectTrigger>
                  <SelectContent>
                    {plans?.map((p) => (
                      <SelectItem key={p.id} value={String(p.id)}>
                        {p.name} (${p.price}/{p.billing_interval === "monthly" ? "mo" : "yr"})
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
              <div className="flex flex-col gap-2">
                <span className="text-sm text-muted-foreground">Status</span>
                <Select
                  value={subscription.status}
                  onValueChange={(v) => updateMutation.mutate({ status: v as SubscriptionStatus })}
                >
                  <SelectTrigger className="w-56">
                    <SelectValue placeholder="Select status" />
                  </SelectTrigger>
                  <SelectContent>
                    {STATUS_OPTIONS.map((s) => (
                      <SelectItem key={s} value={s}>
                        {s.replace("_", " ")}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
              <div className="flex flex-col gap-1">
                <span className="text-sm text-muted-foreground">Student limit</span>
                <span>{subscription.plan.student_limit ?? "Unlimited"}</span>
              </div>
              <div className="flex flex-col gap-1">
                <span className="text-sm text-muted-foreground">Current period end</span>
                <span>
                  {subscription.current_period_end
                    ? new Date(subscription.current_period_end).toLocaleDateString()
                    : "—"}
                </span>
              </div>
            </div>
          )}
          {error && <p className="text-sm text-destructive">{error}</p>}
        </CardContent>
      </Card>
    </div>
  );
}
