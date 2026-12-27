"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { ArrowRight, Compass, PenTool, Plus, X } from "lucide-react";
import { useActiveClient } from "@/contexts/ActiveClientContext";
import { apiFetch } from "@/components/dashboard/marco-zero/api";
import { Panel } from "@/components/dashboard/marco-zero/ui";
import { QuickDecisionForm } from "@/components/dashboard/marco-zero/cockpit/QuickDecisionForm";
import type { BrandDecisionItem } from "@/components/dashboard/marco-zero/cockpit/types";

export function PrismaDecisionBridgeBar() {
  const { activeTenantId } = useActiveClient();
  const [decisions, setDecisions] = useState<BrandDecisionItem[]>([]);
  const [loading, setLoading] = useState(false);
  const [showForm, setShowForm] = useState(false);

  const loadDecisions = useCallback(
    async (signal?: AbortSignal) => {
      if (!activeTenantId) {
        setDecisions([]);
        return;
      }
      setLoading(true);
      try {
        const res = await apiFetch<{ decisions?: BrandDecisionItem[] }>(
          `/api/decisions?tenant_id=${activeTenantId}&status=active`,
          { signal }
        );
        if (!signal?.aborted) {
          setDecisions(Array.isArray(res?.decisions) ? res.decisions : []);
        }
      } catch {
        if (!signal?.aborted) setDecisions([]);
      } finally {
        if (!signal?.aborted) setLoading(false);
      }
    },
    [activeTenantId]
  );

  useEffect(() => {
    const controller = new AbortController();
    loadDecisions(controller.signal);
    return () => controller.abort();
  }, [loadDecisions]);

  return (
    <Panel variant="gold" className="!p-5 sm:!p-6">
      <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
        <div className="space-y-1">
          <div className="inline-flex items-center gap-2 text-[10px] font-bold uppercase tracking-[0.2em] text-[var(--mz-gold-text)]">
            <Compass className="w-3.5 h-3.5" />
            <span>Do Estudo à Decisão</span>
          </div>
          <h2 className="font-abhaya text-2xl sm:text-[26px] font-bold text-[var(--mz-text)] leading-tight">
            Decisões ancoradas no PRISMA ({decisions.length})
          </h2>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <button
            type="button"
            onClick={() => setShowForm((prev) => !prev)}
            className="mz-btn-secondary inline-flex items-center gap-1.5 px-3.5 py-2 text-xs font-semibold cursor-pointer"
          >
            {showForm ? (
              <>
                <X className="w-3.5 h-3.5" /> Fechar
              </>
            ) : (
              <>
                <Plus className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
                <span>Cravar Decisão do Estudo</span>
              </>
            )}
          </button>

          <Link
            href="/dashboard/conteudo"
            className="mz-btn-primary inline-flex items-center gap-1.5 px-4 py-2 text-xs font-bold"
          >
            <PenTool className="w-3.5 h-3.5 text-[var(--mz-action-accent)]" />
            <span>Abrir Estúdio com Olavo</span>
          </Link>
        </div>
      </div>

      {showForm && (
        <div className="mt-5">
          <QuickDecisionForm
            tenantId={activeTenantId}
            onCancel={() => setShowForm(false)}
            onCreated={async () => {
              setShowForm(false);
              await loadDecisions();
            }}
          />
        </div>
      )}

      {!loading && decisions.length > 0 ? (
        <div className="mt-4 pt-4 border-t border-[var(--mz-rule-subtle)] grid grid-cols-1 md:grid-cols-3 gap-3">
          {decisions.slice(0, 3).map((dec) => (
            <div
              key={dec.id}
              className="p-3.5 rounded-2xl bg-[var(--mz-elevated)]/80 border border-[var(--mz-rule-subtle)] hover:border-[var(--mz-gold)]/45 transition-all flex flex-col justify-between gap-3"
            >
              <div className="space-y-1.5">
                {dec.evidence_ids && dec.evidence_ids.length > 0 && (
                  <div className="flex flex-wrap gap-1">
                    {dec.evidence_ids.slice(0, 2).map((ev) => (
                      <span
                        key={ev}
                        className="px-2 py-0.5 rounded-full bg-[var(--mz-gold-soft)] text-[var(--mz-gold-text)] font-mono text-[9.5px] font-bold"
                      >
                        {ev}
                      </span>
                    ))}
                  </div>
                )}
                <p className="font-abhaya text-lg font-bold text-[var(--mz-text)] leading-snug line-clamp-2">
                  {dec.title}
                </p>
              </div>
              <Link
                href={`/dashboard/conteudo?pauta=${encodeURIComponent(dec.title)}&decision_id=${dec.id}`}
                className="inline-flex items-center gap-1 text-xs font-bold text-[var(--mz-gold-text)] hover:text-[var(--mz-text)] transition-colors"
              >
                <span>Escrever com Olavo</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </Link>
            </div>
          ))}
        </div>
      ) : !loading ? (
        <p className="mt-3 pt-3 border-t border-[var(--mz-rule-subtle)] text-xs text-[var(--mz-muted)] leading-relaxed">
          Qualquer descoberta dos 6 módulos abaixo pode virar decisão estratégica formal e pauta pronta no Estúdio com 1 clique.
        </p>
      ) : null}
    </Panel>
  );
}
