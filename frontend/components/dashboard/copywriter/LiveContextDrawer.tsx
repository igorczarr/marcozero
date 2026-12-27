"use client";

import React from "react";
import Link from "next/link";
import { AlertTriangle, BookOpen, Instagram, Layers, ShieldCheck } from "lucide-react";
import type { CopywriterContextSummary } from "./types";

interface LiveContextDrawerProps {
  context: CopywriterContextSummary | null;
  loading: boolean;
}

export function LiveContextDrawer({ context, loading }: LiveContextDrawerProps) {
  if (loading) {
    return (
      <aside className="mz-stage p-4 space-y-3">
        <span className="font-mono text-[10px] font-bold uppercase text-[var(--mz-gold-text)]">
          Contexto Vivo Carregado
        </span>
        <p className="text-xs text-[var(--mz-muted)]">Sincronizando dados do cliente...</p>
      </aside>
    );
  }

  if (!context) {
    return (
      <aside className="mz-stage p-4 space-y-3">
        <span className="font-mono text-[10px] font-bold uppercase text-[var(--mz-gold-text)]">
          Contexto Vivo Carregado
        </span>
        <p className="text-xs text-[var(--mz-muted)]">
          Selecione um cliente no topo para carregar o cérebro estratégico dedicado.
        </p>
      </aside>
    );
  }

  return (
    <aside className="mz-stage p-4 space-y-3.5 h-full">
      <div className="flex items-center justify-between gap-2 pb-2.5 border-b border-[var(--mz-rule)]">
        <div>
          <span className="font-mono text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)] block">
            Contexto Vivo Carregado
          </span>
          <p className="text-xs font-bold text-[var(--mz-text)] truncate">{context.tenant_name}</p>
        </div>
        <span className="font-mono text-[9px] px-2 py-0.5 rounded bg-[var(--mz-subtle)] text-[var(--mz-muted)]">
          #{context.context_hash}
        </span>
      </div>

      {context.warnings.length > 0 && (
        <div className="p-3 rounded-xl bg-amber-50 border border-amber-200 space-y-1.5">
          {context.warnings.map((w, idx) => (
            <div key={idx} className="flex items-start gap-1.5 text-[11px] text-amber-900 leading-snug">
              <AlertTriangle className="w-3.5 h-3.5 shrink-0 mt-0.5 text-amber-700" />
              <span>{w}</span>
            </div>
          ))}
        </div>
      )}

      <div className="p-3 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] space-y-1">
        <div className="flex items-center justify-between">
          <span className="font-mono text-[10px] font-bold uppercase text-[var(--mz-gold-text)]">
            Instagram Conectado
          </span>
          <Instagram className="w-3.5 h-3.5 text-[#C7A86F]" />
        </div>
        <p className="text-xs font-bold text-[var(--mz-text)]">
          {context.instagram.handle || "Sem @ vinculado"}
        </p>
        <p className="text-[11px] text-[var(--mz-muted)]">
          {context.instagram.followers !== null
            ? `${context.instagram.followers.toLocaleString("pt-BR")} seguidores · ER ${
                context.instagram.engagement_rate_pct ?? "-"
              }%`
            : "Sincronização pendente"}
        </p>
        {context.instagram.top_format && (
          <p className="text-[11px] text-[#3E2B1D] font-semibold">
            Formato líder: {context.instagram.top_format}
          </p>
        )}
      </div>

      <div className="p-3 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] space-y-1.5">
        <div className="flex items-center justify-between">
          <span className="font-mono text-[10px] font-bold uppercase text-[var(--mz-gold-text)]">
            DNA do Negócio
          </span>
          <Layers className="w-3.5 h-3.5 text-[#C7A86F]" />
        </div>
        <p className="text-xs font-bold text-[var(--mz-text)]">
          {context.prisma.subniche_name || "Posicionamento Estratégico"}
        </p>
        {context.prisma.big_idea ? (
          <p className="text-[11px] text-[var(--mz-muted)] leading-snug">
            <strong className="text-[var(--mz-text)]">Big Idea:</strong> {context.prisma.big_idea}
          </p>
        ) : (
          <Link
            href="/dashboard/meu-negocio"
            className="text-[11px] font-bold text-[var(--mz-gold-text)] underline block"
          >
            Completar Briefing do Negócio
          </Link>
        )}
        <p className="text-[10px] font-mono text-[var(--mz-muted)]">
          {context.prisma.evidences_count} evidências [E0xx] · {context.prisma.ceps_count} CEPs
        </p>
      </div>

      <div className="p-3 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] space-y-1">
        <div className="flex items-center justify-between">
          <span className="font-mono text-[10px] font-bold uppercase text-[var(--mz-gold-text)]">
            Memória de Estilo
          </span>
          <BookOpen className="w-3.5 h-3.5 text-[#C7A86F]" />
        </div>
        <p className="text-xs font-bold text-[var(--mz-text)]">
          {context.style_memory.learned_edits_count} ajustes reais aprendidos
        </p>
        {context.style_memory.preferred_terms.length > 0 && (
          <p className="text-[11px] text-[var(--mz-muted)]">
            Preferidos: {context.style_memory.preferred_terms.slice(0, 5).join(", ")}
          </p>
        )}
      </div>

      <div className="p-3 rounded-xl bg-white border border-[var(--mz-rule)] flex items-center gap-2">
        <ShieldCheck className="w-4 h-4 text-emerald-700 shrink-0" />
        <span className="text-[11px] font-semibold text-[var(--mz-text)]">
          {context.regulatory.badge}
        </span>
      </div>
    </aside>
  );
}
