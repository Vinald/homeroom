"use client";

import { useEffect } from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { HelpCircle } from "lucide-react";
import { Button } from "@/components/ui/button";
import { ThemeToggle } from "@/components/theme-toggle";
import { useProductTour } from "@/components/product-tour";
import { logout } from "@/lib/auth";
import { useCurrentUser } from "@/lib/hooks";
import { getAccessToken } from "@/lib/api-client";

const NAV_LINKS: Record<string, { href: string; label: string }[]> = {
  platform_admin: [
    { href: "/platform-admin", label: "Schools" },
    { href: "/platform-admin/assistant", label: "Ask AI" },
  ],
  school_admin: [
    { href: "/school-admin", label: "Overview" },
    { href: "/school-admin/students", label: "Students" },
    { href: "/school-admin/teachers", label: "Teachers" },
    { href: "/school-admin/classes", label: "Classes" },
    { href: "/school-admin/subjects", label: "Subjects" },
    { href: "/school-admin/enrollments", label: "Enrollments" },
    { href: "/school-admin/attendance", label: "Attendance" },
    { href: "/school-admin/exams", label: "Exams" },
    { href: "/school-admin/fees", label: "Fees" },
    { href: "/school-admin/website", label: "Website" },
    { href: "/school-admin/billing", label: "Billing" },
    { href: "/school-admin/assistant", label: "Ask AI" },
  ],
  teacher: [
    { href: "/teacher", label: "Attendance" },
    { href: "/teacher/grades", label: "Grades" },
  ],
  student: [
    { href: "/student", label: "Attendance" },
    { href: "/student/grades", label: "Report card" },
    { href: "/student/fees", label: "Fees" },
  ],
  parent: [
    { href: "/parent", label: "Attendance" },
    { href: "/parent/grades", label: "Report card" },
    { href: "/parent/fees", label: "Fees" },
    { href: "/parent/announcements", label: "Announcements" },
  ],
};

export default function DashboardLayout({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const pathname = usePathname();
  const { data: user, isLoading, isError } = useCurrentUser();
  const { element: tour, start: startTour } = useProductTour(user?.role);

  useEffect(() => {
    if (!getAccessToken() || isError) {
      router.replace("/login");
    }
  }, [isError, router]);

  async function handleLogout() {
    await logout();
    router.replace("/login");
  }

  if (isLoading || !user) {
    return <div className="flex flex-1 items-center justify-center p-6">Loading...</div>;
  }

  return (
    <div className="flex flex-1 flex-col">
      {tour}
      <header className="flex items-center justify-between border-b px-6 py-4">
        <div data-tour="user-info">
          <p className="font-medium">{user.email}</p>
          <p className="text-sm text-muted-foreground">
            {user.role.replace("_", " ")}
            {user.school_name ? ` · ${user.school_name}` : ""}
          </p>
        </div>
        <div className="flex items-center gap-3">
          <Button variant="outline" size="icon" aria-label="Replay tour" onClick={startTour}>
            <HelpCircle className="h-4 w-4" />
          </Button>
          <div data-tour="theme-toggle">
            <ThemeToggle />
          </div>
          <Button variant="outline" onClick={handleLogout}>
            Log out
          </Button>
        </div>
      </header>
      {NAV_LINKS[user.role] && (
        <nav className="flex gap-4 border-b px-6 text-sm">
          {NAV_LINKS[user.role].map((link) => (
            <Link
              key={link.href}
              href={link.href}
              className={
                pathname === link.href
                  ? "border-b-2 border-primary py-2 font-medium text-foreground"
                  : "border-b-2 border-transparent py-2 text-muted-foreground hover:text-foreground"
              }
            >
              {link.label}
            </Link>
          ))}
        </nav>
      )}
      <main className="flex-1 p-6">{children}</main>
    </div>
  );
}
