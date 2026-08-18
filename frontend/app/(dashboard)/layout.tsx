"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { Button } from "@/components/ui/button";
import { logout } from "@/lib/auth";
import { useCurrentUser } from "@/lib/hooks";
import { getAccessToken } from "@/lib/api-client";

export default function DashboardLayout({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const { data: user, isLoading, isError } = useCurrentUser();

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
      <header className="flex items-center justify-between border-b px-6 py-4">
        <div>
          <p className="font-medium">{user.email}</p>
          <p className="text-sm text-muted-foreground">
            {user.role.replace("_", " ")}
            {user.school_name ? ` · ${user.school_name}` : ""}
          </p>
        </div>
        <Button variant="outline" onClick={handleLogout}>
          Log out
        </Button>
      </header>
      <main className="flex-1 p-6">{children}</main>
    </div>
  );
}
