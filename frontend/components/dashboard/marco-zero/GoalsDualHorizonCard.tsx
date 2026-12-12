"use client";

import React, { useState } from "react";
import Link from "next/link";
import { ArrowRight, Plus, Target } from "lucide-react";
import { Panel, SectionHead } from "./ui";
import type { DeepInstagramProfile } from "./InstagramDeepPanel";

interface GoalsDualHorizonCardProps {
  profile: DeepInstagramProfile | null;
  apiUrl: string;
  headers: Record<string, string>;
  onGoalLogged: () => Promise<void>;
}

const PACE_BADGES: Record<string, { label: string; cls: string }> = {
  ahead: { label: "Adiantado", cls: "bg-emerald-600/15 text-emerald-800 border-emerald-600/35" },
  on_track: { label: "No Prazo", cls: "bg-[#EFEBE0] text-[#3E2B1D] border-[#C7A86F]" },
  at_risk: { label: "Em Atenção", cls: "bg-amber-500/15 text-amber-800 border-amber-500/35" },
  behind: { label: "Atrasado", cls: "bg-[#3E2B1D]/12 text-[#3E2B1D] border-[#3E2B1D]/40" },
};

function formatGoalValue(val: number, unit: string): string {
  if (unit === "BRL") {
    return `R$ ${Math.round(val).toLocaleString("pt-BR")}`;
  }
  if (unit === "percent") {
    return `${Math.round(val)}%`;
  }
  return Math.round(val).toLocaleString("pt-BR");
}

