"use client";

import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { errorMessage } from "@/lib/api-client";
import { askAssistant } from "@/lib/api/assistant";

interface ChatMessage {
  role: "user" | "assistant";
  content: string;
}

export function AssistantChat() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [question, setQuestion] = useState("");
  const [pendingAction, setPendingAction] = useState<unknown | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleAsk() {
    const trimmed = question.trim();
    if (!trimmed || loading) return;

    setMessages((prev) => [...prev, { role: "user", content: trimmed }]);
    setQuestion("");
    setError(null);
    setLoading(true);
    try {
      const { answer, pending_action } = await askAssistant(trimmed, pendingAction);
      setMessages((prev) => [...prev, { role: "assistant", content: answer }]);
      setPendingAction(pending_action);
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="mx-auto flex max-w-2xl flex-col gap-4">
      <Card>
        <CardHeader>
          <CardTitle>Ask AI</CardTitle>
        </CardHeader>
        <CardContent className="flex flex-col gap-4">
          <div className="flex flex-col gap-3">
            {messages.length === 0 && (
              <p className="text-sm text-muted-foreground">
                Ask about attendance or fee collection — e.g. &ldquo;which sections have
                attendance below 80%?&rdquo; or &ldquo;who has outstanding fees?&rdquo; — or say
                &ldquo;create a school&rdquo; to add a new one.
              </p>
            )}
            {messages.map((message, i) => (
              <div
                key={i}
                className={
                  message.role === "user"
                    ? "self-end whitespace-pre-wrap rounded-lg bg-primary px-3 py-2 text-sm text-primary-foreground"
                    : "self-start whitespace-pre-wrap rounded-lg bg-muted px-3 py-2 text-sm"
                }
              >
                {message.content}
              </div>
            ))}
            {loading && <p className="text-sm text-muted-foreground">Thinking…</p>}
          </div>
          {pendingAction != null && !loading && (
            <p className="text-xs text-muted-foreground">
              Waiting for your reply above — or type &ldquo;cancel&rdquo; to stop.
            </p>
          )}
          {error && <p className="text-sm text-destructive">{error}</p>}
          <div className="flex gap-2">
            <textarea
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter" && !e.shiftKey) {
                  e.preventDefault();
                  handleAsk();
                }
              }}
              placeholder="Ask a question..."
              rows={2}
              className="h-16 w-full min-w-0 resize-none rounded-lg border border-input bg-transparent px-2.5 py-1.5 text-sm outline-none placeholder:text-muted-foreground focus-visible:border-ring focus-visible:ring-3 focus-visible:ring-ring/50"
            />
            <Button onClick={handleAsk} disabled={loading || !question.trim()}>
              Send
            </Button>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
