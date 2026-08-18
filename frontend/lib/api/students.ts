import { apiClient } from "../api-client";
import type { ImportResult, Student } from "./types";

export const listStudents = () => apiClient.request<Student[]>("/students/");

export interface CreateStudentInput {
  email?: string;
  first_name?: string;
  last_name?: string;
  admission_no: string;
  date_of_birth?: string | null;
  gender?: string;
}

export const createStudent = (data: CreateStudentInput) =>
  apiClient.request<Student>("/students/", { method: "POST", body: JSON.stringify(data) });

export const importStudentsCsv = (file: File) => {
  const formData = new FormData();
  formData.append("file", file);
  return apiClient.request<ImportResult<Student>>("/students/import/", {
    method: "POST",
    body: formData,
  });
};
