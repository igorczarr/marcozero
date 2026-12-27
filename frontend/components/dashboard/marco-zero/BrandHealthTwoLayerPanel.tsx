"use client";

import React, { useCallback, useEffect, useState } from "react";
import { BookmarkCheck, CheckCircle2, Compass, Layers, ShieldCheck, TrendingUp } from "lucide-react";
import { useActiveClient } from "@/contexts/ActiveClientContext";
import { apiFetch } from "./api";
import { Panel, Skeleton } from "./ui";
import { cleanTechnicalCopy } from "./cockpit/copyTranslator";
import type { BrandHealthDimension, BrandHealthSummaryPayload } from "./cockpit/types";

const ORIGIN_LABELS: Record<string, { label: string; cls: string }> = {
  integrated: {
    label: "Integrado",
    cls: "bg-[var(--mz-gold-soft)] text-[var(--mz-gold-text)]",
  },
  manual: {
    label: "Manual",
    cls: "bg-[var(--mz-subtle)] text-[var(--mz-navy)]",
  },
  estimated: {
    label: "Observação",
    cls: "bg-[var(--mz-subtle)] text-[var(--mz-gold-text)]",
  },
  insufficient: {
    label: "Aguardando sinal",
    cls: "bg-[var(--mz-subtle)] text-[var(--mz-muted)]",
  },
};

function renderDimensionCard(dim: BrandHealthDimension) {
  const evaluated = dim.status === "evaluated";
  const origin = ORIGIN_LABELS[dim.data_origin] || ORIGIN_LABELS.insufficient;
  const displayText = evaluated
    ? cleanTechnicalCopy(dim.reading)
    : cleanTechnicalCopy(dim.missing_to_unlock || "Em construção com as próximas entregas.");

  return (
    <div
      key={dim.key}
      className="p-3.5 rounded-2xl bg-[var(--mz-elevated)]/80 border border-[var(--mz-rule-subtle)] space-y-1.5"
    >
      <div className="flex items-center justify-between gap-2">
        <span className="text-xs font-bold text-[var(--mz-text)]">{dim.label}</span>
        <span
          className={`px-2 py-0.5 rounded-full text-[9.5px] font-bold uppercase tracking-wider shrink-0 ${origin.cls}`}
        >
          {evaluated ? origin.label : "Em construção"}
        </span>
      </div>
      <p className="text-[11.5px] text-[var(--mz-muted)] leading-snug">{displayText}</p>
      {dim.limitations && (
        <p className="text-[10px] text-[var(--mz-muted)]/80 leading-tight">{dim.limitations}</p>
      )}
    </div>
  );
}

