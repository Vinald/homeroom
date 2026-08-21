import { apiClient } from "../api-client";

export interface DashboardSummary {
  attendance_percent: number | null;
  grade_average: number | null;
  fee_collection: {
    total_due: number;
    total_paid: number;
    total_outstanding: number;
    collection_percent: number | null;
  };
}

export const getDashboardSummary = () => apiClient.request<DashboardSummary>("/dashboard/summary/");
