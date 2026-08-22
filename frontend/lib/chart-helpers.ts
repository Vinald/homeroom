import type { ReportCardExam } from "./api/assessments";

export function monthlyAttendancePercent(records: { date: string; status: string }[]) {
  const buckets = new Map<string, { total: number; present: number }>();
  for (const record of records) {
    const month = record.date.slice(0, 7); // YYYY-MM
    const bucket = buckets.get(month) ?? { total: 0, present: 0 };
    bucket.total += 1;
    if (record.status === "present") bucket.present += 1;
    buckets.set(month, bucket);
  }
  return Array.from(buckets.entries())
    .sort(([a], [b]) => a.localeCompare(b))
    .map(([month, { total, present }]) => ({
      label: new Date(`${month}-01`).toLocaleDateString(undefined, { month: "short", year: "2-digit" }),
      value: total ? Math.round((present / total) * 100) : 0,
    }));
}

export function latestExamSubjectScores(exams: ReportCardExam[]) {
  if (exams.length === 0) return [];
  const latest = [...exams].sort((a, b) => b.start_date.localeCompare(a.start_date))[0];
  return latest.subjects.map((s) => ({
    label: s.subject,
    value: Number(s.max_score) ? Math.round((Number(s.score) / Number(s.max_score)) * 100) : 0,
  }));
}
