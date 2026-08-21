"use client";

import { useQuery } from "@tanstack/react-query";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { downloadFile } from "@/lib/api-client";
import { getMyReportCard } from "@/lib/api/assessments";

export default function StudentGradesPage() {
  const { data: report, isLoading } = useQuery({
    queryKey: ["my-report-card"],
    queryFn: () => getMyReportCard(),
  });

  return (
    <div className="flex flex-col gap-6">
      <div className="flex items-center justify-between gap-4">
        <h1 className="text-2xl font-semibold">My report card</h1>
        <Button
          variant="outline"
          size="sm"
          onClick={() => downloadFile("/report-cards/me/export/", "report-card.pdf")}
        >
          Download PDF
        </Button>
      </div>

      {isLoading ? (
        <p className="text-muted-foreground">Loading...</p>
      ) : !report || report.exams.length === 0 ? (
        <p className="text-muted-foreground">No grades recorded yet.</p>
      ) : (
        report.exams.map((exam) => (
          <Card key={exam.exam}>
            <CardHeader>
              <CardTitle>
                {exam.exam} — {exam.term}
              </CardTitle>
            </CardHeader>
            <CardContent>
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Subject</TableHead>
                    <TableHead>Score</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {exam.subjects.map((s) => (
                    <TableRow key={s.subject}>
                      <TableCell>{s.subject}</TableCell>
                      <TableCell>
                        {s.score} / {s.max_score}
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </CardContent>
          </Card>
        ))
      )}
    </div>
  );
}
