import { apiClient } from "../api-client";

export interface Plan {
  id: number;
  name: string;
  slug: string;
  price: string;
  billing_interval: "monthly" | "yearly";
  student_limit: number | null;
  features: string[];
}

export type SubscriptionStatus = "incomplete" | "trialing" | "active" | "past_due" | "cancelled";

export interface Subscription {
  id: number;
  school: number;
  school_name: string;
  plan: Plan;
  status: SubscriptionStatus;
  current_period_end: string | null;
  created_at: string;
}

export interface SignupPayload {
  school_name: string;
  subdomain: string;
  admin_first_name: string;
  admin_last_name?: string;
  admin_email: string;
  admin_password: string;
  plan: string;
}

export interface SignupResult {
  school: { id: number; name: string; subdomain: string };
  checkout_url: string | null;
}

export const getPlans = () => apiClient.request<Plan[]>("/plans/", { auth: false });

export const signup = (data: SignupPayload) =>
  apiClient.request<SignupResult>("/signup/", { method: "POST", body: JSON.stringify(data), auth: false });

export const getMySubscription = () => apiClient.request<Subscription>("/subscription/");

export const getSchoolSubscription = (schoolId: number) =>
  apiClient.request<Subscription>(`/schools/${schoolId}/subscription/`);

export const updateSchoolSubscription = (schoolId: number, data: { plan?: number; status?: SubscriptionStatus }) =>
  apiClient.request<Subscription>(`/schools/${schoolId}/subscription/`, {
    method: "PATCH",
    body: JSON.stringify(data),
  });
