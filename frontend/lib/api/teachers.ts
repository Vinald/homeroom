import { apiClient } from "../api-client";
import type { Teacher } from "./types";

export const listTeachers = () => apiClient.request<Teacher[]>("/teachers/");

export interface CreateTeacherInput {
  email?: string;
  first_name?: string;
  last_name?: string;
  phone?: string;
  hire_date?: string | null;
}

export const createTeacher = (data: CreateTeacherInput) =>
  apiClient.request<Teacher>("/teachers/", { method: "POST", body: JSON.stringify(data) });
