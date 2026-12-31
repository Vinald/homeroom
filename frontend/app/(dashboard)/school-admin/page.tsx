"use client";

import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { LineChartCard } from "@/components/charts/line-chart-card";
import { DonutChartCard } from "@/components/charts/donut-chart-card";
import { listClasses, listEnrollments } from "@/lib/api/academics";
import { getDashboardSummary } from "@/lib/api/dashboard";
import { listStudents } from "@/lib/api/students";
import { listTeachers } from "@/lib/api/teachers";

function StatCard({
  label,
  value,
  href,
  sublabel,
}: {
  label: string;
  value: number | string | undefined;
  href: string;
  sublabel?: string;
}) {
  return (
    <Link href={href}>
      <Card className="border-l-4 border-l-primary transition-colors hover:bg-muted">
        <CardHeader>
          <CardTitle className="text-sm font-normal text-muted-foreground">{label}</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-3xl font-semibold">{value ?? "-"}</p>
          {sublabel && <p className="text-sm text-muted-foreground">{sublabel}</p>}
        </CardContent>
      </Card>
    </Link>
  );
}

export default function SchoolAdminDashboardPage() {
  const { data: students } = useQuery({ queryKey: ["students"], queryFn: listStudents });
  const { data: teachers } = useQuery({ queryKey: ["teachers"], queryFn: listTeachers });
  const { data: classes } = useQuery({ queryKey: ["classes"], queryFn: listClasses });
  const { data: enrollments } = useQuery({ queryKey: ["enrollments"], queryFn: listEnrollments });
  const { data: summary } = useQuery({ queryKey: ["dashboard-summary"], queryFn: getDashboardSummary });

  return (
    <div className="flex flex-col gap-6">
      <h1 className="text-2xl font-semibold">School admin dashboard</h1>
      <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
        <StatCard label="Students" value={students?.length} href="/school-admin/students" />
        <StatCard label="Teachers" value={teachers?.length} href="/school-admin/teachers" />
        <StatCard label="Classes" value={classes?.length} href="/school-admin/classes" />
        <StatCard label="Enrollments" value={enrollments?.length} href="/school-admin/enrollments" />
      </div>
      <div className="grid grid-cols-2 gap-4 md:grid-cols-3">
        <StatCard
          label="Attendance"
          value={summary?.attendance_percent !== null && summary?.attendance_percent !== undefined ? `${summary.attendance_percent}%` : "-"}
          href="/school-admin/attendance"
        />
        <StatCard
          label="Grade average"
          value={summary?.grade_average !== null && summary?.grade_average !== undefined ? `${summary.grade_average}%` : "-"}
          href="/school-admin/exams"
        />
        <StatCard
          label="Fee collection"
          value={
            summary?.fee_collection.collection_percent !== null &&
            summary?.fee_collection.collection_percent !== undefined
              ? `${summary.fee_collection.collection_percent}%`
              : "-"
          }
          sublabel={
            summary
              ? `${summary.fee_collection.total_paid} of ${summary.fee_collection.total_due} collected`
              : undefined
          }
          href="/school-admin/fees"
        />
      </div>
      {summary && (
        <div className="grid grid-cols-1 gap-4 lg:grid-cols-3">
          <div className="lg:col-span-2">
            <LineChartCard
              title="Daily attendance % (last 30 days)"
              valueLabel="Attendance"
              yDomain={[0, 100]}
              data={summary.attendance_trend.map((row) => ({
                label: new Date(row.date).toLocaleDateString(undefined, { month: "short", day: "numeric" }),
                value: row.percent,
              }))}
            />
          </div>
          <DonutChartCard
            title="Attendance breakdown"
            data={summary.attendance_breakdown.map((row) => ({
              label: row.status,
              value: row.count,
            }))}
          />
          <DonutChartCard
            title="Fee collection"
            data={[
              { label: "Paid", value: summary.fee_collection.total_paid },
              { label: "Outstanding", value: summary.fee_collection.total_outstanding },
            ]}
          />
        </div>
      )}
    </div>
  );
}
