"use client";

import { useMemo, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { BarChartCard } from "@/components/charts/bar-chart-card";
import { errorMessage } from "@/lib/api-client";
import { listMySections, listSectionRoster, listSubjects } from "@/lib/api/academics";
import { listExams, listGradesForExamSubject, submitBulkGrades } from "@/lib/api/assessments";

export default function TeacherGradesPage() {
  const queryClient = useQueryClient();
  const { data: sections } = useQuery({ queryKey: ["my-sections"], queryFn: listMySections });
  const { data: subjects } = useQuery({ queryKey: ["subjects"], queryFn: listSubjects });
  const { data: exams } = useQuery({ queryKey: ["exams"], queryFn: listExams });

  const [selectedSection, setSelectedSection] = useState("");
  const [selectedSubject, setSelectedSubject] = useState("");
  const [selectedExam, setSelectedExam] = useState("");
  const [maxScore, setMaxScore] = useState("100");
  const [overrides, setOverrides] = useState<Record<number, string>>({});
  const [remarksOverrides, setRemarksOverrides] = useState<Record<number, string>>({});
  const [error, setError] = useState<string | null>(null);
  const [saved, setSaved] = useState(false);

  const sectionId = selectedSection ? Number(selectedSection) : null;
  const subjectId = selectedSubject ? Number(selectedSubject) : null;
  const examId = selectedExam ? Number(selectedExam) : null;

  const { data: roster } = useQuery({
    queryKey: ["roster", sectionId],
    queryFn: () => listSectionRoster(sectionId as number),
    enabled: sectionId !== null,
  });

  const { data: existing } = useQuery({
    queryKey: ["grades", examId, subjectId],
    queryFn: () => listGradesForExamSubject(examId as number, subjectId as number),
    enabled: examId !== null && subjectId !== null,
  });

  function scoreFor(studentId: number): string {
    if (overrides[studentId] !== undefined) return overrides[studentId];
    const record = existing?.find((g) => g.student === studentId);
    return record?.score ?? "";
  }

  function remarksFor(studentId: number): string {
    if (remarksOverrides[studentId] !== undefined) return remarksOverrides[studentId];
    return existing?.find((g) => g.student === studentId)?.remarks ?? "";
  }

  const scoreDistribution = useMemo(() => {
    if (!roster) return [];
    return roster
      .filter((entry) => scoreFor(entry.student_id).trim() !== "")
      .map((entry) => ({ label: entry.name, value: Number(scoreFor(entry.student_id)) }));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [roster, overrides, existing]);

  function resetForNewSelection() {
    setOverrides({});
    setRemarksOverrides({});
    setSaved(false);
    setError(null);
  }

  const mutation = useMutation({
    mutationFn: submitBulkGrades,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["grades", examId, subjectId] });
      setError(null);
      setSaved(true);
    },
    onError: (err) => setError(errorMessage(err)),
  });

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!sectionId || !subjectId || !examId || !roster) return;
    const records = roster
      .map((r) => ({
        student: r.student_id,
        score: Number(scoreFor(r.student_id)),
        remarks: remarksFor(r.student_id),
      }))
      .filter((r) => !Number.isNaN(r.score) && scoreFor(r.student).trim() !== "");
    mutation.mutate({ exam: examId, section: sectionId, subject: subjectId, max_score: Number(maxScore), records });
  }

  return (
    <div className="flex flex-col gap-6">
      <h1 className="text-2xl font-semibold">Enter grades</h1>

      <Card>
        <CardContent className="flex flex-wrap items-end gap-4 pt-6">
          <div className="flex flex-col gap-2">
            <Label>Exam</Label>
            <Select
              value={selectedExam}
              onValueChange={(v) => {
                setSelectedExam(v as string);
                resetForNewSelection();
              }}
            >
              <SelectTrigger className="w-48">
                <SelectValue placeholder="Select exam">
                  {exams?.find((e) => String(e.id) === selectedExam)?.name}
                </SelectValue>
              </SelectTrigger>
              <SelectContent>
                {exams?.map((e) => (
                  <SelectItem key={e.id} value={String(e.id)}>
                    {e.name} ({e.term})
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>
          <div className="flex flex-col gap-2">
            <Label>Section</Label>
            <Select
              value={selectedSection}
              onValueChange={(v) => {
                setSelectedSection(v as string);
                resetForNewSelection();
              }}
            >
              <SelectTrigger className="w-48">
                <SelectValue placeholder="Select section">
                  {sections?.find((s) => String(s.id) === selectedSection)?.name}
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
          </div>
          <div className="flex flex-col gap-2">
            <Label>Subject</Label>
            <Select
              value={selectedSubject}
              onValueChange={(v) => {
                setSelectedSubject(v as string);
                resetForNewSelection();
              }}
            >
              <SelectTrigger className="w-48">
                <SelectValue placeholder="Select subject">
                  {subjects?.find((s) => String(s.id) === selectedSubject)?.name}
                </SelectValue>
              </SelectTrigger>
              <SelectContent>
                {subjects?.map((s) => (
                  <SelectItem key={s.id} value={String(s.id)}>
                    {s.name}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>
          <div className="flex flex-col gap-2">
            <Label htmlFor="max-score">Max score</Label>
            <Input
              id="max-score"
              type="number"
              value={maxScore}
              onChange={(e) => setMaxScore(e.target.value)}
              className="w-24"
            />
          </div>
        </CardContent>
      </Card>

      {sectionId && subjectId && examId && roster && (
        <Card>
          <CardHeader>
            <CardTitle>Roster</CardTitle>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleSubmit} className="flex flex-col gap-4">
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Admission no.</TableHead>
                    <TableHead>Name</TableHead>
                    <TableHead>Score</TableHead>
                    <TableHead>Remarks</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {roster.map((entry) => (
                    <TableRow key={entry.student_id}>
                      <TableCell>{entry.admission_no}</TableCell>
                      <TableCell>{entry.name}</TableCell>
                      <TableCell>
                        <Input
                          type="number"
                          className="w-24"
                          value={scoreFor(entry.student_id)}
                          onChange={(e) =>
                            setOverrides({ ...overrides, [entry.student_id]: e.target.value })
                          }
                        />
                      </TableCell>
                      <TableCell>
                        <Input
                          className="w-48"
                          value={remarksFor(entry.student_id)}
                          onChange={(e) =>
                            setRemarksOverrides({ ...remarksOverrides, [entry.student_id]: e.target.value })
                          }
                        />
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
              <div className="flex items-center gap-4">
                <Button type="submit" disabled={mutation.isPending}>
                  {mutation.isPending ? "Saving..." : "Save grades"}
                </Button>
                {error && <p className="text-sm text-destructive">{error}</p>}
                {saved && !mutation.isPending && <p className="text-sm text-muted-foreground">Saved.</p>}
              </div>
            </form>
          </CardContent>
        </Card>
      )}

      {sectionId && subjectId && examId && scoreDistribution.length > 0 && (
        <BarChartCard
          title="Score distribution"
          valueLabel="Score"
          yDomain={[0, Number(maxScore) || 100]}
          data={scoreDistribution}
        />
      )}
    </div>
  );
}
