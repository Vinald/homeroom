import { apiClient } from "../api-client";
import type { SubscriptionStatus } from "./billing";

export interface School {
  id: number;
  name: string;
  subdomain: string;
  custom_domain: string | null;
  logo: string | null;
  theme_primary_color: string;
  theme_secondary_color: string;
  is_active: boolean;
  created_at: string;
  subscription_status: SubscriptionStatus | null;
  plan_name: string | null;
  student_count: number;
}

export interface MySchool {
  id: number;
  name: string;
  subdomain: string;
  logo: string | null;
  theme_primary_color: string;
  theme_secondary_color: string;
}

export const listSchools = () => apiClient.request<School[]>("/schools/");

export const getSchool = (id: number) => apiClient.request<School>(`/schools/${id}/`);

export const suspendSchool = (id: number) =>
  apiClient.request<School>(`/schools/${id}/suspend/`, { method: "POST" });

export const activateSchool = (id: number) =>
  apiClient.request<School>(`/schools/${id}/activate/`, { method: "POST" });

export const getMySchool = () => apiClient.request<MySchool>("/schools/me/");

export const updateMySchool = (data: { logo?: File; theme_primary_color?: string; theme_secondary_color?: string }) => {
  const formData = new FormData();
  if (data.logo) formData.append("logo", data.logo);
  if (data.theme_primary_color !== undefined) formData.append("theme_primary_color", data.theme_primary_color);
  if (data.theme_secondary_color !== undefined)
    formData.append("theme_secondary_color", data.theme_secondary_color);
  return apiClient.request<MySchool>("/schools/me/", { method: "PATCH", body: formData });
};
