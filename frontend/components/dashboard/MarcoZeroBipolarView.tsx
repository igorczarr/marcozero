"use client";

import React, { useEffect, useState, useCallback, useRef } from "react";
import Link from "next/link";
import { ArrowRight, Calendar, PenTool, Compass, KanbanSquare, Briefcase } from "lucide-react";
import { Panel, SectionHead, Skeleton } from "./marco-zero/ui";
import { useBilling } from "./BillingGate";
import { useActiveClient } from "@/contexts/ActiveClientContext";
import { getDailyQuote } from "@/lib/dailyQuotes";
import { MarketRadar, OpportunityItem, SwipeReferenceItem } from "./marco-zero/MarketRadar";
import { ClientInstagramStrip, PortfolioInstagramProfile } from "./marco-zero/ClientInstagramStrip";
import { InstagramDeepPanel, DeepInstagramProfile } from "./marco-zero/InstagramDeepPanel";
import { GoalsDualHorizonCard } from "./marco-zero/GoalsDualHorizonCard";
import { NextBusinessStepsCard, UnifiedActionStep } from "./marco-zero/NextBusinessStepsCard";

export type { UnifiedActionStep };

interface PortalStatus {
  client_name?: string;
  project_name?: string;
  niche?: string;
  has_briefing?: boolean;
  has_strategy?: boolean;
  has_landing_page?: boolean;
  study_status?: string;
  strategy_summary?: { positioning?: string; promise?: string; pillars?: string[] };
  metrics?: { completed_tasks?: number; pending_tasks?: number };
}

interface TaskItem {
  id: number | string;
  title: string;
  status?: string;
  due_date?: string;
  pillar?: string;
}

