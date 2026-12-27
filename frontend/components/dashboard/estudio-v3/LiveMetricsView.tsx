"use client";

import React, { useCallback, useEffect, useState } from "react";
import {
  BarChart3,
  RotateCw,
  TrendingUp,
  TrendingDown,
  Minus,
  CheckCircle2,
  AlertTriangle,
  Plus,
  Award,
  Sliders,
  ShieldCheck,
  Compass,
} from "lucide-react";
import ContentAttributionAudit from "@/components/dashboard/marco-zero/ContentAttributionAudit";
import {
  HORIZON_LABELS,
  HorizonCode,
  LiveMetricsDashboardResponse,
  RecalibrationSuggestion,
  StudioPlanDetail,
  formatLabelShort,
  formatNumberBr,
} from "./types";

interface LiveMetricsViewProps {
  plansByHorizon: Partial<Record<HorizonCode, StudioPlanDetail>>;
  apiUrl: string;
  getAuthHeaders: () => Record<string, string>;
  onOpenWizardIfEmpty: () => void;
  onPlanRecalibrated?: () => Promise<void>;
}

const PACE_STYLE: Record<string, { label: string; cls: string; bar: string }> = {
  ahead: {
    label: "Adiantado",
    cls: "bg-emerald-600/15 text-emerald-800 border border-emerald-600/35",
    bar: "bg-emerald-600",
  },
  on_track: {
    label: "No Prazo",
    cls: "bg-[var(--mz-gold)]/20 text-[var(--mz-gold-text)] border border-[var(--mz-gold)]/45",
    bar: "bg-[#8A6832]",
  },
  at_risk: {
    label: "Em Atenção",
    cls: "bg-amber-500/15 text-amber-800 border border-amber-500/40",
    bar: "bg-amber-600",
  },
  behind: {
    label: "Atrasado",
    cls: "bg-rose-500/15 text-rose-800 border border-rose-500/35",
    bar: "bg-rose-600",
  },
};

const SOURCE_LABELS: Record<string, string> = {
  meta_graph_api: "Meta Graph / Radar",
  apify_radar: "Radar Instagram",
  first_party_linkpage: "Linkpage First-Party",
  manual_self_reported: "Registro Assistido",
  internal_plan_audit: "Auditoria do Plano",
};

