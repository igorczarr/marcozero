"use client";

import React from "react";

/* ============================================================================
   MARCO ZERO — PRIMITIVOS ESCULTURAIS (APPLE-GRADE TONAL ARCHITECTURE)
   Elevação por luz, vidro acetinado (backdrop-blur) e contraste óptico.
   Sem encaixotamento interno: cada palco (.mz-stage) abriga um fluxo contínuo.
   ============================================================================ */

export type PanelVariant = "default" | "gold" | "steel" | "subtle";

export function Panel({
  id,
  children,
  variant = "default",
  className = "",
  onClick,
}: {
  id?: string;
  children: React.ReactNode;
  variant?: PanelVariant;
  className?: string;
  onClick?: () => void;
}) {
  const styles: Record<PanelVariant, string> = {
    default: "mz-stage p-6 sm:p-8",
    gold: "mz-stage-gold p-6 sm:p-8",
    steel: "mz-stage p-6 sm:p-8",
    subtle: "rounded-[24px] bg-[var(--mz-subtle)] p-5 sm:p-6",
  };

  return (
    <section
      id={id}
      onClick={onClick}
      className={`relative overflow-hidden ${styles[variant]} ${
        onClick ? "cursor-pointer" : ""
      } ${className}`}
    >
      <div className="relative z-10">{children}</div>
    </section>
  );
}

export function Eyebrow({
  children,
  tone = "gold",
  className = "",
}: {
  children: React.ReactNode;
  tone?: "gold" | "steel" | "muted";
  className?: string;
}) {
  const color =
    tone === "gold"
      ? "text-[var(--mz-gold-text)]"
      : tone === "steel"
      ? "text-[var(--mz-navy)]"
      : "text-[var(--mz-muted)]";
  return (
    <p
      className={`text-[10px] font-bold uppercase tracking-[0.2em] ${color} ${className}`}
    >
      {children}
    </p>
  );
}

export function SectionHead({
  eyebrow,
  title,
  subtitle,
  sub,
  icon: Icon,
  accent = "gold",
  right,
  aside,
  index,
}: {
  eyebrow?: string;
  title: string;
  subtitle?: string;
  sub?: string;
  icon?: React.ComponentType<{ className?: string }>;
  accent?: "gold" | "steel";
  right?: React.ReactNode;
  aside?: React.ReactNode;
  index?: string;
}) {
  const isGold = accent === "gold";
  const finalSubtitle = subtitle ?? sub;
  const finalRight = right ?? aside;

  return (
    <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4 mb-6">
      <div className="min-w-0">
        {eyebrow && (
          <p
            className={`text-[10px] font-bold uppercase tracking-[0.2em] mb-1.5 ${
              isGold ? "text-[var(--mz-gold-text)]" : "text-[var(--mz-navy)]"
            }`}
          >
            {eyebrow}
          </p>
        )}
        <div className="flex items-center gap-3">
          {index ? (
            <span className="font-abhaya italic text-2xl sm:text-3xl font-bold text-[var(--mz-gold-text)] select-none leading-none">
              {index}
            </span>
          ) : Icon ? (
            <Icon
              className={`w-5 h-5 shrink-0 ${
                isGold ? "text-[var(--mz-gold-text)]" : "text-[var(--mz-navy)]"
              }`}
            />
          ) : null}
          <h2 className="font-abhaya text-2xl sm:text-[32px] font-bold text-[var(--mz-text)] tracking-tight leading-none">
            {title}
          </h2>
        </div>
        {finalSubtitle && (
          <p className="text-xs sm:text-sm text-[var(--mz-muted)] mt-2 leading-relaxed max-w-2xl">
            {finalSubtitle}
          </p>
        )}
      </div>
      {finalRight && (
        <div className="shrink-0 flex items-center gap-3">{finalRight}</div>
      )}
    </div>
  );
}

export function Badge({
  children,
  tone = "gold",
  dashed,
  className = "",
}: {
  children: React.ReactNode;
  tone?: "gold" | "steel" | "muted" | "rose";
  dashed?: boolean;
  className?: string;
}) {
  const tones: Record<string, string> = {
    gold: "bg-[var(--mz-gold-soft)] text-[var(--mz-gold-text)]",
    steel: "bg-[var(--mz-subtle)] text-[var(--mz-navy)]",
    muted: "bg-[var(--mz-subtle)] text-[var(--mz-muted)]",
    rose: "bg-[#B83B32]/12 text-[#B83B32]",
  };
  return (
    <span
      className={`inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-[10px] font-bold uppercase tracking-[0.14em] ${
        tones[tone]
      } ${dashed ? "border border-dashed border-current/30" : ""} ${className}`}
    >
      <span
        className={`w-1.5 h-1.5 rounded-full ${
          tone === "gold"
            ? "bg-[var(--mz-gold)]"
            : tone === "steel"
            ? "bg-[var(--mz-navy)]"
            : tone === "rose"
            ? "bg-[#B83B32]"
            : "bg-[var(--mz-muted)]"
        }`}
      />
      {children}
    </span>
  );
}

