"use client";

import React from "react";
import Link from "next/link";
import { ArrowRight, Briefcase, Layers } from "lucide-react";
import { PrismaCompleteHub } from "@/components/dashboard/prisma-complete/PrismaCompleteHub";

export default function PrismaCompletePage() {
  return (
    <div className="space-y-7 pb-16">
      <header className="flex flex-col lg:flex-row lg:items-end justify-between gap-4 pb-5 border-b border-[var(--mz-rule)]">
        <div className="space-y-2 max-w-3xl">
          <div className="inline-flex items-center gap-2 font-mono text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-gold-text)]">
            <Layers className="w-3.5 h-3.5" />
            PILAR 02 · ESTUDO PRISMA COMPLETO (6 MÓDULOS ESTRATÉGICOS)
          </div>
          <h1 className="font-abhaya text-4xl sm:text-5xl font-bold text-[var(--mz-text)] tracking-tight leading-none">
            Inteligência PRISMA do Cliente
          </h1>
          <p className="text-sm text-[var(--mz-muted)] leading-relaxed">
            Pesquisa unificada em 6 módulos aprofundados: Voz do Mercado, Concorrência &amp; Anúncios,
            Posicionamento &amp; Big Idea, Funil &amp; CEPs, Linha Editorial 60/40 e Plano de Metas.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2.5">
          <Link
            href="/dashboard/meu-negocio"
            className="mz-btn-secondary px-4 py-2.5 text-xs font-bold inline-flex items-center gap-1.5"
          >
            <Briefcase className="w-3.5 h-3.5 text-[#C7A86F]" />
            <span>Briefing &amp; Dados do Negócio</span>
          </Link>
          <Link
            href="/dashboard/copywriter"
            className="mz-btn-primary px-4 py-2.5 text-xs font-bold inline-flex items-center gap-1.5"
          >
            <span>Ir para Copywriter</span>
            <ArrowRight className="w-3.5 h-3.5" />
          </Link>
        </div>
      </header>

      <PrismaCompleteHub />
    </div>
  );
}
