import { apiClient } from "../api-client";

export interface FeeStructure {
  id: number;
  school: number;
  academic_year: number;
  school_class: number | null;
  name: string;
  amount: string;
  due_date: string;
  term: string;
}

export type InvoiceStatus = "unpaid" | "partial" | "paid";

export interface Invoice {
  id: number;
  school: number;
  student: number;
  fee_structure: number;
  amount_due: string;
  amount_paid: string;
  status: InvoiceStatus;
  due_date: string;
}

export interface Payment {
  id: number;
  school: number;
  invoice: number;
  amount: string;
  paid_on: string;
  method: "cash" | "bank" | "mobile_money" | "card";
  reference_no: string;
  recorded_by: number | null;
}

export interface CollectionReportRow {
  student_id: number;
  student_name: string;
  fee_structure: string;
  amount_due: number;
  amount_paid: number;
  status: InvoiceStatus;
}

export interface CollectionReport {
  rows: CollectionReportRow[];
  summary: { total_due: number; total_paid: number; total_outstanding: number };
}

export const listFeeStructures = () => apiClient.request<FeeStructure[]>("/fee-structures/");

export const createFeeStructure = (data: {
  academic_year: number;
  school_class?: number | null;
  name: string;
  amount: string;
  due_date: string;
  term?: string;
}) =>
  apiClient.request<FeeStructure>("/fee-structures/", { method: "POST", body: JSON.stringify(data) });

export const generateInvoices = (feeStructureId: number) =>
  apiClient.request<Invoice[]>("/invoices/generate/", {
    method: "POST",
    body: JSON.stringify({ fee_structure: feeStructureId }),
  });

export const listInvoices = (feeStructureId?: number) =>
  apiClient.request<Invoice[]>(feeStructureId ? `/invoices/?fee_structure=${feeStructureId}` : "/invoices/");

export const getMyInvoices = () => apiClient.request<Invoice[]>("/invoices/me/");

export const getStudentInvoices = (studentId: number) =>
  apiClient.request<Invoice[]>(`/invoices/student/${studentId}/`);

export const listPayments = (invoiceId: number) =>
  apiClient.request<Payment[]>(`/payments/?invoice=${invoiceId}`);

export const recordPayment = (data: {
  invoice: number;
  amount: string;
  paid_on: string;
  method: Payment["method"];
  reference_no?: string;
}) => apiClient.request<Payment>("/payments/", { method: "POST", body: JSON.stringify(data) });

export const getCollectionReport = (feeStructureId: number) =>
  apiClient.request<CollectionReport>(`/finance/reports/collection/?fee_structure=${feeStructureId}`);
