"use client";

import { useMemo, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { DonutChartCard } from "@/components/charts/donut-chart-card";
import { errorMessage } from "@/lib/api-client";
import { AttendanceStatus, listAttendanceForSectionDate, submitBulkAttendance } from "@/lib/api/attendance";
import { listMySections, listSectionRoster } from "@/lib/api/academics";

const STATUS_OPTIONS: { value: AttendanceStatus; label: string }[] = [
  { value: "present", label: "Present" },
  { value: "absent", label: "Absent" },
  { value: "late", label: "Late" },
  { value: "excused", label: "Excused" },
];

function todayIso() {
  return new Date().toISOString().slice(0, 10);
}

export default function TeacherDashboardPage() {
  const queryClient = useQueryClient();
  const { data: sections } = useQuery({ queryKey: ["my-sections"], queryFn: listMySections });

  const [selectedSection, setSelectedSection] = useState("");
  const [date, setDate] = useState(todayIso());
  // Only manual edits live here; the effective status per student is derived
  // (override, falling back to the day's saved record, falling back to "present").
  const [overrides, setOverrides] = useState<Record<number, AttendanceStatus>>({});
  const [error, setError] = useState<string | null>(null);
  const [saved, setSaved] = useState(false);

  const sectionId = selectedSection ? Number(selectedSection) : null;

  const { data: roster } = useQuery({
    queryKey: ["roster", sectionId],
    queryFn: () => listSectionRoster(sectionId as number),
    enabled: sectionId !== null,
  });

  const { data: existing } = useQuery({
    queryKey: ["attendance", sectionId, date],
    queryFn: () => listAttendanceForSectionDate(sectionId as number, date),
    enabled: sectionId !== null,
  });

  function statusFor(studentId: number): AttendanceStatus {
    return (
      overrides[studentId] ??
      existing?.find((r) => r.student === studentId)?.status ??
      "present"
    );
  }

  const statusBreakdown = useMemo(() => {
    if (!roster) return [];
    const counts = new Map<string, number>();
    for (const entry of roster) {
      const status = statusFor(entry.student_id);
      counts.set(status, (counts.get(status) ?? 0) + 1);
    }
    return Array.from(counts, ([label, value]) => ({ label, value }));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [roster, overrides, existing]);

  function resetForNewSelection() {
    setOverrides({});
    setSaved(false);
    setError(null);
  }

  const mutation = useMutation({
    mutationFn: submitBulkAttendance,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["attendance", sectionId, date] });
      setError(null);
      setSaved(true);
    },
    onError: (err) => setError(errorMessage(err)),
  });

  const sectionLabel = useMemo(
    () => sections?.find((s) => String(s.id) === selectedSection)?.name ?? "Select section",
    [sections, selectedSection]
  );

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!sectionId || !roster) return;
    mutation.mutate({
      section: sectionId,
      date,
      records: roster.map((r) => ({ student: r.student_id, status: statusFor(r.student_id) })),
    });
  }

  return (
    <div className="flex flex-col gap-6">
      <h1 className="text-2xl font-semibold">Take attendance</h1>

      <Card>
        <CardContent className="flex flex-wrap items-end gap-4 pt-6">
          <div className="flex flex-col gap-2">
            <Label>Section</Label>
            <Select
              value={selectedSection}
              onValueChange={(v) => {
                setSelectedSection(v as string);
                resetForNewSelection();
              }}
            >
              <SelectTrigger className="w-56">
                <SelectValue placeholder="Select section">{() => sectionLabel}</SelectValue>
              </SelectTrigger>
              <SelectContent>
                {sections?.map((s) => (
                  <SelectItem key={s.id} value={String(s.id)}>
                    {s.name}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>
          <div className="flex flex-col gap-2">
            <Label htmlFor="date">Date</Label>
            <Input
              id="date"
              type="date"
              value={date}
              onChange={(e) => {
                setDate(e.target.value);
                resetForNewSelection();
              }}
              className="w-48"
            />
          </div>
        </CardContent>
      </Card>

      {sectionId && roster && (
        <Card>
          <CardHeader>
            <CardTitle>{sectionLabel} — {date}</CardTitle>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleSubmit} className="flex flex-col gap-4">
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Admission no.</TableHead>
                    <TableHead>Name</TableHead>
                    <TableHead>Status</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {roster.map((entry) => (
                    <TableRow key={entry.student_id}>
                      <TableCell>{entry.admission_no}</TableCell>
                      <TableCell>{entry.name}</TableCell>
                      <TableCell>
                        <Select
                          value={statusFor(entry.student_id)}
                          onValueChange={(v) =>
                            setOverrides({ ...overrides, [entry.student_id]: v as AttendanceStatus })
                          }
                        >
                          <SelectTrigger className="w-36">
                            <SelectValue>
                              {(v: string | null) =>
                                STATUS_OPTIONS.find((o) => o.value === v)?.label ?? "Present"
                              }
                            </SelectValue>
                          </SelectTrigger>
                          <SelectContent>
                            {STATUS_OPTIONS.map((o) => (
                              <SelectItem key={o.value} value={o.value}>
                                {o.label}
                              </SelectItem>
                            ))}
                          </SelectContent>
                        </Select>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
              <div className="flex items-center gap-4">
                <Button type="submit" disabled={mutation.isPending}>
                  {mutation.isPending ? "Saving..." : "Save attendance"}
                </Button>
                {error && <p className="text-sm text-destructive">{error}</p>}
                {saved && !mutation.isPending && <p className="text-sm text-muted-foreground">Saved.</p>}
              </div>
            </form>
          </CardContent>
        </Card>
      )}

      {sectionId && roster && roster.length > 0 && (
        <div className="max-w-sm">
          <DonutChartCard title={`${sectionLabel} — ${date} breakdown`} data={statusBreakdown} />
        </div>
      )}
    </div>
  );
}
