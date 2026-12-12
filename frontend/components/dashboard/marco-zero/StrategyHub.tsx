"use client";

import React, { useEffect, useState, useCallback } from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import {
  FileText,
  BookOpen,
  Check,
  ArrowRight,
  ExternalLink,
  Instagram,
  Globe,
  TrendingUp,
  Heart,
  MessageCircle,
  Play,
  PlugZap,
  Lock,
  Clock,
  PenTool,
  UploadCloud,
  RefreshCw,
  Compass,
} from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";
import { Panel, SectionHead, Badge, Skeleton } from "./ui";
import { StudyFormModal } from "./StudyFormModal";
import { LinkPageBriefingModal } from "./LinkPageBriefingModal";
import { useBilling } from "@/components/dashboard/BillingGate";

type EvalFilter = "instagram" | "linkpage" | "funil";

interface StudyVolume {
  id: string;
  roman: string;
  title: string;
  subtitle: string;
  summary: string;
  highlights: string[];
  actionableSteps: {
    label: string;
    impact: string;
    ctaHref: string;
    ctaText: string;
  }[];
  fullText?: string;
}

export function StrategyHub() {
  const searchParams = useSearchParams();
  const { canAccessLinkpage } = useBilling();
  const [loading, setLoading] = useState(true);

  const [studyModalOpen, setStudyModalOpen] = useState(false);
  const [linkPageModalOpen, setLinkPageModalOpen] = useState(false);

  const [evalFilter, setEvalFilter] = useState<EvalFilter>("instagram");
  const [activeVolumeIdx, setActiveVolumeIdx] = useState(0);

  const [portalStatus, setPortalStatus] = useState<any>(null);
  const [businessProfile, setBusinessProfile] = useState<any>(null);
  const [igMetrics, setIgMetrics] = useState<any>(null);
  const [igPosts, setIgPosts] = useState<any[]>([]);
  const [lpData, setLpData] = useState<any>(null);
  const [funnelData, setFunnelData] = useState<any>(null);

  const [studyForm, setStudyForm] = useState<Record<string, any> | null>(null);
  const [linkPageBriefing, setLinkPageBriefing] =
    useState<Record<string, any> | null>(null);

  const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

  useEffect(() => {
    const modal = searchParams?.get("modal");
    if (modal === "estudo") setStudyModalOpen(true);
    if (modal === "linkpage") setLinkPageModalOpen(true);
  }, [searchParams]);

  const fetchAllBusinessData = useCallback(async () => {
    setLoading(true);

    if (typeof window !== "undefined") {
      try {
        const sRaw = localStorage.getItem("marco_zero_study_form_v1");
        if (sRaw) setStudyForm(JSON.parse(sRaw));
        const lRaw = localStorage.getItem("marco_zero_linkpage_briefing_v1");
        if (lRaw) setLinkPageBriefing(JSON.parse(lRaw));
      } catch {
        // ignore
      }
    }

    const token =
      typeof window !== "undefined"
        ? localStorage.getItem("orion_token") ||
          sessionStorage.getItem("orion_token")
        : null;
    const headers: Record<string, string> = token
      ? { Authorization: `Bearer ${token}` }
      : {};

    try {
      const [statusRes, bpRes, igRes, postsRes, lpRes, funnelRes] =
        await Promise.allSettled([
          fetch(`${API_URL}/api/client-portal/status`, { headers }),
          fetch(`${API_URL}/api/business-memory/business-profile`, { headers }),
          fetch(`${API_URL}/api/instagram/metrics`, { headers }),
          fetch(`${API_URL}/api/instagram/posts?limit=8`, { headers }),
          fetch(`${API_URL}/api/client-portal/linkpage/stats`, { headers }),
          fetch(`${API_URL}/api/funnel/Blueprint`, { headers }),
        ]);

      if (statusRes.status === "fulfilled" && statusRes.value.ok) {
        setPortalStatus(await statusRes.value.json());
      }
      if (bpRes.status === "fulfilled" && bpRes.value.ok) {
        setBusinessProfile(await bpRes.value.json());
      }
      if (igRes.status === "fulfilled" && igRes.value.ok) {
        setIgMetrics(await igRes.value.json());
      }
      if (postsRes.status === "fulfilled" && postsRes.value.ok) {
        const pData = await postsRes.value.json();
        const list = Array.isArray(pData)
          ? pData
          : pData?.posts || pData?.items || [];
        setIgPosts(list);
      }
      if (lpRes.status === "fulfilled" && lpRes.value.ok) {
        const rawLp = await lpRes.value.json();
        const st = rawLp?.stats || {};
        setLpData({
          ...rawLp,
          views: st.pageview ?? 0,
          clicks: (st.click_whatsapp ?? 0) + (st.click_website ?? 0) + (st.click_instagram ?? 0),
        });
      }
      if (funnelRes.status === "fulfilled" && funnelRes.value.ok) {
        setFunnelData(await funnelRes.value.json());
      }
    } catch {
      // fallback gracioso
    } finally {
      setLoading(false);
    }
  }, [API_URL]);

  useEffect(() => {
    fetchAllBusinessData();
  }, [fetchAllBusinessData]);

  const hasSubmittedStudyForm = Boolean(
    businessProfile?.brand_name ||
      studyForm?.submitted ||
      portalStatus?.onboarding_completed ||
      portalStatus?.has_briefing ||
      portalStatus?.briefing_completed
  );

  const hasCompletedStudy =
    hasSubmittedStudyForm &&
    Boolean(
      businessProfile?.brand_name ||
        portalStatus?.onboarding_completed ||
        portalStatus?.has_strategy ||
        portalStatus?.study_status === "ready" ||
        portalStatus?.study_status === "completed" ||
        (portalStatus?.volumes &&
          Object.keys(portalStatus.volumes).length > 0) ||
        studyForm?.submitted
    );

  const buildStudyVolumes = (): StudyVolume[] => {
    const brand =
      businessProfile?.brand_name ||
      portalStatus?.project_name ||
      studyForm?.brandName ||
      portalStatus?.client_name ||
      "Sua Marca";
    const niche =
      businessProfile?.niche ||
      portalStatus?.niche ||
      studyForm?.niche ||
      "Mercado & Autoridade";
    const audience =
      businessProfile?.target_buyer_role ||
      studyForm?.targetAudience ||
      "Decisores e clientes que valorizam excelência técnica, clareza e confiança.";
    const offer =
      businessProfile?.flagship_offer_name ||
      businessProfile?.core_promise ||
      studyForm?.mainOffer ||
      portalStatus?.strategy_summary?.promise ||
      "Oferta principal estruturada para converter autoridade em demanda qualificada.";
    const diff =
      businessProfile?.unique_mechanism ||
      studyForm?.differentiator ||
      portalStatus?.strategy_summary?.positioning ||
      "Domínio técnico aliado a diagnóstico personalizado e entrega comprovada.";
    const goals =
      businessProfile?.core_desire ||
      studyForm?.goals90Days ||
      "Aumentar a geração de oportunidades qualificadas e consolidar autoridade no segmento.";

    const backendVolumes = portalStatus?.volumes || {};

    return [
      {
        id: "vol-1",
        roman: "I",
        title: "Posicionamento & Tese de Autoridade",
        subtitle: `Como ${brand} deve ocupar o topo de percepção em ${niche}`,
        summary:
          backendVolumes?.v1?.summary ||
          `Seu diferencial competitivo ("${diff}") deve ser o eixo central de toda comunicação. O público não compra apenas características técnicas: ele compra a segurança de quem demonstra método claro e diagnóstico preciso.`,
        highlights: [
          `Proposta Central: ${offer}`,
          `Diferencial Dominante: ${diff}`,
          `Meta de 90 Dias: ${goals}`,
        ],
        actionableSteps: [
          {
            label:
              "Publicar um conteúdo manifesto apresentando sua tese central e método proprietário",
            impact: "Eleva percepção de valor imediata",
            ctaHref: `/dashboard/conteudo?pauta=${encodeURIComponent(
              `Manifesto de Posicionamento: Por que ${brand} atua de forma única em ${niche}`
            )}`,
            ctaText: "Criar Manifesto no Estúdio",
          },
          {
            label:
              "Alinhar a headline da Minha Link Page com a promessa principal do estudo",
            impact: "Aumenta conversão de visitantes do perfil",
            ctaHref: "/dashboard/meu-negocio?modal=linkpage",
            ctaText: "Revisar Briefing da Link Page",
          },
        ],
        fullText: backendVolumes?.v1?.content || undefined,
      },
      {
        id: "vol-2",
        roman: "II",
        title: "Psicologia do Público & Comportamento de Compra",
        subtitle: "Mapeamento de dores, objeções silenciosas e gatilhos de decisão",
        summary:
          backendVolumes?.v2?.summary ||
          `Perfil prioritário mapeado: ${audience}. Esse perfil rejeita promessas genéricas e responde fortemente a diagnósticos específicos, estudos de caso reais e clareza sobre os próximos passos.`,
        highlights: [
          "Objeção #1 a neutralizar: 'Será que funciona para o meu cenário específico?'",
          "Gatilho de confiança imediata: Demonstração de bastidores e critérios técnicos",
          "Linguagem recomendada: Direta, executiva, sem jargões vazios",
        ],
        actionableSteps: [
          {
            label:
              "Criar sequência de conteúdo quebrando as 3 maiores objeções do cliente ideal",
            impact: "Destrava leads indecisos no direct e WhatsApp",
            ctaHref: `/dashboard/conteudo?pauta=${encodeURIComponent(
              "Os 3 erros silenciosos que impedem resultados reais no seu negócio"
            )}`,
            ctaText: "Gerar Roteiro Quebra-Objeção",
          },
        ],
        fullText: backendVolumes?.v2?.content || undefined,
      },
      {
        id: "vol-3",
        roman: "III",
        title: "Arquitetura Editorial & Pilares de Conteúdo",
        subtitle: "Distribuição estratégica entre atração, autoridade e conversão",
        summary:
          backendVolumes?.v3?.summary ||
          "Para evitar estagnação de alcance ou excesso de posts puramente técnicos, sua linha editorial deve operar em proporção 40% Atração (Reels de tese/opinião), 40% Autoridade Profunda (Carrosséis de método e provas) e 20% Oferta Direta.",
        highlights: [
          "Pilar 1 (40%): Visão de Mercado & Contraste — atrai novos seguidores qualificados",
          "Pilar 2 (40%): Método, Bastidores & Estudos de Caso — constrói confiança",
          "Pilar 3 (20%): Chamada para Diagnóstico / Link Page — converte audiência em cliente",
        ],
        actionableSteps: [
          {
            label:
              "Organizar as próximas 4 entregas da semana no quadro de Projetos",
            impact: "Garante consistência sem improviso diário",
            ctaHref: "/dashboard/projetos",
            ctaText: "Abrir Projetos & Tarefas",
          },
          {
            label: "Consultar referências validadas na Biblioteca & Swipe File",
            impact: "Acelera criação com ganchos testados",
            ctaHref: "/dashboard/biblioteca",
            ctaText: "Abrir Biblioteca",
          },
        ],
        fullText: backendVolumes?.v3?.content || undefined,
      },
      {
        id: "vol-4",
        roman: "IV",
        title: "Ecossistema de Conversão & Minha Link Page",
        subtitle: "Transformando atenção do Instagram em oportunidades comerciais",
        summary:
          backendVolumes?.v4?.summary ||
          `Sua página oficial deve funcionar como um filtro de alta conversão para: "${offer}". Cada clique vindo da bio precisa encontrar prova social imediata, clareza de proposta e um botão de ação único.`,
        highlights: [
          "Acima da dobra: Headline clara + Foto autoral de alta autoridade + CTA principal",
          "Bloco de Prova: Números, depoimentos ou resultados concretos",
          "Remoção de distrações: Máximo de 3 links estratégicos hierarquizados",
        ],
        actionableSteps: [
          {
            label:
              "Atualizar materiais, fotos e links prioritários da Minha Link Page",
            impact: "Eleva a taxa de clique (CTR) da bio",
            ctaHref: "/dashboard/meu-negocio?modal=linkpage",
            ctaText: "Abrir Briefing da Link Page",
          },
        ],
        fullText: backendVolumes?.v4?.content || undefined,
      },
      {
        id: "vol-5",
        roman: "V",
        title: "Plano de Crescimento & Rotina de 90 Dias",
        subtitle: "Alavancas práticas para escalar resultados com previsibilidade",
        summary:
          backendVolumes?.v5?.summary ||
          `Foco trimestral: ${goals}. A consistência de execução combinada à leitura semanal das métricas do Meu Instagram e da Minha Link Page permitirá dobrar o volume de conversas qualificadas.`,
        highlights: [
          "Semanas 1 a 4: Fundação de posicionamento, página no ar e primeiros 12 conteúdos",
          "Semanas 5 a 8: Repetição dos formatos campeões de retenção e salvamentos",
          "Semanas 9 a 12: Campanha de conversão direta para a oferta principal",
        ],
        actionableSteps: [
          {
            label: "Executar a pauta prioritária de hoje no Estúdio de Conteúdo",
            impact: "Mantém o ritmo semanal ativo",
            ctaHref: "/dashboard/conteudo",
            ctaText: "Ir para o Estúdio",
          },
        ],
        fullText: backendVolumes?.v5?.content || undefined,
      },
    ];
  };

  const volumes = buildStudyVolumes();
  const currentVolume = volumes[activeVolumeIdx] || volumes[0];

  const igFollowers =
    igMetrics?.followers_count ??
    igMetrics?.followers ??
    portalStatus?.metrics?.followers ??
    null;
  const igEngagement =
    igMetrics?.engagement_rate ??
    portalStatus?.metrics?.engagement_rate ??
    null;
  const igReach =
    igMetrics?.reach_30d ??
    igMetrics?.reach ??
    portalStatus?.metrics?.reach_30d ??
    null;
  const igProfileViews =
    igMetrics?.profile_views ?? portalStatus?.metrics?.profile_views ?? null;
  const igConnected = Boolean(
    igFollowers !== null || igPosts.length > 0 || portalStatus?.instagram_connected
  );

  const lpViews =
    lpData?.views ??
    lpData?.page_views ??
    portalStatus?.metrics?.page_views ??
    0;
  const lpClicks =
    lpData?.clicks ??
    lpData?.page_clicks ??
    portalStatus?.metrics?.page_clicks ??
    0;
  const lpCtr =
    lpViews > 0 ? `${((lpClicks / lpViews) * 100).toFixed(1)}%` : "0.0%";
  const lpPublishedUrl =
    lpData?.public_url || lpData?.slug
      ? `/p/${lpData.slug}`
      : portalStatus?.landing_page_url || null;

  const hasSubmittedLinkPage = Boolean(
    linkPageBriefing?.submitted || portalStatus?.has_landing_page
  );

  const completedSetupSteps = [
    hasSubmittedStudyForm,
    hasSubmittedLinkPage,
  ].filter(Boolean).length;

  const brandTitle =
    studyForm?.brandName ||
    portalStatus?.project_name ||
    portalStatus?.client_name ||
    "Presença Autoral";

  if (loading) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-56" />
        <Skeleton className="h-72" />
        <Skeleton className="h-96" />
      </div>
    );
  }

  return (
    <div className="space-y-8 animate-fade-in-up">
      {/* =====================================================================
          1. PALCO SOBERANO DE FUNDAÇÃO DO MEU NEGÓCIO
          ===================================================================== */}
      <section className="mz-stage-gold p-7 sm:p-10 relative overflow-hidden">
        <div
          aria-hidden
          className="pointer-events-none absolute -top-24 -right-24 w-96 h-96 rounded-full opacity-35 blur-3xl"
          style={{
            background:
              "radial-gradient(circle, var(--mz-gold) 0%, transparent 70%)",
          }}
        />

        <div className="relative z-10 flex flex-col lg:flex-row lg:items-end justify-between gap-6 pb-8 border-b border-[var(--mz-rule)]">
          <div className="max-w-2xl">
            <div className="flex items-center gap-3 mb-3">
              <Badge tone="gold">
                {completedSetupSteps} de 2 etapas concluídas
              </Badge>
            </div>
            <h1 className="font-abhaya text-3xl sm:text-5xl font-bold text-[var(--mz-text)] tracking-tight leading-[1.05]">
              Meu Negócio
            </h1>
            <p className="text-sm sm:text-[15px] text-[var(--mz-muted)] mt-2.5 leading-relaxed">
              Configure os dados da sua marca, acompanhe os resultados dos canais e consulte o estudo completo do seu negócio.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-3 shrink-0">
            <button
              type="button"
              onClick={() => setStudyModalOpen(true)}
              className="mz-btn-primary inline-flex items-center gap-2.5 px-5 py-3 text-xs font-bold uppercase tracking-[0.12em] cursor-pointer"
            >
              <FileText className="w-4 h-4 text-[var(--mz-action-accent)]" />
              <span>
                {hasSubmittedStudyForm
                  ? "Atualizar Questionário do Negócio"
                  : "Preencher Questionário do Negócio"}
              </span>
            </button>

            <button
              type="button"
              onClick={() => setLinkPageModalOpen(true)}
              className="mz-btn-secondary inline-flex items-center gap-2.5 px-5 py-3 text-xs font-bold uppercase tracking-[0.12em] cursor-pointer"
            >
              <UploadCloud className="w-4 h-4 text-[var(--mz-gold-text)]" />
              <span>
                {hasSubmittedLinkPage
                  ? "Materiais da Página de Links"
                  : "Dados e Materiais da Página de Links"}
              </span>
            </button>
          </div>
        </div>

        {/* Trilho Panorâmico de 2 Estações (Sem Caixinhas Internas) */}
        <div className="relative z-10 pt-8 grid grid-cols-1 lg:grid-cols-2 gap-8 lg:divide-x lg:divide-[var(--mz-rule)]">
          {/* Estação 01 */}
          <div className="flex flex-col justify-between gap-5">
            <div>
              <div className="flex items-center justify-between gap-2 mb-3">
                <span
                  className={`w-8 h-8 rounded-full flex items-center justify-center font-abhaya font-bold text-base ${
                    hasSubmittedStudyForm
                      ? "bg-[var(--mz-gold)] text-[#090909]"
                      : "bg-[var(--mz-subtle)] text-[var(--mz-text)] border border-[var(--mz-rule)]"
                  }`}
                >
                  {hasSubmittedStudyForm ? (
                    <Check className="w-4 h-4 stroke-[2.5]" />
                  ) : (
                    "1"
                  )}
                </span>
                <span className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)]">
                  {hasSubmittedStudyForm ? "Enviado" : "Passo 01 · Obrigatório"}
                </span>
              </div>
              <h3 className="font-abhaya text-2xl font-bold text-[var(--mz-text)] leading-snug">
                Formulário de Estudo
              </h3>
              <p className="text-xs sm:text-sm text-[var(--mz-muted)] mt-1.5 leading-relaxed">
                Informe posicionamento, oferta principal, público-alvo e metas
                para gerarmos os 5 volumes do seu estudo estratégico.
              </p>
            </div>

            <button
              type="button"
              onClick={() => setStudyModalOpen(true)}
              className="inline-flex items-center gap-1.5 text-xs font-bold text-[var(--mz-gold-text)] hover:text-[var(--mz-text)] transition-colors w-fit cursor-pointer"
            >
              <span>
                {hasSubmittedStudyForm
                  ? "Editar respostas do estudo"
                  : "Preencher formulário agora"}
              </span>
              <ArrowRight className="w-3.5 h-3.5" />
            </button>
          </div>

          {/* Estação 02 */}
          <div className="lg:pl-8 flex flex-col justify-between gap-5">
            {canAccessLinkpage ? (
              <>
                <div>
                  <div className="flex items-center justify-between gap-2 mb-3">
                    <span
                      className={`w-8 h-8 rounded-full flex items-center justify-center font-abhaya font-bold text-base ${
                        hasSubmittedLinkPage
                          ? "bg-[var(--mz-gold)] text-[#090909]"
                          : "bg-[var(--mz-subtle)] text-[var(--mz-text)] border border-[var(--mz-rule)]"
                      }`}
                    >
                      {hasSubmittedLinkPage ? (
                        <Check className="w-4 h-4 stroke-[2.5]" />
                      ) : (
                        "2"
                      )}
                    </span>
                    <span className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)]">
                      {hasSubmittedLinkPage
                        ? "Briefing Enviado"
                        : "Passo 02 · Obrigatório"}
                    </span>
                  </div>
                  <h3 className="font-abhaya text-2xl font-bold text-[var(--mz-text)] leading-snug">
                    Briefing & Materiais da Link Page
                  </h3>
                  <p className="text-xs sm:text-sm text-[var(--mz-muted)] mt-1.5 leading-relaxed">
                    Envie sua bio, promessa, links prioritários e anexe fotos e
                    logotipos para publicarmos sua Link Page oficial.
                  </p>
                </div>

                <button
                  type="button"
                  onClick={() => setLinkPageModalOpen(true)}
                  className="inline-flex items-center gap-1.5 text-xs font-bold text-[var(--mz-gold-text)] hover:text-[var(--mz-text)] transition-colors w-fit cursor-pointer"
                >
                  <span>
                    {hasSubmittedLinkPage
                      ? "Gerenciar briefing e anexos"
                      : "Enviar briefing e anexar arquivos"}
                  </span>
                  <ArrowRight className="w-3.5 h-3.5" />
                </button>
              </>
            ) : (
              <>
                <div>
                  <div className="flex items-center justify-between gap-2 mb-3">
                    <span className="w-8 h-8 rounded-full flex items-center justify-center bg-amber-500/10 text-amber-400 border border-amber-500/30">
                      <Lock className="w-4 h-4" />
                    </span>
                    <span className="text-[10px] font-bold uppercase tracking-[0.16em] text-amber-400 font-semibold">
                      Exclusivo Plano Anual
                    </span>
                  </div>
                  <h3 className="font-abhaya text-2xl font-bold text-[var(--mz-text)] leading-snug">
                    Sua Página e Subdomínio
                  </h3>
                  <p className="text-xs sm:text-sm text-[var(--mz-muted)] mt-1.5 leading-relaxed">
                    A criação e publicação da Página de Links com subdomínio próprio em 5 dias úteis é exclusiva dos clientes do Plano Anual.
                  </p>
                </div>

                <a
                  href="https://wa.me/5511999999999?text=Ol%C3%A1%2C%20gostaria%20de%20fazer%20o%20upgrade%20para%20o%20Plano%20Anual%20do%20Marco%20Zero%20para%20liberar%20minha%20Linkpage"
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center gap-1.5 text-xs font-bold text-[var(--mz-gold-text)] hover:underline transition-colors w-fit cursor-pointer"
                >
                  <span>Fazer upgrade para o Plano Anual</span>
                  <ArrowRight className="w-3.5 h-3.5" />
                </a>
              </>
            )}
          </div>
        </div>
      </section>

      {/* =====================================================================
          2. RESULTADOS DOS CANAIS
          ===================================================================== */}
      <div id="resultados">
        <Panel variant="default">
          <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-6 mb-7">
            <div>
              <span className="text-[10px] font-bold uppercase tracking-[0.2em] text-[var(--mz-gold-text)] block mb-1">
                Métricas e Conversão
              </span>
              <h2 className="font-abhaya text-2xl sm:text-[32px] font-bold text-[var(--mz-text)] tracking-tight leading-none">
                Desempenho dos Canais
              </h2>
            </div>

            {/* Segmented Control Estilo macOS */}
            <div className="inline-flex items-center p-1 rounded-full bg-[var(--mz-subtle)] border border-[var(--mz-rule)] self-start lg:self-auto">
              {(
                [
                  {
                    id: "instagram",
                    label: "Meu Instagram",
                    icon: Instagram,
                  },
                  {
                    id: "linkpage",
                    label: "Página de Links",
                    icon: Globe,
                  },
                  {
                    id: "funil",
                    label: "Funil e Vendas",
                    icon: TrendingUp,
                  },
                ] as const
              ).map((tab) => {
                const Icon = tab.icon;
                const active = evalFilter === tab.id;
                return (
                  <button
                    key={tab.id}
                    type="button"
                    onClick={() => setEvalFilter(tab.id)}
                    className={`relative z-10 px-4 py-2 rounded-full text-xs font-semibold transition-colors flex items-center gap-2 cursor-pointer ${
                      active
                        ? "text-[var(--mz-action-text)]"
                        : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
                    }`}
                  >
                    {active && (
                      <motion.span
                        layoutId="results-channel-segmented"
                        transition={{
                          type: "spring",
                          stiffness: 450,
                          damping: 34,
                        }}
                        className="absolute inset-0 rounded-full bg-[var(--mz-action-bg)] shadow-xs -z-10"
                      />
                    )}
                    <Icon
                      className={`w-3.5 h-3.5 ${
                        active
                          ? "text-[var(--mz-action-accent)]"
                          : "text-[var(--mz-gold-text)]"
                      }`}
                    />
                    <span>{tab.label}</span>
                  </button>
                );
              })}
            </div>
          </div>

          <AnimatePresence mode="wait">
            {evalFilter === "instagram" && (
              <motion.div
                key="channel-instagram"
                initial={{ opacity: 0, y: 6 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -6 }}
                transition={{ duration: 0.2 }}
                className="space-y-8"
              >
                <div className="grid grid-cols-2 lg:grid-cols-4 divide-y lg:divide-y-0 lg:divide-x divide-[var(--mz-rule)] border-t border-b border-[var(--mz-rule)] py-6">
                  <div className="py-2 lg:pr-6">
                    <span className="text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-muted)] block">
                      Seguidores Atuais
                    </span>
                    <p className="font-abhaya text-4xl sm:text-5xl font-bold text-[var(--mz-text)] mt-2 leading-none tabular-nums">
                      {igFollowers !== null
                        ? Number(igFollowers).toLocaleString("pt-BR")
                        : "—"}
                    </p>
                    <span className="text-[11px] text-[var(--mz-gold-text)] font-medium mt-2 block">
                      {igConnected ? "Conta sincronizada" : "Aguardando conexão"}
                    </span>
                  </div>

                  <div className="py-2 lg:px-6">
                    <span className="text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-muted)] block">
                      Taxa de Engajamento
                    </span>
                    <p className="font-abhaya text-4xl sm:text-5xl font-bold text-[var(--mz-text)] mt-2 leading-none tabular-nums">
                      {igEngagement || "—"}
                    </p>
                    <span className="text-[11px] text-[var(--mz-muted)] mt-2 block">
                      Interações por alcance
                    </span>
                  </div>

                  <div className="py-2 lg:px-6">
                    <span className="text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-muted)] block">
                      Alcance (30 dias)
                    </span>
                    <p className="font-abhaya text-4xl sm:text-5xl font-bold text-[var(--mz-text)] mt-2 leading-none tabular-nums">
                      {igReach !== null
                        ? Number(igReach).toLocaleString("pt-BR")
                        : "—"}
                    </p>
                    <span className="text-[11px] text-[var(--mz-muted)] mt-2 block">
                      Contas únicas impactadas
                    </span>
                  </div>

                  <div className="py-2 lg:pl-6">
                    <span className="text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-muted)] block">
                      Visitas ao Perfil
                    </span>
                    <p className="font-abhaya text-4xl sm:text-5xl font-bold text-[var(--mz-text)] mt-2 leading-none tabular-nums">
                      {igProfileViews !== null
                        ? Number(igProfileViews).toLocaleString("pt-BR")
                        : "—"}
                    </p>
                    <span className="text-[11px] text-[var(--mz-muted)] mt-2 block">
                      Potenciais cliques na bio
                    </span>
                  </div>
                </div>

                {igPosts.length > 0 ? (
                  <div>
                    <div className="flex items-center justify-between mb-3">
                      <span className="text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-gold-text)]">
                        Publicações Auditadas ({igPosts.length})
                      </span>
                      <button
                        type="button"
                        onClick={fetchAllBusinessData}
                        className="inline-flex items-center gap-1.5 text-xs font-semibold text-[var(--mz-muted)] hover:text-[var(--mz-text)] transition-colors cursor-pointer"
                      >
                        <RefreshCw className="w-3.5 h-3.5" /> Atualizar
                      </button>
                    </div>

                    <div className="divide-y divide-[var(--mz-rule-subtle)] -mx-2">
                      {igPosts.slice(0, 6).map((post: any, idx: number) => (
                        <div
                          key={post.id || idx}
                          className="py-3.5 px-3 flex flex-col sm:flex-row sm:items-center justify-between gap-4 mz-row-hover"
                        >
                          <div className="flex items-center gap-3.5 min-w-0">
                            <span className="w-6 h-6 rounded-full bg-[var(--mz-subtle)] text-[var(--mz-gold-text)] font-abhaya font-bold text-sm flex items-center justify-center shrink-0">
                              {idx + 1}
                            </span>
                            <div className="min-w-0">
                              <span className="text-[10px] font-bold uppercase tracking-wider text-[var(--mz-muted)] block">
                                {post.media_type || post.type || "Publicação"}
                              </span>
                              <p className="text-sm font-medium text-[var(--mz-text)] line-clamp-1">
                                {post.caption ||
                                  post.title ||
                                  "Publicação sem legenda"}
                              </p>
                            </div>
                          </div>

                          <div className="flex items-center gap-6 shrink-0 text-xs text-[var(--mz-muted)] tabular-nums">
                            <span className="inline-flex items-center gap-1.5">
                              <Heart className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
                              <strong className="font-abhaya text-base text-[var(--mz-text)]">
                                {post.like_count ?? post.likes ?? 0}
                              </strong>
                            </span>
                            <span className="inline-flex items-center gap-1.5">
                              <MessageCircle className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
                              <strong className="font-abhaya text-base text-[var(--mz-text)]">
                                {post.comments_count ?? post.comments ?? 0}
                              </strong>
                            </span>
                            {(post.plays || post.views || post.reach) && (
                              <span className="inline-flex items-center gap-1.5">
                                <Play className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
                                <strong className="font-abhaya text-base text-[var(--mz-text)]">
                                  {post.plays || post.views || post.reach}
                                </strong>
                              </span>
                            )}
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                ) : (
                  <div className="py-6 px-6 rounded-2xl bg-[var(--mz-subtle)] flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                    <div>
                      <h4 className="font-abhaya text-xl font-bold text-[var(--mz-text)]">
                        Conecte o Meu Instagram para auditar suas publicações
                      </h4>
                      <p className="text-xs text-[var(--mz-muted)] mt-0.5">
                        Vincule sua conta profissional para importar alcance,
                        retenção de Reels e salvamentos em tempo real.
                      </p>
                    </div>
                    <Link
                      href="/dashboard/configuracoes"
                      className="mz-btn-primary shrink-0 inline-flex items-center gap-2 px-5 py-2.5 text-xs font-bold"
                    >
                      <Instagram className="w-4 h-4 text-[var(--mz-action-accent)]" />{" "}
                      Configurar @ do Instagram
                    </Link>
                  </div>
                )}
              </motion.div>
            )}

            {evalFilter === "linkpage" && (
              !canAccessLinkpage ? (
                <div className="p-8 sm:p-12 rounded-3xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-center space-y-4">
                  <div className="w-14 h-14 rounded-2xl bg-amber-500/10 border border-amber-500/30 text-amber-400 mx-auto flex items-center justify-center">
                    <Lock className="w-7 h-7" />
                  </div>
                  <span className="text-[10px] font-bold uppercase tracking-[0.2em] text-amber-400 block">
                    Benefício Exclusivo · Plano Anual
                  </span>
                  <h3 className="font-abhaya text-2xl sm:text-3xl font-bold text-[var(--mz-text)]">
                    Sua Página e Subdomínio
                  </h3>
                  <p className="text-xs sm:text-sm text-[var(--mz-muted)] max-w-lg mx-auto leading-relaxed">
                    A criação da Página de Links com subdomínio próprio, texto personalizado e acompanhamento de cliques em tempo real é um benefício exclusivo dos clientes do Plano Anual.
                  </p>
                  <div className="pt-2">
                    <a
                      href="https://wa.me/5511999999999?text=Ol%C3%A1%2C%20gostaria%20de%20fazer%20o%20upgrade%20para%20o%20Plano%20Anual%20do%20Marco%20Zero"
                      target="_blank"
                      rel="noreferrer"
                      className="inline-flex items-center gap-2 px-6 py-3 rounded-full bg-[var(--mz-gold)] text-black font-bold text-xs hover:brightness-110 transition-all shadow-md"
                    >
                      <Compass className="w-4 h-4" />
                      <span>Fazer Upgrade para o Plano Anual</span>
                      <ArrowRight className="w-4 h-4" />
                    </a>
                  </div>
                </div>
              ) : (
              <motion.div
                key="channel-linkpage"
                initial={{ opacity: 0, y: 6 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -6 }}
                transition={{ duration: 0.2 }}
                className="space-y-7"
              >
                <div className="grid grid-cols-2 lg:grid-cols-4 divide-y lg:divide-y-0 lg:divide-x divide-[var(--mz-rule)] border-t border-b border-[var(--mz-rule)] py-6">
                  <div className="py-2 lg:pr-6">
                    <span className="text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-muted)] block">
                      Visualizações da Página
                    </span>
                    <p className="font-abhaya text-4xl sm:text-5xl font-bold text-[var(--mz-text)] mt-2 leading-none tabular-nums">
                      {Number(lpViews).toLocaleString("pt-BR")}
                    </p>
                    <span className="text-[11px] text-[var(--mz-muted)] mt-2 block">
                      Visitantes únicos na bio
                    </span>
                  </div>

                  <div className="py-2 lg:px-6">
                    <span className="text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-muted)] block">
                      Cliques em Botões
                    </span>
                    <p className="font-abhaya text-4xl sm:text-5xl font-bold text-[var(--mz-text)] mt-2 leading-none tabular-nums">
                      {Number(lpClicks).toLocaleString("pt-BR")}
                    </p>
                    <span className="text-[11px] text-[var(--mz-gold-text)] font-medium mt-2 block">
                      Ações de contato / oferta
                    </span>
                  </div>

                  <div className="py-2 lg:px-6">
                    <span className="text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-muted)] block">
                      Taxa de Conversão (CTR)
                    </span>
                    <p className="font-abhaya text-4xl sm:text-5xl font-bold text-[var(--mz-text)] mt-2 leading-none tabular-nums">
                      {lpCtr}
                    </p>
                    <span className="text-[11px] text-[var(--mz-muted)] mt-2 block">
                      Cliques por visita
                    </span>
                  </div>

                  <div className="py-2 lg:pl-6">
                    <span className="text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-muted)] block">
                      Status do Briefing
                    </span>
                    <p className="font-abhaya text-3xl sm:text-4xl font-bold text-[var(--mz-text)] mt-2 leading-none">
                      {hasSubmittedLinkPage ? "Enviado" : "Pendente"}
                    </p>
                    <span className="text-[11px] text-[var(--mz-gold-text)] font-medium mt-2 block">
                      {hasSubmittedLinkPage
                        ? "Materiais sincronizados"
                        : "Envie seus materiais"}
                    </span>
                  </div>
                </div>

                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                  <div>
                    <h4 className="font-abhaya text-xl font-bold text-[var(--mz-text)]">
                      {linkPageBriefing?.headline ||
                        lpData?.headline ||
                        "Estrutura da Minha Link Page"}
                    </h4>
                    <p className="text-xs text-[var(--mz-muted)] mt-0.5">
                      {linkPageBriefing?.bio ||
                        lpData?.bio ||
                        "Atualize os links, bio e materiais visuais sempre que lançar uma nova oferta."}
                    </p>
                  </div>

                  <div className="flex flex-wrap items-center gap-3 shrink-0">
                    <button
                      type="button"
                      onClick={() => setLinkPageModalOpen(true)}
                      className="mz-btn-primary inline-flex items-center gap-2 px-5 py-2.5 text-xs font-bold cursor-pointer"
                    >
                      <UploadCloud className="w-3.5 h-3.5 text-[var(--mz-action-accent)]" />
                      Editar Briefing & Anexos
                    </button>

                    {lpPublishedUrl && (
                      <a
                        href={lpPublishedUrl}
                        target="_blank"
                        rel="noreferrer"
                        className="mz-btn-secondary inline-flex items-center gap-1.5 px-4 py-2.5 text-xs font-semibold"
                      >
                        Ver Página Publicada{" "}
                        <ExternalLink className="w-3.5 h-3.5" />
                      </a>
                    )}
                  </div>
                </div>
              </motion.div>
              )
            )}

            {evalFilter === "funil" && (
              <motion.div
                key="channel-funil"
                initial={{ opacity: 0, y: 6 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -6 }}
                transition={{ duration: 0.2 }}
                className="grid grid-cols-1 lg:grid-cols-3 divide-y lg:divide-y-0 lg:divide-x divide-[var(--mz-rule)] border-t border-b border-[var(--mz-rule)] py-6"
              >
                <div className="py-2 lg:pr-8">
                  <span className="text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-gold-text)] block">
                    01 · Topo de Funil (Atração)
                  </span>
                  <p className="font-abhaya text-4xl sm:text-5xl font-bold text-[var(--mz-text)] mt-2 tabular-nums">
                    {igReach !== null
                      ? Number(igReach).toLocaleString("pt-BR")
                      : "—"}
                  </p>
                  <p className="text-xs text-[var(--mz-muted)] mt-2 leading-relaxed">
                    Pessoas alcançadas pelo Meu Instagram nos últimos 30 dias.
                  </p>
                </div>

                <div className="py-2 lg:px-8">
                  <span className="text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-gold-text)] block">
                    02 · Meio de Funil (Consideração)
                  </span>
                  <p className="font-abhaya text-4xl sm:text-5xl font-bold text-[var(--mz-text)] mt-2 tabular-nums">
                    {Number(lpViews).toLocaleString("pt-BR")}
                  </p>
                  <p className="text-xs text-[var(--mz-muted)] mt-2 leading-relaxed">
                    Visitantes que clicaram na bio e acessaram a Minha Link Page.
                  </p>
                </div>

                <div className="py-2 lg:pl-8">
                  <span className="text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-gold-text)] block">
                    03 · Fundo de Funil (Intenção Comercial)
                  </span>
                  <p className="font-abhaya text-4xl sm:text-5xl font-bold text-[var(--mz-text)] mt-2 tabular-nums">
                    {Number(lpClicks).toLocaleString("pt-BR")}
                  </p>
                  <p className="text-xs text-[var(--mz-muted)] mt-2 leading-relaxed">
                    Cliques diretos nos botões de oferta, aplicação ou WhatsApp (
                    {funnelData?.conversion_goal || "Conversão Direta"}).
                  </p>
                </div>
              </motion.div>
            )}
          </AnimatePresence>
        </Panel>
      </div>

      {/* =====================================================================
          3. DOSSIÊ ESTRATÉGICO INTERATIVO (Leitor com Scrubber Spring Physics)
          ===================================================================== */}
      <Panel variant="default">
        <SectionHead
          eyebrow="Inteligência Aplicada"
          title="Dossiê Estratégico: Como Melhorar Seu Negócio"
          subtitle={
            hasCompletedStudy
              ? "Navegue pelos 5 volumes do seu estudo e transforme cada diretriz em ação imediata."
              : "Disponível exclusivamente após o preenchimento do Formulário de Estudo e conclusão da análise."
          }
          right={
            hasCompletedStudy ? (
              <Badge tone="gold">5 Volumes Disponíveis</Badge>
            ) : hasSubmittedStudyForm ? (
              <Badge tone="steel">Em Processamento</Badge>
            ) : (
              <Badge tone="muted">Aguardando Formulário</Badge>
            )
          }
        />

        {!hasSubmittedStudyForm ? (
          <div className="py-10 px-7 rounded-[24px] bg-[var(--mz-subtle)] flex flex-col lg:flex-row lg:items-center justify-between gap-6">
            <div className="max-w-xl">
              <div className="flex items-center gap-2 text-[var(--mz-gold-text)] text-xs font-bold uppercase tracking-[0.16em] mb-2">
                <Lock className="w-3.5 h-3.5" /> Estudo Bloqueado
              </div>
              <h3 className="font-abhaya text-2xl sm:text-3xl font-bold text-[var(--mz-text)] leading-tight">
                Preencha o Formulário de Estudo para liberarmos seu diagnóstico
              </h3>
              <p className="text-xs sm:text-sm text-[var(--mz-muted)] mt-1.5 leading-relaxed">
                Para que o seu estudo seja fiel à realidade da sua empresa,
                precisamos que você preencha primeiro os dados de
                posicionamento, oferta, público-alvo e metas.
              </p>
            </div>

            <button
              type="button"
              onClick={() => setStudyModalOpen(true)}
              className="mz-btn-primary shrink-0 inline-flex items-center gap-2.5 px-6 py-3.5 text-xs font-bold uppercase tracking-[0.12em] cursor-pointer"
            >
              <FileText className="w-4 h-4 text-[var(--mz-action-accent)]" />
              <span>Preencher Formulário Agora</span>
              <ArrowRight className="w-4 h-4 text-[var(--mz-action-accent)]" />
            </button>
          </div>
        ) : !hasCompletedStudy ? (
          <div className="py-10 px-7 rounded-[24px] bg-[var(--mz-subtle)] flex flex-col lg:flex-row lg:items-center justify-between gap-6">
            <div className="max-w-xl">
              <div className="flex items-center gap-2 text-[var(--mz-gold-text)] text-xs font-bold uppercase tracking-[0.16em] mb-2">
                <Clock className="w-3.5 h-3.5" /> Em Estruturação
              </div>
              <h3 className="font-abhaya text-2xl sm:text-3xl font-bold text-[var(--mz-text)] leading-tight">
                Formulário recebido · Seu Estudo está em elaboração
              </h3>
              <p className="text-xs sm:text-sm text-[var(--mz-muted)] mt-1.5 leading-relaxed">
                Já recebemos os dados do seu negócio. Assim que os 5 volumes do
                seu estudo forem liberados, eles aparecerão aqui para leitura e
                execução.
              </p>
            </div>
            <button
              type="button"
              onClick={() => setStudyModalOpen(true)}
              className="mz-btn-secondary shrink-0 px-5 py-2.5 text-xs font-semibold cursor-pointer"
            >
              Revisar respostas enviadas
            </button>
          </div>
        ) : (
          <div className="space-y-8">
            {/* Scrubber Horizontal de Capítulos (Estilo Apple Books) */}
            <div className="flex items-center gap-2 p-1.5 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] overflow-x-auto no-scrollbar">
              {volumes.map((vol, idx) => {
                const isActive = idx === activeVolumeIdx;
                return (
                  <button
                    key={vol.id}
                    type="button"
                    onClick={() => setActiveVolumeIdx(idx)}
                    className={`relative z-10 flex-1 min-w-[170px] text-left px-4 py-3 rounded-xl transition-colors cursor-pointer ${
                      isActive
                        ? "text-[var(--mz-action-text)]"
                        : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
                    }`}
                  >
                    {isActive && (
                      <motion.span
                        layoutId="study-volume-scrubber"
                        transition={{
                          type: "spring",
                          stiffness: 420,
                          damping: 34,
                        }}
                        className="absolute inset-0 rounded-xl bg-[var(--mz-action-bg)] shadow-sm -z-10"
                      />
                    )}
                    <span
                      className={`text-[10px] font-bold uppercase tracking-[0.18em] block ${
                        isActive
                          ? "text-[var(--mz-action-accent)]"
                          : "text-[var(--mz-gold-text)]"
                      }`}
                    >
                      Volume {vol.roman}
                    </span>
                    <p className="font-abhaya text-base font-bold truncate mt-0.5">
                      {vol.title}
                    </p>
                  </button>
                );
              })}
            </div>

            {/* Página de Leitura Animada */}
            <AnimatePresence mode="wait">
              <motion.article
                key={currentVolume.id}
                initial={{ opacity: 0, y: 8 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -8 }}
                transition={{ duration: 0.24, ease: [0.16, 1, 0.3, 1] }}
                className="space-y-8 pt-2"
              >
                <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 lg:divide-x lg:divide-[var(--mz-rule)]">
                  {/* Coluna Esquerda: Tese Central do Volume */}
                  <div className="lg:col-span-7 space-y-4">
                    <span className="inline-flex items-center gap-1.5 text-[10px] font-bold uppercase tracking-[0.2em] text-[var(--mz-gold-text)]">
                      <BookOpen className="w-3.5 h-3.5" /> Volume{" "}
                      {currentVolume.roman} · Diagnóstico Central
                    </span>
                    <h3 className="font-abhaya text-3xl sm:text-4xl font-bold text-[var(--mz-text)] leading-tight">
                      {currentVolume.title}
                    </h3>
                    <p className="text-xs sm:text-sm text-[var(--mz-muted)]">
                      {currentVolume.subtitle}
                    </p>

                    <blockquote className="mt-4 font-abhaya text-2xl sm:text-[26px] text-[var(--mz-text)] leading-[1.35] border-l-2 border-[var(--mz-gold)] pl-5">
                      {currentVolume.summary}
                    </blockquote>

                    {currentVolume.fullText && (
                      <div className="text-sm text-[var(--mz-muted)] leading-relaxed whitespace-pre-line pt-2">
                        {currentVolume.fullText}
                      </div>
                    )}
                  </div>

                  {/* Coluna Direita: Pilares & Diretrizes Acionáveis */}
                  <div className="lg:col-span-5 lg:pl-8 space-y-6">
                    <div>
                      <h4 className="text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-muted)] mb-3">
                        Pontos-Chave deste Volume
                      </h4>
                      <div className="space-y-3">
                        {currentVolume.highlights.map((h, i) => (
                          <div key={i} className="flex items-start gap-3">
                            <span className="w-5 h-5 rounded-full bg-[var(--mz-gold-soft)] text-[var(--mz-gold-text)] font-abhaya font-bold text-xs flex items-center justify-center shrink-0 mt-0.5">
                              {i + 1}
                            </span>
                            <p className="text-xs sm:text-sm text-[var(--mz-text)] leading-relaxed font-medium">
                              {h}
                            </p>
                          </div>
                        ))}
                      </div>
                    </div>

                    <div className="pt-5 border-t border-[var(--mz-rule)]">
                      <h4 className="text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-gold-text)] mb-3">
                        Ações Práticas Recomendadas
                      </h4>
                      <div className="space-y-3">
                        {currentVolume.actionableSteps.map((step, i) => (
                          <div
                            key={i}
                            className="p-4 rounded-2xl bg-[var(--mz-subtle)] space-y-3"
                          >
                            <div>
                              <p className="text-xs sm:text-sm font-bold text-[var(--mz-text)] leading-snug">
                                {step.label}
                              </p>
                              <p className="text-[11px] text-[var(--mz-gold-text)] font-medium mt-1">
                                Impacto: {step.impact}
                              </p>
                            </div>
                            <Link
                              href={step.ctaHref}
                              className="mz-btn-primary inline-flex items-center gap-2 px-4 py-2 text-xs font-bold"
                            >
                              <PenTool className="w-3.5 h-3.5 text-[var(--mz-action-accent)]" />
                              <span>{step.ctaText}</span>
                            </Link>
                          </div>
                        ))}
                      </div>
                    </div>
                  </div>
                </div>
              </motion.article>
            </AnimatePresence>
          </div>
        )}
      </Panel>

      {/* POPUP 1: FORMULÁRIO DE ESTUDO */}
      <StudyFormModal
        isOpen={studyModalOpen}
        onClose={() => setStudyModalOpen(false)}
        onSuccess={() => {
          const updated = { ...(studyForm || {}), submitted: true };
          setStudyForm(updated);
          if (typeof window !== "undefined") {
            localStorage.setItem(
              "marco_zero_study_form_v1",
              JSON.stringify(updated)
            );
          }
          fetchAllBusinessData();
        }}
      />

      {/* POPUP 2: BRIEFING & MATERIAIS DA LINK PAGE */}
      <LinkPageBriefingModal
        isOpen={linkPageModalOpen}
        onClose={() => setLinkPageModalOpen(false)}
        onSuccess={() => {
          const updated = { ...(linkPageBriefing || {}), submitted: true };
          setLinkPageBriefing(updated);
          if (typeof window !== "undefined") {
            localStorage.setItem(
              "marco_zero_linkpage_briefing_v1",
              JSON.stringify(updated)
            );
          }
          fetchAllBusinessData();
        }}
      />
    </div>
  );
}
