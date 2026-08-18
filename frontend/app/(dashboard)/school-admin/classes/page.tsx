"use client";

import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { errorMessage } from "@/lib/api-client";
import {
  createAcademicYear,
  createClass,
  createSection,
  listAcademicYears,
  listClasses,
  listSections,
} from "@/lib/api/academics";

function SectionsForClass({ classId }: { classId: number }) {
  const queryClient = useQueryClient();
  const { data: sections } = useQuery({
    queryKey: ["sections", classId],
    queryFn: () => listSections(classId),
  });
  const [name, setName] = useState("");

  const mutation = useMutation({
    mutationFn: (sectionName: string) => createSection(classId, { name: sectionName }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["sections", classId] });
      setName("");
    },
  });

  return (
    <div className="ml-4 mt-2 flex flex-col gap-2">
      <div className="flex flex-wrap gap-2">
        {sections?.map((section) => (
          <span key={section.id} className="rounded-md bg-muted px-2 py-1 text-sm">
            {section.name}
          </span>
        ))}
      </div>
      <form
        className="flex gap-2"
        onSubmit={(e) => {
          e.preventDefault();
          if (name.trim()) mutation.mutate(name.trim());
        }}
      >
        <Input
          placeholder="Section name (e.g. A)"
          value={name}
          onChange={(e) => setName(e.target.value)}
          className="h-8 w-40"
        />
        <Button type="submit" size="sm" variant="outline" disabled={mutation.isPending}>
          Add section
        </Button>
      </form>
    </div>
  );
}

export default function ClassesPage() {
  const queryClient = useQueryClient();
  const { data: academicYears } = useQuery({ queryKey: ["academic-years"], queryFn: listAcademicYears });
  const { data: classes, isLoading } = useQuery({ queryKey: ["classes"], queryFn: listClasses });

  const [yearForm, setYearForm] = useState({ name: "", start_date: "", end_date: "" });
  const [yearError, setYearError] = useState<string | null>(null);
  const createYearMutation = useMutation({
    mutationFn: createAcademicYear,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["academic-years"] });
      setYearForm({ name: "", start_date: "", end_date: "" });
      setYearError(null);
    },
    onError: (err) => setYearError(errorMessage(err)),
  });

  const [className, setClassName] = useState("");
  const [selectedYear, setSelectedYear] = useState<string>("");
  const [classError, setClassError] = useState<string | null>(null);
  const createClassMutation = useMutation({
    mutationFn: createClass,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["classes"] });
      setClassName("");
      setClassError(null);
    },
    onError: (err) => setClassError(errorMessage(err)),
  });

  return (
    <div className="flex flex-col gap-6">
      <h1 className="text-2xl font-semibold">Classes</h1>

      <Card>
        <CardHeader>
          <CardTitle>Academic years</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="mb-4 flex flex-wrap gap-2">
            {academicYears?.map((year) => (
              <span key={year.id} className="rounded-md bg-muted px-2 py-1 text-sm">
                {year.name}
                {year.is_current ? " (current)" : ""}
              </span>
            ))}
          </div>
          <form
            className="grid grid-cols-2 gap-4 md:grid-cols-4"
            onSubmit={(e) => {
              e.preventDefault();
              createYearMutation.mutate({ ...yearForm, is_current: true });
            }}
          >
            <div className="flex flex-col gap-2">
              <Label htmlFor="year-name">Name</Label>
              <Input
                id="year-name"
                placeholder="2026/2027"
                required
                value={yearForm.name}
                onChange={(e) => setYearForm({ ...yearForm, name: e.target.value })}
              />
            </div>
            <div className="flex flex-col gap-2">
              <Label htmlFor="start-date">Start date</Label>
              <Input
                id="start-date"
                type="date"
                required
                value={yearForm.start_date}
                onChange={(e) => setYearForm({ ...yearForm, start_date: e.target.value })}
              />
            </div>
            <div className="flex flex-col gap-2">
              <Label htmlFor="end-date">End date</Label>
              <Input
                id="end-date"
                type="date"
                required
                value={yearForm.end_date}
                onChange={(e) => setYearForm({ ...yearForm, end_date: e.target.value })}
              />
            </div>
            <div className="flex items-end">
              <Button type="submit" disabled={createYearMutation.isPending}>
                Add academic year
              </Button>
            </div>
            {yearError && <p className="col-span-full text-sm text-destructive">{yearError}</p>}
          </form>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Add a class</CardTitle>
        </CardHeader>
        <CardContent>
          <form
            className="flex flex-wrap items-end gap-4"
            onSubmit={(e) => {
              e.preventDefault();
              if (!selectedYear) {
                setClassError("Choose an academic year first.");
                return;
              }
              createClassMutation.mutate({ academic_year: Number(selectedYear), name: className });
            }}
          >
            <div className="flex flex-col gap-2">
              <Label>Academic year</Label>
              <Select value={selectedYear} onValueChange={(v) => setSelectedYear(v as string)}>
                <SelectTrigger className="w-48">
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
              <Label htmlFor="class-name">Class name</Label>
              <Input
                id="class-name"
                placeholder="Grade 9"
                required
                value={className}
                onChange={(e) => setClassName(e.target.value)}
              />
            </div>
            <Button type="submit" disabled={createClassMutation.isPending}>
              Add class
            </Button>
            {classError && <p className="text-sm text-destructive">{classError}</p>}
          </form>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>All classes</CardTitle>
        </CardHeader>
        <CardContent>
          {isLoading ? (
            <p className="text-muted-foreground">Loading...</p>
          ) : (
            <div className="flex flex-col gap-4">
              {classes?.map((schoolClass) => (
                <div key={schoolClass.id} className="border-b pb-3 last:border-none">
                  <p className="font-medium">{schoolClass.name}</p>
                  <SectionsForClass classId={schoolClass.id} />
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
