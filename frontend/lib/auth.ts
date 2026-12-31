import { apiClient, clearTokens, getRefreshToken, setTokens } from "./api-client";

export type Role = "school_admin" | "teacher" | "student" | "parent";

export interface CurrentUser {
  id: number;
  email: string;
  first_name: string;
  last_name: string;
  role: Role;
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
  school_admin: "/school-admin",
  teacher: "/teacher",
  student: "/student",
  parent: "/parent",
};

export function requestPasswordReset(email: string) {
  return apiClient.request<void>("/auth/password-reset/", {
    method: "POST",
    body: JSON.stringify({ email }),
    auth: false,
  });
}

export function confirmPasswordReset(uid: string, token: string, newPassword: string) {
  return apiClient.request<void>("/auth/password-reset/confirm/", {
    method: "POST",
    body: JSON.stringify({ uid, token, new_password: newPassword }),
    auth: false,
  });
}
