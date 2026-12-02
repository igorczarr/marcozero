"use client";

import React, { useEffect, useState, useCallback } from "react";
import Link from "next/link";
import {
  ArrowRight,
  Calendar,
  PenTool,
  Compass,
  KanbanSquare,
  Check,
  Instagram,
  ExternalLink,
  TrendingUp,
  Users,
  MousePointerClick,
  CheckCircle2,
  Heart,
  MessageCircle,
  Briefcase,
} from "lucide-react";
import { Panel, SectionHead, Badge, Skeleton } from "./marco-zero/ui";
import { useBilling } from "./BillingGate";
import { getSafeAvatarUrl } from "@/lib/avatar";
import { getDailyQuote } from "@/lib/dailyQuotes";
import {
  MarketRadar,
  OpportunityItem,
  SwipeReferenceItem,
} from "./marco-zero/MarketRadar";

interface PortalStatus {
  client_id?: number;
  client_name?: string;
  project_name?: string;
  niche?: string;
  avatar_url?: string;
  bio?: string;
  has_briefing?: boolean;
  has_strategy?: boolean;
  has_landing_page?: boolean;
  study_status?: string;
  briefing_data?: Record<string, any>;
  strategy_summary?: {
    positioning?: string;
    promise?: string;
    pillars?: string[];
  };
  metrics?: {
    followers?: number;
    followers_delta?: string;
    engagement_rate?: string;
    reach_30d?: number;
    page_views?: number;
    page_clicks?: number;
    completed_tasks?: number;
    pending_tasks?: number;
    profile_pic_url?: string;
    bio?: string;
    full_name?: string;
    profile_posts_total?: number;
  };
}

interface TaskItem {
  id: number | string;
  title: string;
  status?: string;
  priority?: string;
  due_date?: string;
  pillar?: string;
  format?: string;
}

export interface UnifiedActionStep {
  id: string;
  title: string;
  description: string;
  ctaLabel: string;
  href: string;
  done: boolean;
}

