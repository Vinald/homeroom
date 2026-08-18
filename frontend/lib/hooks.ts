"use client";

import { useQuery } from "@tanstack/react-query";
import { getAccessToken } from "./api-client";
import { getCurrentUser } from "./auth";

export function useCurrentUser() {
  return useQuery({
    queryKey: ["current-user"],
    queryFn: getCurrentUser,
    enabled: !!getAccessToken(),
    retry: false,
  });
}
