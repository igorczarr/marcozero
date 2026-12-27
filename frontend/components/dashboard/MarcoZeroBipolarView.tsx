"use client";

import React, { useState } from "react";
import Link from "next/link";
import { ArrowRight, Briefcase } from "lucide-react";
import { Skeleton } from "./marco-zero/ui";
import { API_URL } from "./marco-zero/api";
import { useBilling } from "./BillingGate";
import { useActiveClient } from "@/contexts/ActiveClientContext";
import { getDailyQuote } from "@/lib/dailyQuotes";
import { MarketRadar } from "./marco-zero/MarketRadar";
import { ClientInstagramStrip } from "./marco-zero/ClientInstagramStrip";
import { InstagramDeepPanel } from "./marco-zero/InstagramDeepPanel";
import { GoalsDualHorizonCard } from "./marco-zero/GoalsDualHorizonCard";
import { NextBusinessStepsCard, UnifiedActionStep } from "./marco-zero/NextBusinessStepsCard";
import { SovereignCommandHero } from "./marco-zero/cockpit/SovereignCommandHero";
import { ActiveDecisionsAndOlavoCard } from "./marco-zero/cockpit/ActiveDecisionsAndOlavoCard";
import { useCockpitDashboard } from "./marco-zero/cockpit/useCockpitDashboard";

export type { UnifiedActionStep };

