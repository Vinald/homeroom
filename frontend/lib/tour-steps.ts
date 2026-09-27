export type TourStep = {
  /** CSS selector for the element to highlight, or null for a centered welcome/closing card. */
  target: string | null;
  title: string;
  body: string;
};

const THEME_TOGGLE_STEP: TourStep = {
  target: '[data-tour="theme-toggle"]',
  title: "Light or dark, your call",
  body: "Switch between light and dark mode any time — your choice is remembered.",
};

const ASK_AI_STEP = (href: string): TourStep => ({
  target: `nav a[href="${href}"]`,
  title: "Ask AI",
  body: "Ask plain-English questions about attendance or fees, or say \"create a school\" to walk through adding one.",
});

export const TOUR_STEPS: Record<string, TourStep[]> = {
  platform_admin: [
    {
      target: null,
      title: "Welcome to Homeroom",
      body: "Here's a quick look at what you can do as a platform admin.",
    },
    {
      target: 'nav a[href="/platform-admin"]',
      title: "Schools",
      body: "See every school on the platform, its subscription plan, and how many students it has.",
    },
    ASK_AI_STEP("/platform-admin/assistant"),
    {
      target: '[data-tour="user-info"]',
      title: "Your account",
      body: "Your email and role are always shown here, with sign-out right next to it.",
    },
    THEME_TOGGLE_STEP,
  ],
  school_admin: [
    {
      target: null,
      title: "Welcome to Homeroom",
      body: "Here's a quick tour of your school's dashboard.",
    },
    { target: 'nav a[href="/school-admin"]', title: "Overview", body: "A snapshot of your school's key numbers." },
    {
      target: 'nav a[href="/school-admin/students"]',
      title: "Students",
      body: "Manage student records and profiles.",
    },
    {
      target: 'nav a[href="/school-admin/teachers"]',
      title: "Teachers",
      body: "Manage teaching staff and their subject assignments.",
    },
    {
      target: 'nav a[href="/school-admin/classes"]',
      title: "Classes",
      body: "Set up classes and sections for the school year.",
    },
    {
      target: 'nav a[href="/school-admin/subjects"]',
      title: "Subjects",
      body: "Manage the subjects taught at your school.",
    },
    {
      target: 'nav a[href="/school-admin/enrollments"]',
      title: "Enrollments",
      body: "Enroll students into sections, individually or in bulk.",
    },
    {
      target: 'nav a[href="/school-admin/attendance"]',
      title: "Attendance",
      body: "Review attendance records across the school.",
    },
    { target: 'nav a[href="/school-admin/exams"]', title: "Exams", body: "Track exams and student grades." },
    {
      target: 'nav a[href="/school-admin/fees"]',
      title: "Fees",
      body: "Set up fee structures and track invoices and payments.",
    },
    {
      target: 'nav a[href="/school-admin/website"]',
      title: "Website",
      body: "Edit the public website visitors see for your school.",
    },
    {
      target: 'nav a[href="/school-admin/billing"]',
      title: "Billing",
      body: "Manage your school's own subscription with Homeroom.",
    },
    ASK_AI_STEP("/school-admin/assistant"),
    THEME_TOGGLE_STEP,
  ],
  teacher: [
    { target: null, title: "Welcome to Homeroom", body: "Here's what you can do from your dashboard." },
    { target: 'nav a[href="/teacher"]', title: "Attendance", body: "Mark and review attendance for your classes." },
    { target: 'nav a[href="/teacher/grades"]', title: "Grades", body: "Enter and review grades for your students." },
    THEME_TOGGLE_STEP,
  ],
  student: [
    { target: null, title: "Welcome to Homeroom", body: "Here's what you can do from your dashboard." },
    { target: 'nav a[href="/student"]', title: "Attendance", body: "See your own attendance record." },
    {
      target: 'nav a[href="/student/grades"]',
      title: "Report card",
      body: "View your grades and exam results.",
    },
    { target: 'nav a[href="/student/fees"]', title: "Fees", body: "Check your fee invoices and payment status." },
    THEME_TOGGLE_STEP,
  ],
  parent: [
    { target: null, title: "Welcome to Homeroom", body: "Here's what you can do from your dashboard." },
    { target: 'nav a[href="/parent"]', title: "Attendance", body: "See your child's attendance record." },
    {
      target: 'nav a[href="/parent/grades"]',
      title: "Report card",
      body: "View your child's grades and exam results.",
    },
    { target: 'nav a[href="/parent/fees"]', title: "Fees", body: "Check your child's fee invoices and payments." },
    {
      target: 'nav a[href="/parent/announcements"]',
      title: "Announcements",
      body: "Catch up on announcements from your child's school.",
    },
    THEME_TOGGLE_STEP,
  ],
};