export function ScoreRing({
  score,
  size = 52,
  stroke = 3.5,
  label,
}: {
  score: number;
  size?: number;
  stroke?: number;
  label?: string;
}) {
  const clamped = Math.max(0, Math.min(100, Math.round(score || 0)));
  const radius = (size - stroke) / 2;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (clamped / 100) * circumference;

  return (
    <div
      className="relative inline-flex items-center justify-center shrink-0"
      style={{ width: size, height: size }}
    >
      <svg width={size} height={size} className="-rotate-90">
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="transparent"
          stroke="var(--mz-rule)"
          strokeWidth={stroke}
        />
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="transparent"
          stroke="var(--mz-gold)"
          strokeWidth={stroke}
          strokeLinecap="round"
          strokeDasharray={circumference}
          strokeDashoffset={offset}
          style={{ transition: "stroke-dashoffset 0.8s cubic-bezier(0.16, 1, 0.3, 1)" }}
        />
      </svg>
      <div className="absolute inset-0 flex flex-col items-center justify-center">
        <span className="font-abhaya text-sm font-bold text-[var(--mz-text)] leading-none tabular-nums">
          {clamped}
        </span>
        {label && (
          <span className="text-[7px] font-bold uppercase tracking-wider text-[var(--mz-muted)] mt-0.5">
            {label}
          </span>
        )}
      </div>
    </div>
  );
}

export function Skeleton({ className = "h-28" }: { className?: string }) {
  return (
    <div className={`w-full rounded-[28px] animate-shimmer ${className}`} />
  );
}

export function EmptyState({
  icon: Icon,
  title,
  description,
  body,
  tone,
  action,
}: {
  icon?: React.ComponentType<{ className?: string }>;
  title: string;
  description?: string;
  body?: string;
  tone?: string;
  action?: React.ReactNode;
}) {
  const finalDesc = description ?? body ?? "";
  return (
    <div
      data-tone={tone}
      className="py-10 px-6 rounded-[22px] bg-[var(--mz-subtle)] flex flex-col sm:flex-row sm:items-center justify-between gap-6"
    >
      <div className="max-w-xl">
        <div className="flex items-center gap-2.5 mb-1.5">
          {Icon && <Icon className="w-4 h-4 text-[var(--mz-gold-text)]" />}
          <h3 className="font-abhaya text-2xl font-bold text-[var(--mz-text)]">
            {title}
          </h3>
        </div>
        {finalDesc && (
          <p className="text-xs sm:text-sm text-[var(--mz-muted)] leading-relaxed">
            {finalDesc}
          </p>
        )}
      </div>
      {action && <div className="shrink-0">{action}</div>}
    </div>
  );
}

export function num(value?: number | null): string {
  if (value === null || value === undefined || Number.isNaN(Number(value))) {
    return "0";
  }
  return Number(value).toLocaleString("pt-BR");
}

export function brl(value?: number | null): string {
  if (value === null || value === undefined || Number.isNaN(Number(value))) {
    return "R$ 0";
  }
  return Number(value).toLocaleString("pt-BR", {
    style: "currency",
    currency: "BRL",
    maximumFractionDigits: 0,
  });
}

export function shortDate(iso?: string | null): string {
  if (!iso) return "—";
  try {
    const d = new Date(iso);
    if (Number.isNaN(d.getTime())) return iso;
    return d.toLocaleDateString("pt-BR", { day: "2-digit", month: "short" });
  } catch {
    return iso;
  }
}

export function timeAgo(iso?: string | null): string {
  if (!iso) return "recentemente";
  try {
    const d = new Date(iso);
    if (Number.isNaN(d.getTime())) return iso;
    const diffMin = Math.max(1, Math.floor((Date.now() - d.getTime()) / 60000));
    if (diffMin < 60) return `há ${diffMin} min`;
    const diffHours = Math.floor(diffMin / 60);
    if (diffHours < 24) return `há ${diffHours}h`;
    const diffDays = Math.floor(diffHours / 24);
    return `há ${diffDays}d`;
  } catch {
    return iso;
  }
}

export async function copyText(text: string): Promise<boolean> {
  if (typeof navigator !== "undefined" && navigator.clipboard) {
    try {
      await navigator.clipboard.writeText(text);
      return true;
    } catch {
      return false;
    }
  }
  return false;
}
