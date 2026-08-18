"use client";

import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { errorMessage } from "@/lib/api-client";
import { listAcademicYears } from "@/lib/api/academics";
import { createExam, listExams } from "@/lib/api/assessments";

export default function ExamsPage() {
  const queryClient = useQueryClient();
  const { data: academicYears } = useQuery({ queryKey: ["academic-years"], queryFn: listAcademicYears });
  const { data: exams, isLoading } = useQuery({ queryKey: ["exams"], queryFn: listExams });

  const [selectedYear, setSelectedYear] = useState("");
  const [form, setForm] = useState({ name: "", term: "", start_date: "", end_date: "" });
  const [error, setError] = useState<string | null>(null);

  const mutation = useMutation({
    mutationFn: createExam,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["exams"] });
      setForm({ name: "", term: "", start_date: "", end_date: "" });
      setError(null);
    },
    onError: (err) => setError(errorMessage(err)),
  });

  return (
    <div className="flex flex-col gap-6">
      <h1 className="text-2xl font-semibold">Exams</h1>

      <Card>
        <CardHeader>
          <CardTitle>Add an exam</CardTitle>
        </CardHeader>
        <CardContent>
          <form
            className="grid grid-cols-2 gap-4 md:grid-cols-5"
            onSubmit={(e) => {
              e.preventDefault();
              if (!selectedYear) {
                setError("Choose an academic year first.");
                return;
              }
              mutation.mutate({ ...form, academic_year: Number(selectedYear) });
            }}
          >
            <div className="flex flex-col gap-2">
              <Label>Academic year</Label>
              <Select value={selectedYear} onValueChange={(v) => setSelectedYear(v as string)}>
                <SelectTrigger className="w-full">
                  <SelectValue placeholder="Select year">
                    {(v: string | null) => academicYears?.find((y) => String(y.id) === v)?.name ?? "Select year"}
                  </SelectValue>
                </SelectTrigger>
                <SelectContent>
                  {academicYears?.map((year) => (
                    <SelectItem key={year.id} value={String(year.id)}>
                      {year.name}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
            <div className="flex flex-col gap-2">
              <Label htmlFor="exam-name">Name</Label>
              <Input
                id="exam-name"
                placeholder="Midterm"
                required
                value={form.name}
                onChange={(e) => setForm({ ...form, name: e.target.value })}
              />
            </div>
            <div className="flex flex-col gap-2">
              <Label htmlFor="exam-term">Term</Label>
              <Input
                id="exam-term"
                placeholder="Term 1"
                required
                value={form.term}
                onChange={(e) => setForm({ ...form, term: e.target.value })}
              />
            </div>
            <div className="flex flex-col gap-2">
              <Label htmlFor="exam-start">Start date</Label>
              <Input
                id="exam-start"
                type="date"
                required
                value={form.start_date}
                onChange={(e) => setForm({ ...form, start_date: e.target.value })}
              />
            </div>
            <div className="flex flex-col gap-2">
              <Label htmlFor="exam-end">End date</Label>
              <Input
                id="exam-end"
                type="date"
                required
                value={form.end_date}
                onChange={(e) => setForm({ ...form, end_date: e.target.value })}
              />
            </div>
            <div className="col-span-full flex items-center gap-4">
              <Button type="submit" disabled={mutation.isPending}>
                Add exam
              </Button>
              {error && <p className="text-sm text-destructive">{error}</p>}
            </div>
          </form>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>All exams</CardTitle>
        </CardHeader>
        <CardContent>
          {isLoading ? (
            <p className="text-muted-foreground">Loading...</p>
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Name</TableHead>
                  <TableHead>Term</TableHead>
                  <TableHead>Start</TableHead>
                  <TableHead>End</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {exams?.map((exam) => (
                  <TableRow key={exam.id}>
                    <TableCell>{exam.name}</TableCell>
                    <TableCell>{exam.term}</TableCell>
                    <TableCell>{exam.start_date}</TableCell>
                    <TableCell>{exam.end_date}</TableCell>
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