export default function LiveMetricsView({
  plansByHorizon,
  apiUrl,
  getAuthHeaders,
  onOpenWizardIfEmpty,
  onPlanRecalibrated,
}: LiveMetricsViewProps) {
  const defaultHorizon: HorizonCode = plansByHorizon["12m"]
    ? "12m"
    : plansByHorizon["3m"]
      ? "3m"
      : plansByHorizon["1m"]
        ? "1m"
        : "6m";

  const [selectedHorizon, setSelectedHorizon] = useState<HorizonCode>(defaultHorizon);
  const [dashboard, setDashboard] = useState<LiveMetricsDashboardResponse | null>(null);
  const [loading, setLoading] = useState(false);

  // Formulário rápido de Registro Manual Assistido (Camada 3 ADR-001)
  const [metricType, setMetricType] = useState<string>("lead");
  const [quantity, setQuantity] = useState<number>(1);
  const [revenueBrl, setRevenueBrl] = useState<string>("");
  const [notes, setNotes] = useState<string>("");
  const [recordingManual, setRecordingManual] = useState(false);

  // Confirmação explícita de recalibração (nunca altera sozinho!)
  const [confirmingSuggestionId, setConfirmingSuggestionId] = useState<string | null>(null);
  const [applyingId, setApplyingId] = useState<string | null>(null);
  const [toastMsg, setToastMsg] = useState<string | null>(null);

  const activePlan = plansByHorizon[selectedHorizon] || plansByHorizon["1m"] || plansByHorizon["12m"];

  const fetchDashboard = useCallback(
    async (planId: number) => {
      setLoading(true);
      try {
        const res = await fetch(`${apiUrl}/api/studio/metrics/plans/${planId}/dashboard`, {
          headers: getAuthHeaders(),
        });
        if (res.ok) {
          setDashboard(await res.json());
        }
      } finally {
        setLoading(false);
      }
    },
    [apiUrl, getAuthHeaders]
  );

  useEffect(() => {
    if (activePlan?.id) {
      fetchDashboard(activePlan.id);
    }
  }, [activePlan?.id, fetchDashboard]);

  const handleRecordManualMetric = async () => {
    if (!activePlan) return;
    setRecordingManual(true);
    setToastMsg(null);
    try {
      const res = await fetch(`${apiUrl}/api/studio/metrics/manual`, {
        method: "POST",
        headers: getAuthHeaders(),
        body: JSON.stringify({
          metric_type: metricType,
          quantity: Math.max(1, Number(quantity) || 1),
          revenue_brl: metricType === "sale" ? Math.max(0, Number(revenueBrl) || 0) : 0,
          channel: "instagram",
          notes: notes.trim() || null,
        }),
      });
      if (res.ok) {
        setNotes("");
        if (metricType === "sale") setRevenueBrl("");
        await fetchDashboard(activePlan.id);
        setToastMsg("Resultado registrado com sucesso! Semáforo do plano atualizado.");
      }
    } finally {
      setRecordingManual(false);
    }
  };

  const handleConfirmAndApplyRecalibration = async (sugg: RecalibrationSuggestion) => {
    const targetPlan = plansByHorizon["1m"] || activePlan;
    if (!targetPlan) return;
    setApplyingId(sugg.id);
    setToastMsg(null);
    try {
      const res = await fetch(`${apiUrl}/api/studio/metrics/plans/${targetPlan.id}/recalibrate`, {
        method: "POST",
        headers: getAuthHeaders(),
        body: JSON.stringify({
          suggestion_id: sugg.id,
          action_type: sugg.apply_action.action_type,
          new_brand_pct: sugg.apply_action.new_brand_pct,
          target_format: sugg.apply_action.target_format,
          ceps: sugg.apply_action.ceps,
          max_slots: sugg.apply_action.max_slots || 2,
          confirmed: true,
        }),
      });
      if (res.ok) {
        const data = await res.json();
        setConfirmingSuggestionId(null);
        setToastMsg(
          `Recalibração aplicada (Plano v${data.new_version}): ${data.applied_note?.summary || "slots futuros ajustados."}`
        );
        if (onPlanRecalibrated) {
          await onPlanRecalibrated();
        }
        if (activePlan?.id) {
          await fetchDashboard(activePlan.id);
        }
      }
    } finally {
      setApplyingId(null);
    }
  };

  if (!activePlan) {
    return (
      <div className="space-y-6">
        <div className="p-10 rounded-3xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] text-center space-y-4">
          <BarChart3 className="w-8 h-8 text-[var(--mz-gold-text)] mx-auto" />
          <h3 className="font-abhaya text-3xl font-bold text-[var(--mz-text)]">
            Crie seu Plano para ativar o Semáforo de Metas e o Plano Vivo
          </h3>
          <button
            type="button"
            onClick={onOpenWizardIfEmpty}
            className="mz-btn-primary px-6 py-3 text-xs font-bold cursor-pointer"
          >
            Criar Plano Estratégico (5 Passos)
          </button>
        </div>
        <ContentAttributionAudit />
      </div>
    );
  }

  const brandGoals = (dashboard?.goals_semaphore || []).filter((g) => g.family === "brand");
  const actGoals = (dashboard?.goals_semaphore || []).filter((g) => g.family === "activation");

  return (
    <div className="space-y-6">
      {/* =====================================================================
          1. BARRA DE CONTROLE DE HORIZONTE + STATUS DAS 3 CAMADAS HÍBRIDAS (ADR-001)
          ===================================================================== */}
      <div className="p-5 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-gold)]/45 space-y-4">
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
          <div>
            <span className="font-mono text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)] block">
              PLANO VIVO EM TEMPO REAL · ARQUITETURA HÍBRIDA DE 3 CAMADAS
            </span>
            <h2 className="font-abhaya text-2xl sm:text-3xl font-bold text-[var(--mz-text)]">
              {dashboard?.plan_title || activePlan.title} (v{dashboard?.version || activePlan.version})
            </h2>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            {(["12m", "6m", "3m", "1m"] as HorizonCode[]).map((h) => {
              const exists = Boolean(plansByHorizon[h]);
              return (
                <button
                  key={h}
                  type="button"
                  disabled={!exists}
                  onClick={() => setSelectedHorizon(h)}
                  className={`px-3 py-1.5 rounded-xl font-mono text-xs font-bold border cursor-pointer disabled:opacity-40 ${
                    selectedHorizon === h
                      ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] border-[var(--mz-action-bg)]"
                      : "bg-[var(--mz-subtle)] text-[var(--mz-text)] border-[var(--mz-rule)]"
                  }`}
                >
                  {HORIZON_LABELS[h].short}
                </button>
              );
            })}

            <button
              type="button"
              disabled={loading}
              onClick={() => fetchDashboard(activePlan.id)}
              className="mz-btn-secondary px-3.5 py-1.5 text-xs font-bold inline-flex items-center gap-1.5 cursor-pointer"
            >
              <RotateCw className={`w-3.5 h-3.5 ${loading ? "animate-spin text-[var(--mz-gold)]" : ""}`} />
              <span>Sincronizar Agora</span>
            </button>
          </div>
        </div>

        {/* Pílulas de Saúde das Fontes */}
        {dashboard && (
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-2.5 pt-3 border-t border-[var(--mz-rule)] text-xs">
            <div className="p-3 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
              <span className="font-mono text-[9px] uppercase text-[var(--mz-muted)] block">
                Camada 01 · Radar Instagram
              </span>
              <span className="font-bold text-emerald-700">
                Ativo ({dashboard.data_sources_status.newly_reconciled_plan_items} novas reconciliações)
              </span>
            </div>
            <div className="p-3 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
              <span className="font-mono text-[9px] uppercase text-[var(--mz-muted)] block">
                Camada 02 · Meta Graph API
              </span>
              <span className="font-bold text-[var(--mz-text)]">
                {dashboard.data_sources_status.meta_graph_oauth_connected
                  ? "Conectada (OAuth Oficial)"
                  : "Contingência Automática Radar"}
              </span>
            </div>
            <div className="p-3 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
              <span className="font-mono text-[9px] uppercase text-[var(--mz-muted)] block">
                Camada 03 · Linkpage + Manual
              </span>
              <span className="font-bold text-[var(--mz-text)]">
                {dashboard.data_sources_status.first_party_linkpage_events} cliques ·{" "}
                {dashboard.data_sources_status.manual_self_reported_entries} registros
              </span>
            </div>
            <div className="p-3 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
              <span className="font-mono text-[9px] uppercase text-[var(--mz-muted)] block">
                CEPs Executados (Negócio)
              </span>
              <span className="font-bold text-[var(--mz-gold-text)]">
                {dashboard.cep_execution.executed_coverage_pct}% ({dashboard.cep_execution.covered_count} gatilhos ativos)
              </span>
            </div>
          </div>
        )}

        {toastMsg && (
          <div className="p-3 rounded-xl bg-emerald-600/12 border border-emerald-600/35 text-xs font-semibold text-emerald-900 flex items-center justify-between">
            <span>{toastMsg}</span>
            <button
              type="button"
              onClick={() => setToastMsg(null)}
              className="font-mono text-[10px] underline cursor-pointer"
            >
              Fechar
            </button>
          </div>
        )}
      </div>

      {/* =====================================================================
          2. REGISTRO MANUAL ASSISTIDO DE CONVERSÃO (DIRECT, LEADS, REUNIÕES, VENDAS)
          ===================================================================== */}
      <div className="p-5 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-3">
        <div className="flex items-center justify-between flex-wrap gap-2">
          <div>
            <span className="font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--mz-gold-text)] block">
              CHECK-IN RÁPIDO DE ATIVAÇÃO COMERCIAL (CAMADA 03)
            </span>
            <p className="text-xs text-[var(--mz-muted)]">
              Registre conversas iniciadas no Direct/WhatsApp, leads, reuniões agendadas ou vendas fechadas para atualizar o Semáforo.
            </p>
          </div>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-12 gap-2.5 items-end">
          <div className="sm:col-span-3">
            <label className="block font-mono text-[9.5px] font-bold uppercase text-[var(--mz-muted)] mb-1">
              Tipo de Resultado
            </label>
            <select
              value={metricType}
              onChange={(e) => setMetricType(e.target.value)}
              className="w-full px-3 py-2 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs font-bold text-[var(--mz-text)]"
            >
              <option value="conversation">Conversa Comercial (Direct/WPP)</option>
              <option value="keyword">Palavra-Chave de CTA Recebida</option>
              <option value="lead">Lead Qualificado</option>
              <option value="meeting">Reunião / Diagnóstico Agendado</option>
              <option value="sale">Venda Fechada (R$)</option>
            </select>
          </div>

          <div className="sm:col-span-2">
            <label className="block font-mono text-[9.5px] font-bold uppercase text-[var(--mz-muted)] mb-1">
              Quantidade
            </label>
            <input
              type="number"
              min={1}
              value={quantity}
              onChange={(e) => setQuantity(Number(e.target.value))}
              className="w-full px-3 py-2 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs font-bold text-[var(--mz-text)]"
            />
          </div>

          {metricType === "sale" && (
            <div className="sm:col-span-2">
              <label className="block font-mono text-[9.5px] font-bold uppercase text-[var(--mz-muted)] mb-1">
                Valor Total (R$)
              </label>
              <input
                type="number"
                min={0}
                step={100}
                placeholder="Ex.: 3500"
                value={revenueBrl}
                onChange={(e) => setRevenueBrl(e.target.value)}
                className="w-full px-3 py-2 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs font-bold text-[var(--mz-text)]"
              />
            </div>
          )}

          <div className={metricType === "sale" ? "sm:col-span-3" : "sm:col-span-5"}>
            <label className="block font-mono text-[9.5px] font-bold uppercase text-[var(--mz-muted)] mb-1">
              Observação / Origem (opcional)
            </label>
            <input
              type="text"
              placeholder="Ex.: Veio do Carrossel sobre Rituais"
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
              className="w-full px-3 py-2 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)]"
            />
          </div>

          <div className="sm:col-span-2">
            <button
              type="button"
              disabled={recordingManual}
              onClick={handleRecordManualMetric}
              className="w-full mz-btn-primary py-2 px-3 text-xs font-bold inline-flex items-center justify-center gap-1 cursor-pointer disabled:opacity-50"
            >
              <Plus className="w-3.5 h-3.5" />
              <span>{recordingManual ? "Salvando..." : "Registrar"}</span>
            </button>
          </div>
        </div>
      </div>

      {/* =====================================================================
          3. SEMÁFORO VIVO POR META (FAMÍLIA MARCA VS. FAMÍLIA ATIVAÇÃO)
          ===================================================================== */}
      {dashboard && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {[
            { title: "Família de Marca · Longo Prazo (Sharp & Romaniuk)", items: brandGoals },
            { title: "Família de Ativação · Curto Prazo (Resposta Direta)", items: actGoals },
          ].map((group, gIdx) => (
            <div
              key={gIdx}
              className="p-6 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-4"
            >
              <span className="font-mono text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)] block">
                {group.title}
              </span>

              <div className="space-y-3">
                {group.items.map((g) => {
                  const st = PACE_STYLE[g.pace_status] || PACE_STYLE.on_track;
                  const TrendIcon =
                    g.trend === "up" ? TrendingUp : g.trend === "down" ? TrendingDown : Minus;
                  return (
                    <div
                      key={g.id}
                      className="p-4 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] space-y-2"
                    >
                      <div className="flex items-center justify-between gap-2 flex-wrap">
                        <span className="text-sm font-bold text-[var(--mz-text)]">{g.label}</span>
                        <div className="flex items-center gap-1.5">
                          <span className="inline-flex items-center gap-1 font-mono text-[9.5px] text-[var(--mz-muted)]">
                            <TrendIcon className="w-3 h-3" />
                            {g.trend === "up" ? "Subindo" : g.trend === "down" ? "Queda" : "Estável"}
                          </span>
                          <span className={`px-2 py-0.5 rounded-full font-mono text-[9.5px] font-bold ${st.cls}`}>
                            {st.label}
                          </span>
                        </div>
                      </div>

                      <div className="flex items-baseline justify-between font-mono text-xs">
                        <span>
                          Realizado:{" "}
                          <strong className="text-[var(--mz-text)]">
                            {formatNumberBr(g.current_value, g.unit)}
                          </strong>
                        </span>
                        <span className="text-[var(--mz-gold-text)] font-bold">
                          Meta: {formatNumberBr(g.target_value, g.unit)} ({g.achievement_pct}%)
                        </span>
                      </div>

                      <div className="h-2 rounded-full bg-[var(--mz-surface)] overflow-hidden">
                        <div
                          style={{ width: `${Math.min(100, g.achievement_pct)}%` }}
                          className={`h-full ${st.bar} transition-all`}
                        />
                      </div>

                      <div className="flex items-center justify-between gap-2 text-[11px] text-[var(--mz-muted)]">
                        <span className="line-clamp-2">{g.recommended_action}</span>
                        <span className="font-mono text-[9px] shrink-0">
                          {SOURCE_LABELS[g.primary_source] || g.primary_source}
                        </span>
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          ))}
        </div>
      )}

      {/* =====================================================================
          4. RECALIBRAÇÃO SUGERIDA DO PLANO VIVO (>= 3 AJUSTES ACIONÁVEIS) + APRENDIZADO DA PERSONA
          ===================================================================== */}
      {dashboard && (
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
          {/* Coluna Esquerda: >= 3 Sugestões Acionáveis */}
          <div className="lg:col-span-7 p-6 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-gold)]/45 space-y-4">
            <div className="flex items-center justify-between gap-2 flex-wrap">
              <div>
                <span className="font-mono text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)] flex items-center gap-1.5">
                  <Sliders className="w-3.5 h-3.5" /> RECALIBRAÇÃO SUGERIDA · NUNCA ALTERA SOZINHO
                </span>
                <h3 className="font-abhaya text-2xl font-bold text-[var(--mz-text)] mt-0.5">
                  Ajustes Acionáveis para o Trimestre / Mês ({dashboard.recalibration_suggestions.length})
                </h3>
              </div>
            </div>

            <div className="space-y-3.5">
              {dashboard.recalibration_suggestions.map((sugg) => {
                const isConfirming = confirmingSuggestionId === sugg.id;
                const isApplying = applyingId === sugg.id;
                return (
                  <div
                    key={sugg.id}
                    className="p-4 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] space-y-2.5"
                  >
                    <div className="flex items-start justify-between gap-2">
                      <h4 className="text-sm font-bold text-[var(--mz-text)] leading-snug">
                        {sugg.title}
                      </h4>
                      <span
                        className={`px-2 py-0.5 rounded-full font-mono text-[9px] font-bold uppercase shrink-0 ${
                          sugg.severity === "high"
                            ? "bg-amber-500/20 text-amber-900"
                            : "bg-[var(--mz-gold)]/20 text-[var(--mz-gold-text)]"
                        }`}
                      >
                        {sugg.severity === "high" ? "Prioridade Alta" : "Oportunidade"}
                      </span>
                    </div>

                    <p className="text-xs text-[var(--mz-muted)] leading-relaxed">
                      <strong className="text-[var(--mz-text)]">Evidência:</strong> {sugg.evidence}
                    </p>
                    <p className="text-xs text-[var(--mz-text)] font-medium leading-relaxed">
                      <strong className="text-[var(--mz-gold-text)]">Ação proposta:</strong>{" "}
                      {sugg.proposed_change}
                    </p>

                    <div className="pt-1 flex items-center justify-end gap-2">
                      {!isConfirming ? (
                        <button
                          type="button"
                          onClick={() => setConfirmingSuggestionId(sugg.id)}
                          className="mz-btn-secondary px-3.5 py-2 text-xs font-bold cursor-pointer"
                        >
                          Revisar &amp; Aplicar Ajuste
                        </button>
                      ) : (
                        <div className="flex items-center gap-2 flex-wrap">
                          <span className="text-[11px] font-semibold text-[var(--mz-muted)]">
                            Afeta apenas itens futuros ainda planejados:
                          </span>
                          <button
                            type="button"
                            onClick={() => setConfirmingSuggestionId(null)}
                            className="px-3 py-1.5 rounded-lg border border-[var(--mz-rule)] text-xs cursor-pointer"
                          >
                            Cancelar
                          </button>
                          <button
                            type="button"
                            disabled={isApplying}
                            onClick={() => handleConfirmAndApplyRecalibration(sugg)}
                            className="mz-btn-primary px-4 py-1.5 text-xs font-bold inline-flex items-center gap-1.5 cursor-pointer disabled:opacity-50"
                          >
                            <CheckCircle2 className="w-3.5 h-3.5" />
                            <span>{isApplying ? "Aplicando..." : "Confirmar Recalibração"}</span>
                          </button>
                        </div>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>

            {dashboard.recalibration_history.length > 0 && (
              <div className="pt-3 border-t border-[var(--mz-rule)] space-y-1.5">
                <span className="font-mono text-[9.5px] font-bold uppercase text-[var(--mz-muted)] block">
                  Histórico Auditável de Recalibrações:
                </span>
                {dashboard.recalibration_history.slice(-3).map((h, i) => (
                  <p key={i} className="text-[11px] text-[var(--mz-muted)]">
                    <strong className="font-mono text-[var(--mz-gold-text)]">v{h.version}:</strong>{" "}
                    {h.summary}
                  </p>
                ))}
              </div>
            )}
          </div>

          {/* Coluna Direita: Aprendizado por Formato, Gancho e Swipe File */}
          <div className="lg:col-span-5 p-6 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-4">
            <div className="flex items-center gap-2">
              <Award className="w-4 h-4 text-[var(--mz-gold-text)]" />
              <span className="font-mono text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)]">
                APRENDIZADO DA SUA PERSONA (FORMATOS &amp; SWIPE FILE)
              </span>
            </div>

            {dashboard.persona_learnings.measured_items_count === 0 ? (
              <div className="p-4 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs text-[var(--mz-muted)] leading-relaxed">
                Assim que suas primeiras peças marcadas como <strong>À Espreita</strong> forem publicadas e detectadas no Instagram, o ranking real de formatos, ganchos e cartas do Swipe File para o seu público aparecerá aqui automaticamente.
              </div>
            ) : (
              <div className="space-y-4">
                <div className="grid grid-cols-2 gap-2.5">
                  <div className="p-3 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
                    <span className="font-mono text-[9px] uppercase text-[var(--mz-muted)] block">
                      Formato Campeão
                    </span>
                    <span className="text-sm font-bold text-[var(--mz-text)]">
                      {formatLabelShort(dashboard.persona_learnings.best_format || "reels")}
                    </span>
                  </div>
                  <div className="p-3 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
                    <span className="font-mono text-[9px] uppercase text-[var(--mz-muted)] block">
                      Peças Reconciliadas
                    </span>
                    <span className="text-sm font-bold text-emerald-700">
                      {dashboard.persona_learnings.measured_items_count} publicações
                    </span>
                  </div>
                </div>

                <div className="space-y-2">
                  <span className="font-mono text-[9.5px] font-bold uppercase text-[var(--mz-muted)] block">
                    Desempenho Médio por Formato:
                  </span>
                  {dashboard.persona_learnings.format_rankings.map((fr) => (
                    <div
                      key={fr.format}
                      className="p-3 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] flex items-center justify-between text-xs"
                    >
                      <span className="font-bold text-[var(--mz-text)]">
                        {formatLabelShort(fr.format)} ({fr.pieces_measured})
                      </span>
                      <span className="font-mono text-[11px] text-[var(--mz-gold-text)]">
                        ~{fr.avg_interactions} interações · ~{fr.avg_reach} alcance
                      </span>
                    </div>
                  ))}
                </div>

                {dashboard.persona_learnings.top_performing_pieces.length > 0 && (
                  <div className="space-y-2">
                    <span className="font-mono text-[9.5px] font-bold uppercase text-[var(--mz-muted)] block">
                      Top Ganchos &amp; Cartas do Swipe File na Conta:
                    </span>
                    {dashboard.persona_learnings.top_performing_pieces.map((tp) => (
                      <div
                        key={tp.item_id}
                        className="p-3 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs space-y-1"
                      >
                        <p className="font-bold text-[var(--mz-text)] line-clamp-2">{tp.title}</p>
                        <p className="text-[10.5px] text-[var(--mz-muted)]">
                          {tp.swipe_study_label} · <strong>{tp.interactions} interações</strong>
                        </p>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      )}

      {/* =====================================================================
          5. CONFERÊNCIA DETALHADA DO RADAR À ESPREITA (POSTS ATRIBUÍDOS VS AVULSOS)
          ===================================================================== */}
      <ContentAttributionAudit />
    </div>
  );
}
