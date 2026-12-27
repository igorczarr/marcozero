"use client";

import React, { useState } from "react";
import Link from "next/link";
import { ArrowRight, Check, CheckCircle2, ChevronDown, ChevronUp, Compass } from "lucide-react";
import { Badge, Panel, SectionHead } from "./ui";

export interface UnifiedActionStep {
  id: string;
  title: string;
  description: string;
  ctaLabel: string;
  href: string;
  done: boolean;
}

interface NextBusinessStepsCardProps {
  steps: UnifiedActionStep[];
}

export function NextBusinessStepsCard({ steps }: NextBusinessStepsCardProps) {
  const completedCount = steps.filter((s) => s.done).length;
  const allDone = steps.length > 0 && completedCount === steps.length;
  const [expanded, setExpanded] = useState(false);
  const currentAction = steps.find((s) => !s.done) || steps[steps.length - 1];

  if (allDone && !expanded) {
    return (
      <Panel variant="subtle" className="!py-4 !px-5 border border-[var(--mz-rule)]">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-3 min-w-0">
            <span className="w-7 h-7 rounded-full bg-[var(--mz-gold-soft)] text-[var(--mz-gold-text)] flex items-center justify-center shrink-0">
              <CheckCircle2 className="w-4 h-4" />
            </span>
            <div className="min-w-0">
              <p className="text-xs sm:text-sm font-bold text-[var(--mz-text)]">
                Base inicial concluída ({completedCount}/{steps.length})
              </p>
              <p className="text-[11px] text-[var(--mz-muted)] truncate">
                Estudo, página de links e ritmo semanal estruturados.
              </p>
            </div>
          </div>

          <button
            type="button"
            onClick={() => setExpanded(true)}
            className="mz-btn-secondary inline-flex items-center gap-1.5 px-3.5 py-1.5 text-xs font-semibold cursor-pointer"
          >
            <span>Revisar etapas</span>
            <ChevronDown className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
          </button>
        </div>
      </Panel>
    );
  }

  return (
    <Panel variant="default">
      <SectionHead
        eyebrow="Passo a Passo"
        title="Próximos Passos do Negócio"
        subtitle="Etapas principais para organizar seus estudos, sua página e seus conteúdos."
        right={
          <div className="flex items-center gap-2">
            <Badge tone={allDone ? "gold" : "muted"}>
              {completedCount} de {steps.length} concluídos
            </Badge>
            {allDone && (
              <button
                type="button"
                onClick={() => setExpanded(false)}
                className="mz-btn-secondary inline-flex items-center gap-1 px-3 py-1 text-[11px] font-semibold cursor-pointer"
              >
                <span>Recolher</span>
                <ChevronUp className="w-3.5 h-3.5" />
              </button>
            )}
          </div>
        }
      />

      {currentAction && !allDone && (
        <div className="p-5 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] mb-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div className="space-y-1.5">
            <span className="inline-flex items-center gap-1 text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)]">
              <Compass className="w-3 h-3" /> Prioridade Agora
            </span>
            <h3 className="font-abhaya text-xl sm:text-2xl font-bold text-[var(--mz-text)] leading-snug">
              {currentAction.title}
            </h3>
            <p className="text-xs text-[var(--mz-muted)] leading-relaxed">
              {currentAction.description}
            </p>
          </div>

          <Link
            href={currentAction.href}
            className="mz-btn-primary inline-flex items-center gap-2 px-5 py-2.5 text-xs font-bold uppercase tracking-[0.12em] shrink-0 self-start sm:self-center"
          >
            <span>{currentAction.ctaLabel}</span>
            <ArrowRight className="w-4 h-4 text-[var(--mz-action-accent)]" />
          </Link>
        </div>
      )}

      <div className="divide-y divide-[var(--mz-rule-subtle)] -mx-2">
        {steps.map((step, idx) => (
          <div
            key={step.id}
            className="py-3.5 px-3 flex flex-col sm:flex-row sm:items-center justify-between gap-3 mz-row-hover rounded-xl"
          >
            <div className="flex items-start gap-3 min-w-0">
              <span
                className={`w-6 h-6 rounded-full flex items-center justify-center shrink-0 text-xs font-bold mt-0.5 ${
                  step.done
                    ? "bg-[var(--mz-gold)] text-[#090909]"
                    : "bg-[var(--mz-subtle)] text-[var(--mz-text)] border border-[var(--mz-rule)]"
                }`}
              >
                {step.done ? <Check className="w-3.5 h-3.5 stroke-[2.5]" /> : idx + 1}
              </span>
              <div className="min-w-0">
                <p className="text-sm font-bold leading-snug text-[var(--mz-text)]">
                  {step.title}
                </p>
                <p className="text-xs text-[var(--mz-muted)] mt-0.5 line-clamp-2">
                  {step.description}
                </p>
              </div>
            </div>

            <div className="flex items-center gap-2.5 shrink-0 self-end sm:self-auto">
              {step.done && (
                <span className="inline-flex items-center gap-1 text-[11px] font-semibold text-[var(--mz-gold-text)]">
                  <CheckCircle2 className="w-3.5 h-3.5" /> Concluído
                </span>
              )}
              <Link
                href={step.href}
                className={
                  step.done
                    ? "mz-btn-secondary px-3 py-1.5 text-xs font-semibold"
                    : "mz-btn-primary px-3.5 py-1.5 text-xs font-bold"
                }
              >
                {step.ctaLabel}
              </Link>
            </div>
          </div>
        ))}
      </div>
    </Panel>
  );
}