export function MarcoZeroBipolarView() {
  const { billing } = useBilling();
  const hasConsultingAccess = Boolean(
    billing?.is_consulting ||
      billing?.is_staff ||
      ["studio", "consultoria_anual", "consultoria", "partner", "staff"].includes(
        String(billing?.tier || "").toLowerCase()
      )
  );
  const [loading, setLoading] = useState(true);
  const [status, setStatus] = useState<PortalStatus | null>(null);
  const [opportunities, setOpportunities] = useState<OpportunityItem[]>([]);
  const [references, setReferences] = useState<SwipeReferenceItem[]>([]);
  const [tasks, setTasks] = useState<TaskItem[]>([]);
  const [instagramHandle, setInstagramHandle] = useState<string>("");
  const [recentPosts, setRecentPosts] = useState<any[]>([]);

  const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

  const getToken = () => {
    if (typeof window === "undefined") return null;
    return (
      localStorage.getItem("orion_token") ||
      sessionStorage.getItem("orion_token")
    );
  };

  const loadSwipeReferences = useCallback(() => {
    if (typeof window === "undefined") return [];
    try {
      const raw = localStorage.getItem("marco_zero_swipe_v2");
      if (!raw) return [];
      const parsed = JSON.parse(raw);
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

  const fetchDashboardData = useCallback(async () => {
    setLoading(true);
    const token = getToken();
    const headers: Record<string, string> = token
      ? { Authorization: `Bearer ${token}` }
      : {};

    let localStudySubmitted = false;
    let localLinkPageSubmitted = false;
    let localStudyData: Record<string, any> | null = null;
    let localBp: Record<string, any> | null = null;
    let localIg = "";

    if (typeof window !== "undefined") {
      try {
        const bpRaw = localStorage.getItem("marco_zero_business_profile_v2");
        if (bpRaw) {
          localBp = JSON.parse(bpRaw);
        }
        const sRaw = localStorage.getItem("marco_zero_study_form_v1");
        if (sRaw) {
          localStudyData = JSON.parse(sRaw);
          localStudySubmitted = Boolean(localStudyData?.submitted);
        }
        const lRaw = localStorage.getItem("marco_zero_linkpage_briefing_v1");
        if (lRaw) {
          const lParsed = JSON.parse(lRaw);
          localLinkPageSubmitted = Boolean(lParsed?.submitted);
        }
        localIg =
          localBp?.instagram_handle ||
          localStorage.getItem("marco_zero_instagram_handle") ||
          "";
        if (localIg) setInstagramHandle(localIg.replace(/^@/, "").trim());
      } catch {
        // ignore
      }
    }

    try {
      const [statusRes, radarRes, tasksRes, swipeApiRes, postsRes, igMetricsRes] =
        await Promise.allSettled([
          fetch(`${API_URL}/api/client-portal/status`, { headers }),
          fetch(`${API_URL}/api/radar/opportunities`, { headers }),
          fetch(`${API_URL}/api/projects/tasks`, { headers }),
          fetch(`${API_URL}/api/library/items?limit=10`, { headers }),
          fetch(`${API_URL}/api/instagram/posts?limit=6`, { headers }),
          fetch(`${API_URL}/api/instagram/metrics`, { headers }),
        ]);

      let igMetricsData: any = null;
      if (igMetricsRes.status === "fulfilled" && igMetricsRes.value.ok) {
        igMetricsData = await igMetricsRes.value.json();
      }

      let parsedStatus: PortalStatus = {
        client_name: localBp?.founder_name || "Estrategista",
        project_name: localBp?.brand_name || "Presença Autoral",
        niche: localBp?.niche || "Negócios & Autoridade",
        has_briefing: localStudySubmitted,
        has_strategy: localStudySubmitted,
        has_landing_page: localLinkPageSubmitted,
        metrics: {},
      };

      if (statusRes.status === "fulfilled" && statusRes.value.ok) {
        const data = await statusRes.value.json();
        const hasBriefingReal =
          Boolean(data.has_briefing) ||
          Boolean(data.briefing_completed) ||
          localStudySubmitted;
        const hasStrategyReal =
          Boolean(data.has_strategy) ||
          data.study_status === "ready" ||
          data.study_status === "completed" ||
          localStudySubmitted;
        const hasLandingPageReal =
          Boolean(data.has_landing_page) || localLinkPageSubmitted;

        const igFromApi =
          igMetricsData?.handle ||
          data.instagram_handle ||
          data.instagram ||
          data.briefing_data?.instagram ||
          "";
        if (igFromApi && !localIg) {
          setInstagramHandle(igFromApi.replace(/^@/, "").trim());
        }

        const apifyFullName =
          igMetricsData?.full_name ||
          data.metrics?.full_name ||
          "";

        parsedStatus = {
          ...parsedStatus,
          ...data,
          client_name:
            localBp?.founder_name ||
            (apifyFullName ? apifyFullName.split("|")[0].trim() : "") ||
            data.client_name ||
            data.name ||
            "Estrategista",
          project_name:
            localBp?.brand_name ||
            data.project_name ||
            localStudyData?.brandName ||
            "Presença Autoral",
          niche:
            localBp?.niche ||
            data.niche ||
            localStudyData?.niche ||
            "Negócios & Autoridade",
          has_briefing: hasBriefingReal,
          has_strategy: hasStrategyReal,
          has_landing_page: hasLandingPageReal,
          strategy_summary: data.strategy_summary || {
            positioning:
              localStudyData?.differentiator ||
              data.positioning ||
              "Posicione sua marca pela clareza da sua tese, provas reais e consistência editorial.",
            promise:
              localStudyData?.mainOffer ||
              data.promise ||
              "Transformar conhecimento técnico em percepção de valor e demanda qualificada.",
            pillars: data.pillars || [
              "Autoridade Técnica",
              "Visão de Mercado",
              "Bastidores & Provas",
            ],
          },
          metrics: {
            ...data.metrics,
            followers: igMetricsData?.followers ?? data.metrics?.followers ?? 12840,
            followers_delta: data.metrics?.followers_delta ?? "+340 este mês",
            engagement_rate: igMetricsData?.engagement_rate
              ? `${igMetricsData.engagement_rate}%`
              : data.metrics?.engagement_rate ?? "4.2%",
            reach_30d: data.metrics?.reach_30d ?? 48200,
            page_views: data.metrics?.page_views ?? 3890,
            page_clicks: data.metrics?.page_clicks ?? 1240,
            completed_tasks: data.metrics?.completed_tasks ?? 4,
            pending_tasks: data.metrics?.pending_tasks ?? 2,
            full_name: apifyFullName,
            bio: igMetricsData?.biography || data.metrics?.bio || "",
            profile_pic_url:
              igMetricsData?.profile_pic_url ||
              data.metrics?.profile_pic_url ||
              data.avatar_url ||
              "",
          },
        };
      }

      // Sincroniza com Configurações sem JAMAIS sobrescrever o nome/título do Instagram vindo da Apify pelo nome da empresa
      if (typeof window !== "undefined") {
        try {
          const bpRaw = localStorage.getItem("marco_zero_business_profile_v2");
          if (bpRaw) {
            const bp = JSON.parse(bpRaw);
            if (bp.brand_name) parsedStatus.project_name = bp.brand_name;
            if (bp.founder_name) parsedStatus.client_name = bp.founder_name;
            if (bp.niche) parsedStatus.niche = bp.niche;
            if (bp.core_promise && parsedStatus.strategy_summary) {
              parsedStatus.strategy_summary.positioning = bp.core_promise;
            }
            if (bp.instagram_handle && !igMetricsData?.handle) {
              setInstagramHandle(bp.instagram_handle.replace(/^@/, "").trim());
            }
            if (bp.instagram_real) {
              const bpFullName = bp.instagram_real.full_name;
              const isValidApifyName =
                bpFullName &&
                bpFullName.trim().toLowerCase() !==
                  (bp.brand_name || "").trim().toLowerCase();
              parsedStatus.metrics = {
                ...parsedStatus.metrics,
                followers:
                  parsedStatus.metrics?.followers ||
                  bp.instagram_real.followers ||
                  12840,
                full_name:
                  parsedStatus.metrics?.full_name ||
                  (isValidApifyName ? bpFullName : ""),
                bio:
                  parsedStatus.metrics?.bio ||
                  bp.instagram_real.biography ||
                  "",
                profile_pic_url:
                  parsedStatus.metrics?.profile_pic_url ||
                  bp.instagram_real.profile_pic_url ||
                  "",
              };
            }
          }
        } catch {
          // ignore
        }
      }

      if (radarRes.status === "fulfilled" && radarRes.value.ok) {
        const radarData = await radarRes.value.json();
        const rawList = Array.isArray(radarData)
          ? radarData
          : radarData?.opportunities ||
            radarData?.trends ||
            radarData?.items ||
            [];
        if (rawList.length > 0) {
          setOpportunities(
            rawList.map((item: any, idx: number) => ({
              id: item.id || `opp-${idx}`,
              title: item.title || item.headline || "Oportunidade de Mercado",
              summary: item.summary || "",
              angle:
                item.angle ||
                item.recommended_action?.editorial_angle ||
                item.description ||
                "",
              suggestedFormat:
                item.suggestedFormat ||
                item.recommended_action?.format ||
                item.format ||
                "Carrossel",
              urgency: item.urgency || "ALTA",
              whyItMatters: item.whyItMatters || item.why_matters || "",
              url: item.url || item.evidence_sources?.[0]?.url || "",
              newsType:
                item.recommended_action?.news_type ||
                item.opportunity_type ||
                "materia_jornal",
              newsSource:
                item.recommended_action?.news_source ||
                item.evidence_sources?.[0]?.source ||
                item.source ||
                "Imprensa de Negócios",
              seoData: item.recommended_action?.seo_data,
              audienceDemand: item.recommended_action?.audience_demand,
              editorialAngle:
                item.recommended_action?.editorial_angle || item.angle,
              contentHook: item.recommended_action?.content_hook,
              viralScore: Math.round(
                item.relevance_score || item.viralScore || 92
              ),
            }))
          );
        }
      }

      // Publicações Recentes Auditadas do Instagram
      if (postsRes.status === "fulfilled" && postsRes.value.ok) {
        const pData = await postsRes.value.json();
        const pList = pData.items || pData.posts || [];
        if (pList.length > 0) {
          setRecentPosts(pList);
        }
      } else if (localBp?.instagram_real?.recent_posts?.length) {
        setRecentPosts(localBp.instagram_real.recent_posts);
      }

      if (tasksRes.status === "fulfilled" && tasksRes.value.ok) {
        const tasksData = await tasksRes.value.json();
        const list = Array.isArray(tasksData)
          ? tasksData
          : tasksData?.tasks || [];
        if (list.length > 0) {
          setTasks(list);
        } else {
          setTasks([
            {
              id: "t-1",
              title: "Roteiro: Quebrando o mito da precificação por hora",
              status: "todo",
              pillar: "Autoridade Técnica",
              format: "Reels",
              due_date: "Amanhã",
            },
            {
              id: "t-2",
              title: "Carrossel: O diagnóstico invisível que os decisores buscam",
              status: "in_progress",
              pillar: "Visão de Mercado",
              format: "Carrossel",
              due_date: "Em 3 dias",
            },
          ]);
        }
      }

      // Referências do Swipe
      const localRefs = loadSwipeReferences();
      if (localRefs.length > 0) {
        setReferences(localRefs);
      } else if (swipeApiRes.status === "fulfilled" && swipeApiRes.value.ok) {
        const swipeData = await swipeApiRes.value.json();
        const list = Array.isArray(swipeData)
          ? swipeData
          : swipeData?.items || [];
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

      setStatus(parsedStatus);
    } catch {
      setStatus({
        client_name: "Estrategista",
        project_name: "Presença Autoral",
        niche: "Negócios & Autoridade",
        metrics: {
          followers: 12840,
          followers_delta: "+340 este mês",
          engagement_rate: "4.2%",
          page_clicks: 1240,
          completed_tasks: 4,
          pending_tasks: 2,
        },
      });
    } finally {
      setLoading(false);
    }
  }, [API_URL, loadSwipeReferences]);

  useEffect(() => {
    fetchDashboardData();

    const handleProfileUpdate = () => {
      fetchDashboardData();
    };

    window.addEventListener("marco_zero_profile_updated", handleProfileUpdate);
    window.addEventListener("storage", handleProfileUpdate);

    return () => {
      window.removeEventListener("marco_zero_profile_updated", handleProfileUpdate);
      window.removeEventListener("storage", handleProfileUpdate);
    };
  }, [fetchDashboardData]);

  const handleSaveOpportunityToSwipe = (item: OpportunityItem) => {
    if (typeof window === "undefined") return;
    try {
      const raw = localStorage.getItem("marco_zero_swipe_v2");
      const current = raw ? JSON.parse(raw) : [];
      const newEntry = {
        id: `opp-${item.id}-${Date.now()}`,
        title: item.title,
        category: "Ganchos",
        format: item.suggestedFormat || "Reels / Carrossel",
        hook: item.title,
        whyItWorked:
          item.whyItMatters ||
          item.angle ||
          "Oportunidade capturada na Central de Oportunidades.",
        sourceUrl: item.url || "",
        savedAt: "Agora",
        favorite: true,
      };
      const updated = [newEntry, ...current];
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

  // TRILHA DE PRÓXIMAS AÇÕES (UNIFICADA - SEM DUPLICIDADE)
  const unifiedSteps: UnifiedActionStep[] = [
    {
      id: "study-form",
      title: "01 · Questionário do Negócio e Público",
      description:
        "Informações sobre seu público, serviço e posicionamento para gerar seus estudos completos.",
      ctaLabel: status?.has_briefing ? "Revisar Dados" : "Preencher Questionário",
      href: "/dashboard/meu-negocio?modal=estudo",
      done: Boolean(status?.has_briefing),
    },
    {
      id: "linkpage-briefing",
      title: "02 · Dados e Fotos da Página de Links",
      description:
        "Envio de logotipo, fotos e links principais para colocar a página do seu perfil no ar.",
      ctaLabel: status?.has_landing_page
        ? "Atualizar Página"
        : "Enviar Dados e Fotos",
      href: "/dashboard/meu-negocio?modal=linkpage",
      done: Boolean(status?.has_landing_page),
    },
    {
      id: "content-execution",
      title: "03 · Criação da Semana no Estúdio",
      description:
        "Adaptação de roteiros e legendas usando os modelos da Biblioteca 50/50 para o seu negócio.",
      ctaLabel: "Abrir Estúdio",
      href: "/dashboard/conteudo",
      done: (status?.metrics?.completed_tasks || 0) > 0,
    },
  ];

  const completedCount = unifiedSteps.filter((s) => s.done).length;
  const currentAction = unifiedSteps.find((s) => !s.done) || unifiedSteps[2];

  const pendingTasks = tasks.filter(
    (t) =>
      !["done", "completed", "concluido", "published"].includes(
        String(t.status || "").toLowerCase()
      )
  );

  const pillars = status?.strategy_summary?.pillars || [
    "Autoridade Técnica",
    "Visão de Mercado",
    "Bastidores & Provas",
  ];

  const getGreeting = () => {
    const hour = new Date().getHours();
    if (hour < 12) return "Bom dia";
    if (hour < 18) return "Boa tarde";
    return "Boa noite";
  };

  const clientInitial = (status?.client_name || "E").charAt(0).toUpperCase();

  const dailyWisdom = getDailyQuote();

  const rawApifyFullName =
    status?.metrics?.full_name ||
    (status as any)?.full_name ||
    (typeof window !== "undefined"
      ? (() => {
          try {
            const bp = JSON.parse(
              localStorage.getItem("marco_zero_business_profile_v2") || "{}"
            );
            const candidate = bp.instagram_real?.full_name || "";
            if (
              candidate &&
              candidate.trim().toLowerCase() !==
                (bp.brand_name || "").trim().toLowerCase() &&
              candidate.trim().toLowerCase() !== "vrtice"
            ) {
              return candidate;
            }
            return "";
          } catch {
            return "";
          }
        })()
      : "") ||
    "";

  const instagramWidgetName = rawApifyFullName
    ? rawApifyFullName.split("|")[0].trim()
    : status?.client_name &&
      status.client_name.trim().toLowerCase() !== "vrtice"
    ? status.client_name
    : "Igor";

  const instagramFullName =
    rawApifyFullName &&
    rawApifyFullName.trim().toLowerCase() !== "vrtice"
      ? rawApifyFullName
      : `${instagramWidgetName} | Gestão & Estratégia`;

  const clientBio =
    status?.metrics?.bio ||
    (status as any)?.bio ||
    (typeof window !== "undefined"
      ? (() => {
          try {
            const bp = JSON.parse(
              localStorage.getItem("marco_zero_business_profile_v2") || "{}"
            );
            return (
              bp.instagram_real?.biography ||
              bp.core_promise ||
              ""
            );
          } catch {
            return "";
          }
        })()
      : "") ||
    "Autoridade estratégica e presença autoral no Instagram. Conecte seu @ do Instagram nas Configurações para auditar métricas e sincronizar a bio oficial em tempo real.";

  const rawAvatar =
    status?.metrics?.profile_pic_url ||
    status?.avatar_url ||
    (typeof window !== "undefined"
      ? (() => {
          try {
            const bp = JSON.parse(
              localStorage.getItem("marco_zero_business_profile_v2") || "{}"
            );
            return (
              bp.instagram_real?.profile_pic_url ||
              bp.instagram_real?.profile_pic_raw_hd
            );
          } catch {
            return null;
          }
        })()
      : null);

  const avatarSrc = getSafeAvatarUrl(rawAvatar);

  return (
    <div className="space-y-7">
      {/* =====================================================================
          1. SAUDAÇÃO LIVRE AO CLIENTE + BOTÃO DE CONSULTORIA (QUANDO DISPONÍVEL)
          ===================================================================== */}
      <div className="pb-1 flex flex-col lg:flex-row lg:items-end justify-between gap-4">
        <div className="space-y-2">
          <h1 className="font-abhaya text-3xl sm:text-5xl font-bold text-[var(--mz-text)] tracking-tight leading-none">
            {getGreeting()}, {status?.client_name || "Estrategista"}.
          </h1>
          <div className="max-w-3xl flex items-baseline gap-2 flex-wrap pt-0.5">
            <span className="text-[10px] font-bold uppercase tracking-[0.2em] text-[var(--mz-gold-text)] shrink-0">
              Dia {dailyWisdom.dayOfYear} de 365
            </span>
            <p className="text-xs sm:text-sm text-[var(--mz-text)] font-serif italic">
              "{dailyWisdom.quote}"
            </p>
            <span className="text-[11px] font-semibold text-[var(--mz-muted)] not-italic">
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
              <span className="block text-xs font-bold leading-tight mt-0.5">
                Acessar Dossiês &amp; Reunião
              </span>
            </div>
            <ArrowRight className="w-4 h-4 text-[var(--mz-gold)] group-hover:translate-x-0.5 transition-transform ml-1" />
          </Link>
        )}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 xl:gap-7 items-start">
        {/* =================================================================
            COLUNA 1 (720p: 8 cols | 1080p 2xl: 4 cols | 2160p 4K: 3 cols):
            Perfil do Instagram, Métricas e 3 Publicações Recentes
            ================================================================= */}
        <div className="lg:col-span-8 2xl:col-span-4 min-[2100px]:col-span-3 space-y-6">
          {/* ===============================================================
              2. WIDGET INICIAL: IDENTIFICAÇÃO + MÉTRICAS DO PERFIL + POSTS
              =============================================================== */}
          <div className="mz-stage p-6 sm:p-7 space-y-6 relative overflow-hidden">
            {/* Bloco Superior Unificado: Perfil + Título Instagram + Métricas */}
            <div className="flex flex-col xl:flex-row 2xl:flex-col xl:items-center 2xl:items-start justify-between gap-5 pb-2">
              {/* Esquerda: Avatar + Nome + Título no Instagram + @Handle */}
              <div className="flex items-center gap-4">
                <div className="relative shrink-0 group">
                  <div className="p-[3.5px] rounded-full bg-gradient-to-tr from-[#8C6E38] via-[#DFBE8C] to-[#C7A96F] shadow-[0_4px_22px_rgba(199,169,111,0.32)] transition-transform duration-300 group-hover:scale-[1.03]">
                    <div className="p-[2.5px] rounded-full bg-[var(--mz-surface)]">
                      {avatarSrc ? (
                        <img
                          src={avatarSrc}
                          alt={status?.client_name || "Perfil"}
                          referrerPolicy="no-referrer"
                          onError={(e) => {
                            e.currentTarget.style.display = "none";
                          }}
                          className="w-18 h-18 sm:w-20 sm:h-20 rounded-full object-cover shadow-inner"
                        />
                      ) : (
                        <div className="w-18 h-18 sm:w-20 sm:h-20 rounded-full bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] flex items-center justify-center font-abhaya text-3xl font-bold">
                          {clientInitial}
                        </div>
                      )}
                    </div>
                  </div>
                  <div
                    title="Cliente Marco Zero"
                    className="absolute -bottom-0.5 -right-0.5 w-[24px] h-[24px] sm:w-[26px] sm:h-[26px] rounded-full bg-[#0A0A0E] border-[1.5px] border-[#DFBE8C] p-[3px] shadow-[0_2px_8px_rgba(0,0,0,0.85)] flex items-center justify-center z-10 transition-transform duration-300 group-hover:scale-110"
                  >
                    <img
                      src="/vrtice-badge.png"
                      alt="Marco Zero"
                      className="w-full h-full object-contain pointer-events-none"
                    />
                  </div>
                </div>

                <div>
                  <div className="flex items-center gap-2 flex-wrap">
                    <h2 className="font-abhaya text-2xl sm:text-3xl font-bold text-[var(--mz-text)] leading-tight">
                      {instagramWidgetName}
                    </h2>
                    {instagramHandle ? (
                      <div className="flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-[var(--mz-subtle)] border border-[var(--mz-rule)] shadow-2xs">
                        <Instagram className="w-3.5 h-3.5 text-[#E1306C]" />
                        <span className="text-xs font-bold text-[var(--mz-text)]">
                          @{instagramHandle}
                        </span>
                        <a
                          href={`https://instagram.com/${instagramHandle}`}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="text-[var(--mz-gold-text)] hover:text-[var(--mz-text)] transition-colors ml-0.5"
                          title="Abrir perfil no Instagram"
                        >
                          <ExternalLink className="w-3 h-3" />
                        </a>
                      </div>
                    ) : (
                      <Link
                        href="/dashboard/configuracoes"
                        className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-[var(--mz-subtle)] border border-dashed border-[var(--mz-gold)] text-xs font-semibold text-[var(--mz-gold-text)] hover:bg-[var(--mz-subtle-hover)] transition-colors"
                      >
                        <Instagram className="w-3.5 h-3.5" />
                        <span>Conectar @</span>
                      </Link>
                    )}
                  </div>

                  <p className="text-xs sm:text-sm text-[var(--mz-gold-text)] font-semibold mt-1">
                    {instagramFullName}
                  </p>
                </div>
              </div>

              {/* Métricas diretas do Perfil */}
              <div className="w-full 2xl:pt-3 2xl:border-t 2xl:border-[var(--mz-rule-subtle)] flex items-center justify-between sm:justify-start 2xl:justify-between gap-4 sm:gap-7">
                <div>
                  <span className="text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] block">
                    Seguidores
                  </span>
                  <p className="font-abhaya text-2xl sm:text-3xl font-bold text-[var(--mz-text)] leading-none mt-1 tabular-nums">
                    {status?.metrics?.followers
                      ? status.metrics.followers.toLocaleString("pt-BR")
                      : "12.840"}
                  </p>
                </div>

                <div className="h-8 w-[1px] bg-[var(--mz-rule)]" />

                <div>
                  <span className="text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] block">
                    Engajamento
                  </span>
                  <p className="font-abhaya text-2xl sm:text-3xl font-bold text-[var(--mz-text)] leading-none mt-1 tabular-nums">
                    {status?.metrics?.engagement_rate || "4.2%"}
                  </p>
                </div>

                <div className="h-8 w-[1px] bg-[var(--mz-rule)]" />

                <div>
                  <span className="text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] block">
                    Cliques na Bio
                  </span>
                  <p className="font-abhaya text-2xl sm:text-3xl font-bold text-[var(--mz-text)] leading-none mt-1 tabular-nums">
                    {typeof status?.metrics?.page_clicks === "number"
                      ? status.metrics.page_clicks.toLocaleString("pt-BR")
                      : "1.240"}
                  </p>
                </div>
              </div>
            </div>

            {/* BIOGRAFIA OFICIAL */}
            <div className="px-1 text-xs sm:text-sm text-[var(--mz-text)] leading-relaxed whitespace-pre-line font-medium border-l-2 border-[var(--mz-gold)] pl-4 py-1">
              <p>{clientBio}</p>
            </div>

            {/* 3 PUBLICAÇÕES MAIS RECENTES */}
            <div className="pt-2">
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                {(recentPosts.length > 0 ? recentPosts.slice(0, 3) : []).length > 0 ? (
                  recentPosts.slice(0, 3).map((post: any, idx: number) => {
                    const rawImg =
                      post.display_url ||
                      post.thumbnail_url ||
                      post.image ||
                      (post.shortcode
                        ? `/api/instagram/post-cover/${post.shortcode}`
                        : null);
                    const postImg = rawImg ? getSafeAvatarUrl(rawImg) : null;
                    return (
                      <a
                        key={post.id || post.shortcode || idx}
                        href={
                          post.url ||
                          (instagramHandle
                            ? `https://instagram.com/${instagramHandle}`
                            : "#")
                        }
                        target="_blank"
                        rel="noopener noreferrer"
                        className="group relative aspect-[4/5] rounded-2xl overflow-hidden bg-[var(--mz-subtle)] border border-[var(--mz-rule)] hover:border-[var(--mz-gold)] transition-all shadow-sm hover:shadow-lg block"
                      >
                        {postImg ? (
                          <img
                            src={postImg}
                            alt={post.caption || "Publicação do Instagram"}
                            referrerPolicy="no-referrer"
                            onError={(e) => {
                              e.currentTarget.style.display = "none";
                            }}
                            className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500"
                          />
                        ) : null}

                        <div className={`w-full h-full flex flex-col justify-between p-4 bg-gradient-to-br from-[var(--mz-subtle)] to-[var(--mz-surface)] ${postImg ? "hidden" : "flex"}`}>
                          <div className="flex items-center justify-between">
                            <span className="text-[10px] font-bold uppercase tracking-wider text-[var(--mz-gold-text)]">
                              {post.media_type || "Post"}
                            </span>
                            <Instagram className="w-4 h-4 text-[var(--mz-muted)]" />
                          </div>
                          <p className="text-xs text-[var(--mz-text)] line-clamp-4 leading-relaxed font-medium">
                            {post.caption || "Publicação recente do perfil."}
                          </p>
                          <div className="flex items-center gap-3 text-xs text-[var(--mz-muted)] pt-2.5 border-t border-[var(--mz-rule-subtle)]">
                            <span className="flex items-center gap-1 font-semibold">
                              <Heart className="w-3.5 h-3.5 text-[var(--mz-gold)] fill-current" />
                              {post.likes || 0}
                            </span>
                            <span className="flex items-center gap-1 font-semibold">
                              <MessageCircle className="w-3.5 h-3.5" />
                              {post.comments || 0}
                            </span>
                          </div>
                        </div>

                        {postImg && (
                          <div className="absolute top-2.5 right-2.5 px-2 py-0.5 rounded-lg bg-black/65 backdrop-blur-md text-[9px] font-bold uppercase tracking-wider text-white border border-white/20 shadow-sm">
                            {post.media_type || "Post"}
                          </div>
                        )}

                        {postImg && (
                          <div className="absolute inset-0 bg-gradient-to-t from-black/85 via-black/40 to-transparent opacity-0 group-hover:opacity-100 transition-opacity flex flex-col justify-end p-4 text-white">
                            <p className="text-xs line-clamp-3 leading-snug mb-2.5 font-medium opacity-90">
                              {post.caption || "Ver publicação no Instagram"}
                            </p>
                            <div className="flex items-center gap-3 text-xs font-bold">
                              <span className="flex items-center gap-1">
                                <Heart className="w-3.5 h-3.5 text-[var(--mz-gold)] fill-current" />
                                {post.likes || 0}
                              </span>
                              <span className="flex items-center gap-1">
                                <MessageCircle className="w-3.5 h-3.5" />
                                {post.comments || 0}
                              </span>
                            </div>
                          </div>
                        )}
                      </a>
                    );
                  })
                ) : (
                  [
                    {
                      format: "Carrossel",
                      caption: "Como estruturar o posicionamento e a proposta do seu negócio",
                      likes: 142,
                      comments: 28,
                    },
                    {
                      format: "Reels",
                      caption:
                        "Por que cobrar por hora reduz a percepção de valor do seu serviço",
                      likes: 384,
                      comments: 54,
                    },
                    {
                      format: "Estudo de Caso",
                      caption:
                        "Bastidores reais de aplicação em cliente atendido",
                      likes: 215,
                      comments: 42,
                    },
                  ].map((sample, sIdx) => (
                    <div
                      key={sIdx}
                      className="aspect-[4/5] rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] p-4 flex flex-col justify-between group hover:border-[var(--mz-gold)] transition-all shadow-sm hover:shadow-md"
                    >
                      <div className="flex items-center justify-between">
                        <span className="text-[10px] font-bold uppercase tracking-wider text-[var(--mz-gold-text)]">
                          {sample.format}
                        </span>
                        <Instagram className="w-4 h-4 text-[var(--mz-muted)]" />
                      </div>
                      <p className="text-xs text-[var(--mz-text)] line-clamp-4 leading-relaxed font-medium">
                        {sample.caption}
                      </p>
                      <div className="flex items-center gap-3 text-xs text-[var(--mz-muted)] pt-2.5 border-t border-[var(--mz-rule-subtle)]">
                        <span className="flex items-center gap-1 font-semibold">
                          <Heart className="w-3.5 h-3.5 text-[var(--mz-gold)] fill-current" />{" "}
                          {sample.likes}
                        </span>
                        <span className="flex items-center gap-1 font-semibold">
                          <MessageCircle className="w-3.5 h-3.5" />{" "}
                          {sample.comments}
                        </span>
                      </div>
                    </div>
                  ))
                )}
              </div>
            </div>
          </div>
        </div>

        {/* =================================================================
            COLUNA 2 (720p: 8 cols | 1080p 2xl: 4 cols | 2160p 4K: 6 cols divididos em 2 colunas de 3):
            Próximos Passos do Negócio + Linha Editorial e Fila de Pautas
            ================================================================= */}
        <div className="lg:col-span-8 2xl:col-span-4 min-[2100px]:col-span-6 grid grid-cols-1 min-[2100px]:grid-cols-2 gap-6 xl:gap-7 items-start">
          {/* ===============================================================
              3. PRÓXIMOS PASSOS DO NEGÓCIO
              =============================================================== */}
          <Panel variant="default">
            <SectionHead
              eyebrow="Passo a Passo"
              title="Próximos Passos do Negócio"
              subtitle="Etapas principais para organizar seus estudos, sua página e seus conteúdos."
              right={
                <Badge tone={completedCount === 3 ? "gold" : "muted"}>
                  {completedCount} de {unifiedSteps.length} concluídos
                </Badge>
              }
            />

            {/* Ação Prioritária do Momento */}
            <div className="p-5 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] mb-5 flex flex-col sm:flex-row 2xl:flex-col sm:items-center 2xl:items-start justify-between gap-4">
              <div className="space-y-1.5">
                <div className="flex items-center gap-2">
                  <span className="inline-flex items-center gap-1 text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)]">
                    <Compass className="w-3 h-3" /> Prioridade Agora
                  </span>
                  {currentAction.done && (
                    <span className="text-[10px] text-[var(--mz-muted)]">
                      · Etapas iniciais concluídas
                    </span>
                  )}
                </div>
                <h3 className="font-abhaya text-xl sm:text-2xl font-bold text-[var(--mz-text)] leading-snug">
                  {currentAction.title}
                </h3>
                <p className="text-xs text-[var(--mz-muted)] leading-relaxed">
                  {currentAction.description}
                </p>
              </div>

              <Link
                href={currentAction.href}
                className="mz-btn-primary inline-flex items-center gap-2 px-5 py-2.5 text-xs font-bold uppercase tracking-[0.12em] shrink-0 self-start"
              >
                <span>{currentAction.ctaLabel}</span>
                <ArrowRight className="w-4 h-4 text-[var(--mz-action-accent)]" />
              </Link>
            </div>

            {/* Roteiro Linear das Etapas */}
            <div className="divide-y divide-[var(--mz-rule-subtle)] -mx-2">
              {unifiedSteps.map((step, idx) => (
                <div
                  key={step.id}
                  className="py-3.5 px-3 flex flex-col sm:flex-row sm:items-center justify-between gap-3 mz-row-hover rounded-xl"
                >
                  <div className="flex items-start gap-3 min-w-0">
                    <span
                      className={`w-6 h-6 rounded-full flex items-center justify-center shrink-0 text-xs font-bold mt-0.5 ${
                        step.done
                          ? "bg-[var(--mz-gold)] text-[#090909]"
                          : "bg-[var(--mz-subtle)] text-[var(--mz-text)] border border-[var(--mz-rule)]"
                      }`}
                    >
                      {step.done ? (
                        <Check className="w-3.5 h-3.5 stroke-[2.5]" />
                      ) : (
                        idx + 1
                      )}
                    </span>
                    <div className="min-w-0">
                      <p className="text-sm font-bold leading-snug text-[var(--mz-text)]">
                        {step.title}
                      </p>
                      <p className="text-xs text-[var(--mz-muted)] mt-0.5 line-clamp-2">
                        {step.description}
                      </p>
                    </div>
                  </div>

                  <div className="flex items-center gap-2.5 shrink-0 self-end sm:self-auto">
                    {step.done ? (
                      <span className="inline-flex items-center gap-1 text-[11px] font-semibold text-[var(--mz-gold-text)]">
                        <CheckCircle2 className="w-3.5 h-3.5" /> Concluído
                      </span>
                    ) : null}

                    <Link
                      href={step.href}
                      className={
                        step.done
                          ? "mz-btn-secondary px-3 py-1.5 text-xs font-semibold"
                          : "mz-btn-primary px-3.5 py-1.5 text-xs font-bold"
                      }
                    >
                      {step.ctaLabel}
                    </Link>
                  </div>
                </div>
              ))}
            </div>
          </Panel>

          {/* ===============================================================
              4. LINHA EDITORIAL E FILA DE PAUTAS
              =============================================================== */}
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
                    <Compass className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />{" "}
                    Meu Negócio
                  </Link>
                  <Link
                    href="/dashboard/conteudo"
                    className="mz-btn-primary inline-flex items-center gap-1.5 px-3.5 py-1.5 text-xs font-bold"
                  >
                    <PenTool className="w-3.5 h-3.5 text-[var(--mz-action-accent)]" />{" "}
                    Criar Conteúdo
                  </Link>
                </div>
              }
            />

            <div className="space-y-6 pt-2">
              {/* Pilares Editoriais da Marca */}
              <div className="pb-5 border-b border-[var(--mz-rule-subtle)] flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                <div>
                  <span className="text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-muted)] block mb-2">
                    Temas Principais da Marca
                  </span>
                  <div className="flex flex-wrap gap-2">
                    {pillars.map((pillar, i) => (
                      <Link
                        key={i}
                        href={`/dashboard/conteudo?pauta=${encodeURIComponent(
                          `Conteúdo sobre ${pillar}`
                        )}`}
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
                  className="inline-flex items-center gap-1.5 text-xs font-bold text-[var(--mz-gold-text)] hover:text-[var(--mz-text)] transition-colors shrink-0"
                >
                  <span>
                    {status?.has_strategy
                      ? "Ver Estudo Completo"
                      : "Configurar Estudo"}
                  </span>
                  <ArrowRight className="w-3.5 h-3.5" />
                </Link>
              </div>

              {/* Fila de Tarefas / Pautas */}
              <div>
                <div className="flex items-center justify-between gap-2 mb-3">
                  <span className="text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-muted)]">
                    Fila de Pautas ({pendingTasks.length})
                  </span>
                  <Link
                    href="/dashboard/projetos"
                    className="inline-flex items-center gap-1 text-xs font-semibold text-[var(--mz-gold-text)] hover:text-[var(--mz-text)] transition-colors"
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
                        href={`/dashboard/conteudo?pauta=${encodeURIComponent(
                          task.title
                        )}`}
                        className="py-3 px-3 flex items-center justify-between gap-4 mz-row-hover group"
                      >
                        <div className="flex items-center gap-3 min-w-0">
                          <span className="w-6 h-6 rounded-full bg-[var(--mz-subtle)] text-[var(--mz-gold-text)] font-abhaya font-bold text-sm flex items-center justify-center shrink-0">
                            {idx + 1}
                          </span>
                          <div className="min-w-0">
                            <p className="text-sm font-semibold text-[var(--mz-text)] group-hover:text-[var(--mz-gold-text)] transition-colors truncate">
                              {task.title}
                            </p>
                            <div className="flex items-center gap-2 mt-0.5">
                              <span className="text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)]">
                                {task.pillar || "Conteúdo"}
                              </span>
                              {task.due_date && (
                                <>
                                  <span className="text-[var(--mz-rule)]">•</span>
                                  <span className="text-[11px] text-[var(--mz-muted)] flex items-center gap-1">
                                    <Calendar className="w-3 h-3 text-[var(--mz-gold-text)]" />
                                    {task.due_date}
                                  </span>
                                </>
                              )}
                            </div>
                          </div>
                        </div>

                        <span className="shrink-0 inline-flex items-center gap-1 text-xs font-bold text-[var(--mz-gold-text)] group-hover:translate-x-0.5 transition-transform">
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

        {/* =================================================================
            COLUNA 3 (720p: 4 cols | 1080p 2xl: 4 cols | 2160p 4K: 3 cols):
            Oportunidades de Conteúdo (Radar de Mercado)
            ================================================================= */}
        <div className="lg:col-span-4 2xl:col-span-4 min-[2100px]:col-span-3 space-y-6 lg:sticky lg:top-24">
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
