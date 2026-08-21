"use client";

import { useQuery } from "@tanstack/react-query";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { downloadFile } from "@/lib/api-client";
import { getMyInvoices } from "@/lib/api/finance";

const STATUS_LABEL: Record<string, string> = {
  unpaid: "Unpaid",
  partial: "Partially paid",
  paid: "Paid",
};

export default function StudentFeesPage() {
  const { data: invoices, isLoading } = useQuery({ queryKey: ["my-invoices"], queryFn: getMyInvoices });

  return (
    <div className="flex flex-col gap-6">
      <h1 className="text-2xl font-semibold">My fees</h1>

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
