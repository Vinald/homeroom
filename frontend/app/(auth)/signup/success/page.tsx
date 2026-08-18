"use client";

import { useRouter } from "next/navigation";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

export default function SignupSuccessPage() {
  const router = useRouter();

  return (
    <main className="flex flex-1 items-center justify-center p-6">
      <Card className="w-full max-w-md text-center">
        <CardHeader>
          <CardTitle>You&apos;re all set</CardTitle>
        </CardHeader>
        <CardContent className="flex flex-col gap-4">
          <p className="text-sm text-muted-foreground">
            Your school has been created. Sign in with the admin email and password you just chose to
            start adding students, teachers, and classes.
          </p>
          <Button onClick={() => router.push("/login")}>Sign in</Button>
        </CardContent>
      </Card>
    </main>
  );
}
