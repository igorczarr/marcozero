"use client";

import React, { useState, useEffect } from "react";
import { createPortal } from "react-dom";
import Link from "next/link";
import {
  X,
  Compass,
  BookOpen,
  Layers,
  PenTool,
  FileText,
  Copy,
  Check,
  ArrowRight,
  Video,
  Lock,
  CheckCircle2,
  ShieldCheck,
  RotateCw,
  Target,
} from "lucide-react";
import { MarkdownRenderer } from "@/components/dashboard/marco-zero/MarkdownRenderer";

export interface SwipeDossierModalProps {
  letter: any;
  initialTab?: "ficha" | "modulo1" | "modulo2" | "modulo3";
  onClose: () => void;
}

type SectionKey =
  | "prisma_client"
  | "ficha"
  | "modulo1"
  | "modulo2"
  | "five_hooks"
  | "ad_template"
  | "reels_template"
  | "carousel_template"
  | "editorial_line"
  | "topic_bank_24"
  | "big_idea"
  | "offer_engineering"
  | "guarantee_engineering"
  | "contemporary_applications";

export function SwipeDossierModal({
  letter,
  initialTab = "ficha",
  onClose,
}: SwipeDossierModalProps) {
  const [section, setSection] = useState<SectionKey>(
    initialTab === "modulo3" ? "prisma_client" : initialTab
  );
  const [copiedKey, setCopiedKey] = useState<string | null>(null);
  const [transposition, setTransposition] = useState<any>(null);
  const [loadingTransposition, setLoadingTransposition] = useState<boolean>(false);

  const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

  useEffect(() => {
    if (!letter?.id) return;
    let cancelled = false;
    const fetchTransposition = async () => {
      setLoadingTransposition(true);
      try {
        const token =
          typeof window !== "undefined"
            ? localStorage.getItem("orion_token") || sessionStorage.getItem("orion_token")
            : null;
        const res = await fetch(
          `${API_URL}/api/content/transpose-swipe?letter_id=${encodeURIComponent(letter.id)}`,
          {
            headers: {
              "Content-Type": "application/json",
              ...(token ? { Authorization: `Bearer ${token}` } : {}),
            },
          }
        );
        if (res.ok && !cancelled) {
          const data = await res.json();
          setTransposition(data);
        }
      } catch {
        // fallback silencioso
      } finally {
        if (!cancelled) setLoadingTransposition(false);
      }
    };
    fetchTransposition();
    return () => {
      cancelled = true;
    };
  }, [API_URL, letter?.id]);

  if (!letter) return null;

  const d = letter.module3Deliverables || {};
  const hooks = d.five_hooks?.items?.length ? d.five_hooks.items : letter.hookVariations || [];
  const adStages = d.ad_template?.stages || [];
  const reelsScenes = d.reels_template?.scenes || [];
  const carouselSlides = d.carousel_template?.slides || [];
  const pillars = d.editorial_line?.pillars || [];
  const topics = d.topic_bank_24?.items || [];

  const copyText = (key: string, text: string) => {
    navigator.clipboard.writeText(text);
    setCopiedKey(key);
    setTimeout(() => setCopiedKey(null), 1800);
  };

  return createPortal(
    <div
      className="fixed inset-0 z-[100] flex items-center justify-center p-2 sm:p-4 bg-black/75 backdrop-blur-md"
      onClick={onClose}
    >
      <div
        onClick={(e) => e.stopPropagation()}
        className="w-[96vw] max-w-[2100px] h-[90vh] rounded-3xl bg-[var(--mz-surface-solid)] border border-[var(--mz-gold)]/40 shadow-2xl flex flex-col overflow-hidden relative"
      >
        {/* TOP BAR COMPACTA */}
        <div className="px-5 sm:px-6 py-4 border-b border-[var(--mz-rule)] flex items-center justify-between gap-4 shrink-0 bg-[var(--mz-surface-solid)]">
          <div className="min-w-0 flex items-center gap-3 flex-wrap">
            {letter.studyNumber && (
              <span className="px-2.5 py-0.5 rounded-full bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] font-mono text-[10px] font-bold uppercase tracking-wider shrink-0">
                #{letter.studyNumber}
              </span>
            )}
            <h3 className="font-abhaya text-xl sm:text-2xl font-bold text-[var(--mz-text)] truncate">
              {letter.title}
            </h3>
            <span className="text-xs text-[var(--mz-muted)] hidden md:inline shrink-0">
              · {letter.author} ·{" "}
              <strong className="text-[var(--mz-gold-text)]">{letter.category}</strong>
            </span>
          </div>

          <div className="flex items-center gap-2 shrink-0">
            <button
              type="button"
              onClick={() => setSection("prisma_client")}
              className={`px-3.5 py-2 rounded-xl text-xs font-bold inline-flex items-center gap-1.5 border transition-all cursor-pointer ${
                section === "prisma_client"
                  ? "bg-[var(--mz-gold)] text-[#090909] border-[var(--mz-gold)]"
                  : "bg-[var(--mz-subtle)] text-[var(--mz-text)] border-[var(--mz-gold)]/50 hover:border-[var(--mz-gold)]"
              }`}
            >
              <Target className="w-3.5 h-3.5" />
              <span>Moldado para o Meu Negócio</span>
            </button>
            <Link
              href={`/dashboard/conteudo?letter_id=${encodeURIComponent(letter.id)}&format=${encodeURIComponent("Carta de Vendas")}`}
              className="mz-btn-secondary hidden sm:inline-flex items-center gap-1.5 px-3.5 py-2 text-xs font-bold"
            >
              <FileText className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
              <span>Carta de Vendas</span>
            </Link>
            <Link
              href={`/dashboard/conteudo?letter_id=${encodeURIComponent(letter.id)}&pauta=${encodeURIComponent(letter.title)}`}
              className="mz-btn-primary inline-flex items-center gap-1.5 px-4 py-2 text-xs font-bold"
            >
              <PenTool className="w-3.5 h-3.5 text-[var(--mz-action-accent)]" />
              <span>Moldar no Estúdio</span>
            </Link>
            <button
              type="button"
              onClick={onClose}
              className="w-9 h-9 rounded-full bg-[var(--mz-subtle)] flex items-center justify-center text-[var(--mz-muted)] hover:text-[var(--mz-text)] cursor-pointer"
            >
              <X className="w-4 h-4" />
            </button>
          </div>
        </div>

        {/* CORPO EM 2 COLUNAS */}
        <div className="flex-1 flex flex-col lg:flex-row min-h-0 overflow-hidden">
          {/* MENU LATERAL DIRETO (SEM ABAS ANINHADAS) */}
          <aside className="lg:w-64 shrink-0 border-b lg:border-b-0 lg:border-r border-[var(--mz-rule)] bg-[var(--mz-subtle)]/45 p-3 sm:p-4 overflow-x-auto lg:overflow-y-auto custom-scrollbar flex lg:flex-col gap-1.5">
            <button
              type="button"
              onClick={() => setSection("prisma_client")}
              className={`px-3 py-2.5 rounded-xl text-xs font-bold transition-all cursor-pointer flex items-center justify-between gap-2 shrink-0 lg:w-full text-left border ${
                section === "prisma_client"
                  ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] border-[var(--mz-action-bg)] shadow-xs"
                  : "bg-[var(--mz-card)] text-[var(--mz-gold-text)] border-[var(--mz-gold)]/45 hover:border-[var(--mz-gold)]"
              }`}
            >
              <span className="flex items-center gap-2 truncate">
                <Target className="w-3.5 h-3.5 shrink-0" />
                <span className="truncate">Moldado para o Meu Negócio</span>
              </span>
              {transposition && !transposition.prisma_ready && (
                <Lock className="w-3 h-3 shrink-0 opacity-75" />
              )}
            </button>

            <span className="hidden lg:block px-2.5 pt-3 pb-1 font-mono text-[9.5px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)]">
              Estrutura do Modelo
            </span>
            {(
              [
                { id: "ficha", label: "Resumo e Estrutura", icon: Compass },
                { id: "modulo1", label: "Módulo 1 · Texto Original", icon: BookOpen },
                { id: "modulo2", label: "Módulo 2 · Análise Prática", icon: Layers },
              ] as Array<{ id: SectionKey; label: string; icon: React.ComponentType<{ className?: string }> }>
            ).map((nav) => {
              const Icon = nav.icon;
              const active = section === nav.id;
              return (
                <button
                  key={nav.id}
                  type="button"
                  onClick={() => setSection(nav.id)}
                  className={`px-3 py-2 rounded-xl text-xs font-bold transition-all cursor-pointer flex items-center gap-2 shrink-0 lg:w-full text-left ${
                    active
                      ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-xs"
                      : "text-[var(--mz-text)] hover:bg-[var(--mz-card)]"
                  }`}
                >
                  <Icon className="w-3.5 h-3.5 shrink-0" />
                  <span className="truncate">{nav.label}</span>
                </button>
              );
            })}

            <span className="hidden lg:block px-2.5 pt-4 pb-1 font-mono text-[9.5px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)]">
              Módulo 3 · Peças da Carta
            </span>
            {(
              [
                { id: "five_hooks", label: `5 Ganchos (${hooks.length})` },
                { id: "ad_template", label: `Anúncio (${adStages.length})` },
                { id: "reels_template", label: `Reels (do Anúncio)` },
                { id: "carousel_template", label: `Carrossel (${carouselSlides.length} Slides)` },
                { id: "editorial_line", label: `8 Pilares Editoriais` },
                { id: "topic_bank_24", label: `24 Pautas (${topics.length})` },
                { id: "big_idea", label: "Big Idea" },
                { id: "offer_engineering", label: "Engenharia da Oferta" },
                { id: "guarantee_engineering", label: "Engenharia da Garantia" },
                { id: "contemporary_applications", label: "Aplicações & Visual" },
              ] as Array<{ id: SectionKey; label: string }>
            ).map((st) => {
              const active = section === st.id;
              return (
                <button
                  key={st.id}
                  type="button"
                  onClick={() => setSection(st.id)}
                  className={`px-3 py-2 rounded-xl text-xs font-semibold transition-all cursor-pointer flex items-center justify-between gap-2 shrink-0 lg:w-full text-left ${
                    active
                      ? "bg-[var(--mz-gold)]/20 text-[var(--mz-text)] border border-[var(--mz-gold)]/60 font-bold"
                      : "text-[var(--mz-muted)] hover:text-[var(--mz-text)] hover:bg-[var(--mz-card)] border border-transparent"
                  }`}
                >
                  <span className="truncate">{st.label}</span>
                </button>
              );
            })}
          </aside>

          {/* ÁREA DE LEITURA AMPLA */}
          <div className="flex-1 overflow-y-auto custom-scrollbar p-6 sm:p-8 select-text">
            {/* ==============================================================
                SEÇÃO 0: APLICADO AO MEU NEGÓCIO (TRANSPOSIÇÃO PRISMA 4 PILARES)
               ============================================================== */}
            {section === "prisma_client" && (
              <div className="space-y-6 w-full">
                {loadingTransposition ? (
                  <div className="py-20 flex flex-col items-center justify-center gap-3">
                    <RotateCw className="w-6 h-6 text-[var(--mz-gold)] animate-spin" />
                    <p className="text-xs text-[var(--mz-muted)]">
                      Consultando seu Estudo PRISMA (Mercado, Persona, Branding e Estratégia)...
                    </p>
                  </div>
                ) : !transposition || !transposition.prisma_ready ? (
                  /* GATE DO ESTUDO PRISMA: EXIGE QUE O ESTUDO PRISMA ESTEJA PRONTO */
                  <div className="p-8 rounded-3xl bg-[var(--mz-card)] border-2 border-[var(--mz-gold)]/45 space-y-6 max-w-4xl">
                    <div className="space-y-2">
                      <span className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-[var(--mz-gold)]/15 border border-[var(--mz-gold)]/35 font-mono text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)]">
                        <Lock className="w-3 h-3" /> Pré-Requisito · Motor Alimentado pelo Estudo PRISMA
                      </span>
                      <h4 className="font-abhaya text-3xl font-bold text-[var(--mz-text)] leading-tight">
                        O Estudo PRISMA deve estar pronto para converter esta carta para o seu negócio
                      </h4>
                      <p className="text-xs sm:text-sm text-[var(--mz-muted)] leading-relaxed">
                        A conversão da{" "}
                        <strong className="text-[var(--mz-text)]">
                          Linha Editorial (8 Pilares), das 24 Pautas e dos 5 Ganchos
                        </strong>{" "}
                        desta carta não é feita com frases genéricas — ela é abastecida diretamente pelos{" "}
                        <strong className="text-[var(--mz-text)]">
                          4 Pilares do seu Estudo PRISMA (Mercado, Persona VoC, Branding/Inimigo em Comum e Estratégia 60/40)
                        </strong>
                        .
                      </p>
                    </div>

                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                      <div
                        className={`p-5 rounded-2xl border flex flex-col justify-between gap-4 ${
                          transposition?.prerequisites?.form_completed
                            ? "bg-emerald-500/5 border-emerald-500/30"
                            : "bg-[var(--mz-subtle)] border-[var(--mz-gold)]/45"
                        }`}
                      >
                        <div className="space-y-1.5">
                          <div className="flex items-center justify-between">
                            <span className="font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--mz-gold-text)]">
                              ETAPA 01 · MEU NEGÓCIO
                            </span>
                            {transposition?.prerequisites?.form_completed ? (
                              <span className="inline-flex items-center gap-1 text-xs font-bold text-emerald-600">
                                <CheckCircle2 className="w-3.5 h-3.5" /> Concluído
                              </span>
                            ) : (
                              <span className="text-xs font-semibold text-[var(--mz-gold-text)]">
                                Pendente
                              </span>
                            )}
                          </div>
                          <h5 className="font-abhaya text-xl font-bold text-[var(--mz-text)]">
                            Formulário de Diagnóstico
                          </h5>
                          <p className="text-xs text-[var(--mz-muted)]">
                            Define seu produto, ticket, mecanismo único, concorrentes e inimigo em comum.
                          </p>
                        </div>
                        <Link
                          href="/dashboard/meu-negocio"
                          className="mz-btn-secondary px-4 py-2.5 text-xs font-bold inline-flex items-center justify-center gap-1.5"
                        >
                          <span>
                            {transposition?.prerequisites?.form_completed
                              ? "Revisar Meu Negócio"
                              : "Preencher Formulário"}
                          </span>
                          <ArrowRight className="w-3.5 h-3.5" />
                        </Link>
                      </div>

                      <div
                        className={`p-5 rounded-2xl border flex flex-col justify-between gap-4 ${
                          transposition?.prerequisites?.study_delivered
                            ? "bg-emerald-500/5 border-emerald-500/30"
                            : "bg-[var(--mz-subtle)] border-[var(--mz-gold)]/45"
                        }`}
                      >
                        <div className="space-y-1.5">
                          <div className="flex items-center justify-between">
                            <span className="font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--mz-gold-text)]">
                              ETAPA 02 · ESTUDO PRISMA
                            </span>
                            <span className="text-xs font-semibold text-[var(--mz-gold-text)]">
                              Status: {transposition?.prerequisites?.study_status || "Não iniciado"}
                            </span>
                          </div>
                          <h5 className="font-abhaya text-xl font-bold text-[var(--mz-text)]">
                            Estudo PRISMA (Mercado, Persona, Branding &amp; Estratégia)
                          </h5>
                          <p className="text-xs text-[var(--mz-muted)]">
                            Extrai as evidências reais (VoC), dores, desejos, tese e territórios editoriais que alimentam este motor.
                          </p>
                        </div>
                        <Link
                          href="/dashboard/persona"
                          className="mz-btn-primary px-4 py-2.5 text-xs font-bold inline-flex items-center justify-center gap-1.5"
                        >
                          <span>Gerar / Concluir Estudo PRISMA</span>
                          <ArrowRight className="w-3.5 h-3.5" />
                        </Link>
                      </div>
                    </div>
                  </div>
                ) : (
                  /* TRANSPOSIÇÃO PRISMA ATIVA E COMPLETA */
                  <>
                    {/* CABEÇALHO DO LINK SWIPE x PRISMA */}
                    <div className="p-5 rounded-2xl bg-[var(--mz-card)] border-2 border-[var(--mz-gold)]/45 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                      <div className="space-y-1">
                        <div className="inline-flex items-center gap-1.5 font-mono text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)]">
                          <ShieldCheck className="w-3.5 h-3.5" />
                          MOTOR DE TRANSPOSIÇÃO PRISMA ATIVO · {transposition.study_dna_summary?.brand_name} ({transposition.study_dna_summary?.niche})
                        </div>
                        <h4 className="font-abhaya text-2xl font-bold text-[var(--mz-text)]">
                          Como esta carta se converte para Mercado, Persona, Branding e Estratégia da sua marca
                        </h4>
                      </div>
                      <Link
                        href={`/dashboard/conteudo?letter_id=${encodeURIComponent(letter.id)}`}
                        className="mz-btn-primary px-4 py-2.5 text-xs font-bold inline-flex items-center gap-1.5 shrink-0"
                      >
                        <PenTool className="w-3.5 h-3.5" />
                        <span>Abrir Linha Convertida no Estúdio</span>
                      </Link>
                    </div>

                    {/* 1. PONTE DOS 4 PILARES PRISMA */}
                    <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-3.5">
                      {Object.entries(transposition.prisma_bridge || {}).map(([key, item]: [string, any]) => (
                        <div
                          key={key}
                          className="p-4 rounded-2xl bg-[var(--mz-card)] border border-[var(--mz-rule)] space-y-1.5"
                        >
                          <span className="font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--mz-gold-text)] block">
                            {item.pillar_label}
                          </span>
                          <p className="text-xs font-bold text-[var(--mz-text)]">
                            Insumo do seu Estudo: <span className="font-normal text-[var(--mz-muted)]">{item.study_input}</span>
                          </p>
                          <p className="text-xs text-[var(--mz-text)] leading-relaxed pt-1 border-t border-[var(--mz-rule-subtle)]">
                            {item.application}
                          </p>
                        </div>
                      ))}
                    </div>

                    {/* 2. BIG IDEA CONVERTIDA */}
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-3.5">
                      <div className="p-4 rounded-2xl bg-[var(--mz-subtle)]/60 border border-[var(--mz-rule)] space-y-1">
                        <span className="font-mono text-[9.5px] font-bold uppercase tracking-wider text-[var(--mz-muted)]">
                          Big Idea Original da Carta
                        </span>
                        <p className="text-xs italic text-[var(--mz-text)] leading-relaxed">
                          “{transposition.transposed_big_idea?.original}”
                        </p>
                      </div>
                      <div className="p-4 rounded-2xl bg-[var(--mz-card)] border-l-3 border-[var(--mz-gold)] space-y-1">
                        <span className="font-mono text-[9.5px] font-bold uppercase tracking-wider text-[var(--mz-gold-text)]">
                          Big Idea Convertida para {transposition.study_dna_summary?.brand_name}
                        </span>
                        <p className="text-sm font-bold text-[var(--mz-text)] leading-relaxed">
                          “{transposition.transposed_big_idea?.client_big_idea}”
                        </p>
                      </div>
                    </div>

                    {/* 3. LINHA EDITORIAL: 8 PILARES CONVERTIDOS PARA O CLIENTE */}
                    <div className="space-y-3">
                      <h5 className="font-abhaya text-2xl font-bold text-[var(--mz-text)] pb-1 border-b border-[var(--mz-rule-subtle)]">
                        8 Temas do Modelo Adaptados para a Sua Linha Editorial
                      </h5>
                      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-3">
                        {(transposition.transposed_pillars || []).map((pl: any) => (
                          <div
                            key={pl.number}
                            className="p-4 rounded-2xl bg-[var(--mz-card)] border border-[var(--mz-rule)] space-y-1.5"
                          >
                            <div className="flex items-center justify-between gap-2">
                              <span className="font-mono text-[10px] font-bold uppercase text-[var(--mz-gold-text)]">
                                Pilar 0{pl.number} · {pl.prisma_anchor}
                              </span>
                              <span className="px-2 py-0.5 rounded-full bg-[var(--mz-subtle)] font-mono text-[9.5px] font-bold text-[var(--mz-text)]">
                                {pl.ratio_tag}
                              </span>
                            </div>
                            <p className="text-xs font-bold text-[var(--mz-text)]">
                              {pl.client_pillar_name}
                            </p>
                            <p className="text-xs text-[var(--mz-muted)] leading-relaxed">
                              {pl.client_direction}
                            </p>
                          </div>
                        ))}
                      </div>
                    </div>

                    {/* 4. 24 PAUTAS CONVERTIDAS PARA OS INTERESSES DO CLIENTE */}
                    <div className="space-y-3">
                      <div className="flex items-center justify-between gap-2 pb-1 border-b border-[var(--mz-rule-subtle)]">
                        <h5 className="font-abhaya text-2xl font-bold text-[var(--mz-text)]">
                          24 Pautas Adaptadas para o Seu Negócio (Mercado + Público + Posicionamento + Estratégia)
                        </h5>
                      </div>
                      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 2xl:grid-cols-4 gap-3.5">
                        {(transposition.transposed_topics_24 || []).map((tp: any) => (
                          <div
                            key={tp.number}
                            className="p-4 rounded-2xl bg-[var(--mz-card)] border border-[var(--mz-rule)] flex flex-col justify-between gap-3"
                          >
                            <div className="space-y-2">
                              <div className="flex items-center justify-between gap-1.5 flex-wrap">
                                <span className="font-mono text-[10px] font-bold uppercase text-[var(--mz-gold-text)]">
                                  #{String(tp.number).padStart(2, "0")} · {tp.category}
                                </span>
                                <div className="flex items-center gap-1">
                                  <span className="text-[9.5px] px-2 py-0.5 rounded-full bg-[var(--mz-subtle)] font-mono font-bold text-[var(--mz-text)]">
                                    {tp.ratio_tag}
                                  </span>
                                  <span className="text-[9.5px] px-2 py-0.5 rounded-full bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] font-mono font-bold">
                                    {tp.suggested_format}
                                  </span>
                                </div>
                              </div>

                              <p className="text-sm font-bold text-[var(--mz-text)] leading-snug">
                                {tp.client_title}
                              </p>

                              <p className="text-[11px] text-[var(--mz-muted)] line-clamp-1">
                                Ref. Carta: <em>{tp.original_title}</em>
                              </p>

                              <div className="pt-1.5 border-t border-[var(--mz-rule-subtle)] flex flex-wrap gap-1">
                                <span className="px-2 py-0.5 rounded bg-[var(--mz-gold)]/12 text-[9.5px] font-semibold text-[var(--mz-gold-text)]">
                                  Eixo: {tp.primary_prisma_pillar}
                                </span>
                              </div>
                            </div>

                            <Link
                              href={`/dashboard/conteudo?letter_id=${encodeURIComponent(letter.id)}&format=${encodeURIComponent(tp.suggested_format || "Carrossel")}&pauta=${encodeURIComponent(tp.client_title)}`}
                              className="text-xs font-bold text-[var(--mz-gold-text)] hover:underline inline-flex items-center gap-1"
                            >
                              Produzir Pauta Convertida <ArrowRight className="w-3.5 h-3.5" />
                            </Link>
                          </div>
                        ))}
                      </div>
                    </div>
                  </>
                )}
              </div>
            )}

            {/* RESUMO & ARQUITETURA ÚNICA */}
            {section === "ficha" && (
              <div className="space-y-6 w-full">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div className="p-5 rounded-2xl bg-[var(--mz-card)] border-l-3 border-[var(--mz-gold)] space-y-1.5">
                    <span className="font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--mz-gold-text)] block">
                      Ideia Principal Reutilizável
                    </span>
                    <p className="font-abhaya text-xl font-bold text-[var(--mz-text)] leading-snug">
                      &ldquo;{letter.reusableBigIdea || letter.bigIdea}&rdquo;
                    </p>
                  </div>

                  <div className="p-5 rounded-2xl bg-[var(--mz-card)] border border-[var(--mz-rule)] space-y-1.5">
                    <span className="font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--mz-gold-text)] block">
                      Estrutura deste Modelo
                    </span>
                    <p className="text-sm font-bold text-[var(--mz-text)] leading-snug">
                      {letter.framework}
                    </p>
                    <p className="text-xs text-[var(--mz-muted)]">
                      Abordagem: {letter.uniqueMechanism}
                    </p>
                  </div>
                </div>

                {letter.frameworkStages?.length > 0 && (
                  <div className="space-y-3">
                    <h4 className="font-mono text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)]">
                      Etapas da Estrutura ({letter.frameworkStages.length})
                    </h4>
                    <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 2xl:grid-cols-4 gap-3">
                      {letter.frameworkStages.map((stage: any, i: number) => (
                        <div
                          key={i}
                          className="p-4 rounded-2xl bg-[var(--mz-card)] border border-[var(--mz-rule)] space-y-1.5"
                        >
                          <div className="flex items-center gap-2">
                            <span className="w-6 h-6 rounded-full bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] font-mono text-[10px] font-bold flex items-center justify-center shrink-0">
                              {String(i + 1).padStart(2, "0")}
                            </span>
                            <span className="text-xs font-bold text-[var(--mz-text)]">
                              {stage.label}
                            </span>
                          </div>
                          {stage.summary && (
                            <p className="text-xs text-[var(--mz-muted)] leading-relaxed">
                              {stage.summary}
                            </p>
                          )}
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {letter.targetNiches?.length > 0 && (
                  <div className="flex items-center gap-2 flex-wrap pt-2">
                    <span className="font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)]">
                      Nichos:
                    </span>
                    {letter.targetNiches.map((tn: string, i: number) => (
                      <span
                        key={i}
                        className="px-3 py-1 rounded-full bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs font-medium text-[var(--mz-text)]"
                      >
                        {tn}
                      </span>
                    ))}
                  </div>
                )}
              </div>
            )}

            {/* MÓDULO 1 */}
            {section === "modulo1" && (
              <div className="space-y-4 max-w-4xl">
                <div className="flex items-center justify-between pb-3 border-b border-[var(--mz-rule-subtle)]">
                  <h4 className="font-abhaya text-2xl font-bold text-[var(--mz-text)]">
                    Módulo 1 · Transcrição Integral
                  </h4>
                  <button
                    type="button"
                    onClick={() => copyText("mod1", letter.module1Letter || "")}
                    className="mz-btn-secondary inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-semibold cursor-pointer"
                  >
                    {copiedKey === "mod1" ? (
                      <><Check className="w-3.5 h-3.5 text-emerald-600" /> Copiado</>
                    ) : (
                      <><Copy className="w-3.5 h-3.5" /> Copiar</>
                    )}
                  </button>
                </div>
                <div className="p-6 sm:p-8 rounded-2xl bg-[var(--mz-card)] border border-[var(--mz-rule)]">
                  <MarkdownRenderer content={letter.module1Letter || ""} />
                </div>
              </div>
            )}

            {/* MÓDULO 2 */}
            {section === "modulo2" && (
              <div className="space-y-4 max-w-4xl">
                <div className="flex items-center justify-between pb-3 border-b border-[var(--mz-rule-subtle)]">
                  <h4 className="font-abhaya text-2xl font-bold text-[var(--mz-text)]">
                    Módulo 2 · Debriefing Estratégico
                  </h4>
                  <button
                    type="button"
                    onClick={() => copyText("mod2", letter.module2Debriefing || "")}
                    className="mz-btn-secondary inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-semibold cursor-pointer"
                  >
                    {copiedKey === "mod2" ? (
                      <><Check className="w-3.5 h-3.5 text-emerald-600" /> Copiado</>
                    ) : (
                      <><Copy className="w-3.5 h-3.5" /> Copiar</>
                    )}
                  </button>
                </div>
                <div className="p-6 sm:p-8 rounded-2xl bg-[var(--mz-card)] border border-[var(--mz-rule)]">
                  <MarkdownRenderer content={letter.module2Debriefing || "Debriefing disponível no resumo."} />
                </div>
              </div>
            )}

            {/* 5 GANCHOS */}
            {section === "five_hooks" && (
              <div className="space-y-4 w-full">
                <div className="flex items-center justify-between gap-2 pb-2 border-b border-[var(--mz-rule-subtle)]">
                  <h4 className="font-abhaya text-2xl font-bold text-[var(--mz-text)]">
                    5 Variações de Abertura (Ganchos)
                  </h4>
                  <Link
                    href={`/dashboard/conteudo?letter_id=${encodeURIComponent(letter.id)}&format=Reels`}
                    className="mz-btn-primary px-3.5 py-2 text-xs font-bold inline-flex items-center gap-1.5"
                  >
                    Usar no Estúdio <ArrowRight className="w-3.5 h-3.5" />
                  </Link>
                </div>
                <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-3.5">
                  {hooks.map((hv: any, idx: number) => (
                    <div
                      key={idx}
                      className="p-5 rounded-2xl bg-[var(--mz-card)] border border-[var(--mz-rule)] space-y-2.5 flex flex-col justify-between"
                    >
                      <div className="space-y-2">
                        <div className="flex items-center justify-between gap-2">
                          <span className="font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--mz-gold-text)]">
                            0{idx + 1} · {hv.angle}
                          </span>
                          <button
                            type="button"
                            onClick={() => copyText(`hook-${idx}`, hv.hook)}
                            className="text-[11px] font-semibold text-[var(--mz-muted)] hover:text-[var(--mz-text)] inline-flex items-center gap-1 cursor-pointer"
                          >
                            {copiedKey === `hook-${idx}` ? (
                              <><Check className="w-3 h-3 text-emerald-600" /> Copiado</>
                            ) : (
                              <><Copy className="w-3 h-3" /> Copiar</>
                            )}
                          </button>
                        </div>
                        <p className="text-[15px] font-semibold text-[var(--mz-text)] leading-relaxed">
                          “{hv.hook}”
                        </p>
                      </div>
                      {hv.why_it_works && (
                        <p className="text-xs text-[var(--mz-muted)] pt-2 border-t border-[var(--mz-rule-subtle)]">
                          {hv.why_it_works}
                        </p>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* ANÚNCIO */}
            {section === "ad_template" && (
              <div className="space-y-4 w-full">
                <div className="flex items-center justify-between gap-3 pb-2 border-b border-[var(--mz-rule-subtle)]">
                  <h4 className="font-abhaya text-2xl font-bold text-[var(--mz-text)]">
                    Modelo de Anúncio ({adStages.length} Etapas)
                  </h4>
                  <Link
                    href={`/dashboard/conteudo?letter_id=${encodeURIComponent(letter.id)}&format=${encodeURIComponent("Anúncio")}`}
                    className="mz-btn-primary px-3.5 py-2 text-xs font-bold inline-flex items-center gap-1.5"
                  >
                    Usar no Estúdio <ArrowRight className="w-3.5 h-3.5" />
                  </Link>
                </div>
                <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 2xl:grid-cols-4 gap-3.5">
                  {adStages.map((st: any) => (
                    <div
                      key={st.number}
                      className="p-4 rounded-2xl bg-[var(--mz-card)] border border-[var(--mz-rule)] flex items-start gap-3"
                    >
                      <span className="w-7 h-7 rounded-full bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] font-mono text-[11px] font-bold flex items-center justify-center shrink-0">
                        {String(st.number).padStart(2, "0")}
                      </span>
                      <div className="space-y-1 min-w-0">
                        <span className="font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--mz-gold-text)] block">
                          {st.stage}
                        </span>
                        <p className="text-sm text-[var(--mz-text)] leading-relaxed whitespace-pre-line">
                          {st.guidance}
                        </p>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* REELS (DERIVADO DO ANÚNCIO) */}
            {section === "reels_template" && (
              <div className="space-y-4 max-w-5xl">
                <div className="flex items-center justify-between gap-3 pb-2 border-b border-[var(--mz-rule-subtle)]">
                  <div className="flex items-center gap-2.5">
                    <Video className="w-5 h-5 text-[var(--mz-gold-text)]" />
                    <h4 className="font-abhaya text-2xl font-bold text-[var(--mz-text)]">
                      Template de Reels (Derivado do Anúncio)
                    </h4>
                  </div>
                  <Link
                    href={`/dashboard/conteudo?letter_id=${encodeURIComponent(letter.id)}&format=Reels`}
                    className="mz-btn-primary px-3.5 py-2 text-xs font-bold inline-flex items-center gap-1.5"
                  >
                    Produzir Reels no Estúdio <ArrowRight className="w-3.5 h-3.5" />
                  </Link>
                </div>
                <div className="space-y-3">
                  {reelsScenes.map((sc: any) => (
                    <div
                      key={sc.scene_number}
                      className="p-5 rounded-2xl bg-[var(--mz-card)] border border-[var(--mz-rule)] flex flex-col sm:flex-row sm:items-start gap-4"
                    >
                      <div className="sm:w-40 shrink-0 space-y-1">
                        <span className="inline-block px-2.5 py-1 rounded-lg bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] font-mono text-[11px] font-bold">
                          {sc.timing}
                        </span>
                        <span className="font-mono text-[10px] font-bold uppercase text-[var(--mz-gold-text)] block">
                          {sc.title}
                        </span>
                      </div>
                      <p className="text-sm text-[var(--mz-text)] leading-relaxed whitespace-pre-line flex-1">
                        {sc.script}
                      </p>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* CARROSSEL (12 SLIDES) */}
            {section === "carousel_template" && (
              <div className="space-y-4 w-full">
                <div className="flex items-center justify-between gap-3 pb-2 border-b border-[var(--mz-rule-subtle)]">
                  <h4 className="font-abhaya text-2xl font-bold text-[var(--mz-text)]">
                    Carrossel ({carouselSlides.length} Slides)
                  </h4>
                  <Link
                    href={`/dashboard/conteudo?letter_id=${encodeURIComponent(letter.id)}&format=Carrossel`}
                    className="mz-btn-primary px-3.5 py-2 text-xs font-bold inline-flex items-center gap-1.5"
                  >
                    Usar no Estúdio <ArrowRight className="w-3.5 h-3.5" />
                  </Link>
                </div>
                <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 2xl:grid-cols-4 gap-3.5">
                  {carouselSlides.map((sl: any) => (
                    <div
                      key={sl.slide_number}
                      className="rounded-2xl bg-[var(--mz-card)] border border-[var(--mz-rule)] overflow-hidden flex flex-col"
                    >
                      <div className="px-4 py-2 bg-[var(--mz-subtle)] border-b border-[var(--mz-rule-subtle)] flex items-center justify-between gap-2">
                        <span className="font-mono text-[10px] font-bold text-[var(--mz-gold-text)]">
                          SLIDE {String(sl.slide_number).padStart(2, "0")}
                        </span>
                        <span className="text-[11px] font-bold text-[var(--mz-text)] truncate">
                          {sl.title}
                        </span>
                      </div>
                      <p className="p-4 text-sm text-[var(--mz-text)] leading-relaxed">
                        {sl.guidance}
                      </p>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* 8 PILARES */}
            {section === "editorial_line" && (
              <div className="space-y-4 w-full">
                <h4 className="font-abhaya text-2xl font-bold text-[var(--mz-text)] pb-2 border-b border-[var(--mz-rule-subtle)]">
                  8 Temas Editoriais
                </h4>
                <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-3.5">
                  {pillars.map((pl: any) => (
                    <div
                      key={pl.number}
                      className="p-4 rounded-2xl bg-[var(--mz-card)] border border-[var(--mz-rule)] space-y-1.5"
                    >
                      <span className="font-mono text-[10px] font-bold uppercase text-[var(--mz-gold-text)]">
                        Tema 0{pl.number} · {pl.name}
                      </span>
                      <p className="text-xs text-[var(--mz-muted)] leading-relaxed">
                        {pl.description}
                      </p>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* 24 PAUTAS */}
            {section === "topic_bank_24" && (
              <div className="space-y-4 w-full">
                <h4 className="font-abhaya text-2xl font-bold text-[var(--mz-text)] pb-2 border-b border-[var(--mz-rule-subtle)]">
                  Banco de 24 Pautas
                </h4>
                <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 2xl:grid-cols-4 gap-3.5">
                  {topics.map((tp: any) => (
                    <div
                      key={tp.number}
                      className="p-4 rounded-2xl bg-[var(--mz-card)] border border-[var(--mz-rule)] flex flex-col justify-between gap-3"
                    >
                      <div className="space-y-1.5">
                        <div className="flex items-center justify-between gap-2">
                          <span className="font-mono text-[10px] font-bold uppercase text-[var(--mz-gold-text)]">
                            #{String(tp.number).padStart(2, "0")} · {tp.category}
                          </span>
                          <span className="text-[10px] px-2 py-0.5 rounded-full bg-[var(--mz-subtle)] font-mono font-semibold text-[var(--mz-text)]">
                            {tp.suggested_format}
                          </span>
                        </div>
                        <p className="text-sm font-bold text-[var(--mz-text)] leading-snug">
                          {tp.title}
                        </p>
                      </div>
                      <Link
                        href={`/dashboard/conteudo?letter_id=${encodeURIComponent(letter.id)}&format=${encodeURIComponent(tp.suggested_format || "Carrossel")}&pauta=${encodeURIComponent(tp.title)}`}
                        className="text-xs font-bold text-[var(--mz-gold-text)] hover:underline inline-flex items-center gap-1"
                      >
                        Produzir no Estúdio <ArrowRight className="w-3.5 h-3.5" />
                      </Link>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* BIG IDEA */}
            {section === "big_idea" && (
              <div className="space-y-4 max-w-4xl">
                <div className="p-6 rounded-2xl bg-[var(--mz-card)] border-2 border-[var(--mz-gold)]/45 space-y-2">
                  <span className="font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--mz-gold-text)]">
                    Big Idea Reutilizável
                  </span>
                  <p className="font-abhaya text-2xl font-bold text-[var(--mz-text)] leading-snug">
                    “{d.big_idea?.reusable_big_idea || letter.reusableBigIdea}”
                  </p>
                </div>
                {d.big_idea?.content && (
                  <div className="p-6 rounded-2xl bg-[var(--mz-card)] border border-[var(--mz-rule)]">
                    <MarkdownRenderer content={d.big_idea.content} />
                  </div>
                )}
              </div>
            )}

            {/* OFERTA */}
            {section === "offer_engineering" && (
              <div className="space-y-4 max-w-4xl">
                <div className="flex items-center justify-between pb-2 border-b border-[var(--mz-rule-subtle)]">
                  <h4 className="font-abhaya text-2xl font-bold text-[var(--mz-text)]">
                    Engenharia da Oferta
                  </h4>
                  <Link
                    href={`/dashboard/conteudo?letter_id=${encodeURIComponent(letter.id)}&format=${encodeURIComponent("Carta de Vendas")}`}
                    className="mz-btn-primary px-3.5 py-2 text-xs font-bold inline-flex items-center gap-1.5"
                  >
                    Aplicar na Carta de Vendas <ArrowRight className="w-3.5 h-3.5" />
                  </Link>
                </div>
                <div className="p-6 rounded-2xl bg-[var(--mz-card)] border border-[var(--mz-rule)]">
                  <MarkdownRenderer content={d.offer_engineering?.content || "Consulte o Módulo 3."} />
                </div>
              </div>
            )}

            {/* GARANTIA */}
            {section === "guarantee_engineering" && (
              <div className="space-y-4 max-w-4xl">
                <div className="flex items-center justify-between pb-2 border-b border-[var(--mz-rule-subtle)]">
                  <h4 className="font-abhaya text-2xl font-bold text-[var(--mz-text)]">
                    Engenharia da Garantia
                  </h4>
                  <Link
                    href={`/dashboard/conteudo?letter_id=${encodeURIComponent(letter.id)}&format=${encodeURIComponent("Carta de Vendas")}`}
                    className="mz-btn-primary px-3.5 py-2 text-xs font-bold inline-flex items-center gap-1.5"
                  >
                    Aplicar na Carta de Vendas <ArrowRight className="w-3.5 h-3.5" />
                  </Link>
                </div>
                <div className="p-6 rounded-2xl bg-[var(--mz-card)] border border-[var(--mz-rule)]">
                  <MarkdownRenderer content={d.guarantee_engineering?.content || "Consulte o Módulo 3."} />
                </div>
              </div>
            )}

            {/* APLICAÇÕES */}
            {section === "contemporary_applications" && (
              <div className="space-y-4 max-w-4xl">
                <h4 className="font-abhaya text-2xl font-bold text-[var(--mz-text)] pb-2 border-b border-[var(--mz-rule-subtle)]">
                  Aplicações Contemporâneas &amp; Direção Visual
                </h4>
                <div className="p-6 rounded-2xl bg-[var(--mz-card)] border border-[var(--mz-rule)]">
                  <MarkdownRenderer content={d.contemporary_applications?.content || "Consulte o Módulo 3."} />
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>,
    document.body
  );
}
