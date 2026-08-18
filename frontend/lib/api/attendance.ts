import { apiClient } from "../api-client";

export interface AttendanceSection {
  id: number;
  name: string;
  school_class: string;
}

export interface RosterEntry {
  student_id: number;
  name: string;
  admission_no: string;
}

export type AttendanceStatus = "present" | "absent" | "late" | "excused";

export interface AttendanceRecord {
  id: number;
  school: number;
  student: number;
  section: number;
  date: string;
  status: AttendanceStatus;
  marked_by: number | null;
  remarks: string;
}

export interface SectionReportRow {
  student_id: number;
  student_name: string;
  total_days: number;
  present_days: number;
  attendance_percent: number | null;
}

export const listMySections = () =>
  apiClient.request<AttendanceSection[]>("/attendance/my-sections/");

export const listRoster = (sectionId: number) =>
  apiClient.request<RosterEntry[]>(`/attendance/section/${sectionId}/roster/`);

export const listAttendanceForSectionDate = (sectionId: number, date: string) =>
  apiClient.request<AttendanceRecord[]>(
    `/attendance/?section=${sectionId}&date=${date}`
  );

export interface BulkAttendanceEntry {
  student: number;
  status: AttendanceStatus;
  remarks?: string;
}

export const submitBulkAttendance = (data: {
  section: number;
  date: string;
  records: BulkAttendanceEntry[];
}) =>
  apiClient.request<AttendanceRecord[]>("/attendance/bulk/", {
    method: "POST",
    body: JSON.stringify(data),
  });

export const getStudentAttendanceHistory = (studentId: number) =>
  apiClient.request<AttendanceRecord[]>(`/attendance/student/${studentId}/`);

export const getMyAttendance = () => apiClient.request<AttendanceRecord[]>("/attendance/me/");

export const getSectionReport = (sectionId: number) =>
  apiClient.request<SectionReportRow[]>(`/attendance/reports/section/${sectionId}/`);
