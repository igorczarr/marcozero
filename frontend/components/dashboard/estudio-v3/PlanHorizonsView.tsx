"use client";

import React, { useState } from "react";
import {
  Target,
  Calendar,
  ArrowRight,
  Plus,
  CheckCircle2,
  AlertTriangle,
  ShieldCheck,
  Compass,
  PenTool,
  RotateCw,
} from "lucide-react";
import {
  BUSINESS_MODEL_LABELS,
  HORIZON_LABELS,
  HorizonCode,
  PHASE_LABELS,
  StudioPlanDetail,
  StudioPlanItemRow,
  formatLabelShort,
  formatNumberBr,
} from "./types";

interface PlanHorizonsViewProps {
  plansByHorizon: Partial<Record<HorizonCode, StudioPlanDetail>>;
  activeHorizon: HorizonCode;
  onSelectHorizon: (h: HorizonCode) => void;
  immediateItems: StudioPlanItemRow[];
  onOpenItemInProduction: (item: StudioPlanItemRow) => void;
  onGoToCalendar: () => void;
  onOpenNewPlanWizard: () => void;
  onDeriveNextSlice: (parentPlanId: number, targetHorizon: HorizonCode, sliceStartDate: string) => Promise<void>;
}

const PACE_BADGE: Record<string, { label: string; cls: string }> = {
  ahead: {
    label: "Adiantado",
    cls: "bg-emerald-600/15 text-emerald-800 border border-emerald-600/35",
  },
  on_track: {
    label: "No Prazo",
    cls: "bg-[var(--mz-gold)]/20 text-[var(--mz-gold-text)] border border-[var(--mz-gold)]/45",
  },
  at_risk: {
    label: "Em Atenção",
    cls: "bg-amber-500/15 text-amber-800 border border-amber-500/40",
  },
  behind: {
    label: "Atrasado",
    cls: "bg-rose-500/15 text-rose-800 border border-rose-500/35",
  },
};

