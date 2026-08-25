import { apiClient } from "../api-client";

export interface AssistantResponse {
  answer: string;
  pending_action: unknown | null;
}

export const askAssistant = (question: string, pendingAction?: unknown) =>
  apiClient.request<AssistantResponse>("/assistant/ask/", {
    method: "POST",
    body: JSON.stringify(
      pendingAction !== undefined && pendingAction !== null
        ? { question, pending_action: pendingAction }
        : { question }
    ),
  });
