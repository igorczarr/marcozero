"use client";

import React from "react";
import Link from "next/link";
import {
  ArrowRight,
  CheckCircle2,
  Compass,
  PenTool,
  ShieldCheck,
  Sparkles,
} from "lucide-react";
import { Badge, Panel } from "../ui";
import {
  buildExecutiveMove,
  summarizeBrandHealth,
  translateAlerts,
  translateMaturityStage,
} from "./copyTranslator";
import type {
  BrandDecisionItem,
  BrandHealthSummaryPayload,
  OverviewCockpitPayload,
} from "./types";

interface SovereignCommandHeroProps {
  brandName: string;
  niche: string;
  positioning?: string;
  promise?: string;
  cockpit: OverviewCockpitPayload | null;
  brandHealth: BrandHealthSummaryPayload | null;
  decisions: BrandDecisionItem[];
  hasBriefing: boolean;
  hasStrategy: boolean;
  pendingTasksCount: number;
  onQuickCreateDecision: () => void;
}

export function SovereignCommandHero({
  brandName,
  niche,
  positioning,
  promise,
  cockpit,
  brandHealth,
  decisions,
  hasBriefing,
  hasStrategy,
  pendingTasksCount,
  onQuickCreateDecision,
}: SovereignCommandHeroProps) {
  const stage = translateMaturityStage(cockpit?.maturity_stage);
  const move = buildExecutiveMove(cockpit, {
    hasBriefing,
    hasStrategy,
    pendingTasksCount,
    activeDecisionsCount: decisions.length,
  });
  const healthSummary = summarizeBrandHealth(brandHealth);
  const alerts = translateAlerts(cockpit?.alerts);

  const activeDecisionsCount =
    cockpit?.active_work?.active_decisions ?? decisions.length;
  const pendingApprovalsCount = cockpit?.active_work?.pending_approvals ?? 0;
  const activeAssetsCount = cockpit?.active_work?.active_assets ?? pendingTasksCount;

  const firstDecisionTitle = decisions[0]?.title;
  const olavoHref = firstDecisionTitle
    ? `/dashboard/conteudo?pauta=${encodeURIComponent(firstDecisionTitle)}&decision_id=${decisions[0].id}`
    : "/dashboard/conteudo";

  const scrollToDecisions = (openForm = false) => {
    if (openForm) onQuickCreateDecision();
    if (typeof document !== "undefined") {
      document
        .getElementById("decisoes-ativas")
        ?.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  };

  const thesisLine = positioning || promise;

  return (
    <Panel variant="gold" className="relative">
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-7 items-stretch">
        {/* COLUNA PRINCIPAL: IDENTIDADE + JOGADA DE MAIOR RETORNO */}
        <div className="lg:col-span-7 flex flex-col justify-between gap-6">
          <div className="space-y-4">
            <div className="flex flex-wrap items-center gap-2.5">
              <span className="inline-flex items-center gap-1.5 text-[10px] font-bold uppercase tracking-[0.2em] text-[var(--mz-gold-text)]">
                <Compass className="w-3.5 h-3.5" />
                {brandName}
              </span>
              <span className="text-[var(--mz-rule)]">·</span>
              <span className="text-[11px] font-medium text-[var(--mz-muted)]">
                {niche}
              </span>
              <Badge tone={stage.tone} className="ml-auto sm:ml-1">
                {stage.label}
              </Badge>
            </div>

            {thesisLine && (
              <p className="border-l-2 border-[var(--mz-gold)] pl-3.5 text-xs sm:text-sm italic text-[var(--mz-muted)] leading-relaxed max-w-2xl">
                {thesisLine}
              </p>
            )}

            <div className="space-y-2.5 pt-1">
              <div className="flex flex-wrap items-center gap-2">
                <span className="inline-flex items-center gap-1.5 text-[10px] font-bold uppercase tracking-[0.2em] text-[var(--mz-gold-text)]">
                  <Sparkles className="w-3 h-3" />
                  {move.eyebrow}
                </span>
                {move.evidenceChip && (
                  <span className="px-2.5 py-0.5 rounded-full bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-[10px] font-mono font-semibold text-[var(--mz-muted)]">
                    {move.evidenceChip}
                  </span>
                )}
              </div>

              <h2 className="font-abhaya text-2xl sm:text-[34px] font-bold text-[var(--mz-text-strong)] leading-[1.08] tracking-tight">
                {move.headline}
              </h2>

              <p className="text-xs sm:text-sm text-[var(--mz-muted)] leading-relaxed max-w-2xl">
                {move.rationale}
              </p>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-3 pt-1">
            {move.opensQuickDecision ? (
              <button
                type="button"
                onClick={() => scrollToDecisions(true)}
                className="mz-btn-primary inline-flex items-center gap-2 px-5 py-2.5 text-xs font-bold uppercase tracking-[0.1em] cursor-pointer"
              >
                <span>{move.ctaLabel}</span>
                <ArrowRight className="w-4 h-4 text-[var(--mz-action-accent)]" />
              </button>
            ) : (
              <Link
                href={move.href}
                className="mz-btn-primary inline-flex items-center gap-2 px-5 py-2.5 text-xs font-bold uppercase tracking-[0.1em]"
              >
                <span>{move.ctaLabel}</span>
                <ArrowRight className="w-4 h-4 text-[var(--mz-action-accent)]" />
              </Link>
            )}

            <Link
              href={olavoHref}
              className="mz-btn-secondary inline-flex items-center gap-2 px-4 py-2.5 text-xs font-semibold"
            >
              <PenTool className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
              <span>Abrir Olavo no Estúdio</span>
            </Link>
          </div>
        </div>

        {/* COLUNA LATERAL: PULSO VITAL DA MARCA + SINAIS ACIONÁVEIS */}
        <div className="lg:col-span-5 rounded-[22px] bg-[var(--mz-subtle)]/90 border border-[var(--mz-rule)] p-5 flex flex-col justify-between gap-4">
          <div className="space-y-3">
            <div className="flex items-center justify-between">
              <span className="text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-gold-text)]">
                Pulso Vital da Marca
              </span>
              <Link
                href="/dashboard/resultados"
                className="text-[11px] font-semibold text-[var(--mz-muted)] hover:text-[var(--mz-text)] transition-colors"
              >
                Ver Resultados →
              </Link>
            </div>

            <div className="grid grid-cols-3 gap-2.5">
              <Link
                href="/dashboard/resultados"
                className="p-3 rounded-2xl bg-[var(--mz-elevated)]/80 border border-[var(--mz-rule-subtle)] hover:border-[var(--mz-gold)]/45 transition-all block"
              >
                <span className="block text-[9.5px] font-bold uppercase tracking-[0.14em] text-[var(--mz-muted)]">
                  Coerência
                </span>
                <span className="block font-abhaya text-2xl font-bold text-[var(--mz-text)] tabular-nums leading-tight mt-1">
                  {healthSummary.evaluatedCount}/{healthSummary.totalCount}
                </span>
                <span className="block text-[10px] text-[var(--mz-gold-text)] font-semibold truncate mt-0.5">
                  {healthSummary.tone === "gold" ? "Consistente" : "Em construção"}
                </span>
              </Link>

              <button
                type="button"
                onClick={() => scrollToDecisions(false)}
                className="p-3 rounded-2xl bg-[var(--mz-elevated)]/80 border border-[var(--mz-rule-subtle)] hover:border-[var(--mz-gold)]/45 transition-all text-left cursor-pointer"
              >
                <span className="block text-[9.5px] font-bold uppercase tracking-[0.14em] text-[var(--mz-muted)]">
                  Decisões
                </span>
                <span className="block font-abhaya text-2xl font-bold text-[var(--mz-text)] tabular-nums leading-tight mt-1">
                  {activeDecisionsCount}
                </span>
                <span className="block text-[10px] text-[var(--mz-muted)] font-medium truncate mt-0.5">
                  {activeDecisionsCount > 0 ? "Ativas no ciclo" : "Nenhuma cravada"}
                </span>
              </button>

              <Link
                href="/dashboard/conteudo"
                className="p-3 rounded-2xl bg-[var(--mz-elevated)]/80 border border-[var(--mz-rule-subtle)] hover:border-[var(--mz-gold)]/45 transition-all block"
              >
                <span className="block text-[9.5px] font-bold uppercase tracking-[0.14em] text-[var(--mz-muted)]">
                  {pendingApprovalsCount > 0 ? "Aprovações" : "Em Produção"}
                </span>
                <span className="block font-abhaya text-2xl font-bold text-[var(--mz-text)] tabular-nums leading-tight mt-1">
                  {pendingApprovalsCount > 0 ? pendingApprovalsCount : activeAssetsCount}
                </span>
                <span className="block text-[10px] text-[var(--mz-muted)] font-medium truncate mt-0.5">
                  {pendingApprovalsCount > 0 ? "Aguardando revisão" : "Peças no Estúdio"}
                </span>
              </Link>
            </div>

            <p className="text-[11px] text-[var(--mz-muted)] leading-snug">
              {healthSummary.sublabel}
            </p>
          </div>

          <div className="pt-3 border-t border-[var(--mz-rule-subtle)] space-y-1.5">
            {alerts.length === 0 ? (
              <div className="flex items-center gap-2 text-xs text-[var(--mz-muted)]">
                <CheckCircle2 className="w-4 h-4 text-[var(--mz-gold-text)] shrink-0" />
                <span>Operação sincronizada · Nenhum bloqueio ativo neste ciclo.</span>
              </div>
            ) : (
              alerts.map((alert) => (
                <Link
                  key={alert.code}
                  href={alert.href}
                  className="flex items-center justify-between gap-2.5 px-2.5 py-2 -mx-1 mz-row-hover group"
                >
                  <span className="flex items-start gap-2 text-[11.5px] text-[var(--mz-text)] leading-snug min-w-0">
                    <ShieldCheck
                      className={`w-3.5 h-3.5 shrink-0 mt-0.5 ${
                        alert.severity === "warning"
                          ? "text-[var(--mz-gold-text)]"
                          : "text-[var(--mz-navy)]"
                      }`}
                    />
                    <span className="line-clamp-2">{alert.message}</span>
                  </span>
                  <span className="text-[10.5px] font-bold text-[var(--mz-gold-text)] shrink-0 group-hover:translate-x-0.5 transition-transform">
                    {alert.actionLabel} →
                  </span>
                </Link>
              ))
            )}
          </div>
        </div>
      </div>
    </Panel>
  );
}
