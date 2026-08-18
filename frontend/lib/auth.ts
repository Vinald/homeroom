import { apiClient, clearTokens, getRefreshToken, setTokens } from "./api-client";

export type Role = "platform_admin" | "school_admin" | "teacher" | "student" | "parent";

export interface CurrentUser {
  id: number;
  email: string;
  first_name: string;
  last_name: string;
  role: Role;
  school_id: number | null;
  school_name: string | null;
  school_subdomain: string | null;
}

export async function login(email: string, password: string) {
  const { access, refresh } = await apiClient.request<{ access: string; refresh: string }>(
    "/auth/login/",
    { method: "POST", body: JSON.stringify({ email, password }), auth: false }
  );
  setTokens(access, refresh);
}

export async function logout() {
  const refresh = getRefreshToken();
  if (refresh) {
    await apiClient
      .request("/auth/logout/", { method: "POST", body: JSON.stringify({ refresh }) })
      .catch(() => {});
  }
  clearTokens();
}

export function getCurrentUser() {
  return apiClient.request<CurrentUser>("/auth/me/");
}

export const roleDashboardPath: Record<Role, string> = {
  platform_admin: "/platform-admin",
  school_admin: "/school-admin",
  teacher: "/teacher",
  student: "/student",
  parent: "/parent",
};
