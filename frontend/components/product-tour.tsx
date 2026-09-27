"use client";

import { useCallback, useEffect, useState, useSyncExternalStore } from "react";
import { X } from "lucide-react";
import { Button } from "@/components/ui/button";
import { TOUR_STEPS, type TourStep } from "@/lib/tour-steps";

const STORAGE_PREFIX = "homeroom-tour-done:";

function tourStorageKey(role: string) {
  return `${STORAGE_PREFIX}${role}`;
}

function hasCompletedTour(role: string) {
  try {
    return localStorage.getItem(tourStorageKey(role)) === "1";
  } catch {
    return true;
  }
}

function markTourCompleted(role: string) {
  try {
    localStorage.setItem(tourStorageKey(role), "1");
  } catch {
    // Best-effort — a private-browsing tab just re-shows the tour next visit.
  }
}

const noopSubscribe = () => () => {};

/** Renders nothing itself; call `useProductTour(role)` and mount the returned element. */
export function useProductTour(role: string | undefined) {
  // Reads localStorage (a browser-only external system) without setState-in-effect:
  // the server snapshot assumes "already completed" so nothing flashes before hydration.
  const completedBeforeThisSession = useSyncExternalStore(
    noopSubscribe,
    () => (role ? hasCompletedTour(role) : true),
    () => true
  );
  const [override, setOverride] = useState<"shown" | "hidden" | null>(null);

  const shouldShow = override ? override === "shown" : !completedBeforeThisSession;
  const start = useCallback(() => setOverride("shown"), []);
  const stop = useCallback(() => {
    setOverride("hidden");
    if (role) markTourCompleted(role);
  }, [role]);

  const element =
    role && TOUR_STEPS[role] && shouldShow ? <ProductTour steps={TOUR_STEPS[role]} onDone={stop} /> : null;

  return { element, start };
}

type Rect = { top: number; left: number; width: number; height: number };

function measure(selector: string | null): Rect | null {
  if (!selector) return null;
  const el = document.querySelector(selector);
  if (!el) return null;
  const r = el.getBoundingClientRect();
  return { top: r.top, left: r.left, width: r.width, height: r.height };
}

function ProductTour({ steps, onDone }: { steps: TourStep[]; onDone: () => void }) {
  const [index, setIndex] = useState(0);
  const [rect, setRect] = useState<Rect | null>(null);
  const step = steps[index];

  useEffect(() => {
    function reposition() {
      setRect(measure(step.target));
    }
    if (step.target) {
      document.querySelector(step.target)?.scrollIntoView({ block: "center", behavior: "smooth" });
    }
    reposition();
    window.addEventListener("resize", reposition);
    window.addEventListener("scroll", reposition, true);
    return () => {
      window.removeEventListener("resize", reposition);
      window.removeEventListener("scroll", reposition, true);
    };
  }, [step.target]);

  const isLast = index === steps.length - 1;
  const padding = 6;

  const cardPosition = (() => {
    if (!rect) {
      return { top: "50%", left: "50%", transform: "translate(-50%, -50%)" } as const;
    }
    const spaceBelow = window.innerHeight - (rect.top + rect.height);
    const placeBelow = spaceBelow > 220 || rect.top < 220;
    const top = placeBelow ? rect.top + rect.height + padding + 12 : rect.top - padding - 12;
    const left = Math.min(Math.max(rect.left, 16), window.innerWidth - 336);
    return placeBelow
      ? ({ top, left } as const)
      : ({ top, left, transform: "translateY(-100%)" } as const);
  })();

  return (
    <div className="fixed inset-0 z-50">
      {rect ? (
        <div
          className="pointer-events-none fixed rounded-md transition-all duration-200"
          style={{
            top: rect.top - padding,
            left: rect.left - padding,
            width: rect.width + padding * 2,
            height: rect.height + padding * 2,
            boxShadow: "0 0 0 9999px rgb(0 0 0 / 0.6)",
          }}
        />
      ) : (
        <div className="fixed inset-0 bg-black/60" />
      )}

      <div
        className="fixed w-80 rounded-lg border bg-popover p-4 text-popover-foreground shadow-lg"
        style={cardPosition}
      >
        <div className="flex items-start justify-between gap-2">
          <h3 className="font-medium">{step.title}</h3>
          <button
            type="button"
            aria-label="Close tour"
            onClick={onDone}
            className="text-muted-foreground hover:text-foreground"
          >
            <X className="h-4 w-4" />
          </button>
        </div>
        <p className="mt-1 text-sm text-muted-foreground">{step.body}</p>
        <div className="mt-4 flex items-center justify-between">
          <span className="text-xs text-muted-foreground">
            {index + 1} of {steps.length}
          </span>
          <div className="flex gap-2">
            {index > 0 && (
              <Button variant="outline" size="sm" onClick={() => setIndex((i) => i - 1)}>
                Back
              </Button>
            )}
            <Button size="sm" onClick={() => (isLast ? onDone() : setIndex((i) => i + 1))}>
              {isLast ? "Done" : "Next"}
            </Button>
          </div>
        </div>
      </div>
    </div>
  );
}
