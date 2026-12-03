"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { ArrowRight, GitCompare, MessageCircle, TrendingUp } from "lucide-react";

interface NorthStarPayload {
  funnel: {
    evidenced_opportunities: number;
    actions_executed: number;
    whatsapp_clicks: number;
    conversations_started: number;
    proposals_sent: number;
    sales_closed: number;
  };
  nsm_closed_loop_opportunities: number;
  attributed_revenue_brl: number;
}

interface DiffPayload {
  has_comparison: boolean;
  summary: string;
  changes?: {
    new_objections?: string[];
    new_white_spaces?: string[];
  };
}

export function NorthStarAndDiffPanel() {
  const [nsm, setNsm] = useState<NorthStarPayload | null>(null);
  const [diff, setDiff] = useState<DiffPayload | null>(null);

  const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

  useEffect(() => {
    const token =
      typeof window !== "undefined"
        ? localStorage.getItem("orion_token") || sessionStorage.getItem("orion_token")
        : null;
    if (!token) return;
    const headers = { Authorization: `Bearer ${token}` };

    Promise.allSettled([
      fetch(`${API_URL}/api/attribution/north-star`, { headers }),
      fetch(`${API_URL}/api/prisma/studies/diff`, { headers }),
    ]).then(async ([nsmRes, diffRes]) => {
      if (nsmRes.status === "fulfilled" && nsmRes.value.ok) {
        setNsm(await nsmRes.value.json());
      }
      if (diffRes.status === "fulfilled" && diffRes.value.ok) {
        setDiff(await diffRes.value.json());
      }
    });
  }, [API_URL]);

  if (!nsm && !diff) return null;

  return (
    <section className="grid grid-cols-1 md:grid-cols-2 gap-5">
      {/* Funil da Métrica Norteadora (NSM) */}
      {nsm && (
        <div className="rounded-2xl border border-[var(--mz-border)] bg-[var(--mz-surface)] p-5 space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-[#8A6832]">
              <MessageCircle className="w-4 h-4" />
              Resultado Comercial (WhatsApp & Funil)
            </div>
            <Link
              href="/dashboard/resultados"
              className="text-[11px] font-semibold text-[#8A6832] hover:underline inline-flex items-center gap-1"
            >
              Detalhes <ArrowRight className="w-3 h-3" />
            </Link>
          </div>

          <div className="grid grid-cols-4 gap-2 text-center">
            <div className="p-2.5 rounded-xl bg-[var(--mz-bg)] border border-[var(--mz-border)]">
              <p className="text-[10px] uppercase text-[var(--mz-muted)]">Oportunidades</p>
              <p className="text-lg font-bold text-[var(--mz-text)]">
                {nsm.funnel.evidenced_opportunities}
              </p>
            </div>
            <div className="p-2.5 rounded-xl bg-[var(--mz-bg)] border border-[var(--mz-border)]">
              <p className="text-[10px] uppercase text-[var(--mz-muted)]">Ações</p>
              <p className="text-lg font-bold text-[var(--mz-text)]">
                {nsm.funnel.actions_executed}
              </p>
            </div>
            <div className="p-2.5 rounded-xl bg-[var(--mz-bg)] border border-[var(--mz-border)]">
              <p className="text-[10px] uppercase text-[var(--mz-muted)]">Cliques WA</p>
              <p className="text-lg font-bold text-[#8A6832]">
                {nsm.funnel.whatsapp_clicks}
              </p>
            </div>
            <div className="p-2.5 rounded-xl bg-[var(--mz-bg)] border border-[var(--mz-border)]">
              <p className="text-[10px] uppercase text-[var(--mz-muted)]">Vendas</p>
              <p className="text-lg font-bold text-emerald-600">
                {nsm.funnel.sales_closed}
              </p>
            </div>
          </div>

          <div className="flex items-center justify-between text-xs text-[var(--mz-muted)] pt-1">
            <span>
              Ciclos completos (Evidência → Resultado):{" "}
              <strong className="text-[var(--mz-text)]">{nsm.nsm_closed_loop_opportunities}</strong>
            </span>
            {nsm.attributed_revenue_brl > 0 && (
              <span className="font-bold text-emerald-600">
                R$ {nsm.attributed_revenue_brl.toLocaleString("pt-BR")}
              </span>
            )}
          </div>
        </div>
      )}

      {/* Memória Estratégica Contínua */}
      {diff && (
        <div className="rounded-2xl border border-[var(--mz-border)] bg-[var(--mz-surface)] p-5 space-y-3">
          <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-[#8A6832]">
            <GitCompare className="w-4 h-4" />
            O que mudou no seu mercado
          </div>
          <p className="text-sm text-[var(--mz-text)] leading-relaxed">{diff.summary}</p>
          {diff.has_comparison && (diff.changes?.new_objections?.length || diff.changes?.new_white_spaces?.length) ? (
            <div className="space-y-1.5 text-xs text-[var(--mz-muted)]">
              {diff.changes?.new_objections?.slice(0, 2).map((o, i) => (
                <p key={`obj-${i}`} className="flex items-center gap-1.5">
                  <TrendingUp className="w-3.5 h-3.5 text-[#8A6832] shrink-0" />
                  Nova objeção: <strong className="text-[var(--mz-text)]">{o}</strong>
                </p>
              ))}
              {diff.changes?.new_white_spaces?.slice(0, 2).map((ws, i) => (
                <p key={`ws-${i}`} className="flex items-center gap-1.5">
                  <TrendingUp className="w-3.5 h-3.5 text-emerald-600 shrink-0" />
                  Novo espaço aberto: <strong className="text-[var(--mz-text)]">{ws}</strong>
                </p>
              ))}
            </div>
          ) : (
            <Link
              href="/dashboard/persona"
              className="inline-flex items-center gap-1.5 text-xs font-semibold text-[#8A6832] hover:underline"
            >
              Acompanhar evolução do diagnóstico <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          )}
        </div>
      )}
    </section>
  );
}
