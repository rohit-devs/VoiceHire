"use client";

import Link from "next/link";
import { ChevronRight, Clock, Star, Sparkles } from "lucide-react";
import type { InterviewConfig } from "@/types";

interface RecentInterviewsProps {
  interviews: InterviewConfig[];
}

const TYPE_COLORS: Record<string, string> = {
  technical: "bg-blue-500/20 text-blue-300 border-blue-500/30",
  behavioral: "bg-emerald-500/20 text-emerald-300 border-emerald-500/30",
  hr: "bg-purple-500/20 text-purple-300 border-purple-500/30",
  mixed: "bg-amber-500/20 text-amber-300 border-amber-500/30",
  system_design: "bg-rose-500/20 text-rose-300 border-rose-500/30",
};

const DEFAULT_TYPE_COLOR = "bg-slate-500/20 text-slate-300 border-slate-500/30";

function getStateMeta(state?: string) {
  switch (state) {
    case "completed":
      return {
        label: "Completed",
        dotClass: "bg-emerald-400",
        textClass: "text-emerald-300/90",
      };
    case "in_progress":
    case "active":
      return {
        label: "In progress",
        dotClass: "bg-amber-400 animate-pulse",
        textClass: "text-amber-300/90",
      };
    default:
      return {
        label: state ? state.replaceAll("_", " ") : "Status unavailable",
        dotClass: "bg-slate-400",
        textClass: "text-muted-foreground",
      };
  }
}

export function RecentInterviews({ interviews }: RecentInterviewsProps) {
  return (
    <section
      aria-labelledby="recent-interviews-heading"
      className="rounded-xl border border-white/[0.08] bg-white/[0.03] p-4 sm:p-6 overflow-hidden"
    >
      <div className="mb-5 flex items-center justify-between gap-3">
        <h3
          id="recent-interviews-heading"
          className="text-base sm:text-lg font-semibold text-white truncate"
        >
          Recent Interviews
        </h3>
        <Link
          href="/interviews"
          className="shrink-0 text-sm font-medium text-violet-400 hover:text-violet-300 transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-violet-500/60 rounded-sm"
        >
          View all
        </Link>
      </div>

      <div className="space-y-2.5 sm:space-y-3">
        {interviews.length === 0 ? (
          <div
            role="status"
            className="flex flex-col items-center justify-center rounded-lg border border-dashed border-white/10 bg-white/[0.01] py-8 px-4 text-center"
          >
            <Sparkles className="h-5 w-5 text-violet-400/70 mb-2" aria-hidden="true" />
            <p className="text-sm text-muted-foreground">
              Your saved interview sessions will appear here.
            </p>
          </div>
        ) : (
          interviews.map((interview) => {
            const typeClass = TYPE_COLORS[interview.interviewType] ?? DEFAULT_TYPE_COLOR;
            const stateMeta = getStateMeta(interview.currentState);
            const href =
              interview.currentState === "completed"
                ? `/reports/${interview.id}`
                : `/interview/live/${interview.id}`;

            return (
              <Link
                key={interview.id}
                href={href}
                className="group flex items-center justify-between gap-3 rounded-lg border border-white/[0.06] bg-white/[0.02] p-3.5 sm:p-4 transition-all duration-200 hover:border-white/15 hover:bg-white/[0.04] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-violet-500/60"
              >
                {/* Left Section: Icon + Role + Metadata */}
                <div className="flex min-w-0 flex-1 items-center gap-3 sm:gap-4">
                  <div className="flex h-9 w-9 sm:h-10 sm:w-10 shrink-0 items-center justify-center rounded-lg bg-gradient-to-br from-violet-500/20 to-blue-500/20 border border-violet-500/20">
                    <Star className="h-4 w-4 text-violet-400" aria-hidden="true" />
                  </div>

                  <div className="min-w-0 flex-1">
                    <p
                      title={interview.role}
                      className="truncate text-sm font-medium text-white group-hover:text-violet-300 transition-colors"
                    >
                      {interview.role}
                    </p>

                    <div className="flex flex-wrap items-center gap-2 mt-1">
                      <span
                        className={`shrink-0 whitespace-nowrap rounded-full border px-2 py-0.5 text-[10px] font-medium uppercase tracking-wider ${typeClass}`}
                      >
                        {interview.interviewType.replaceAll("_", " ")}
                      </span>

                      {interview.isDemo && (
                        <span className="shrink-0 whitespace-nowrap text-[10px] font-medium text-amber-200/90">
                          Simulated demo
                        </span>
                      )}

                      <span className="shrink-0 whitespace-nowrap flex items-center gap-1 text-xs text-muted-foreground">
                        <Clock className="h-3 w-3" aria-hidden="true" />
                        {interview.duration}m
                      </span>

                      {/* Mobile-only inline status so the right side stays uncluttered at 375px */}
                      <span
                        className={`sm:hidden shrink-0 whitespace-nowrap inline-flex items-center gap-1.5 text-[11px] font-medium capitalize ${stateMeta.textClass}`}
                      >
                        <span className={`h-1.5 w-1.5 rounded-full ${stateMeta.dotClass}`} aria-hidden="true" />
                        {stateMeta.label}
                      </span>
                    </div>
                  </div>
                </div>

                {/* Right Section: Desktop Status + Chevron */}
                <div className="flex shrink-0 items-center gap-2 sm:gap-3">
                  <span
                    className={`hidden sm:inline-flex items-center gap-1.5 whitespace-nowrap rounded-full bg-white/[0.04] border border-white/[0.06] px-2.5 py-1 text-xs font-medium capitalize ${stateMeta.textClass}`}
                  >
                    <span className={`h-1.5 w-1.5 rounded-full ${stateMeta.dotClass}`} aria-hidden="true" />
                    {stateMeta.label}
                  </span>
                  <ChevronRight
                    className="h-4 w-4 shrink-0 text-muted-foreground transition-transform duration-200 group-hover:translate-x-0.5 group-hover:text-foreground"
                    aria-hidden="true"
                  />
                </div>
              </Link>
            );
          })
        )}
      </div>
    </section>
  );
}