export interface Person {
  id: number;
  user_id: number;
  email: string;
  first_name: string;
  last_name: string;
  is_active: boolean;
  temporary_password: string | null;
}

export interface Student extends Person {
  admission_no: string;
  date_of_birth: string | null;
  gender: string;
  enrollment_date: string | null;
}

export interface Teacher extends Person {
  phone: string;
  hire_date: string | null;
}

export interface AcademicYear {
  id: number;
  school: number;
  name: string;
  start_date: string;
  end_date: string;
  is_current: boolean;
}

export interface SchoolClass {
  id: number;
  school: number;
  academic_year: number;
  name: string;
}

export interface Section {
  id: number;
  school: number;
  school_class: number;
  name: string;
  homeroom_teacher: number | null;
}

export interface Subject {
  id: number;
  school: number;
  name: string;
  code: string;
}

export interface Enrollment {
  id: number;
  school: number;
  student: number;
  section: number;
  academic_year: number;
  enrolled_on: string;
  status: "active" | "transferred" | "graduated";
}

export interface ImportResult<T> {
  created: T[];
  errors: { row: number; errors: unknown }[];
}
