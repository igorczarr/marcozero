"use client";

import React, { useState } from "react";
import {
  CheckCircle2,
  Circle,
  Compass,
  ChevronDown,
  ChevronUp,
  ArrowRight,
  Building2,
} from "lucide-react";
import { StudioMainTab } from "./types";

interface StudioOnboardingGuideProps {
  operatingMode: "autonomous" | "agency" | string;
  myRoleLabel?: string;
  hasPlan: boolean;
  producedCount: number;
  publishedOrMonitoredCount: number;
  onNavigateTab: (tab: StudioMainTab) => void;
  onOpenWizard: () => void;
}

export default function StudioOnboardingGuide({
  operatingMode,
  myRoleLabel,
  hasPlan,
  producedCount,
  publishedOrMonitoredCount,
  onNavigateTab,
  onOpenWizard,
}: StudioOnboardingGuideProps) {
  const [expanded, setExpanded] = useState<boolean>(!hasPlan);

  const steps = [
    {
      id: "step-plan",
      title: "1. Plano em 4 Horizontes",
      desc: "Defina objetivo, cadência e ciclo comercial para gerar 12, 6, 3 e 1 mês ancorados no seu negócio.",
      done: hasPlan,
      actionLabel: hasPlan ? "Ver Plano" : "Criar Plano",
      onAction: () => (hasPlan ? onNavigateTab("plan") : onOpenWizard()),
    },
    {
      id: "step-cal",
      title: "2. Calendário Sazonal",
      desc: "Revise datas móveis, campanhas e grade de feed; arraste pautas respeitando sua capacidade.",
      done: hasPlan,
      actionLabel: "Abrir Calendário",
      onAction: () => onNavigateTab("calendar"),
    },
    {
      id: "step-prod",
      title: "3. Produção em Lote",
      desc: "Confeccione uma semana inteira de roteiros, legendas e direção visual com o Swipe File.",
      done: producedCount > 0,
      actionLabel: "Ir para Produção",
      onAction: () => onNavigateTab("production"),
    },
    {
      id: "step-metrics",
      title: "4. Plano Vivo & PDFs",
      desc: "Acompanhe o semáforo real, envie para aprovação externa ou exporte os PDFs executivos.",
      done: publishedOrMonitoredCount > 0,
      actionLabel: "Ver Métricas",
      onAction: () => onNavigateTab("metrics"),
    },
  ];

  const completedCount = steps.filter((s) => s.done).length;

  return (
    <aside
      aria-label="Guia rápido de operação do Estúdio"
      className="p-4 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)]"
    >
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-2.5">
          {operatingMode === "agency" ? (
            <Building2 className="w-4 h-4 text-[var(--mz-gold-text)] shrink-0" />
          ) : (
            <Compass className="w-4 h-4 text-[var(--mz-gold-text)] shrink-0" />
          )}
          <div>
            <span className="font-mono text-[10px] font-bold uppercase tracking-[0.15em] text-[var(--mz-gold-text)]">
              {operatingMode === "agency"
                ? `GUIA OPERACIONAL MODO AGÊNCIA${myRoleLabel ? ` · PAPEL: ${myRoleLabel.toUpperCase()}` : ""}`
                : "TRILHA DE AUTONOMIA DO ESTÚDIO · PASSO A PASSO"}
            </span>
            <p className="text-xs text-[var(--mz-muted)]">
              Progresso deste cliente: <strong className="text-[var(--mz-text)]">{completedCount} de 4 etapas ativas</strong>
            </p>
          </div>
        </div>

        <button
          type="button"
          onClick={() => setExpanded((v) => !v)}
          aria-expanded={expanded}
          aria-label={expanded ? "Recolher guia rápido" : "Expandir guia rápido"}
          className="px-3 py-1.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-[11px] font-bold text-[var(--mz-text)] inline-flex items-center gap-1 cursor-pointer"
        >
          <span>{expanded ? "Recolher Guia" : "Como Funciona (4 Passos)"}</span>
          {expanded ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
        </button>
      </div>

      {expanded && (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 mt-4 pt-3.5 border-t border-[var(--mz-rule-subtle)]">
          {steps.map((st) => (
            <div
              key={st.id}
              className="p-3.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] flex flex-col justify-between gap-2.5"
            >
              <div className="space-y-1">
                <div className="flex items-center gap-1.5">
                  {st.done ? (
                    <CheckCircle2 className="w-4 h-4 text-emerald-700 shrink-0" />
                  ) : (
                    <Circle className="w-4 h-4 text-[var(--mz-gold-text)] shrink-0" />
                  )}
                  <span className="text-xs font-bold text-[var(--mz-text)]">{st.title}</span>
                </div>
                <p className="text-[11px] text-[var(--mz-muted)] leading-relaxed">{st.desc}</p>
              </div>
              <button
                type="button"
                onClick={st.onAction}
                className="text-[11px] font-bold text-[var(--mz-gold-text)] inline-flex items-center gap-1 hover:underline self-start cursor-pointer"
              >
                <span>{st.actionLabel}</span>
                <ArrowRight className="w-3 h-3" />
              </button>
            </div>
          ))}
        </div>
      )}
    </aside>
  );
}
