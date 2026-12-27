"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { ArrowRight, Compass, PenTool } from "lucide-react";
import { apiFetch } from "@/components/dashboard/marco-zero/api";
import type { BrandDecisionItem } from "@/components/dashboard/marco-zero/cockpit/types";

interface StudioDecisionContextRibbonProps {
  tenantId: number | null;
  initialDecisionId: number | null;
  onApplyDecisionToOlavo: (decision: BrandDecisionItem) => void;
}

export function StudioDecisionContextRibbon({
  tenantId,
  initialDecisionId,
  onApplyDecisionToOlavo,
}: StudioDecisionContextRibbonProps) {
  const [decisions, setDecisions] = useState<BrandDecisionItem[]>([]);
  const [selectedId, setSelectedId] = useState<number | null>(initialDecisionId);
  const [loaded, setLoaded] = useState(false);

  useEffect(() => {
    if (!tenantId) {
      setDecisions([]);
      setLoaded(true);
      return;
    }
    const controller = new AbortController();
    setLoaded(false);
    apiFetch<{ decisions?: BrandDecisionItem[] }>(
      `/api/decisions?tenant_id=${tenantId}&status=active`,
      { signal: controller.signal }
    )
      .then((res) => {
        if (controller.signal.aborted) return;
        const rows = Array.isArray(res?.decisions) ? res.decisions : [];
        setDecisions(rows);
        if (rows.length > 0) {
          const matched =
            initialDecisionId && rows.some((d) => d.id === initialDecisionId)
              ? initialDecisionId
              : rows[0].id;
          setSelectedId(matched);
        } else {
          setSelectedId(null);
        }
      })
      .catch(() => {
        if (!controller.signal.aborted) {
          setDecisions([]);
          setSelectedId(null);
        }
      })
      .finally(() => {
        if (!controller.signal.aborted) setLoaded(true);
      });

    return () => controller.abort();
  }, [tenantId, initialDecisionId]);

  if (!loaded) return null;

  if (decisions.length === 0) {
    return (
      <div className="rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] px-4 py-2.5 flex flex-wrap items-center justify-between gap-2">
        <span className="inline-flex items-center gap-2 text-xs text-[var(--mz-muted)]">
          <Compass className="w-3.5 h-3.5 text-[var(--mz-gold-text)] shrink-0" />
          <span>
            Nenhuma decisão estratégica formal ativa neste ciclo — o Olavo está operando com a linha editorial do negócio.
          </span>
        </span>
        <Link
          href="/dashboard#decisoes-ativas"
          className="text-xs font-bold text-[var(--mz-gold-text)] hover:text-[var(--mz-text)] whitespace-nowrap"
        >
          Cravar 1ª decisão no Início →
        </Link>
      </div>
    );
  }

  const selected = decisions.find((d) => d.id === selectedId) || decisions[0];
  const brandPct = selected.horizon_mix?.brand_building_pct;
  const actPct = selected.horizon_mix?.commercial_activation_pct;

  return (
    <div className="rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-gold)]/35 px-4 py-3.5 flex flex-col lg:flex-row lg:items-center justify-between gap-3 shadow-[0_12px_30px_-20px_rgba(38,24,16,0.28)]">
      <div className="min-w-0 space-y-1">
        <div className="flex flex-wrap items-center gap-2">
          <span className="text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-gold-text)]">
            Decisão em Execução · Olavo 50/50
          </span>
          {selected.evidence_ids?.slice(0, 2).map((ev) => (
            <span
              key={ev}
              className="px-2 py-0.5 rounded-full bg-[var(--mz-gold-soft)] text-[var(--mz-gold-text)] font-mono text-[9.5px] font-bold"
            >
              {ev}
            </span>
          ))}
          {typeof brandPct === "number" && typeof actPct === "number" && (
            <span className="px-2 py-0.5 rounded-full bg-[var(--mz-subtle)] border border-[var(--mz-rule)] font-mono text-[9.5px] text-[var(--mz-muted)]">
              {brandPct}/{actPct}
            </span>
          )}
        </div>

        <p className="font-abhaya text-xl font-bold text-[var(--mz-text)] leading-snug">
          {selected.title}
        </p>

        <p className="text-xs text-[var(--mz-muted)] line-clamp-1">
          {selected.objective || selected.rationale}
        </p>
      </div>

      <div className="flex flex-wrap items-center gap-2 shrink-0">
        {decisions.length > 1 && (
          <select
            aria-label="Selecionar decisão ativa para o Olavo"
            value={selected.id}
            onChange={(e) => setSelectedId(Number(e.target.value))}
            className="px-3 py-1.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs font-semibold text-[var(--mz-text)] max-w-[220px]"
          >
            {decisions.map((d) => (
              <option key={d.id} value={d.id}>
                {d.title}
              </option>
            ))}
          </select>
        )}

        <button
          type="button"
          onClick={() => onApplyDecisionToOlavo(selected)}
          className="mz-btn-primary inline-flex items-center gap-1.5 px-4 py-2 text-xs font-bold cursor-pointer"
        >
          <PenTool className="w-3.5 h-3.5 text-[var(--mz-action-accent)]" />
          <span>Aplicar no Olavo 50/50</span>
          <ArrowRight className="w-3.5 h-3.5" />
        </button>
      </div>
    </div>
  );
}
