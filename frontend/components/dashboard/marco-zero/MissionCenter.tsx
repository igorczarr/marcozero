"use client";

import React from "react";
import Link from "next/link";
import {
  ArrowRight,
  Check,
  Compass,
} from "lucide-react";

export interface MissionStep {
  id: string;
  title: string;
  description: string;
  ctaLabel: string;
  href: string;
  done: boolean;
  optional?: boolean;
}

export function MissionCenter({
  clientName,
  projectName,
  steps,
  primaryAction,
}: {
  clientName: string;
  projectName?: string;
  steps: MissionStep[];
  primaryAction?: {
    eyebrow: string;
    title: string;
    description: string;
    ctaLabel: string;
    href: string;
    secondaryLabel?: string;
    secondaryHref?: string;
  };
}) {
  const completedCount = steps.filter((s) => s.done).length;
  const totalCount = steps.length;
  const allDone = totalCount > 0 && completedCount === totalCount;
  const nextStep = steps.find((s) => !s.done);

  const hero = primaryAction || {
    eyebrow: allDone ? "Sua missão agora" : "Próximo passo prioritário",
    title: nextStep
      ? nextStep.title
      : "Produzir o próximo conteúdo estratégico da semana",
    description: nextStep
      ? nextStep.description
      : "Sua fundação está ativa. Escolha uma oportunidade ao lado ou abra seu Estúdio para publicar.",
    ctaLabel: nextStep ? nextStep.ctaLabel : "Abrir Estúdio de Conteúdo",
    href: nextStep ? nextStep.href : "/dashboard/conteudo",
    secondaryLabel: "Projetos & Tarefas",
    secondaryHref: "/dashboard/projetos",
  };

  return (
    <section className="mz-stage-gold p-7 sm:p-10 relative overflow-hidden">
      {/* Luz Atmosférica Radial Sutil */}
      <div
        aria-hidden
        className="pointer-events-none absolute -top-24 -right-24 w-96 h-96 rounded-full opacity-40 blur-3xl"
        style={{
          background:
            "radial-gradient(circle, var(--mz-gold) 0%, transparent 70%)",
        }}
      />

      {/* Topo: Identificação & Indicador de Progresso Circular/Linear */}
      <div className="relative z-10 flex flex-wrap items-center justify-between gap-4 mb-6">
        <div className="flex items-center gap-3">
          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-[var(--mz-gold-soft)] text-[var(--mz-gold-text)] text-[10px] font-bold uppercase tracking-[0.18em]">
            <Compass className="w-3 h-3" /> {hero.eyebrow}
          </span>
          {projectName && (
            <span className="text-xs font-medium text-[var(--mz-muted)]">
              {clientName} · {projectName}
            </span>
          )}
        </div>

        {totalCount > 0 && (
          <div className="flex items-center gap-3">
            <span className="text-xs font-semibold text-[var(--mz-muted)] tabular-nums">
              Fundação{" "}
              <strong className="text-[var(--mz-text)]">
                {completedCount}/{totalCount}
              </strong>
            </span>
            <div className="w-24 h-1.5 rounded-full bg-[var(--mz-subtle)] overflow-hidden">
              <div
                className="h-full rounded-full bg-[var(--mz-gold)] transition-all duration-700"
                style={{
                  width: `${Math.round((completedCount / totalCount) * 100)}%`,
                }}
              />
            </div>
          </div>
        )}
      </div>

      {/* Centro: Manchete Escultural & Botões Táteis */}
      <div className="relative z-10 max-w-3xl">
        <h1 className="font-abhaya text-3xl sm:text-5xl font-bold text-[var(--mz-text)] leading-[1.06] tracking-tight">
          {hero.title}
        </h1>
        <p className="text-sm sm:text-[15px] text-[var(--mz-muted)] mt-3.5 leading-relaxed max-w-2xl">
          {hero.description}
        </p>

        <div className="mt-7 flex flex-wrap items-center gap-3.5">
          <Link
            href={hero.href}
            className="mz-btn-primary inline-flex items-center gap-2.5 px-6 py-3.5 text-xs font-bold uppercase tracking-[0.12em]"
          >
            <span>{hero.ctaLabel}</span>
            <ArrowRight className="w-4 h-4 text-[var(--mz-action-accent)]" />
          </Link>

          {hero.secondaryLabel && hero.secondaryHref && (
            <Link
              href={hero.secondaryHref}
              className="mz-btn-secondary inline-flex items-center gap-2 px-5 py-3.5 text-xs font-semibold"
            >
              {hero.secondaryLabel}
            </Link>
          )}
        </div>
      </div>

      {/* Base Integrada: Trilho Contínuo de Marcos (Sem Caixinhas) */}
      {steps.length > 0 && (
        <div className="relative z-10 mt-9 pt-7 border-t border-[var(--mz-rule)]">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {steps.map((step, idx) => (
              <Link
                key={step.id}
                href={step.href}
                className="group flex items-start gap-3.5 p-2 -m-2 rounded-2xl hover:bg-[var(--mz-subtle)] transition-all"
              >
                <span
                  className={`w-7 h-7 rounded-full flex items-center justify-center shrink-0 text-xs font-bold transition-all mt-0.5 ${
                    step.done
                      ? "bg-[var(--mz-gold)] text-[#090909] shadow-xs"
                      : "bg-[var(--mz-subtle)] text-[var(--mz-text)] border border-[var(--mz-rule)] group-hover:border-[var(--mz-gold)]"
                  }`}
                >
                  {step.done ? (
                    <Check className="w-3.5 h-3.5 stroke-[2.5]" />
                  ) : (
                    idx + 1
                  )}
                </span>

                <div className="min-w-0">
                  <p
                    className={`text-xs font-bold leading-snug transition-colors ${
                      step.done
                        ? "text-[var(--mz-muted)]"
                        : "text-[var(--mz-text)] group-hover:text-[var(--mz-gold-text)]"
                    }`}
                  >
                    {step.title}
                  </p>
                  <span className="inline-flex items-center gap-1 text-[11px] text-[var(--mz-gold-text)] font-medium mt-0.5">
                    {step.done ? "Concluído" : step.ctaLabel}
                    <ArrowRight className="w-3 h-3 opacity-0 -translate-x-1 group-hover:opacity-100 group-hover:translate-x-0 transition-all" />
                  </span>
                </div>
              </Link>
            ))}
          </div>
        </div>
      )}
    </section>
  );
}
