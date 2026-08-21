"use client";

import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import type { Student } from "@/lib/api/types";

export function ChildSelect({
  students,
  value,
  onChange,
}: {
  students: Student[];
  value: number | null;
  onChange: (id: number) => void;
}) {
  if (students.length < 2) return null;

  const label = students.find((c) => c.id === value);
  const labelText = label ? `${label.first_name} ${label.last_name}` : "Select child";

  return (
    <div className="flex flex-col gap-2">
      <Label>Child</Label>
      <Select value={value ? String(value) : ""} onValueChange={(v) => onChange(Number(v))}>
        <SelectTrigger className="w-56">
          <SelectValue placeholder="Select child">{() => labelText}</SelectValue>
        </SelectTrigger>
        <SelectContent>
          {students.map((c) => (
            <SelectItem key={c.id} value={String(c.id)}>
              {c.first_name} {c.last_name}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>
    </div>
  );
}
