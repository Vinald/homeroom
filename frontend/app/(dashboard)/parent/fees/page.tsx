"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { ChildSelect } from "@/components/child-select";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { downloadFile } from "@/lib/api-client";
import { getStudentInvoices } from "@/lib/api/finance";
import { useMyChildren } from "@/lib/hooks";

const STATUS_LABEL: Record<string, string> = {
  unpaid: "Unpaid",
  partial: "Partially paid",
  paid: "Paid",
};

export default function ParentFeesPage() {
  const { data: myChildren, isLoading: childrenLoading, isError: childrenError } = useMyChildren();
  const [selected, setSelected] = useState<number | null>(null);
  const childId = selected ?? myChildren?.[0]?.id ?? null;
  const child = myChildren?.find((c) => c.id === childId);

  const { data: invoices, isLoading } = useQuery({
    queryKey: ["child-invoices", childId],
    queryFn: () => getStudentInvoices(childId as number),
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
        <h1 className="text-2xl font-semibold">{child ? `${child.first_name}'s fees` : "Fees"}</h1>
        <ChildSelect students={myChildren ?? []} value={childId} onChange={setSelected} />
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Invoices</CardTitle>
        </CardHeader>
        <CardContent>
          {isLoading ? (
            <p className="text-muted-foreground">Loading...</p>
          ) : invoices?.length === 0 ? (
            <p className="text-muted-foreground">No invoices yet.</p>
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Amount due</TableHead>
                  <TableHead>Amount paid</TableHead>
                  <TableHead>Status</TableHead>
                  <TableHead>Due date</TableHead>
                  <TableHead>Receipt</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {invoices?.map((invoice) => (
                  <TableRow key={invoice.id}>
                    <TableCell>{invoice.amount_due}</TableCell>
                    <TableCell>{invoice.amount_paid}</TableCell>
                    <TableCell>{STATUS_LABEL[invoice.status] ?? invoice.status}</TableCell>
                    <TableCell>{invoice.due_date}</TableCell>
                    <TableCell>
                      {invoice.status !== "unpaid" && (
                        <Button
                          size="sm"
                          variant="outline"
                          onClick={() => downloadFile(`/invoices/${invoice.id}/receipt/`, `receipt-${invoice.id}.pdf`)}
                        >
                          Download
                        </Button>
                      )}
                    </TableCell>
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
