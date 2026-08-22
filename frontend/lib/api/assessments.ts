import { apiClient } from "../api-client";

export interface Exam {
  id: number;
  school: number;
  academic_year: number;
  name: string;
  term: string;
  start_date: string;
  end_date: string;
}

export interface Grade {
  id: number;
  school: number;
  exam: number;
  student: number;
  subject: number;
  score: string;
  max_score: string;
  remarks: string;
  entered_by: number | null;
}

export interface ReportCardExam {
  exam: string;
  term: string;
  start_date: string;
  subjects: { subject: string; score: string; max_score: string }[];
}

export interface ReportCard {
  student_id: number;
  student_name: string;
  exams: ReportCardExam[];
  attendance: {
    total_days: number;
    present_days: number;
    attendance_percent: number | null;
  };
}

export const listExams = () => apiClient.request<Exam[]>("/exams/");

export const createExam = (data: {
  academic_year: number;
  name: string;
  term: string;
  start_date: string;
  end_date: string;
}) => apiClient.request<Exam>("/exams/", { method: "POST", body: JSON.stringify(data) });

export const listGradesForExamSubject = (examId: number, subjectId: number) =>
  apiClient.request<Grade[]>(`/grades/?exam=${examId}&subject=${subjectId}`);

export interface BulkGradeEntry {
  student: number;
  score: number;
  remarks?: string;
}

export const submitBulkGrades = (data: {
  exam: number;
  section: number;
  subject: number;
  max_score: number;
  records: BulkGradeEntry[];
}) =>
  apiClient.request<Grade[]>("/grades/bulk/", {
    method: "POST",
    body: JSON.stringify(data),
  });

export const getReportCard = (studentId: number, academicYearId?: number) =>
  apiClient.request<ReportCard>(
    `/report-cards/student/${studentId}/${academicYearId ? `?academic_year=${academicYearId}` : ""}`
  );

export const getMyReportCard = (academicYearId?: number) =>
  apiClient.request<ReportCard>(
    `/report-cards/me/${academicYearId ? `?academic_year=${academicYearId}` : ""}`
  );
