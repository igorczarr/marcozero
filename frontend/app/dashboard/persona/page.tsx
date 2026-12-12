"use client";

import React from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import {
  ArrowRight,
  ShieldCheck,
  Layers,
  UserSearch,
  Globe2,
  Award,
  PenTool,
} from "lucide-react";
import { PrismaStudyPanel } from "@/components/dashboard/marco-zero/PrismaStudyPanel";

const VOC_SOURCES = [
  "Amazon Reviews",
  "YouTube (BR/EN/ES)",
  "Reddit",
  "X",
  "Reclame Aqui",
  "Google SEO & Trends",
];

const FOUR_PILLARS = [
  {
    code: "01",
    title: "Público (Dados Reais)",
    desc: "Problemas reais, dúvidas frequentes e comentários extraídos de avaliações públicas na internet.",
    icon: UserSearch,
  },
  {
    code: "02",
    title: "Mercado e Demanda",
    desc: "Pontos falhos da concorrência, demandas do setor e temas que despertam interesse imediato.",
    icon: Globe2,
  },
  {
    code: "03",
    title: "Posicionamento e Marca",
    desc: "Proposta clara de valor, o que você faz diferente do padrão do mercado e tom de voz.",
    icon: Award,
  },
  {
    code: "04",
    title: "Estratégia e Linha Editorial",
    desc: "Argumentos de venda por momento do cliente, temas 60/40 e pautas que abastecem o Estúdio.",
    icon: PenTool,
  },
];

export default function PersonaPage() {
  const router = useRouter();

  return (
    <div className="space-y-8 pb-16">
      <header className="flex flex-col lg:flex-row lg:items-end justify-between gap-6 pb-6 border-b border-[var(--mz-rule)]">
        <div className="space-y-2.5 max-w-3xl">
          <div className="inline-flex items-center gap-2 font-mono text-[10px] font-semibold uppercase tracking-[0.18em] text-[var(--mz-gold-text)]">
            <Layers className="w-3.5 h-3.5" />
            ESTUDO COMPLETO DO NEGÓCIO · 4 FRENTES INTEGRADAS
          </div>
          <h1 className="font-abhaya text-4xl sm:text-5xl font-bold text-[var(--mz-text-strong)] tracking-tight leading-none">
            Público, Mercado, Posicionamento e Estratégia
          </h1>
          <p className="text-sm text-[var(--mz-muted)] leading-relaxed">
            A pesquisa que organiza a comunicação do seu negócio e abastece o seu Estúdio. Este
            estudo reúne comentários reais do seu público, análise de mercado, posicionamento e
            linha editorial 60/40 — facilitando a criação de cada conteúdo.
          </p>
          <div className="flex flex-wrap items-center gap-1.5 pt-1">
            {VOC_SOURCES.map((src) => (
              <span
                key={src}
                className="px-2.5 py-1 rounded-md bg-[var(--mz-elevated)] border border-[var(--mz-rule)] font-mono text-[10px] text-[var(--mz-muted)]"
              >
                {src}
              </span>
            ))}
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-2.5">
          <Link
            href="/dashboard/prisma"
            className="mz-btn-primary px-4 py-2.5 text-xs font-semibold inline-flex items-center gap-1.5"
          >
            Abrir Nova Visão 6 Módulos
            <ArrowRight className="w-3.5 h-3.5" />
          </Link>
          <Link
            href="/dashboard/meu-negocio"
            className="mz-btn-secondary px-4 py-2.5 text-xs font-semibold inline-flex items-center gap-1.5"
          >
            Formulário do Negócio
            <ArrowRight className="w-3.5 h-3.5" />
          </Link>
          <Link
            href="/dashboard/conteudo"
            className="mz-btn-secondary px-4 py-2.5 text-xs font-semibold inline-flex items-center gap-1.5"
          >
            Produzir no Estúdio
            <ArrowRight className="w-3.5 h-3.5" />
          </Link>
        </div>
      </header>

      {/* Arquitetura dos 4 Pilares do Estudo */}
      <section className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3.5">
        {FOUR_PILLARS.map((pillar) => {
          const Icon = pillar.icon;
          return (
            <div
              key={pillar.code}
              className="p-4 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] flex flex-col justify-between gap-2.5"
            >
              <div className="flex items-center justify-between">
                <span className="font-mono text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-gold-text)]">
                  EIXO {pillar.code}
                </span>
                <span className="w-7 h-7 rounded-lg bg-[var(--mz-subtle)] border border-[var(--mz-rule)] flex items-center justify-center text-[var(--mz-gold-text)]">
                  <Icon className="w-3.5 h-3.5" />
                </span>
              </div>
              <div>
                <h2 className="font-abhaya text-lg font-bold text-[var(--mz-text)] leading-snug">
                  {pillar.title}
                </h2>
                <p className="text-[11.5px] text-[var(--mz-muted)] leading-relaxed mt-1">
                  {pillar.desc}
                </p>
              </div>
            </div>
          );
        })}
      </section>

      <div className="p-4 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] flex flex-wrap items-center justify-between gap-3 text-xs text-[var(--mz-muted)]">
        <div className="flex items-center gap-2">
          <ShieldCheck className="w-4 h-4 text-[var(--mz-gold-text)] shrink-0" />
          <span>
            <strong className="text-[var(--mz-text)]">Integração obrigatória com o Estúdio:</strong>{" "}
            assim que este estudo é concluído, sua Linha Editorial pré-montada e os templates 50/50
            (Reels, Carrossel e Legendas) são liberados automaticamente.
          </span>
        </div>
        <Link
          href="/dashboard/meu-negocio"
          className="font-mono text-[11px] font-semibold text-[var(--mz-gold-text)] hover:underline"
        >
          Atualizar formulário do negócio →
        </Link>
      </div>

      <PrismaStudyPanel onOpenBriefing={() => router.push("/dashboard/meu-negocio")} />
    </div>
  );
}