const ACTIVE_TENANT_KEY = "marco_zero_active_tenant_id";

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

  const [loading, setLoading] = useState(true);
  const [activeTenantId, setActiveTenantId] = useState<number | null>(null);
  const activeTenantIdRef = useRef<number | null>(null);
  const [portfolioProfiles, setPortfolioProfiles] = useState<PortfolioInstagramProfile[]>([]);
  const [deepProfile, setDeepProfile] = useState<DeepInstagramProfile | null>(null);
  const [status, setStatus] = useState<PortalStatus | null>(null);
  const [opportunities, setOpportunities] = useState<OpportunityItem[]>([]);
  const [references, setReferences] = useState<SwipeReferenceItem[]>([]);
  const [tasks, setTasks] = useState<TaskItem[]>([]);

  const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

  const getHeaders = useCallback((): Record<string, string> => {
    if (typeof window === "undefined") return {};
    const token = localStorage.getItem("orion_token") || sessionStorage.getItem("orion_token");
    return token ? { Authorization: `Bearer ${token}` } : {};
  }, []);

  const loadSwipeReferences = useCallback((): SwipeReferenceItem[] => {
    if (typeof window === "undefined") return [];
    try {
      const raw = localStorage.getItem("marco_zero_swipe_v2");
      const parsed = raw ? JSON.parse(raw) : [];
      if (!Array.isArray(parsed)) return [];
      return parsed.map((item: any, idx: number) => ({
        id: String(item.id || `swipe-${idx}`),
        title: item.title || "Referência Estratégica",
        category: item.category || "Swipe File",
        hook: item.hook || "",
        whyItWorked: item.whyItWorked || "",
        format: item.format || "Conteúdo",
        sourceUrl: item.sourceUrl || "",
      }));
    } catch {
      return [];
    }
  }, []);

  const loadDeepProfile = useCallback(
    async (tenantId: number | null) => {
      const headers = getHeaders();
      const qs = tenantId ? `?tenant_id=${tenantId}` : "";
      const res = await fetch(`${API_URL}/api/instagram/deep-profile${qs}`, { headers });
      if (res.ok) {
        const data: DeepInstagramProfile = await res.json();
        setDeepProfile(data);
        setActiveTenantId(data.tenant_id);
        if (typeof window !== "undefined") {
          localStorage.setItem(ACTIVE_TENANT_KEY, String(data.tenant_id));
        }
      }
    },
    [API_URL, getHeaders]
  );

  const fetchDashboardData = useCallback(
    async (preferredTenantId?: number | null) => {
      setLoading(true);
      const headers = getHeaders();
      const savedTid =
        preferredTenantId ??
        (typeof window !== "undefined"
          ? Number(localStorage.getItem(ACTIVE_TENANT_KEY) || "") || null
          : null);

      try {
        const [profilesRes, deepRes, statusRes, radarRes, tasksRes, swipeApiRes] =
          await Promise.allSettled([
            fetch(`${API_URL}/api/instagram/portfolio-profiles`, { headers }),
            fetch(`${API_URL}/api/instagram/deep-profile${savedTid ? `?tenant_id=${savedTid}` : ""}`, {
              headers,
            }),
            fetch(`${API_URL}/api/client-portal/status`, { headers }),
            fetch(`${API_URL}/api/radar/opportunities`, { headers }),
            fetch(`${API_URL}/api/projects/tasks`, { headers }),
            fetch(`${API_URL}/api/library/items?limit=10`, { headers }),
          ]);

        if (profilesRes.status === "fulfilled" && profilesRes.value.ok) {
          const pData = await profilesRes.value.json();
          setPortfolioProfiles(Array.isArray(pData.profiles) ? pData.profiles : []);
        }

        if (deepRes.status === "fulfilled" && deepRes.value.ok) {
          const dData: DeepInstagramProfile = await deepRes.value.json();
          setDeepProfile(dData);
          setActiveTenantId(dData.tenant_id);
          if (typeof window !== "undefined") {
            localStorage.setItem(ACTIVE_TENANT_KEY, String(dData.tenant_id));
          }
        } else if (savedTid) {
          // Caso o tenant salvo não seja mais acessível, busca o padrão
          await loadDeepProfile(null);
        }

        if (statusRes.status === "fulfilled" && statusRes.value.ok) {
          const data = await statusRes.value.json();
          setStatus({
            client_name: data.client_name || data.name || "Estrategista",
            project_name: data.project_name || "Sua Marca",
            niche: data.niche || "Negócios & Autoridade",
            has_briefing: Boolean(data.has_briefing || data.briefing_completed),
            has_strategy: Boolean(
              data.has_strategy || data.study_status === "ready" || data.study_status === "completed"
            ),
            has_landing_page: Boolean(data.has_landing_page),
            strategy_summary: data.strategy_summary,
            metrics: data.metrics || {},
          });
        }

        if (radarRes.status === "fulfilled" && radarRes.value.ok) {
          const radarData = await radarRes.value.json();
          const rawList = Array.isArray(radarData)
            ? radarData
            : radarData?.opportunities || radarData?.trends || radarData?.items || [];
          setOpportunities(
            rawList.map((item: any, idx: number) => ({
              id: item.id || `opp-${idx}`,
              title: item.title || item.headline || "Oportunidade de Mercado",
              summary: item.summary || "",
              angle: item.angle || item.recommended_action?.editorial_angle || item.description || "",
              suggestedFormat: item.suggestedFormat || item.recommended_action?.format || item.format || "Carrossel",
              urgency: item.urgency || "ALTA",
              whyItMatters: item.whyItMatters || item.why_matters || "",
              url: item.url || item.evidence_sources?.[0]?.url || "",
              newsType: item.recommended_action?.news_type || item.opportunity_type || "materia_jornal",
              newsSource: item.recommended_action?.news_source || item.evidence_sources?.[0]?.source || item.source || "Imprensa",
              seoData: item.recommended_action?.seo_data,
              audienceDemand: item.recommended_action?.audience_demand,
              editorialAngle: item.recommended_action?.editorial_angle || item.angle,
              contentHook: item.recommended_action?.content_hook,
              viralScore: Math.round(item.relevance_score || item.viralScore || 92),
            }))
          );
        }

        if (tasksRes.status === "fulfilled" && tasksRes.value.ok) {
          const tData = await tasksRes.value.json();
          setTasks(Array.isArray(tData) ? tData : tData?.tasks || []);
        }

        const localRefs = loadSwipeReferences();
        if (localRefs.length > 0) {
          setReferences(localRefs);
        } else if (swipeApiRes.status === "fulfilled" && swipeApiRes.value.ok) {
          const swData = await swipeApiRes.value.json();
          const list = Array.isArray(swData) ? swData : swData?.items || [];
          setReferences(
            list.map((item: any, idx: number) => ({
              id: String(item.id || `swipe-api-${idx}`),
              title: item.title || item.title_or_hook || "Referência de Acervo",
              category: item.category || "Swipe File",
              hook: item.title_or_hook || item.hook || "",
              whyItWorked: item.whyItWorked || item.content || "",
              format: item.format || "Conteúdo",
              sourceUrl: item.sourceUrl || "",
            }))
          );
        }
      } finally {
        setLoading(false);
      }
    },
    [API_URL, getHeaders, loadDeepProfile, loadSwipeReferences]
  );

  useEffect(() => {
    activeTenantIdRef.current = activeTenantId;
  }, [activeTenantId]);

  useEffect(() => {
    fetchDashboardData();
    const onUpdated = () => fetchDashboardData(activeTenantIdRef.current);
    const onGlobalClientChanged = (ev: Event) => {
      const tid = (ev as CustomEvent<{ tenantId?: number }>).detail?.tenantId;
      if (tid && tid !== activeTenantIdRef.current) {
        setActiveTenantId(tid);
        loadDeepProfile(tid);
      }
    };
    window.addEventListener("marco_zero_profile_updated", onUpdated);
    window.addEventListener("marco_zero_active_client_changed", onGlobalClientChanged);
    return () => {
      window.removeEventListener("marco_zero_profile_updated", onUpdated);
      window.removeEventListener("marco_zero_active_client_changed", onGlobalClientChanged);
    };
  }, [fetchDashboardData, loadDeepProfile]);

  const handleSelectTenant = async (tenantId: number) => {
    setActiveTenantId(tenantId);
    selectGlobalClient(tenantId);
    await loadDeepProfile(tenantId);
  };

  const handleSaveOpportunityToSwipe = (item: OpportunityItem) => {
    if (typeof window === "undefined") return;
    try {
      const raw = localStorage.getItem("marco_zero_swipe_v2");
      const current = raw ? JSON.parse(raw) : [];
      const updated = [
        {
          id: `opp-${item.id}-${Date.now()}`,
          title: item.title,
          category: "Ganchos",
          format: item.suggestedFormat || "Reels / Carrossel",
          hook: item.title,
          whyItWorked: item.whyItMatters || item.angle || "Pauta salva do Radar de Mercado.",
          sourceUrl: item.url || "",
          savedAt: "Agora",
          favorite: true,
        },
        ...current,
      ];
      localStorage.setItem("marco_zero_swipe_v2", JSON.stringify(updated));
      setReferences(loadSwipeReferences());
    } catch {
      // ignore
    }
  };

  if (loading) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-44" />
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

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 xl:gap-7 items-start">
        {/* COLUNA PRINCIPAL: Instagram + Metas + Próximos Passos Abaixo + Pautas */}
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
              await loadDeepProfile(activeTenantId);
            }}
          />

          {/* PRÓXIMOS PASSOS DO NEGÓCIO EXPLICITAMENTE ABAIXO DO BLOCO INSTAGRAM/METAS */}
          <NextBusinessStepsCard steps={unifiedSteps} />

          <Panel variant="default">
            <SectionHead
              eyebrow="Planejamento Semanal"
              title="Linha Editorial e Fila de Pautas"
              subtitle="Temas principais do seu negócio e próximos conteúdos para produzir."
              right={
                <div className="flex items-center gap-2">
                  <Link
                    href="/dashboard/meu-negocio"
                    className="mz-btn-secondary inline-flex items-center gap-1.5 px-3.5 py-1.5 text-xs font-semibold"
                  >
                    <Compass className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" /> Meu Negócio
                  </Link>
                  <Link
                    href="/dashboard/conteudo"
                    className="mz-btn-primary inline-flex items-center gap-1.5 px-3.5 py-1.5 text-xs font-bold"
                  >
                    <PenTool className="w-3.5 h-3.5 text-[var(--mz-action-accent)]" /> Criar Conteúdo
                  </Link>
                </div>
              }
            />

            <div className="space-y-6 pt-2">
              <div className="pb-5 border-b border-[var(--mz-rule-subtle)] flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                <div>
                  <span className="text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-muted)] block mb-2">
                    Temas Principais da Marca
                  </span>
                  <div className="flex flex-wrap gap-2">
                    {pillars.map((pillar, i) => (
                      <Link
                        key={i}
                        href={`/dashboard/conteudo?pauta=${encodeURIComponent(`Conteúdo sobre ${pillar}`)}`}
                        className="mz-btn-secondary px-3 py-1.5 text-xs font-semibold inline-flex items-center gap-1.5"
                      >
                        <span className="w-1.5 h-1.5 rounded-full bg-[var(--mz-gold)]" />
                        {pillar}
                      </Link>
                    ))}
                  </div>
                </div>
                <Link
                  href="/dashboard/persona"
                  className="inline-flex items-center gap-1.5 text-xs font-bold text-[var(--mz-gold-text)] hover:text-[var(--mz-text)] shrink-0"
                >
                  <span>{status?.has_strategy ? "Ver Estudo Completo" : "Configurar Estudo"}</span>
                  <ArrowRight className="w-3.5 h-3.5" />
                </Link>
              </div>

              <div>
                <div className="flex items-center justify-between gap-2 mb-3">
                  <span className="text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-muted)]">
                    Fila de Pautas ({pendingTasks.length})
                  </span>
                  <Link
                    href="/dashboard/projetos"
                    className="inline-flex items-center gap-1 text-xs font-semibold text-[var(--mz-gold-text)] hover:text-[var(--mz-text)]"
                  >
                    <KanbanSquare className="w-3.5 h-3.5" /> Ver Calendário
                  </Link>
                </div>

                {pendingTasks.length === 0 ? (
                  <div className="py-7 px-5 rounded-2xl bg-[var(--mz-subtle)] text-center">
                    <p className="font-abhaya text-xl font-bold text-[var(--mz-text)]">
                      Nenhuma pauta pendente na fila
                    </p>
                    <p className="text-xs text-[var(--mz-muted)] mt-1">
                      Escolha uma oportunidade ao lado ou comece um roteiro no Estúdio.
                    </p>
                  </div>
                ) : (
                  <div className="divide-y divide-[var(--mz-rule-subtle)] -mx-2">
                    {pendingTasks.slice(0, 4).map((task, idx) => (
                      <Link
                        key={task.id}
                        href={`/dashboard/conteudo?pauta=${encodeURIComponent(task.title)}`}
                        className="py-3 px-3 flex items-center justify-between gap-4 mz-row-hover group"
                      >
                        <div className="flex items-center gap-3 min-w-0">
                          <span className="w-6 h-6 rounded-full bg-[var(--mz-subtle)] text-[var(--mz-gold-text)] font-abhaya font-bold text-sm flex items-center justify-center shrink-0">
                            {idx + 1}
                          </span>
                          <div className="min-w-0">
                            <p className="text-sm font-semibold text-[var(--mz-text)] group-hover:text-[var(--mz-gold-text)] truncate">
                              {task.title}
                            </p>
                            <div className="flex items-center gap-2 mt-0.5">
                              <span className="text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)]">
                                {task.pillar || "Conteúdo"}
                              </span>
                              {task.due_date && (
                                <span className="text-[11px] text-[var(--mz-muted)] flex items-center gap-1">
                                  <Calendar className="w-3 h-3 text-[var(--mz-gold-text)]" />
                                  {task.due_date}
                                </span>
                              )}
                            </div>
                          </div>
                        </div>
                        <span className="shrink-0 inline-flex items-center gap-1 text-xs font-bold text-[var(--mz-gold-text)]">
                          Criar <ArrowRight className="w-3.5 h-3.5" />
                        </span>
                      </Link>
                    ))}
                  </div>
                )}
              </div>
            </div>
          </Panel>
        </div>

        {/* COLUNA LATERAL: Radar de Mercado */}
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