export function MarcoZeroBipolarView() {
  const { billing } = useBilling();
  const { selectClient: selectGlobalClient, refreshClients: refreshGlobalClients } = useActiveClient();
  const hasConsultingAccess = Boolean(
    billing?.is_consulting ||
      billing?.is_staff ||
      ["studio", "consultoria_anual", "consultoria", "partner", "staff"].includes(
        String(billing?.tier || "").toLowerCase()
      )
  );

  const {
    loading,
    activeTenantId,
    portfolioProfiles,
    deepProfile,
    status,
    cockpit,
    brandHealth,
    decisions,
    opportunities,
    references,
    tasks,
    getHeaders,
    fetchDashboardData,
    loadTenantCockpitSlices,
    handleSelectTenant,
    handleSaveOpportunityToSwipe,
  } = useCockpitDashboard(selectGlobalClient);

  const [quickDecisionOpen, setQuickDecisionOpen] = useState(false);

  if (loading) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-56" />
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-7">
          <Skeleton className="h-96 lg:col-span-8" />
          <Skeleton className="h-96 lg:col-span-4" />
        </div>
      </div>
    );
  }

  const unifiedSteps: UnifiedActionStep[] = [
    {
      id: "study-form",
      title: "01 · Questionário do Negócio e Público",
      description: "Informações sobre seu público, serviço e posicionamento para gerar seus estudos completos.",
      ctaLabel: status?.has_briefing ? "Revisar Dados" : "Preencher Questionário",
      href: "/dashboard/meu-negocio?modal=estudo",
      done: Boolean(status?.has_briefing),
    },
    {
      id: "linkpage-briefing",
      title: "02 · Dados e Fotos da Página de Links",
      description: "Envio de logotipo, fotos e links principais para colocar a página do seu perfil no ar.",
      ctaLabel: status?.has_landing_page ? "Atualizar Página" : "Enviar Dados e Fotos",
      href: "/dashboard/meu-negocio?modal=linkpage",
      done: Boolean(status?.has_landing_page),
    },
    {
      id: "content-execution",
      title: "03 · Criação da Semana no Estúdio",
      description: "Crie roteiros e legendas da semana combinando estruturas testadas com a sua própria voz.",
      ctaLabel: "Abrir Estúdio",
      href: "/dashboard/conteudo",
      done: (status?.metrics?.completed_tasks || 0) > 0,
    },
  ];

  const pendingTasks = tasks.filter(
    (t) => !["done", "completed", "concluido", "published"].includes(String(t.status || "").toLowerCase())
  );
  const pillars = status?.strategy_summary?.pillars || [
    "Autoridade Técnica",
    "Visão de Mercado",
    "Bastidores & Provas",
  ];
  const hour = new Date().getHours();
  const greeting = hour < 12 ? "Bom dia" : hour < 18 ? "Boa tarde" : "Boa noite";
  const dailyWisdom = getDailyQuote();
  const authHeaders = getHeaders();
  const activeBrandName = deepProfile?.client_name || status?.project_name || "Sua Marca";
  const activeBrandNiche = deepProfile?.niche || status?.niche || "Negócios & Autoridade";

  return (
    <div className="space-y-7">
      <div className="pb-1 flex flex-col lg:flex-row lg:items-end justify-between gap-4">
        <div className="space-y-2">
          <h1 className="font-abhaya text-3xl sm:text-5xl font-bold text-[var(--mz-text)] tracking-tight leading-none">
            {greeting}, {status?.client_name || "Estrategista"}.
          </h1>
          <div className="max-w-3xl flex items-baseline gap-2 flex-wrap pt-0.5">
            <span className="text-[10px] font-bold uppercase tracking-[0.2em] text-[var(--mz-gold-text)] shrink-0">
              Dia {dailyWisdom.dayOfYear} de 365
            </span>
            <p className="text-xs sm:text-sm text-[var(--mz-text)] font-serif italic">
              "{dailyWisdom.quote}"
            </p>
            <span className="text-[11px] font-semibold text-[var(--mz-muted)]">
              — {dailyWisdom.author}{dailyWisdom.role ? ` (${dailyWisdom.role})` : ""}
            </span>
          </div>
        </div>

        {hasConsultingAccess && (
          <Link
            href="/dashboard/consultoria"
            className="shrink-0 self-start lg:self-end inline-flex items-center gap-2.5 px-5 py-3 rounded-2xl bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] border border-[var(--mz-gold)]/45 shadow-[0_14px_34px_-14px_rgba(38,24,16,0.45)] hover:brightness-110 transition-all group"
          >
            <span className="w-7 h-7 rounded-xl bg-[var(--mz-gold)]/20 border border-[var(--mz-gold)]/40 flex items-center justify-center text-[var(--mz-gold)]">
              <Briefcase className="w-3.5 h-3.5" />
            </span>
            <div className="text-left">
              <span className="block font-mono text-[9px] font-bold uppercase tracking-[0.18em] text-[var(--mz-gold)] leading-none">
                Consultoria Ativa
              </span>
              <span className="block text-xs font-bold leading-tight mt-0.5">Ver Estudos e Reunião</span>
            </div>
            <ArrowRight className="w-4 h-4 text-[var(--mz-gold)] group-hover:translate-x-0.5 transition-transform ml-1" />
          </Link>
        )}
      </div>

      {/* HERO SOBERANO ACIMA DA DOBRA (5 SEGUNDOS) */}
      <SovereignCommandHero
        brandName={activeBrandName}
        niche={activeBrandNiche}
        positioning={status?.strategy_summary?.positioning}
        promise={status?.strategy_summary?.promise}
        cockpit={cockpit}
        brandHealth={brandHealth}
        decisions={decisions}
        hasBriefing={Boolean(status?.has_briefing)}
        hasStrategy={Boolean(status?.has_strategy)}
        pendingTasksCount={pendingTasks.length}
        onQuickCreateDecision={() => setQuickDecisionOpen(true)}
      />

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 xl:gap-7 items-start">
        <div className="lg:col-span-8 space-y-6">
          <ClientInstagramStrip
            profiles={portfolioProfiles}
            activeTenantId={activeTenantId}
            apiUrl={API_URL}
            headers={authHeaders}
            onSelectTenant={handleSelectTenant}
            onClientCreated={async (newTid) => {
              await refreshGlobalClients(newTid);
              await fetchDashboardData(newTid);
            }}
          />

          <InstagramDeepPanel
            profile={deepProfile}
            apiUrl={API_URL}
            headers={authHeaders}
            onSynced={async () => {
              await fetchDashboardData(activeTenantId);
            }}
          />

          <GoalsDualHorizonCard
            profile={deepProfile}
            apiUrl={API_URL}
            headers={authHeaders}
            onGoalLogged={async () => {
              if (activeTenantId) {
                await fetchDashboardData(activeTenantId);
              }
            }}
          />

          <ActiveDecisionsAndOlavoCard
            tenantId={activeTenantId}
            decisions={decisions}
            pillars={pillars}
            pendingTasks={pendingTasks}
            hasStrategy={Boolean(status?.has_strategy)}
            quickFormOpen={quickDecisionOpen}
            onToggleQuickForm={setQuickDecisionOpen}
            onDecisionCreated={async () => {
              if (activeTenantId) {
                await loadTenantCockpitSlices(activeTenantId);
              }
            }}
          />

          {/* PRÓXIMOS PASSOS DO NEGÓCIO EXPLICITAMENTE ABAIXO DE INSTAGRAM/METAS */}
          <NextBusinessStepsCard steps={unifiedSteps} />
        </div>

        <div className="lg:col-span-4 space-y-6 lg:sticky lg:top-24">
          <MarketRadar
            opportunities={opportunities}
            references={references}
            onSaveSwipe={handleSaveOpportunityToSwipe}
          />
        </div>
      </div>
    </div>
  );
}