export function BrandHealthTwoLayerPanel() {
  const { activeTenantId } = useActiveClient();
  const [data, setData] = useState<BrandHealthSummaryPayload | null>(null);
  const [loading, setLoading] = useState(true);
  const [savingSnap, setSavingSnap] = useState(false);
  const [snapSaved, setSnapSaved] = useState(false);

  const loadHealth = useCallback(
    async (persist = false, signal?: AbortSignal) => {
      if (!activeTenantId) {
        setData(null);
        setLoading(false);
        return;
      }
      if (!persist) setLoading(true);
      try {
        const res = await apiFetch<BrandHealthSummaryPayload>(
          `/api/brand-health/summary?tenant_id=${activeTenantId}&window_days=30${
            persist ? "&persist=true" : ""
          }`,
          { signal }
        );
        if (!signal?.aborted) {
          setData(res);
          if (persist) setSnapSaved(true);
        }
      } catch {
        if (!signal?.aborted && !persist) setData(null);
      } finally {
        if (!signal?.aborted) {
          setLoading(false);
          setSavingSnap(false);
        }
      }
    },
    [activeTenantId]
  );

  useEffect(() => {
    const controller = new AbortController();
    setSnapSaved(false);
    loadHealth(false, controller.signal);
    return () => controller.abort();
  }, [loadHealth]);

  const handleSaveSnapshot = async () => {
    setSavingSnap(true);
    setSnapSaved(false);
    await loadHealth(true);
  };

  if (loading) {
    return <Skeleton className="h-64" />;
  }

  if (!data) return null;

  const layerA = data.category_a_health || [];
  const layerB = data.category_b_performance || [];
  const evaluatedA = layerA.filter((d) => d.status === "evaluated").length;
  const evaluatedB = layerB.filter((d) => d.status === "evaluated").length;

  return (
    <Panel variant="gold">
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4 pb-5 mb-6 border-b border-[var(--mz-rule)]">
        <div className="space-y-1.5">
          <div className="inline-flex items-center gap-2 text-[10px] font-bold uppercase tracking-[0.2em] text-[var(--mz-gold-text)]">
            <Layers className="w-3.5 h-3.5" />
            <span>Saúde &amp; Retorno em 2 Camadas · Janela de {data.window_days} Dias</span>
          </div>
          <h2 className="font-abhaya text-2xl sm:text-[32px] font-bold text-[var(--mz-text)] leading-none">
            Fundamento da Marca vs. Tração Real
          </h2>
          <p className="text-xs text-[var(--mz-muted)] max-w-2xl leading-relaxed">
            Separamos a solidez da sua narrativa e provas internas dos sinais reais de mercado — sem inflar vaidade nem penalizar ciclos iniciais.
          </p>
        </div>

        <button
          type="button"
          disabled={savingSnap}
          onClick={handleSaveSnapshot}
          className="mz-btn-secondary inline-flex items-center gap-1.5 px-4 py-2 text-xs font-semibold shrink-0 cursor-pointer disabled:opacity-60"
        >
          {snapSaved ? (
            <>
              <CheckCircle2 className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
              <span>Leitura registrada</span>
            </>
          ) : (
            <>
              <BookmarkCheck className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
              <span>{savingSnap ? "Registrando..." : "Salvar Snapshot"}</span>
            </>
          )}
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* CAMADA 01: COERÊNCIA & FUNDAMENTO */}
        <div className="lg:col-span-6 rounded-[22px] bg-[var(--mz-subtle)]/85 border border-[var(--mz-rule)] p-5 space-y-4">
          <div className="flex items-start justify-between gap-3">
            <div className="space-y-0.5">
              <span className="inline-flex items-center gap-1.5 text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-gold-text)]">
                <ShieldCheck className="w-3.5 h-3.5" />
                Camada 01 · Coerência &amp; Fundamento
              </span>
              <p className="text-xs text-[var(--mz-muted)]">
                Consistência de posicionamento, identidade e provas antes de escalar alcance.
              </p>
            </div>
            <div className="text-right shrink-0">
              <span className="font-abhaya text-3xl font-bold text-[var(--mz-text)] tabular-nums leading-none">
                {evaluatedA}/{layerA.length}
              </span>
              <span className="block text-[10px] font-semibold text-[var(--mz-gold-text)]">
                consolidados
              </span>
            </div>
          </div>

          <div className="space-y-2.5">{layerA.map(renderDimensionCard)}</div>
        </div>

        {/* CAMADA 02: DESEMPENHO & TRAÇÃO REAL */}
        <div className="lg:col-span-6 rounded-[22px] bg-[var(--mz-subtle)]/85 border border-[var(--mz-rule)] p-5 space-y-4">
          <div className="flex items-start justify-between gap-3">
            <div className="space-y-0.5">
              <span className="inline-flex items-center gap-1.5 text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-navy)]">
                <TrendingUp className="w-3.5 h-3.5" />
                Camada 02 · Desempenho &amp; Tração Real
              </span>
              <p className="text-xs text-[var(--mz-muted)]">
                Sinais auditáveis de reconhecimento, relacionamento, ativação e vendas.
              </p>
            </div>
            <div className="text-right shrink-0">
              <span className="font-abhaya text-3xl font-bold text-[var(--mz-text)] tabular-nums leading-none">
                {evaluatedB}/{layerB.length}
              </span>
              <span className="block text-[10px] font-semibold text-[var(--mz-muted)]">
                com sinal ativo
              </span>
            </div>
          </div>

          <div className="space-y-2.5">{layerB.map(renderDimensionCard)}</div>

          {!data.has_connected_channel && (
            <div className="pt-1 flex items-center gap-2 text-[11px] text-[var(--mz-muted)]">
              <Compass className="w-3.5 h-3.5 text-[var(--mz-gold-text)] shrink-0" />
              <span>
                Canal social ainda não conectado — lançamentos manuais e cliques na Página de Links já alimentam esta leitura sem penalizar a marca.
              </span>
            </div>
          )}
        </div>
      </div>
    </Panel>
  );
}
