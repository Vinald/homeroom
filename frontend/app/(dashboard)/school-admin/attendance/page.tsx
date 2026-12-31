"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { downloadFile } from "@/lib/api-client";
import { getSectionReport } from "@/lib/api/attendance";
import { listMySections } from "@/lib/api/academics";

export default function AttendanceReportPage() {
  const { data: sections } = useQuery({ queryKey: ["my-sections"], queryFn: listMySections });
  const [selectedSection, setSelectedSection] = useState("");
  const sectionId = selectedSection ? Number(selectedSection) : null;

  const { data: report, isLoading } = useQuery({
    queryKey: ["section-report", sectionId],
    queryFn: () => getSectionReport(sectionId as number),
    enabled: sectionId !== null,
  });

  return (
    <div className="flex flex-col gap-6">
      <h1 className="text-2xl font-semibold">Attendance reports</h1>

      <Card>
        <CardContent className="pt-6">
          <Select value={selectedSection} onValueChange={(v) => setSelectedSection(v as string)}>
            <SelectTrigger className="w-56">
              <SelectValue placeholder="Select section">
                {(v: string | null) => sections?.find((s) => String(s.id) === v)?.name ?? "Select section"}
              </SelectValue>
            </SelectTrigger>
            <SelectContent>
              {sections?.map((s) => (
                <SelectItem key={s.id} value={String(s.id)}>
                  {s.name}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </CardContent>
      </Card>

      {sectionId && (
        <Card>
          <CardHeader className="flex flex-row items-center justify-between">
            <CardTitle>Attendance by student</CardTitle>
            <Button
              variant="outline"
              size="sm"
              onClick={() =>
                downloadFile(
                  `/attendance/reports/section/${sectionId}/export/`,
                  `attendance-report-section-${sectionId}.csv`
                )
              }
            >
              Export CSV
            </Button>
          </CardHeader>
          <CardContent>
            {isLoading ? (
              <p className="text-muted-foreground">Loading...</p>
            ) : (
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Student</TableHead>
                    <TableHead>Present days</TableHead>
                    <TableHead>Total days</TableHead>
                    <TableHead>Attendance %</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {report?.map((row) => (
                    <TableRow key={row.student_id}>
                      <TableCell>{row.student_name}</TableCell>
                      <TableCell>{row.present_days}</TableCell>
                      <TableCell>{row.total_days}</TableCell>
                      <TableCell>
                        {row.attendance_percent !== null ? `${row.attendance_percent}%` : "-"}
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            )}
          </CardContent>
        </Card>
      )}
    </div>
  );
}
