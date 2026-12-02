"use client";

import React from "react";
import Link from "next/link";
import { ArrowRight, BookOpen, Radar, ShieldCheck } from "lucide-react";
import { ContentScout } from "@/components/dashboard/marco-zero/ContentScout";

export default function RadarVivoPage() {
  return (
    <div className="space-y-8 pb-16">
      <header className="flex flex-col lg:flex-row lg:items-end justify-between gap-6 pb-6 border-b border-[var(--mz-rule)]">
        <div className="space-y-2.5 max-w-3xl">
          <div className="inline-flex items-center gap-2 font-mono text-[10px] font-semibold uppercase tracking-[0.18em] text-[var(--mz-gold-text)]">
            <Radar className="w-3.5 h-3.5" />
            MONITORAMENTO DE TEMAS E NOTÍCIAS DO SEU SETOR
          </div>
          <h1 className="font-abhaya text-4xl sm:text-5xl font-bold text-[var(--mz-text-strong)] tracking-tight leading-none">
            Radar de Mercado
          </h1>
          <p className="text-sm text-[var(--mz-muted)] leading-relaxed">
            Assuntos públicos acompanhados diariamente (Google Trends, Google Notícias 24h,
            YouTube e artigos científicos), prontos para você transformar em roteiro no Estúdio.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2.5">
          <Link
            href="/dashboard/biblioteca"
            className="mz-btn-secondary px-4 py-2.5 text-xs font-semibold inline-flex items-center gap-1.5"
          >
            <BookOpen className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
            Abrir Biblioteca
          </Link>
          <Link
            href="/dashboard/conteudo"
            className="mz-btn-primary px-4 py-2.5 text-xs font-semibold inline-flex items-center gap-1.5"
          >
            Ir para o Estúdio
            <ArrowRight className="w-3.5 h-3.5" />
          </Link>
        </div>
      </header>

      <div className="p-4 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] flex flex-wrap items-center justify-between gap-3 text-xs text-[var(--mz-muted)]">
        <div className="flex items-center gap-2">
          <ShieldCheck className="w-4 h-4 text-[var(--mz-gold-text)] shrink-0" />
          <span>
            <strong className="text-[var(--mz-text)]">Fontes públicas verificáveis:</strong>{" "}
            toda notícia ou busca exibida vem diretamente da fonte original para você consultar com segurança.
          </span>
        </div>
        <Link
          href="/seguranca"
          className="font-mono text-[11px] font-semibold text-[var(--mz-gold-text)] hover:underline"
        >
          Ver política de segurança →
        </Link>
      </div>

      <ContentScout layout="grid" />
    </div>
  );
}
