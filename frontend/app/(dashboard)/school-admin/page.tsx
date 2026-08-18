"use client";

import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { listClasses, listEnrollments } from "@/lib/api/academics";
import { listStudents } from "@/lib/api/students";
import { listTeachers } from "@/lib/api/teachers";

function StatCard({ label, value, href }: { label: string; value: number | undefined; href: string }) {
  return (
    <Link href={href}>
      <Card className="transition-colors hover:bg-muted">
        <CardHeader>
          <CardTitle className="text-sm font-normal text-muted-foreground">{label}</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-3xl font-semibold">{value ?? "—"}</p>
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

  return (
    <div className="flex flex-col gap-6">
      <h1 className="text-2xl font-semibold">School admin dashboard</h1>
      <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
        <StatCard label="Students" value={students?.length} href="/school-admin/students" />
        <StatCard label="Teachers" value={teachers?.length} href="/school-admin/teachers" />
        <StatCard label="Classes" value={classes?.length} href="/school-admin/classes" />
        <StatCard label="Enrollments" value={enrollments?.length} href="/school-admin/enrollments" />
      </div>
    </div>
  );
}
