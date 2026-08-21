"use client";

import { useQuery } from "@tanstack/react-query";
import { getAccessToken } from "./api-client";
import { getCurrentUser } from "./auth";
import { getMyChildren } from "./api/parents";

export function useCurrentUser() {
  return useQuery({
    queryKey: ["current-user"],
    queryFn: getCurrentUser,
    enabled: !!getAccessToken(),
    retry: false,
  });
}

export function useMyChildren() {
  return useQuery({ queryKey: ["my-children"], queryFn: getMyChildren });
}
