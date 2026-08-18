"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { getAccessToken } from "@/lib/api-client";
import { getCurrentUser, roleDashboardPath } from "@/lib/auth";

export default function Home() {
  const router = useRouter();

  useEffect(() => {
    if (!getAccessToken()) {
      router.replace("/login");
      return;
    }
    getCurrentUser()
      .then((me) => router.replace(roleDashboardPath[me.role]))
      .catch(() => router.replace("/login"));
  }, [router]);

  return <div className="flex flex-1 items-center justify-center p-6">Loading...</div>;
}
