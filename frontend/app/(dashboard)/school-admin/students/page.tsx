"use client";

import { useRef, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { errorMessage } from "@/lib/api-client";
import { createStudent, importStudentsCsv, listStudents } from "@/lib/api/students";
import type { ImportResult, Student } from "@/lib/api/types";

export default function StudentsPage() {
  const queryClient = useQueryClient();
  const { data: students, isLoading } = useQuery({ queryKey: ["students"], queryFn: listStudents });

  const [form, setForm] = useState({ email: "", first_name: "", last_name: "", admission_no: "" });
  const [createdPassword, setCreatedPassword] = useState<{ email: string; password: string } | null>(null);
  const [formError, setFormError] = useState<string | null>(null);

  const createMutation = useMutation({
    mutationFn: createStudent,
    onSuccess: (student: Student) => {
      queryClient.invalidateQueries({ queryKey: ["students"] });
      setForm({ email: "", first_name: "", last_name: "", admission_no: "" });
      setFormError(null);
      if (student.temporary_password) {
        setCreatedPassword({ email: student.email, password: student.temporary_password });
      }
    },
    onError: (err) => setFormError(errorMessage(err)),
  });

  const fileInputRef = useRef<HTMLInputElement>(null);
  const [importResult, setImportResult] = useState<ImportResult<Student> | null>(null);
  const importMutation = useMutation({
    mutationFn: importStudentsCsv,
    onSuccess: (result) => {
      queryClient.invalidateQueries({ queryKey: ["students"] });
      setImportResult(result);
      if (fileInputRef.current) fileInputRef.current.value = "";
    },
  });

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    createMutation.mutate(form);
  }

  function handleFileChange(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (file) importMutation.mutate(file);
  }

  return (
    <div className="flex flex-col gap-6">
      <h1 className="text-2xl font-semibold">Students</h1>

      <Card>
        <CardHeader>
          <CardTitle>Add a student</CardTitle>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSubmit} className="grid grid-cols-2 gap-4 md:grid-cols-4">
            <div className="flex flex-col gap-2">
              <Label htmlFor="email">Email (optional)</Label>
              <Input
                id="email"
                type="email"
                placeholder="Auto-generated if left blank"
                value={form.email}
                onChange={(e) => setForm({ ...form, email: e.target.value })}
              />
            </div>
            <div className="flex flex-col gap-2">
              <Label htmlFor="first_name">First name</Label>
              <Input
                id="first_name"
                value={form.first_name}
                onChange={(e) => setForm({ ...form, first_name: e.target.value })}
              />
            </div>
            <div className="flex flex-col gap-2">
              <Label htmlFor="last_name">Last name</Label>
              <Input
                id="last_name"
                value={form.last_name}
                onChange={(e) => setForm({ ...form, last_name: e.target.value })}
              />
            </div>
            <div className="flex flex-col gap-2">
              <Label htmlFor="admission_no">Admission no.</Label>
              <Input
                id="admission_no"
                required
                value={form.admission_no}
                onChange={(e) => setForm({ ...form, admission_no: e.target.value })}
              />
            </div>
            <div className="col-span-full flex items-center gap-4">
              <Button type="submit" disabled={createMutation.isPending}>
                {createMutation.isPending ? "Adding..." : "Add student"}
              </Button>
              {formError && <p className="text-sm text-destructive">{formError}</p>}
            </div>
          </form>

          {createdPassword && (
            <p className="mt-4 rounded-md bg-muted p-3 text-sm">
              Created <strong>{createdPassword.email}</strong> — temporary password:{" "}
              <code>{createdPassword.password}</code> (share this with the student; it won&apos;t be shown again).
            </p>
          )}

          <div className="mt-6 flex flex-col gap-2">
            <Label htmlFor="csv">
              Or bulk-import via CSV (columns: email,first_name,last_name,admission_no,date_of_birth,gender —
              leave email blank to auto-generate it from the name)
            </Label>
            <input
              id="csv"
              ref={fileInputRef}
              type="file"
              accept=".csv"
              onChange={handleFileChange}
              className="text-sm"
            />
            {importMutation.isPending && <p className="text-sm text-muted-foreground">Importing...</p>}
            {importResult && (
              <p className="text-sm">
                Imported {importResult.created.length} student(s), {importResult.errors.length} error(s).
                {importResult.errors.length > 0 && (
                  <span className="text-destructive">
                    {" "}
                    {importResult.errors.map((e) => `row ${e.row}: ${JSON.stringify(e.errors)}`).join("; ")}
                  </span>
                )}
              </p>
            )}
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>All students</CardTitle>
        </CardHeader>
        <CardContent>
          {isLoading ? (
            <p className="text-muted-foreground">Loading...</p>
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Admission no.</TableHead>
                  <TableHead>Name</TableHead>
                  <TableHead>Email</TableHead>
                  <TableHead>Active</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {students?.map((student) => (
                  <TableRow key={student.id}>
                    <TableCell>{student.admission_no}</TableCell>
                    <TableCell>
                      {student.first_name} {student.last_name}
                    </TableCell>
                    <TableCell>{student.email}</TableCell>
                    <TableCell>{student.is_active ? "Yes" : "No"}</TableCell>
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
