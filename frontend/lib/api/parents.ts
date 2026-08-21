import { apiClient } from "../api-client";
import type { Student } from "./types";

export const getMyChildren = () => apiClient.request<Student[]>("/parents/me/children/");
