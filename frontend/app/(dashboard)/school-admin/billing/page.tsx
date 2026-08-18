"use client";

import { useQuery } from "@tanstack/react-query";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { getMySubscription } from "@/lib/api/billing";

const STATUS_LABEL: Record<string, string> = {
  incomplete: "Payment incomplete",
  trialing: "Trialing",
  active: "Active",
  past_due: "Payment past due",
  cancelled: "Cancelled",
};

export default function SchoolAdminBillingPage() {
  const { data: subscription, isLoading } = useQuery({
    queryKey: ["my-subscription"],
    queryFn: getMySubscription,
  });

  return (
    <div className="flex flex-col gap-6">
      <h1 className="text-2xl font-semibold">Billing</h1>

      <Card>
        <CardHeader>
          <CardTitle>Your plan</CardTitle>
        </CardHeader>
        <CardContent>
          {isLoading && <p className="text-muted-foreground">Loading...</p>}
          {subscription && (
            <div className="grid gap-4 sm:grid-cols-2">
              <div className="flex flex-col gap-1">
                <span className="text-sm text-muted-foreground">Plan</span>
                <span className="text-lg font-medium">{subscription.plan.name}</span>
              </div>
              <div className="flex flex-col gap-1">
                <span className="text-sm text-muted-foreground">Status</span>
                <span className="text-lg font-medium">
                  {STATUS_LABEL[subscription.status] ?? subscription.status}
                </span>
              </div>
              <div className="flex flex-col gap-1">
                <span className="text-sm text-muted-foreground">Price</span>
                <span>
                  ${subscription.plan.price}/{subscription.plan.billing_interval === "monthly" ? "mo" : "yr"}
                </span>
              </div>
              <div className="flex flex-col gap-1">
                <span className="text-sm text-muted-foreground">Student limit</span>
                <span>{subscription.plan.student_limit ?? "Unlimited"}</span>
              </div>
              <div className="flex flex-col gap-1 sm:col-span-2">
                <span className="text-sm text-muted-foreground">Current period ends</span>
                <span>
                  {subscription.current_period_end
                    ? new Date(subscription.current_period_end).toLocaleDateString()
                    : "—"}
                </span>
              </div>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
