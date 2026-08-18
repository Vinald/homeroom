import { apiClient } from "../api-client";
import type { SubscriptionStatus } from "./billing";

export interface School {
  id: number;
  name: string;
  subdomain: string;
  custom_domain: string | null;
  theme_primary_color: string;
  theme_secondary_color: string;
  is_active: boolean;
  created_at: string;
  subscription_status: SubscriptionStatus | null;
  plan_name: string | null;
  student_count: number;
}

export const listSchools = () => apiClient.request<School[]>("/schools/");

export const getSchool = (id: number) => apiClient.request<School>(`/schools/${id}/`);

export const suspendSchool = (id: number) =>
  apiClient.request<School>(`/schools/${id}/suspend/`, { method: "POST" });

export const activateSchool = (id: number) =>
  apiClient.request<School>(`/schools/${id}/activate/`, { method: "POST" });
