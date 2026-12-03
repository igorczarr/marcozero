"use client";

import React, { useEffect, useState, useCallback } from "react";
import Link from "next/link";
import {
  ArrowRight,
  Compass,
  TrendingUp,
  MessageSquareWarning,
  SlidersHorizontal,
  CheckCircle2,
  Sparkles,
  ExternalLink,
} from "lucide-react";
import { NorthStarAndDiffPanel } from "./NorthStarAndDiffPanel";

interface OpportunityCard {
  id: string;
  slotLabel: string;
  title: string;
  summary: string;
  evidenceTag: string;
  confidenceLabel: string;
  actionHref: string;
  actionLabel: string;
  icon: "positioning" | "demand" | "objection";
}

interface ExecutiveOpportunitiesHomeProps {
  onOpenFullWorkspace: () => void;
}

export function ExecutiveOpportunitiesHome({
  onOpenFullWorkspace,
}: ExecutiveOpportunitiesHomeProps) {
  const [loading, setLoading] = useState(true);
  const [brandName, setBrandName] = useState("sua empresa");
  const [hasStudy, setHasStudy] = useState(false);
  const [cards, setCards] = useState<OpportunityCard[]>([]);

  const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

  const getGreeting = () => {
    const h = new Date().getHours();
    if (h < 12) return "Bom dia";
    if (h < 18) return "Boa tarde";
    return "Boa noite";
  };

  const loadExecutiveBrief = useCallback(async () => {
    setLoading(true);
    try {
      const token =
        typeof window !== "undefined"
          ? localStorage.getItem("orion_token") || sessionStorage.getItem("orion_token")
          : null;
      const headers: Record<string, string> = token
        ? { Authorization: `Bearer ${token}` }
        : {};

      const [statusRes, radarRes] = await Promise.allSettled([
        fetch(`${API_URL}/api/client-portal/status`, { headers }),
        fetch(`${API_URL}/api/radar/opportunities?limit=6`, { headers }),
      ]);

      let projectLabel = "sua empresa";
      let studyReady = false;

      if (statusRes.status === "fulfilled" && statusRes.value.ok) {
        const st = await statusRes.value.json();
        projectLabel = st?.project_name || st?.client_name || "sua empresa";
        studyReady = Boolean(
          st?.has_strategy ||
            st?.study_status === "complete" ||
            st?.onboarding_completed
        );
      }

      setBrandName(projectLabel);
      setHasStudy(studyReady);

      let radarItems: any[] = [];
      if (radarRes.status === "fulfilled" && radarRes.value.ok) {
        const rd = await radarRes.value.json();
        radarItems = Array.isArray(rd) ? rd : Array.isArray(rd?.opportunities) ? rd.opportunities : [];
      }

      const topThree: OpportunityCard[] = [];
      const slots: Array<{
        slotLabel: string;
        fallbackTitle: string;
        fallbackSummary: string;
        icon: "positioning" | "demand" | "objection";
      }> = [
        {
          slotLabel: "Oportunidade 1 · Posicionamento",
          fallbackTitle: "Espaço aberto de diferenciação no seu segmento",
          fallbackSummary:
            "Conclua seu diagnóstico de mercado para identificar onde seus concorrentes repetem as mesmas promessas e qual posição sua marca pode ocupar.",
          icon: "positioning",
        },
        {
          slotLabel: "Oportunidade 2 · Demanda em Alta",
          fallbackTitle: "Tema com busca crescente e baixa concorrência",
          fallbackSummary:
            "Ative o Radar de Mercado para cruzar buscas reais do consumidor brasileiro com a sua oferta e priorizar o que comunicar esta semana.",
          icon: "demand",
        },
        {
          slotLabel: "Oportunidade 3 · Objeção Comercial",
          fallbackTitle: "Dúvida recorrente da audiência ainda sem resposta",
          fallbackSummary:
            "Mapeie as principais objeções reais antes da contratação para transformar atenção orgânica em conversas qualificadas no WhatsApp.",
          icon: "objection",
        },
      ];

      for (let idx = 0; idx < 3; idx++) {
        const item = radarItems[idx];
        const slot = slots[idx];
        if (item) {
          const sourcesCount = Array.isArray(item.evidence_sources)
            ? item.evidence_sources.length
            : 1;
          topThree.push({
            id: String(item.id || `opp-${idx}`),
            slotLabel: slot.slotLabel,
            title: item.title || slot.fallbackTitle,
            summary: item.summary || slot.fallbackSummary,
            evidenceTag: `${sourcesCount} ${sourcesCount === 1 ? "fonte pública verificável" : "fontes públicas verificáveis"}`,
            confidenceLabel:
              item.confidence_level === "high"
                ? "Alta confiança"
                : item.confidence_level === "medium"
                ? "Confiança moderada"
                : "Hipótese em validação",
            actionHref: `/dashboard/conteudo?opportunity_id=${encodeURIComponent(String(item.id || ""))}`,
            actionLabel: "Transformar em plano de ação",
            icon: slot.icon,
          });
        } else {
          topThree.push({
            id: `fallback-${idx}`,
            slotLabel: slot.slotLabel,
            title: slot.fallbackTitle,
            summary: slot.fallbackSummary,
            evidenceTag: studyReady ? "Baseado no seu diagnóstico" : "Aguardando 1º diagnóstico",
            confidenceLabel: studyReady ? "Pronto para ação" : "Primeiro passo",
            actionHref: studyReady ? "/dashboard/conteudo" : "/dashboard/persona",
            actionLabel: studyReady ? "Transformar em plano de ação" : "Iniciar diagnóstico de mercado",
            icon: slot.icon,
          });
        }
      }

      setCards(topThree);
    } catch {
      setCards([]);
    } finally {
      setLoading(false);
    }
  }, [API_URL]);

  useEffect(() => {
    loadExecutiveBrief();
  }, [loadExecutiveBrief]);

  const renderIcon = (kind: OpportunityCard["icon"]) => {
    if (kind === "positioning") return <Compass className="w-5 h-5 text-[#8A6832]" />;
    if (kind === "demand") return <TrendingUp className="w-5 h-5 text-[#8A6832]" />;
    return <MessageSquareWarning className="w-5 h-5 text-[#8A6832]" />;
  };

  if (loading) {
    return (
      <div className="max-w-5xl mx-auto py-16 flex flex-col items-center justify-center gap-3">
        <div className="w-10 h-10 border-4 border-[#C7A96F]/25 border-t-[#8A6832] rounded-full animate-spin" />
        <p className="text-sm text-[var(--mz-muted)]">
          Consolidando as oportunidades prioritárias do seu mercado...
        </p>
      </div>
    );
  }

  return (
    <div className="max-w-5xl mx-auto space-y-8">
      {/* Cabeçalho Executivo Limpo */}
      <header className="flex flex-col sm:flex-row sm:items-end justify-between gap-4 border-b border-[var(--mz-border)] pb-6">
        <div className="space-y-2">
          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-[11px] font-semibold uppercase tracking-wider bg-[#C7A96F]/15 text-[#8A6832] border border-[#C7A96F]/30">
            <Sparkles className="w-3.5 h-3.5" />
            Central de Decisões · Marco Zero
          </span>
          <h1 className="font-abhaya text-3xl sm:text-4xl font-bold text-[var(--mz-text)] leading-tight">
            {getGreeting()}. Encontramos 3 oportunidades para{" "}
            <span className="text-[#8A6832]">{brandName}</span>.
          </h1>
          <p className="text-sm sm:text-base text-[var(--mz-muted)] max-w-2xl">
            Priorize o que realmente move posicionamento e geração de clientes — sem se perder em painéis complexos.
          </p>
        </div>

        <button
          type="button"
          onClick={onOpenFullWorkspace}
          className="self-start sm:self-auto inline-flex items-center gap-2 px-4 py-2.5 rounded-xl border border-[var(--mz-border)] bg-[var(--mz-surface)] hover:border-[#8A6832]/50 text-xs font-semibold text-[var(--mz-text)] transition-colors cursor-pointer"
        >
          <SlidersHorizontal className="w-3.5 h-3.5 text-[#8A6832]" />
          Visão operacional completa
        </button>
      </header>

      {/* 3 Cards de Oportunidade Acionáveis */}
      <section className="grid grid-cols-1 md:grid-cols-3 gap-5">
        {cards.map((card) => (
          <article
            key={card.id}
            className="flex flex-col justify-between rounded-2xl border border-[var(--mz-border)] bg-[var(--mz-surface)] p-6 shadow-sm hover:border-[#C7A96F]/60 transition-all"
          >
            <div className="space-y-4">
              <div className="flex items-center justify-between gap-2">
                <div className="w-10 h-10 rounded-xl bg-[#C7A96F]/12 border border-[#C7A96F]/25 flex items-center justify-center shrink-0">
                  {renderIcon(card.icon)}
                </div>
                <span className="text-[11px] font-medium px-2.5 py-1 rounded-full bg-[var(--mz-bg)] border border-[var(--mz-border)] text-[var(--mz-muted)]">
                  {card.confidenceLabel}
                </span>
              </div>

              <div className="space-y-1.5">
                <p className="text-[11px] font-bold uppercase tracking-wider text-[#8A6832]">
                  {card.slotLabel}
                </p>
                <h2 className="text-lg font-bold text-[var(--mz-text)] leading-snug">
                  {card.title}
                </h2>
                <p className="text-sm text-[var(--mz-muted)] leading-relaxed">
                  {card.summary}
                </p>
              </div>
            </div>

            <div className="pt-5 mt-5 border-t border-[var(--mz-border)] space-y-3">
              <div className="flex items-center gap-1.5 text-xs text-[var(--mz-muted)]">
                <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600 shrink-0" />
                <span>{card.evidenceTag}</span>
              </div>
              <Link
                href={card.actionHref}
                className="w-full inline-flex items-center justify-center gap-2 px-4 py-2.5 rounded-xl bg-[#111113] hover:bg-[#261810] text-[#FAF8F4] text-xs font-semibold transition-colors"
              >
                {card.actionLabel}
                <ArrowRight className="w-3.5 h-3.5 text-[#C7A96F]" />
              </Link>
            </div>
          </article>
        ))}
      </section>

      {/* Métrica Norteadora (WhatsApp/Funil) & Memória Contínua ("O que mudou") */}
      <NorthStarAndDiffPanel />

      {/* Atalhos Estratégicos Limpos (4 Núcleos) */}
      <section className="rounded-2xl border border-[var(--mz-border)] bg-[var(--mz-surface)] p-5 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <div className="space-y-1">
          <p className="text-xs font-bold uppercase tracking-wider text-[#8A6832]">
            {hasStudy ? "Próximo passo recomendado" : "Comece pela base estratégica"}
          </p>
          <p className="text-sm text-[var(--mz-text)] font-medium">
            {hasStudy
              ? "Acompanhe quantas oportunidades viraram ações publicadas e conversas no WhatsApp."
              : "Cadastre os dados do seu negócio e rode seu primeiro diagnóstico de mercado em minutos."}
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2.5">
          <Link
            href={hasStudy ? "/dashboard/resultados" : "/dashboard/meu-negocio"}
            className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-gradient-to-r from-[#DFC58E] via-[#C7A96F] to-[#B89555] text-[#090909] text-xs font-bold shadow-sm hover:opacity-95 transition-opacity"
          >
            {hasStudy ? "Ver resultados comerciais" : "Configurar meu negócio"}
            <ArrowRight className="w-3.5 h-3.5" />
          </Link>
          <Link
            href="/dashboard/persona"
            className="inline-flex items-center gap-1.5 px-4 py-2.5 rounded-xl border border-[var(--mz-border)] text-xs font-semibold text-[var(--mz-text)] hover:border-[#8A6832]/50 transition-colors"
          >
            Ver evidências do mercado
            <ExternalLink className="w-3.5 h-3.5 text-[#8A6832]" />
          </Link>
        </div>
      </section>
    </div>
  );
}