export default function PlanHorizonsView({
  plansByHorizon,
  activeHorizon,
  onSelectHorizon,
  immediateItems,
  onOpenItemInProduction,
  onGoToCalendar,
  onOpenNewPlanWizard,
  onDeriveNextSlice,
}: PlanHorizonsViewProps) {
  const [deriving, setDeriving] = useState(false);
  const currentPlan = plansByHorizon[activeHorizon] || plansByHorizon["1m"] || plansByHorizon["12m"];

  const todayIso = new Date().toISOString().slice(0, 10);
  const todayOrNextItem =
    immediateItems.find((it) => it.scheduled_date >= todayIso && it.status !== "published") ||
    immediateItems[0] ||
    null;

  if (!currentPlan) {
    return (
      <div className="p-10 rounded-3xl bg-[var(--mz-surface)] border border-[var(--mz-gold)]/45 text-center space-y-4">
        <Compass className="w-9 h-9 text-[var(--mz-gold-text)] mx-auto" />
        <h2 className="font-abhaya text-3xl font-bold text-[var(--mz-text)]">
          Comece por uma Meta, nunca por uma peça solta
        </h2>
        <p className="text-xs sm:text-sm text-[var(--mz-muted)] max-w-xl mx-auto">
          Responda 5 perguntas rápidas para cruzar o DNA do seu Negócio com o Calendário Comercial e o Swipe File, gerando seu Plano de 12, 6, 3 e 1 mês.
        </p>
        <button
          type="button"
          onClick={onOpenNewPlanWizard}
          className="mz-btn-primary px-6 py-3 text-xs font-bold inline-flex items-center gap-2 cursor-pointer"
        >
          <Plus className="w-4 h-4" />
          <span>Criar Meu Plano Estratégico (5 Passos)</span>
        </button>
      </div>
    );
  }

  const brandGoals = currentPlan.goals.filter((g) => g.family === "brand");
  const activationGoals = currentPlan.goals.filter((g) => g.family === "activation");
  const modelMeta = BUSINESS_MODEL_LABELS[currentPlan.business_model] || {
    label: currentPlan.business_model,
  };
  const qa = plansByHorizon["1m"]?.quality_audit || currentPlan.quality_audit;

  const childTargetMap: Partial<Record<HorizonCode, HorizonCode>> = {
    "12m": "6m",
    "6m": "3m",
    "3m": "1m",
  };
  const nextChildHorizon = childTargetMap[currentPlan.horizon];

  const handleDeriveNext = async () => {
    if (!nextChildHorizon) return;
    setDeriving(true);
    try {
      const existingChild = plansByHorizon[nextChildHorizon];
      let nextStart = currentPlan.start_date;
      if (existingChild?.end_date) {
        const d = new Date(`${existingChild.end_date}T12:00:00`);
        d.setDate(d.getDate() + 1);
        nextStart = d.toISOString().slice(0, 10);
      }
      if (nextStart > currentPlan.end_date) {
        nextStart = currentPlan.start_date;
      }
      await onDeriveNextSlice(currentPlan.id, nextChildHorizon, nextStart);
    } finally {
      setDeriving(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* 1. FAIXA "HOJE" (AUTONOMIA IMEDIATA PARA O PROFISSIONAL SOLO) */}
      {todayOrNextItem && (
        <div className="p-5 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-gold)]/55 shadow-sm flex flex-col lg:flex-row lg:items-center justify-between gap-4">
          <div className="space-y-1">
            <div className="flex items-center gap-2 flex-wrap">
              <span className="px-2.5 py-0.5 rounded-full bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] font-mono text-[9.5px] font-bold uppercase tracking-wider">
                FOCO IMEDIATO · {todayOrNextItem.scheduled_date === todayIso ? "HOJE" : `PRÓXIMA PAUTA (${todayOrNextItem.scheduled_date})`}
              </span>
              <span className="font-mono text-[10px] font-bold uppercase text-[var(--mz-gold-text)]">
                {formatLabelShort(todayOrNextItem.format)} ·{" "}
                {todayOrNextItem.role_family === "brand" ? "Construção de Marca" : "Ativação Comercial"} ·{" "}
                Camada {todayOrNextItem.content_tier.toUpperCase()}
              </span>
            </div>
            <h3 className="font-abhaya text-2xl font-bold text-[var(--mz-text)]">
              {todayOrNextItem.title}
            </h3>
            <p className="text-xs text-[var(--mz-muted)] line-clamp-1">
              Swipe File: <strong className="text-[var(--mz-text)]">{todayOrNextItem.swipe_study_label || "Acervo Marco Zero"}</strong>
              {todayOrNextItem.cep_trigger ? ` · Gatilho CEP: "${todayOrNextItem.cep_trigger}"` : ""}
            </p>
          </div>
          <div className="flex items-center gap-2.5 shrink-0">
            <button
              type="button"
              onClick={onGoToCalendar}
              className="mz-btn-secondary px-4 py-2.5 text-xs font-bold inline-flex items-center gap-1.5 cursor-pointer"
            >
              <Calendar className="w-3.5 h-3.5" />
              <span>Abrir Calendário</span>
            </button>
            <button
              type="button"
              onClick={() => onOpenItemInProduction(todayOrNextItem)}
              className="mz-btn-primary px-5 py-2.5 text-xs font-bold inline-flex items-center gap-1.5 cursor-pointer"
            >
              <PenTool className="w-3.5 h-3.5" />
              <span>Produzir esta Peça →</span>
            </button>
          </div>
        </div>
      )}

      {/* 2. SELETOR DOS 4 HORIZONTES ENCADEADOS (12m -> 6m -> 3m -> 1m) */}
      <div
        role="tablist"
        aria-label="Seleção de Horizonte do Plano Estratégico"
        className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3"
      >
        {(["12m", "6m", "3m", "1m"] as HorizonCode[]).map((h) => {
          const plan = plansByHorizon[h];
          const isSelected = activeHorizon === h;
          const info = HORIZON_LABELS[h];
          return (
            <button
              key={h}
              type="button"
              role="tab"
              aria-selected={isSelected}
              disabled={!plan}
              onClick={() => plan && onSelectHorizon(h)}
              className={`p-4 rounded-2xl border text-left transition-all cursor-pointer focus-visible:ring-2 focus-visible:ring-[#8A6832] disabled:opacity-45 ${
                isSelected
                  ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] border-[var(--mz-action-bg)] shadow-md"
                  : "bg-[var(--mz-surface)] hover:bg-[var(--mz-subtle)] text-[var(--mz-text)] border-[var(--mz-rule)]"
              }`}
            >
              <div className="flex items-center justify-between gap-2">
                <span className="font-mono text-[10px] font-bold uppercase tracking-[0.16em] opacity-80">
                  {info.full}
                </span>
                {plan && (
                  <span className="font-mono text-[9.5px] font-bold px-2 py-0.5 rounded-full bg-black/15">
                    v{plan.version}
                  </span>
                )}
              </div>
              <p className="font-abhaya text-2xl font-bold mt-1">{info.short}</p>
              <p className="text-[11px] opacity-80 mt-0.5 line-clamp-2">{info.sub}</p>
              {plan && (
                <span className="font-mono text-[10px] opacity-75 block mt-2">
                  {plan.start_date} → {plan.end_date}
                </span>
              )}
            </button>
          );
        })}
      </div>

      {/* 3. PAINEL CENTRAL DO HORIZONTE SELECIONADO */}
      <div className="p-6 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-5">
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4 pb-4 border-b border-[var(--mz-rule)]">
          <div className="space-y-1">
            <div className="flex items-center gap-2 flex-wrap">
              <span className="font-mono text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)]">
                {HORIZON_LABELS[currentPlan.horizon].full} · {modelMeta.label}
              </span>
              <span className="px-2.5 py-0.5 rounded-full bg-[var(--mz-subtle)] border border-[var(--mz-rule)] font-mono text-[10px] font-bold text-[var(--mz-text)]">
                Capacidade: {currentPlan.cadence_per_week} peças/semana
              </span>
            </div>
            <h2 className="font-abhaya text-2xl sm:text-3xl font-bold text-[var(--mz-text)]">
              {currentPlan.primary_objective}
            </h2>
            {currentPlan.strategic_summary && (
              <p className="text-xs text-[var(--mz-muted)] leading-relaxed max-w-4xl">
                {currentPlan.strategic_summary}
              </p>
            )}
          </div>

          <div className="flex items-center gap-2 flex-wrap shrink-0">
            {nextChildHorizon && (
              <button
                type="button"
                disabled={deriving}
                onClick={handleDeriveNext}
                className="mz-btn-secondary px-3.5 py-2 text-xs font-bold inline-flex items-center gap-1.5 cursor-pointer disabled:opacity-50"
              >
                {deriving ? <RotateCw className="w-3.5 h-3.5 animate-spin" /> : <Plus className="w-3.5 h-3.5" />}
                <span>Derivar Próximo Recorte ({nextChildHorizon})</span>
              </button>
            )}
            <button
              type="button"
              onClick={onOpenNewPlanWizard}
              className="mz-btn-secondary px-3.5 py-2 text-xs font-bold inline-flex items-center gap-1.5 cursor-pointer"
            >
              <Target className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
              <span>Novo Plano</span>
            </button>
          </div>
        </div>

        {/* Barra Binet & Field do Plano */}
        <div className="p-4 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] space-y-2">
          <div className="flex items-center justify-between text-xs font-bold">
            <span className="text-[var(--mz-gold-text)]">
              Construção de Marca ({currentPlan.brand_mix_pct}%) · Alcance, Disponibilidade Mental &amp; CEPs
            </span>
            <span className="text-[var(--mz-text)]">
              Ativação Comercial ({currentPlan.activation_mix_pct}%) · Cliques, Conversas &amp; Vendas
            </span>
          </div>
          <div className="h-3 rounded-full overflow-hidden flex bg-[var(--mz-surface)] border border-[var(--mz-rule)]">
            <div style={{ width: `${currentPlan.brand_mix_pct}%` }} className="bg-[#C7A96F]" />
            <div style={{ width: `${currentPlan.activation_mix_pct}%` }} className="bg-[#261810]" />
          </div>
        </div>

        {/* Metas Separadas: Marca vs. Ativação */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
          <div className="space-y-3">
            <span className="font-mono text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)] block">
              METAS DE LONGO PRAZO · CONSTRUÇÃO DE MARCA (SHARP &amp; ROMANIUK)
            </span>
            {brandGoals.map((g) => {
              const badge = PACE_BADGE[g.pace_status] || PACE_BADGE.on_track;
              return (
                <div
                  key={g.id}
                  className="p-4 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] space-y-2"
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-xs font-bold text-[var(--mz-text)]">{g.label}</span>
                    <span className={`px-2 py-0.5 rounded-full font-mono text-[9.5px] font-bold ${badge.cls}`}>
                      {badge.label}
                    </span>
                  </div>
                  <div className="flex items-baseline justify-between font-mono text-xs">
                    <span className="text-[var(--mz-muted)]">
                      Realizado: <strong className="text-[var(--mz-text)]">{formatNumberBr(g.current_value, g.unit)}</strong>
                    </span>
                    <span className="text-[var(--mz-gold-text)] font-bold">
                      Meta: {formatNumberBr(g.target_value, g.unit)} ({g.achievement_pct}%)
                    </span>
                  </div>
                  <div className="h-1.5 rounded-full bg-[var(--mz-surface)] overflow-hidden">
                    <div
                      style={{ width: `${Math.min(100, g.achievement_pct)}%` }}
                      className="h-full bg-[#8A6832]"
                    />
                  </div>
                </div>
              );
            })}
          </div>

          <div className="space-y-3">
            <span className="font-mono text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-text)] block">
              METAS DE CURTO PRAZO · ATIVAÇÃO COMERCIAL (RESPOSTA DIRETA)
            </span>
            {activationGoals.map((g) => {
              const badge = PACE_BADGE[g.pace_status] || PACE_BADGE.on_track;
              return (
                <div
                  key={g.id}
                  className="p-4 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] space-y-2"
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-xs font-bold text-[var(--mz-text)]">{g.label}</span>
                    <span className={`px-2 py-0.5 rounded-full font-mono text-[9.5px] font-bold ${badge.cls}`}>
                      {badge.label}
                    </span>
                  </div>
                  <div className="flex items-baseline justify-between font-mono text-xs">
                    <span className="text-[var(--mz-muted)]">
                      Realizado: <strong className="text-[var(--mz-text)]">{formatNumberBr(g.current_value, g.unit)}</strong>
                    </span>
                    <span className="text-[var(--mz-text)] font-bold">
                      Meta: {formatNumberBr(g.target_value, g.unit)} ({g.achievement_pct}%)
                    </span>
                  </div>
                  <div className="h-1.5 rounded-full bg-[var(--mz-surface)] overflow-hidden">
                    <div
                      style={{ width: `${Math.min(100, g.achievement_pct)}%` }}
                      className="h-full bg-[#261810]"
                    />
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </div>

      {/* 4. CAMPANHAS DO HORIZONTE + AUDITORIA CIENTÍFICA & COBERTURA DE CEPs */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        <div className="lg:col-span-7 p-6 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-4">
          <div className="flex items-center justify-between gap-2">
            <div>
              <span className="font-mono text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)] block">
                ARQUITETURA DE CICLOS E SAZONALIDADE
              </span>
              <h3 className="font-abhaya text-2xl font-bold text-[var(--mz-text)]">
                Campanhas Planejadas no Período ({currentPlan.campaigns.length})
              </h3>
            </div>
            <button
              type="button"
              onClick={onGoToCalendar}
              className="text-xs font-bold text-[var(--mz-gold-text)] hover:underline inline-flex items-center gap-1 cursor-pointer"
            >
              <span>Ver no Calendário</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </button>
          </div>

          <div className="space-y-3">
            {currentPlan.campaigns.map((camp) => (
              <div
                key={camp.id}
                className="p-4 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] space-y-2.5"
              >
                <div className="flex items-center justify-between gap-2 flex-wrap">
                  <span className="text-sm font-bold text-[var(--mz-text)]">{camp.name}</span>
                  <span className="font-mono text-[10px] font-bold px-2.5 py-0.5 rounded-full bg-[var(--mz-surface)] border border-[var(--mz-rule)] text-[var(--mz-gold-text)] uppercase">
                    Ciclo: {camp.sales_cycle_code} · {camp.start_date} a {camp.end_date}
                  </span>
                </div>
                {camp.phases_schedule?.length > 0 && (
                  <div className="flex flex-wrap gap-1.5">
                    {camp.phases_schedule.map((ph) => (
                      <span
                        key={`${camp.id}-${ph.step}`}
                        className="px-2 py-1 rounded-lg bg-[var(--mz-surface)] border border-[var(--mz-rule)] font-mono text-[9.5px] text-[var(--mz-muted)]"
                      >
                        <strong className="text-[var(--mz-text)]">
                          {PHASE_LABELS[ph.phase] || ph.phase}
                        </strong>{" "}
                        ({ph.start_date.slice(5)}→{ph.end_date.slice(5)})
                      </span>
                    ))}
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>

        <div className="lg:col-span-5 p-6 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-4">
          <div className="flex items-center gap-2">
            <ShieldCheck className="w-4 h-4 text-[var(--mz-gold-text)]" />
            <span className="font-mono text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)]">
              AUDITORIA DE QUALIDADE &amp; COBERTURA DE CEPs
            </span>
          </div>

          {qa && (
            <div className="grid grid-cols-2 gap-2.5">
              <div className="p-3 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
                <span className="font-mono text-[9.5px] uppercase text-[var(--mz-muted)] block">
                  Cobertura de CEPs
                </span>
                <span className="font-mono text-lg font-bold text-emerald-700">
                  {qa.cep_coverage_pct}%
                </span>
              </div>
              <div className="p-3 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
                <span className="font-mono text-[9.5px] uppercase text-[var(--mz-muted)] block">
                  Capacidade Semanal
                </span>
                <span className="font-mono text-sm font-bold text-[var(--mz-text)] flex items-center gap-1 mt-0.5">
                  {qa.respects_capacity ? (
                    <>
                      <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" /> Respeitada ({qa.max_items_in_any_week}/{qa.cadence_limit_per_week})
                    </>
                  ) : (
                    <>
                      <AlertTriangle className="w-3.5 h-3.5 text-amber-600" /> Acima ({qa.max_items_in_any_week}/{qa.cadence_limit_per_week})
                    </>
                  )}
                </span>
              </div>
              <div className="p-3 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
                <span className="font-mono text-[9.5px] uppercase text-[var(--mz-muted)] block">
                  Anti-Repetição
                </span>
                <span className="font-mono text-xs font-bold text-[var(--mz-text)] block mt-1">
                  {qa.has_duplicate_titles ? "Títulos repetidos" : "100% Títulos Únicos"}
                </span>
              </div>
              <div className="p-3 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
                <span className="font-mono text-[9.5px] uppercase text-[var(--mz-muted)] block">
                  Mix Realizado (1m)
                </span>
                <span className="font-mono text-xs font-bold text-[var(--mz-gold-text)] block mt-1">
                  {qa.realized_brand_pct ?? currentPlan.brand_mix_pct}% Marca /{" "}
                  {qa.realized_activation_pct ?? currentPlan.activation_mix_pct}% Venda
                </span>
              </div>
            </div>
          )}

          <div className="space-y-2 pt-1">
            <span className="font-mono text-[9.5px] font-bold uppercase tracking-wider text-[var(--mz-muted)] block">
              Category Entry Points (Negócio) Ancorados no Plano:
            </span>
            <div className="space-y-1.5 max-h-56 overflow-y-auto custom-scrollbar pr-1">
              {(currentPlan.cep_targets || []).map((c) => (
                <div
                  key={c.code}
                  className="p-2.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs flex items-start gap-2"
                >
                  <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600 shrink-0 mt-0.5" />
                  <div>
                    <span className="font-mono text-[9px] font-bold text-[var(--mz-gold-text)] mr-1.5">
                      {c.code}
                    </span>
                    <span className="text-[var(--mz-text)] font-medium">{c.cep}</span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
