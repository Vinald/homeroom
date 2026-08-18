"use client";

import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { errorMessage } from "@/lib/api-client";
import {
  assignTeacher,
  createEnrollment,
  listAcademicYears,
  listAllSections,
  listEnrollments,
  listSubjects,
} from "@/lib/api/academics";
import { listStudents } from "@/lib/api/students";
import { listTeachers } from "@/lib/api/teachers";

function PersonPicker<T extends { id: number }>({
  label,
  items,
  value,
  onChange,
  display,
}: {
  label: string;
  items: T[] | undefined;
  value: string;
  onChange: (v: string) => void;
  display: (item: T) => string;
}) {
  const labelFor = (v: string) => {
    const item = items?.find((i) => String(i.id) === v);
    return item ? display(item) : v;
  };

  return (
    <Select value={value} onValueChange={(v) => onChange(v as string)}>
      <SelectTrigger className="w-56">
        <SelectValue placeholder={label}>{(v: string | null) => (v ? labelFor(v) : label)}</SelectValue>
      </SelectTrigger>
      <SelectContent>
        {items?.map((item) => (
          <SelectItem key={item.id} value={String(item.id)}>
            {display(item)}
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  );
}

export default function EnrollmentsPage() {
  const queryClient = useQueryClient();
  const { data: students } = useQuery({ queryKey: ["students"], queryFn: listStudents });
  const { data: teachers } = useQuery({ queryKey: ["teachers"], queryFn: listTeachers });
  const { data: sections } = useQuery({ queryKey: ["sections-all"], queryFn: listAllSections });
  const { data: subjects } = useQuery({ queryKey: ["subjects"], queryFn: listSubjects });
  const { data: academicYears } = useQuery({ queryKey: ["academic-years"], queryFn: listAcademicYears });
  const { data: enrollments, isLoading } = useQuery({ queryKey: ["enrollments"], queryFn: listEnrollments });

  const [enrollStudent, setEnrollStudent] = useState("");
  const [enrollSection, setEnrollSection] = useState("");
  const [enrollYear, setEnrollYear] = useState("");
  const [enrollError, setEnrollError] = useState<string | null>(null);
  const enrollMutation = useMutation({
    mutationFn: createEnrollment,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["enrollments"] });
      setEnrollStudent("");
      setEnrollSection("");
      setEnrollYear("");
      setEnrollError(null);
    },
    onError: (err) => setEnrollError(errorMessage(err)),
  });

  const [assignSection, setAssignSection] = useState("");
  const [assignSubject, setAssignSubject] = useState("");
  const [assignTeacherId, setAssignTeacherId] = useState("");
  const [assignError, setAssignError] = useState<string | null>(null);
  const [assignSuccess, setAssignSuccess] = useState(false);
  const assignMutation = useMutation({
    mutationFn: () =>
      assignTeacher(Number(assignSection), {
        subject: Number(assignSubject),
        teacher: Number(assignTeacherId),
      }),
    onSuccess: () => {
      setAssignSuccess(true);
      setAssignError(null);
    },
    onError: (err) => setAssignError(errorMessage(err)),
  });

  const studentById = new Map(students?.map((s) => [s.id, s]));
  const sectionById = new Map(sections?.map((s) => [s.id, s]));

  return (
    <div className="flex flex-col gap-6">
      <h1 className="text-2xl font-semibold">Enrollments &amp; teacher assignments</h1>

      <Card>
        <CardHeader>
          <CardTitle>Enroll a student in a section</CardTitle>
        </CardHeader>
        <CardContent>
          <form
            className="flex flex-wrap items-end gap-4"
            onSubmit={(e) => {
              e.preventDefault();
              if (!enrollStudent || !enrollSection || !enrollYear) {
                setEnrollError("Choose a student, section, and academic year.");
                return;
              }
              enrollMutation.mutate({
                student: Number(enrollStudent),
                section: Number(enrollSection),
                academic_year: Number(enrollYear),
              });
            }}
          >
            <PersonPicker
              label="Student"
              items={students}
              value={enrollStudent}
              onChange={setEnrollStudent}
              display={(s) => `${s.first_name} ${s.last_name} (${s.admission_no})`}
            />
            <PersonPicker
              label="Section"
              items={sections}
              value={enrollSection}
              onChange={setEnrollSection}
              display={(s) => s.name}
            />
            <PersonPicker
              label="Academic year"
              items={academicYears}
              value={enrollYear}
              onChange={setEnrollYear}
              display={(y) => y.name}
            />
            <Button type="submit" disabled={enrollMutation.isPending}>
              Enroll
            </Button>
            {enrollError && <p className="text-sm text-destructive">{enrollError}</p>}
          </form>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Assign a teacher to a section&apos;s subject</CardTitle>
        </CardHeader>
        <CardContent>
          <form
            className="flex flex-wrap items-end gap-4"
            onSubmit={(e) => {
              e.preventDefault();
              if (!assignSection || !assignSubject || !assignTeacherId) {
                setAssignError("Choose a section, subject, and teacher.");
                return;
              }
              assignMutation.mutate();
            }}
          >
            <PersonPicker
              label="Section"
              items={sections}
              value={assignSection}
              onChange={setAssignSection}
              display={(s) => s.name}
            />
            <PersonPicker
              label="Subject"
              items={subjects}
              value={assignSubject}
              onChange={setAssignSubject}
              display={(s) => s.name}
            />
            <PersonPicker
              label="Teacher"
              items={teachers}
              value={assignTeacherId}
              onChange={setAssignTeacherId}
              display={(t) => `${t.first_name} ${t.last_name}`}
            />
            <Button type="submit" disabled={assignMutation.isPending}>
              Assign
            </Button>
            {assignError && <p className="text-sm text-destructive">{assignError}</p>}
            {assignSuccess && <p className="text-sm text-muted-foreground">Assigned.</p>}
          </form>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Current enrollments</CardTitle>
        </CardHeader>
        <CardContent>
          {isLoading ? (
            <p className="text-muted-foreground">Loading...</p>
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Student</TableHead>
                  <TableHead>Section</TableHead>
                  <TableHead>Status</TableHead>
                  <TableHead>Enrolled on</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {enrollments?.map((enrollment) => {
                  const student = studentById.get(enrollment.student);
                  const section = sectionById.get(enrollment.section);
                  return (
                    <TableRow key={enrollment.id}>
                      <TableCell>
                        {student ? `${student.first_name} ${student.last_name}` : enrollment.student}
                      </TableCell>
                      <TableCell>{section ? section.name : enrollment.section}</TableCell>
                      <TableCell>{enrollment.status}</TableCell>
                      <TableCell>{enrollment.enrolled_on}</TableCell>
                    </TableRow>
                  );
                })}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
