import { apiClient } from "../api-client";
import type { AcademicYear, Enrollment, SchoolClass, Section, Subject } from "./types";

export const listAcademicYears = () => apiClient.request<AcademicYear[]>("/academic-years/");

export const createAcademicYear = (data: {
  name: string;
  start_date: string;
  end_date: string;
  is_current?: boolean;
}) => apiClient.request<AcademicYear>("/academic-years/", { method: "POST", body: JSON.stringify(data) });

export const listClasses = () => apiClient.request<SchoolClass[]>("/classes/");

export const createClass = (data: { academic_year: number; name: string }) =>
  apiClient.request<SchoolClass>("/classes/", { method: "POST", body: JSON.stringify(data) });

export const listSections = (classId: number) =>
  apiClient.request<Section[]>(`/classes/${classId}/sections/`);

export const listAllSections = () => apiClient.request<Section[]>("/sections/");

export const createSection = (classId: number, data: { name: string }) =>
  apiClient.request<Section>(`/classes/${classId}/sections/`, {
    method: "POST",
    body: JSON.stringify(data),
  });

export const listSubjects = () => apiClient.request<Subject[]>("/subjects/");

export const createSubject = (data: { name: string; code: string }) =>
  apiClient.request<Subject>("/subjects/", { method: "POST", body: JSON.stringify(data) });

export const assignTeacher = (sectionId: number, data: { subject: number; teacher: number }) =>
  apiClient.request(`/sections/${sectionId}/assign-teacher/`, {
    method: "POST",
    body: JSON.stringify(data),
  });

export const listEnrollments = () => apiClient.request<Enrollment[]>("/enrollments/");

export const createEnrollment = (data: {
  student: number;
  section: number;
  academic_year: number;
}) => apiClient.request<Enrollment>("/enrollments/", { method: "POST", body: JSON.stringify(data) });

// "My sections" / roster: shared by any teacher-facing feature (attendance,
// grades, ...) that needs "which classes are mine" and "who's in this one".

export interface TeachingSection {
  id: number;
  name: string;
  school_class: string;
}

export interface RosterEntry {
  student_id: number;
  name: string;
  admission_no: string;
}

export const listMySections = () => apiClient.request<TeachingSection[]>("/my-sections/");

export const listSectionRoster = (sectionId: number) =>
  apiClient.request<RosterEntry[]>(`/sections/${sectionId}/roster/`);
