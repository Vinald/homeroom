"use client";

import Link from "next/link";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { BarChartCard } from "@/components/charts/bar-chart-card";
import { DonutChartCard } from "@/components/charts/donut-chart-card";
import { activateSchool, listSchools, suspendSchool } from "@/lib/api/schools";

export default function PlatformAdminDashboardPage() {
  const queryClient = useQueryClient();
  const { data: schools, isLoading } = useQuery({ queryKey: ["schools"], queryFn: listSchools });

  const suspendMutation = useMutation({
    mutationFn: suspendSchool,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["schools"] }),
  });
  const activateMutation = useMutation({
    mutationFn: activateSchool,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["schools"] }),
  });

  const activeCount = schools?.filter((s) => s.is_active).length ?? 0;
  const totalStudents = schools?.reduce((sum, s) => sum + s.student_count, 0) ?? 0;

  const studentsBySchool = schools?.map((s) => ({ label: s.name, value: s.student_count })) ?? [];

  const planCounts = new Map<string, number>();
  for (const school of schools ?? []) {
    const plan = school.plan_name ?? "No plan";
    planCounts.set(plan, (planCounts.get(plan) ?? 0) + 1);
  }
  const schoolsByPlan = Array.from(planCounts, ([label, value]) => ({ label, value }));

  return (
    <div className="flex flex-col gap-6">
      <h1 className="text-2xl font-semibold">Platform admin</h1>

      <div className="grid gap-4 sm:grid-cols-3">
        <Card>
          <CardHeader>
            <CardTitle className="text-sm text-muted-foreground">Schools</CardTitle>
          </CardHeader>
          <CardContent className="text-2xl font-semibold">{schools?.length ?? "-"}</CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle className="text-sm text-muted-foreground">Active</CardTitle>
          </CardHeader>
          <CardContent className="text-2xl font-semibold">{activeCount}</CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle className="text-sm text-muted-foreground">Total students</CardTitle>
          </CardHeader>
          <CardContent className="text-2xl font-semibold">{totalStudents}</CardContent>
        </Card>
      </div>

      {schools && schools.length > 0 && (
        <div className="grid grid-cols-1 gap-4 lg:grid-cols-3">
          <div className="lg:col-span-2">
            <BarChartCard title="Students per school" valueLabel="Students" data={studentsBySchool} />
          </div>
          <DonutChartCard title="Schools by plan" data={schoolsByPlan} />
        </div>
      )}

      <Card>
        <CardHeader>
          <CardTitle>Schools</CardTitle>
        </CardHeader>
        <CardContent>
          {isLoading ? (
            <p className="text-muted-foreground">Loading...</p>
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Name</TableHead>
                  <TableHead>Subdomain</TableHead>
                  <TableHead>Plan</TableHead>
                  <TableHead>Subscription</TableHead>
                  <TableHead>Students</TableHead>
                  <TableHead>Status</TableHead>
                  <TableHead></TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {schools?.map((school) => (
                  <TableRow key={school.id}>
                    <TableCell>
                      <Link href={`/platform-admin/schools/${school.id}`} className="underline">
                        {school.name}
                      </Link>
                    </TableCell>
                    <TableCell>{school.subdomain}</TableCell>
                    <TableCell>{school.plan_name ?? "—"}</TableCell>
                    <TableCell>{school.subscription_status ?? "—"}</TableCell>
                    <TableCell>{school.student_count}</TableCell>
                    <TableCell>{school.is_active ? "Active" : "Suspended"}</TableCell>
                    <TableCell>
                      {school.is_active ? (
                        <Button
                          size="sm"
                          variant="outline"
                          disabled={suspendMutation.isPending}
                          onClick={() => suspendMutation.mutate(school.id)}
                        >
                          Suspend
                        </Button>
                      ) : (
                        <Button
                          size="sm"
                          variant="outline"
                          disabled={activateMutation.isPending}
                          onClick={() => activateMutation.mutate(school.id)}
                        >
                          Activate
                        </Button>
                      )}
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