export function GoalsDualHorizonCard({
  profile,
  apiUrl,
  headers,
  onGoalLogged,
}: GoalsDualHorizonCardProps) {
  const [logOpen, setLogOpen] = useState(false);
  const [metricType, setMetricType] = useState("qualified_leads");
  const [quantity, setQuantity] = useState("1");
  const [revenueBrl, setRevenueBrl] = useState("0");
  const [saving, setSaving] = useState(false);

  if (!profile) return null;
  const goals = profile.goals;

  const handleLogResult = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    try {
      const res = await fetch(`${apiUrl}/api/studio/metrics/manual`, {
        method: "POST",
        headers: { ...headers, "Content-Type": "application/json" },
        body: JSON.stringify({
          tenant_id: profile.tenant_id,
          metric_type: metricType,
          quantity: Math.max(0, Number(quantity) || 0),
          revenue_brl: Math.max(0, Number(revenueBrl) || 0),
          channel: "instagram",
        }),
      });
      if (res.ok) {
        setLogOpen(false);
        await onGoalLogged();
      }
    } finally {
      setSaving(false);
    }
  };

  const renderGoalRow = (g: DeepInstagramProfile["goals"]["long_term_brand"][number]) => {
    const pace = PACE_BADGES[g.pace_status] || PACE_BADGES.behind;
    const pctClamped = Math.max(0, Math.min(100, Math.round(g.pct || 0)));

    return (
      <div
        key={g.id}
        className="p-3.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] space-y-2"
      >
        <div className="flex items-center justify-between gap-2">
          <span className="text-xs font-bold text-[var(--mz-text)]">{g.label}</span>
          <span
            className={`px-2 py-0.5 rounded-full border font-mono text-[9.5px] font-bold uppercase shrink-0 ${pace.cls}`}
          >
            {pace.label}
          </span>
        </div>
        <div className="flex items-center justify-between text-[11px] text-[var(--mz-muted)] tabular-nums">
          <span>
            Realizado: <strong className="text-[var(--mz-text)]">{formatGoalValue(g.actual, g.unit)}</strong>
          </span>
          <span>
            Meta: <strong className="text-[var(--mz-text)]">{formatGoalValue(g.target, g.unit)}</strong> ({pctClamped}%)
          </span>
        </div>
        <div className="h-1.5 w-full rounded-full bg-[var(--mz-rule-subtle)] overflow-hidden">
          <div
            className="h-full rounded-full bg-gradient-to-r from-[#131E34] to-[#C7A86F] transition-all"
            style={{ width: `${pctClamped}%` }}
          />
        </div>
      </div>
    );
  };

  return (
    <Panel variant="default">
      <SectionHead
        eyebrow={`Metas do Cliente · ${profile.client_name}`}
        title="Construção de Marca & Ativação Comercial"
        subtitle={
          goals.has_active_plan
            ? `${goals.plan_name || "Plano Ativo"} (${goals.period_label || "Ciclo atual"})`
            : "Acompanhamento de Brand Equity (Sharp & Romaniuk) e Resposta Direta."
        }
        right={
          goals.has_active_plan ? (
            <button
              type="button"
              onClick={() => setLogOpen((p) => !p)}
              className="mz-btn-secondary px-3 py-1.5 text-xs font-bold inline-flex items-center gap-1.5 cursor-pointer"
            >
              <Plus className="w-3.5 h-3.5 text-[#C7A86F]" />
              <span>Registrar Resultado</span>
            </button>
          ) : null
        }
      />

      {logOpen && (
        <form
          onSubmit={handleLogResult}
          className="mb-5 p-4 rounded-2xl bg-[var(--mz-subtle)] border border-[#C7A86F] grid grid-cols-1 sm:grid-cols-4 gap-3 items-end"
        >
          <div>
            <label className="font-mono text-[10px] font-bold uppercase text-[var(--mz-muted)] block mb-1">
              Métrica
            </label>
            <select
              value={metricType}
              onChange={(e) => setMetricType(e.target.value)}
              className="w-full px-3 py-2 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)]"
            >
              <option value="qualified_leads">Leads Qualificados</option>
              <option value="scheduled_meetings">Reuniões Agendadas</option>
              <option value="closed_sales_brl">Receita Fechada (R$)</option>
            </select>
          </div>
          <div>
            <label className="font-mono text-[10px] font-bold uppercase text-[var(--mz-muted)] block mb-1">
              Quantidade
            </label>
            <input
              type="number"
              min={0}
              value={quantity}
              onChange={(e) => setQuantity(e.target.value)}
              className="w-full px-3 py-2 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)]"
            />
          </div>
          <div>
            <label className="font-mono text-[10px] font-bold uppercase text-[var(--mz-muted)] block mb-1">
              Receita (R$)
            </label>
            <input
              type="number"
              min={0}
              step="100"
              value={revenueBrl}
              onChange={(e) => setRevenueBrl(e.target.value)}
              className="w-full px-3 py-2 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)]"
            />
          </div>
          <button
            type="submit"
            disabled={saving}
            className="mz-btn-primary px-4 py-2 text-xs font-bold cursor-pointer"
          >
            {saving ? "Salvando..." : "Atualizar Meta"}
          </button>
        </form>
      )}

      {!goals.has_active_plan ? (
        <div className="p-5 rounded-2xl bg-[var(--mz-subtle)] border border-dashed border-[var(--mz-rule)] flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div className="flex items-start gap-3">
            <Target className="w-5 h-5 text-[#C7A86F] shrink-0 mt-0.5" />
            <div>
              <p className="text-sm font-bold text-[var(--mz-text)]">
                Plano estratégico de metas ainda não gerado para {profile.client_name}
              </p>
              <p className="text-xs text-[var(--mz-muted)] mt-0.5">
                Gere o plano no Estúdio para acompanhar Contas Alcançadas, Novos Seguidores, CEPs, Leads, Reuniões e Receita.
              </p>
            </div>
          </div>
          <Link
            href="/dashboard/conteudo"
            className="mz-btn-primary px-4 py-2.5 text-xs font-bold inline-flex items-center gap-1.5 shrink-0"
          >
            <span>Gerar Metas no Estúdio</span>
            <ArrowRight className="w-3.5 h-3.5" />
          </Link>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
          <div className="space-y-2.5">
            <h3 className="font-mono text-[10px] font-bold uppercase tracking-[0.14em] text-[#131E34]">
              METAS DE LONGO PRAZO · CONSTRUÇÃO DE MARCA (SHARP &amp; ROMANIUK)
            </h3>
            <div className="space-y-2.5">
              {goals.long_term_brand.map(renderGoalRow)}
            </div>
          </div>

          <div className="space-y-2.5">
            <h3 className="font-mono text-[10px] font-bold uppercase tracking-[0.14em] text-[#3E2B1D]">
              METAS DE CURTO PRAZO · ATIVAÇÃO COMERCIAL (RESPOSTA DIRETA)
            </h3>
            <div className="space-y-2.5">
              {goals.short_term_activation.map(renderGoalRow)}
            </div>
          </div>
        </div>
      )}
    </Panel>
  );
}
