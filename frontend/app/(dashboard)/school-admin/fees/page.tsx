"use client";

import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { StatusBadge } from "@/components/status-badge";
import { downloadFile, errorMessage } from "@/lib/api-client";
import { listAcademicYears, listClasses } from "@/lib/api/academics";
import {
  createFeeStructure,
  generateInvoices,
  getCollectionReport,
  listFeeStructures,
  listInvoices,
  recordPayment,
} from "@/lib/api/finance";

const METHODS = [
  { value: "cash", label: "Cash" },
  { value: "bank", label: "Bank transfer" },
  { value: "mobile_money", label: "Mobile money" },
  { value: "card", label: "Card" },
] as const;

function todayIso() {
  return new Date().toISOString().slice(0, 10);
}

export default function FeesPage() {
  const queryClient = useQueryClient();
  const { data: academicYears } = useQuery({ queryKey: ["academic-years"], queryFn: listAcademicYears });
  const { data: classes } = useQuery({ queryKey: ["classes"], queryFn: listClasses });
  const { data: feeStructures } = useQuery({ queryKey: ["fee-structures"], queryFn: listFeeStructures });

  const [selectedYear, setSelectedYear] = useState("");
  const [selectedClass, setSelectedClass] = useState("");
  const [form, setForm] = useState({ name: "", amount: "", due_date: "", term: "" });
  const [formError, setFormError] = useState<string | null>(null);

  const createMutation = useMutation({
    mutationFn: createFeeStructure,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["fee-structures"] });
      setForm({ name: "", amount: "", due_date: "", term: "" });
      setFormError(null);
    },
    onError: (err) => setFormError(errorMessage(err)),
  });

  const generateMutation = useMutation({
    mutationFn: generateInvoices,
    onSuccess: (created, feeStructureId) => {
      queryClient.invalidateQueries({ queryKey: ["collection-report", feeStructureId] });
      alert(`Created ${created.length} new invoice(s).`);
    },
  });

  const [reportFeeStructure, setReportFeeStructure] = useState("");
  const reportFeeStructureId = reportFeeStructure ? Number(reportFeeStructure) : null;
  const { data: report } = useQuery({
    queryKey: ["collection-report", reportFeeStructureId],
    queryFn: () => getCollectionReport(reportFeeStructureId as number),
    enabled: reportFeeStructureId !== null,
  });
  const { data: reportInvoices } = useQuery({
    queryKey: ["invoices", reportFeeStructureId],
    queryFn: () => listInvoices(reportFeeStructureId as number),
    enabled: reportFeeStructureId !== null,
  });

  const [payAmount, setPayAmount] = useState<Record<number, string>>({});
  const [payMethod, setPayMethod] = useState<Record<number, string>>({});
  const [payError, setPayError] = useState<string | null>(null);
  const payMutation = useMutation({
    mutationFn: recordPayment,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["collection-report", reportFeeStructureId] });
      queryClient.invalidateQueries({ queryKey: ["invoices", reportFeeStructureId] });
      setPayError(null);
    },
    onError: (err) => setPayError(errorMessage(err)),
  });

  return (
    <div className="flex flex-col gap-6">
      <h1 className="text-2xl font-semibold">Fees</h1>

      <Card>
        <CardHeader>
          <CardTitle>Add a fee structure</CardTitle>
        </CardHeader>
        <CardContent>
          <form
            className="grid grid-cols-2 gap-4 md:grid-cols-6"
            onSubmit={(e) => {
              e.preventDefault();
              if (!selectedYear) {
                setFormError("Choose an academic year first.");
                return;
              }
              createMutation.mutate({
                academic_year: Number(selectedYear),
                school_class: selectedClass ? Number(selectedClass) : null,
                ...form,
              });
            }}
          >
            <div className="flex flex-col gap-2">
              <Label>Academic year</Label>
              <Select value={selectedYear} onValueChange={(v) => setSelectedYear(v as string)}>
                <SelectTrigger className="w-full">
                  <SelectValue placeholder="Select year">
                    {academicYears?.find((y) => String(y.id) === selectedYear)?.name}
                  </SelectValue>
                </SelectTrigger>
                <SelectContent>
                  {academicYears?.map((y) => (
                    <SelectItem key={y.id} value={String(y.id)}>
                      {y.name}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
            <div className="flex flex-col gap-2">
              <Label>Class (blank = school-wide)</Label>
              <Select value={selectedClass} onValueChange={(v) => setSelectedClass(v as string)}>
                <SelectTrigger className="w-full">
                  <SelectValue placeholder="School-wide">
                    {classes?.find((c) => String(c.id) === selectedClass)?.name}
                  </SelectValue>
                </SelectTrigger>
                <SelectContent>
                  {classes?.map((c) => (
                    <SelectItem key={c.id} value={String(c.id)}>
                      {c.name}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
            <div className="flex flex-col gap-2">
              <Label htmlFor="fee-name">Name</Label>
              <Input
                id="fee-name"
                placeholder="Term 1 tuition"
                required
                value={form.name}
                onChange={(e) => setForm({ ...form, name: e.target.value })}
              />
            </div>
            <div className="flex flex-col gap-2">
              <Label htmlFor="fee-amount">Amount</Label>
              <Input
                id="fee-amount"
                type="number"
                step="0.01"
                required
                value={form.amount}
                onChange={(e) => setForm({ ...form, amount: e.target.value })}
              />
            </div>
            <div className="flex flex-col gap-2">
              <Label htmlFor="fee-due">Due date</Label>
              <Input
                id="fee-due"
                type="date"
                required
                value={form.due_date}
                onChange={(e) => setForm({ ...form, due_date: e.target.value })}
              />
            </div>
            <div className="flex flex-col gap-2">
              <Label htmlFor="fee-term">Term</Label>
              <Input
                id="fee-term"
                placeholder="Term 1"
                value={form.term}
                onChange={(e) => setForm({ ...form, term: e.target.value })}
              />
            </div>
            <div className="col-span-full flex items-center gap-4">
              <Button type="submit" disabled={createMutation.isPending}>
                Add fee structure
              </Button>
              {formError && <p className="text-sm text-destructive">{formError}</p>}
            </div>
          </form>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>All fee structures</CardTitle>
        </CardHeader>
        <CardContent>
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Name</TableHead>
                <TableHead>Amount</TableHead>
                <TableHead>Due date</TableHead>
                <TableHead>Class</TableHead>
                <TableHead></TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {feeStructures?.map((fs) => (
                <TableRow key={fs.id}>
                  <TableCell>{fs.name}</TableCell>
                  <TableCell>{fs.amount}</TableCell>
                  <TableCell>{fs.due_date}</TableCell>
                  <TableCell>{fs.school_class ? classes?.find((c) => c.id === fs.school_class)?.name : "School-wide"}</TableCell>
                  <TableCell>
                    <Button
                      size="sm"
                      variant="outline"
                      disabled={generateMutation.isPending}
                      onClick={() => generateMutation.mutate(fs.id)}
                    >
                      Generate invoices
                    </Button>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Collection report</CardTitle>
        </CardHeader>
        <CardContent className="flex flex-col gap-4">
          <div className="flex items-center gap-4">
            <Select value={reportFeeStructure} onValueChange={(v) => setReportFeeStructure(v as string)}>
              <SelectTrigger className="w-64">
                <SelectValue placeholder="Select a fee structure">
                  {feeStructures?.find((fs) => String(fs.id) === reportFeeStructure)?.name}
                </SelectValue>
              </SelectTrigger>
              <SelectContent>
                {feeStructures?.map((fs) => (
                  <SelectItem key={fs.id} value={String(fs.id)}>
                    {fs.name}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
            {reportFeeStructureId && (
              <Button
                variant="outline"
                size="sm"
                onClick={() =>
                  downloadFile(
                    `/finance/reports/collection/export/?fee_structure=${reportFeeStructureId}`,
                    `fee-collection-report-${reportFeeStructureId}.csv`
                  )
                }
              >
                Export CSV
              </Button>
            )}
          </div>

          {report && (
            <>
              <p className="text-sm text-muted-foreground">
                Due: {report.summary.total_due} · Paid: {report.summary.total_paid} · Outstanding:{" "}
                {report.summary.total_outstanding}
              </p>
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Student</TableHead>
                    <TableHead>Due</TableHead>
                    <TableHead>Paid</TableHead>
                    <TableHead>Status</TableHead>
                    <TableHead>Receipt</TableHead>
                    <TableHead>Record payment</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {report.rows.map((row) => (
                    <TableRow key={row.student_id}>
                      <TableCell>{row.student_name}</TableCell>
                      <TableCell>{row.amount_due}</TableCell>
                      <TableCell>{row.amount_paid}</TableCell>
                      <TableCell>
                        <StatusBadge tone={row.status === "paid" ? "success" : row.status === "partial" ? "warning" : "danger"}>
                          {row.status}
                        </StatusBadge>
                      </TableCell>
                      <TableCell>
                        {row.status !== "unpaid" &&
                          (() => {
                            const invoice = reportInvoices?.find((inv) => inv.student === row.student_id);
                            if (!invoice) return null;
                            return (
                              <Button
                                size="sm"
                                variant="outline"
                                onClick={() => downloadFile(`/invoices/${invoice.id}/receipt/`, `receipt-${invoice.id}.pdf`)}
                              >
                                Download
                              </Button>
                            );
                          })()}
                      </TableCell>
                      <TableCell>
                        {row.status !== "paid" && (
                          <form
                            className="flex items-center gap-2"
                            onSubmit={(e) => {
                              e.preventDefault();
                              const amount = payAmount[row.student_id];
                              const invoice = reportInvoices?.find((inv) => inv.student === row.student_id);
                              if (!amount || !invoice) {
                                setPayError("Could not find that student's invoice.");
                                return;
                              }
                              payMutation.mutate({
                                invoice: invoice.id,
                                amount,
                                paid_on: todayIso(),
                                method: (payMethod[row.student_id] ?? "cash") as (typeof METHODS)[number]["value"],
                              });
                            }}
                          >
                            <Input
                              type="number"
                              step="0.01"
                              placeholder="Amount"
                              className="w-24"
                              value={payAmount[row.student_id] ?? ""}
                              onChange={(e) =>
                                setPayAmount({ ...payAmount, [row.student_id]: e.target.value })
                              }
                            />
                            <Select
                              value={payMethod[row.student_id] ?? "cash"}
                              onValueChange={(v) =>
                                setPayMethod({ ...payMethod, [row.student_id]: v as string })
                              }
                            >
                              <SelectTrigger className="w-32">
                                <SelectValue>
                                  {METHODS.find((m) => m.value === (payMethod[row.student_id] ?? "cash"))?.label}
                                </SelectValue>
                              </SelectTrigger>
                              <SelectContent>
                                {METHODS.map((m) => (
                                  <SelectItem key={m.value} value={m.value}>
                                    {m.label}
                                  </SelectItem>
                                ))}
                              </SelectContent>
                            </Select>
                            <Button type="submit" size="sm" disabled={payMutation.isPending}>
                              Pay
                            </Button>
                          </form>
                        )}
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
              {payError && <p className="text-sm text-destructive">{payError}</p>}
            </>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
