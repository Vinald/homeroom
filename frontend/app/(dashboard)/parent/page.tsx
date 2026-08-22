"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { ChildSelect } from "@/components/child-select";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { BarChartCard } from "@/components/charts/bar-chart-card";
import { getStudentAttendanceHistory } from "@/lib/api/attendance";
import { useMyChildren } from "@/lib/hooks";
import { monthlyAttendancePercent } from "@/lib/chart-helpers";

const STATUS_LABEL: Record<string, string> = {
  present: "Present",
  absent: "Absent",
  late: "Late",
  excused: "Excused",
};

export default function ParentDashboardPage() {
  const { data: myChildren, isLoading: childrenLoading, isError: childrenError } = useMyChildren();
  const [selected, setSelected] = useState<number | null>(null);
  const childId = selected ?? myChildren?.[0]?.id ?? null;
  const child = myChildren?.find((c) => c.id === childId);

  const { data: records, isLoading } = useQuery({
    queryKey: ["child-attendance", childId],
    queryFn: () => getStudentAttendanceHistory(childId as number),
    enabled: childId !== null,
  });

  const total = records?.length ?? 0;
  const present = records?.filter((r) => r.status === "present").length ?? 0;
  const percent = total ? Math.round((present / total) * 100) : null;

  if (childrenLoading) {
    return <p className="text-muted-foreground">Loading...</p>;
  }
  if (childrenError) {
    return <p className="text-muted-foreground">Couldn&apos;t load your children.</p>;
  }
  if (myChildren?.length === 0) {
    return <p className="text-muted-foreground">No children are linked to your account yet.</p>;
  }

  return (
    <div className="flex flex-col gap-6">
      <div className="flex items-end justify-between gap-4">
        <h1 className="text-2xl font-semibold">{child ? `${child.first_name}'s attendance` : "Attendance"}</h1>
        <ChildSelect students={myChildren ?? []} value={childId} onChange={setSelected} />
      </div>

      <Card className="max-w-xs">
        <CardHeader>
          <CardTitle className="text-sm font-normal text-muted-foreground">Attendance rate</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-3xl font-semibold">{percent !== null ? `${percent}%` : "—"}</p>
          <p className="text-sm text-muted-foreground">
            {present} of {total} day{total === 1 ? "" : "s"} present
          </p>
        </CardContent>
      </Card>

      {records && records.length > 0 && (
        <div className="max-w-2xl">
          <BarChartCard
            title="Monthly attendance %"
            valueLabel="Attendance"
            yDomain={[0, 100]}
            data={monthlyAttendancePercent(records)}
          />
        </div>
      )}

      <Card>
        <CardHeader>
          <CardTitle>History</CardTitle>
        </CardHeader>
        <CardContent>
          {isLoading ? (
            <p className="text-muted-foreground">Loading...</p>
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Date</TableHead>
                  <TableHead>Status</TableHead>
                  <TableHead>Remarks</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {records?.map((record) => (
                  <TableRow key={record.id}>
                    <TableCell>{record.date}</TableCell>
                    <TableCell>{STATUS_LABEL[record.status] ?? record.status}</TableCell>
                    <TableCell>{record.remarks}</TableCell>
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
