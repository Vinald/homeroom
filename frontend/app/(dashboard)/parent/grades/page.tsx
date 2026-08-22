"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { ChildSelect } from "@/components/child-select";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { BarChartCard } from "@/components/charts/bar-chart-card";
import { downloadFile } from "@/lib/api-client";
import { getReportCard } from "@/lib/api/assessments";
import { useMyChildren } from "@/lib/hooks";
import { latestExamSubjectScores } from "@/lib/chart-helpers";

export default function ParentGradesPage() {
  const { data: myChildren, isLoading: childrenLoading, isError: childrenError } = useMyChildren();
  const [selected, setSelected] = useState<number | null>(null);
  const childId = selected ?? myChildren?.[0]?.id ?? null;
  const child = myChildren?.find((c) => c.id === childId);

  const { data: report, isLoading } = useQuery({
    queryKey: ["child-report-card", childId],
    queryFn: () => getReportCard(childId as number),
    enabled: childId !== null,
  });

  if (childrenLoading) {
    return <p className="text-muted-foreground">Loading...</p>;
  }
  if (childrenError) {
    return <p className="text-muted-foreground">Couldn&apos;t load your children.</p>;
  }
  if (myChildren?.length === 0) {
    return <p className="text-muted-foreground">No children are linked to your account yet.</p>;
  }

  return (
    <div className="flex flex-col gap-6">
      <div className="flex items-end justify-between gap-4">
        <h1 className="text-2xl font-semibold">
          {child ? `${child.first_name}'s report card` : "Report card"}
        </h1>
        <div className="flex items-end gap-4">
          {childId && (
            <Button
              variant="outline"
              size="sm"
              onClick={() => downloadFile(`/report-cards/student/${childId}/export/`, `report-card-${childId}.pdf`)}
            >
              Download PDF
            </Button>
          )}
          <ChildSelect students={myChildren ?? []} value={childId} onChange={setSelected} />
        </div>
      </div>

      {isLoading ? (
        <p className="text-muted-foreground">Loading...</p>
      ) : !report || report.exams.length === 0 ? (
        <p className="text-muted-foreground">No grades recorded yet.</p>
      ) : (
        <>
          <div className="max-w-2xl">
            <BarChartCard
              title="Latest exam — score by subject (%)"
              valueLabel="Score"
              yDomain={[0, 100]}
              data={latestExamSubjectScores(report.exams)}
            />
          </div>
          {report.exams.map((exam) => (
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
          ))}
        </>
      )}
    </div>
  );
}
