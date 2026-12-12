"use client";

import React, { useState, useEffect, useCallback, useMemo } from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import {
  Compass,
  BookOpen,
  TrendingUp,
  Award,
  Search,
  Copy,
  Check,
  PenTool,
  X,
  ChevronDown,
  ChevronLeft,
  ChevronRight,
  CheckCircle2,
  Lock,
  Target,
  Clock,
  FileText,
  Send,
  RotateCw,
  UploadCloud,
  Instagram,
  Heart,
  MessageCircle,
  ArrowRight,
  Share2,
  Filter,
} from "lucide-react";
import { AnimatePresence, motion } from "framer-motion";
import { apiFetch } from "./api";
import { EmptyState, shortDate } from "./ui";
import { StudyFormModal } from "./StudyFormModal";
import { LinkPageBriefingModal } from "./LinkPageBriefingModal";
import { PrismaStudyPanel } from "./PrismaStudyPanel";
import { PrismaSuggestionsBanner } from "./PrismaSuggestionsBanner";

type ActiveSection = "missoes" | "dossie" | "canais" | "ativos";
type ChannelFilter = "instagram" | "linkpage" | "funil";

interface JourneyResource {
  title?: string;
  body?: string;
  example?: string;
  type?: string;
  url?: string;
  why_now?: string;
  what_to_do?: string;
  how_to_do?: string;
  deliverable?: string;
  completion_criteria_detail?: string;
  next_step_unlocks?: string;
}

interface JourneyMission {
  id: number;
  code: string;
  area?: string;
  title: string | null;
  summary: string | null;
  context?: string | null;
  instructions?: string[];
  resource?: JourneyResource;
  completion?: string | null;
  expected_result?: string | null;
  volume_ref?: string | null;
  status: string;
  week: number;
  estimated_minutes: number | null;
  checklist_state?: boolean[];
  completion_note?: string | null;
  evidence_url?: string | null;
  why_now?: string | null;
  what_to_do?: string | null;
  how_to_do?: string | null;
  deliverable?: string | null;
  completion_criteria_detail?: string | null;
  next_step_unlocks?: string | null;
  mission_role?: "principal" | "construcao" | "campo" | null;
  intensity_tier?: "essencial" | "regular" | "intensiva" | null;
  implementation_intention?: string | null;
}

interface JourneyPhase {
  month: number;
  name: string;
  focus: string;
  goal: string;
  state: "done" | "current" | "overdue" | "locked";
  unlock_date: string;
  done: number;
  total: number;
  percent: number;
  missions: JourneyMission[];
}

interface JourneyAsset {
  id: number;
  mission_id?: number;
  asset_type: string;
  title: string;
  content: string;
  version: number;
  created_at?: string;
}

interface JourneyResponse {
  current_month: number;
  current_week: number;
  day: number;
  overall: { done: number; total: number; percent: number };
  next_action: JourneyMission | null;
  phases: JourneyPhase[];
  assets?: JourneyAsset[];
  intensity_route?: "essencial" | "regular" | "intensiva";
  continuity_panel?: {
    month1_assets: { id: number; type: string; title: string; content_preview: string }[];
    month1_missions_completed: { code: string; title: string | null; completed_at: string | null; has_evidence: boolean }[];
    briefing_hypotheses: Record<string, string | null>;
    prisma_study: { id: number; completed_at: string | null; has_persona: boolean; has_competitors: boolean; has_positioning: boolean; has_editorial: boolean } | null;
    continuity_rule: string;
  };
  month_meta?: {
    theme?: string;
    subtitle?: string;
    central_objective: string[];
    decision_question: string;
    main_experiment: string;
    weekly_milestones: { week: number; name: string; title?: string; marco: string }[];
    before_after: { dimension: string; before: string; after: string }[];
    transfer_to_month_3: string[];
  } | null;
}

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

const AREA_LABEL: Record<string, string> = {
  fundacao: "Fundação & Presença",
  oferta: "Oferta & Posicionamento",
  persona: "Público & Voz do Cliente",
  copy: "Narrativa & Argumentação",
  editorial: "Sistema Editorial",
  ativacao: "Ativação Comercial",
  medicao: "Métricas & Escala",
  posicionamento: "Posicionamento & ERRC",
  autoridade: "Confiança & Provas",
  captacao: "Captação & Contatos",
  escala: "Descoberta & Escala",
  ciclo: "Otimização & Ciclo",
};

const MISSION_ROLE_SHORT: Record<string, string> = {
  principal: "Tarefa Principal",
  construcao: "Tarefa de Construção",
  campo: "Tarefa Prática",
};

const WEEK_TITLES: Record<number, string> = {
  1: "Fundação & Clareza",
  2: "Oferta & Provas",
  3: "Conteúdo & Ativação",
  4: "Medição & Escala",
};

const MONTH2_WEEK_TITLES: Record<number, string> = {
  1: "Direção · Investigação",
  2: "Descoberta · Voz Real",
  3: "Decisão · Alternativas e ERRC",
  4: "Aplicação · Mensagem e Teste",
};

const MONTH3_WEEK_TITLES: Record<number, string> = {
  1: "Arquitetura Editorial",
  2: "Identidade & Formatos",
  3: "Produção & Templates",
  4: "Aplicação & Sistema",
};

const MONTH4_WEEK_TITLES: Record<number, string> = {
  1: "Mapa de Descoberta",
  2: "Presença & Encontrabilidade",
  3: "Distribuição Contextual",
  4: "Origem & Mensuração",
};

const MONTH5_WEEK_TITLES: Record<number, string> = {
  1: "Diagnóstico da Jornada",
  2: "Fricções & Priorização",
  3: "Construção & Simplificação",
  4: "Validação & Decisão",
};

const MONTH6_WEEK_TITLES: Record<number, string> = {
  1: "Diagnóstico de Confiança",
  2: "Construção de Provas",
  3: "Aplicação Comercial",
  4: "Validação & Aprendizagem",
};

const MONTH7_WEEK_TITLES: Record<number, string> = {
  1: "Diagnóstico do Fluxo Comercial",
  2: "Organização do Pipeline",
  3: "Operação & Acompanhamento",
  4: "Análise de Perdas & Otimização",
};

const MONTH8_WEEK_TITLES: Record<number, string> = {
  1: "Diagnóstico da Oferta",
  2: "Redesenho & Arquitetura",
  3: "Experimentação Comercial",
  4: "Sustentabilidade & Decisão",
};

const MONTH9_WEEK_TITLES: Record<number, string> = {
  1: "Diagnóstico Pós-Compra",
  2: "Onboarding & Recursos de Apoio",
  3: "Operação, Suporte & Feedback",
  4: "Continuidade & Portão de Prontidão",
};

const MONTH10_WEEK_TITLES: Record<number, string> = {
  1: "Portão de Prontidão & Objetivos",
  2: "Hipótese & Cartão de Experimento",
  3: "Produção de Peças & Teste Controlado",
  4: "Funil Comercial, CAC & Decisão",
};

const MONTH11_WEEK_TITLES: Record<number, string> = {
  1: "Auditoria do Desempenho",
  2: "Replicação com Propósito",
  3: "Redução de Desperdícios",
  4: "Distribuição & Padronização",
};

const MONTH12_WEEK_TITLES: Record<number, string> = {
  1: "Histórico & Linha de Base",
  2: "Evidências & Interpretação",
  3: "Estratégia & Plano Ano 2",
  4: "Renovação do Sistema & Workspace",
};

const MONTH_WEEK_TITLES: Record<number, Record<number, string>> = {
  1: WEEK_TITLES,
  2: MONTH2_WEEK_TITLES,
  3: MONTH3_WEEK_TITLES,
  4: MONTH4_WEEK_TITLES,
  5: MONTH5_WEEK_TITLES,
  6: MONTH6_WEEK_TITLES,
  7: MONTH7_WEEK_TITLES,
  8: MONTH8_WEEK_TITLES,
  9: MONTH9_WEEK_TITLES,
  10: MONTH10_WEEK_TITLES,
  11: MONTH11_WEEK_TITLES,
  12: MONTH12_WEEK_TITLES,
};

const VOLUME_GUIDE: Record<
  string,
  {
    roman: string;
    title: string;
    summary: string;
    toolHref: string;
    toolLabel: string;
  }
> = {
  fundacao: {
    roman: "IV",
    title: "Volume IV · Página de Links e Conversão",
    summary:
      "Diretrizes para alinhar bio, promessa principal, provas reais e botão de ação único na sua página.",
    toolHref: "/dashboard/meu-negocio?modal=linkpage",
    toolLabel: "Dados da Página de Links",
  },
  oferta: {
    roman: "I",
    title: "Volume I · Posicionamento e Proposta",
    summary:
      "Estrutura da sua proposta de valor, método de trabalho e diferencial claro no seu mercado.",
    toolHref: "/dashboard/meu-negocio?modal=estudo",
    toolLabel: "Questionário do Negócio",
  },
  persona: {
    roman: "II",
    title: "Volume II · Psicologia do Comprador",
    summary:
      "Mapeamento das dores silenciosas, objeções recorrentes e critérios de decisão do cliente ideal.",
    toolHref: "/dashboard/conteudo",
    toolLabel: "Abrir Estúdio",
  },
  copy: {
    roman: "IV",
    title: "Volume IV · Narrativa & Conversão",
    summary:
      "Argumentos de conversão direta, clareza de proposta e condução para diagnóstico ou WhatsApp.",
    toolHref: "/dashboard/conteudo",
    toolLabel: "Abrir Estúdio",
  },
  editorial: {
    roman: "III",
    title: "Volume III · Arquitetura Editorial",
    summary:
      "Distribuição recomendada: 40% Atração (Tese), 40% Autoridade (Método & Bastidores) e 20% Oferta Direta.",
    toolHref: "/dashboard/conteudo",
    toolLabel: "Abrir Estúdio",
  },
  ativacao: {
    roman: "V",
    title: "Volume V · Rotina Comercial",
    summary:
      "Roteiros práticos de ativação de conversas, repescagem de oportunidades e fechamento.",
    toolHref: "/dashboard/projetos",
    toolLabel: "Abrir Projetos",
  },
  medicao: {
    roman: "V",
    title: "Volume V · Métricas & Escala",
    summary:
      "Consolidação dos formatos campeões de retenção, cliques na bio e geração de demanda qualificada.",
    toolHref: "/dashboard/projetos",
    toolLabel: "Abrir Projetos",
  },
};

function getRelativeWeek(missionWeek: number): number {
  return ((Math.max(1, missionWeek) - 1) % 4) + 1;
}

export function MeuNegocioTabs() {
  const searchParams = useSearchParams();

  // Seção ativa na barra horizontal
  const [activeSection, setActiveSection] = useState<ActiveSection>("missoes");
  const [showMonthSelector, setShowMonthSelector] = useState(false);

  // Subfiltros
  const [selectedMonth, setSelectedMonth] = useState<number | null>(null);
  const [dossieSubView, setDossieSubView] = useState<"prisma" | "volumes">("prisma");
  const [activeVolumeRoman, setActiveVolumeRoman] = useState<string>("I");
  const [channelFilter, setChannelFilter] =
    useState<ChannelFilter>("instagram");
  const [searchQuery, setSearchQuery] = useState("");
  const [assetPage, setAssetPage] = useState(0);

  // Dados reais do banco
  const [loading, setLoading] = useState(true);
  const [journeyData, setJourneyData] = useState<JourneyResponse | null>(null);
  const [portalStatus, setPortalStatus] = useState<any>(null);
  const [businessProfile, setBusinessProfile] = useState<any>(null);
  const [igMetrics, setIgMetrics] = useState<any>(null);
  const [igPosts, setIgPosts] = useState<any[]>([]);
  const [lpData, setLpData] = useState<any>(null);

  // Modais de Formulário (Estudo & Link Page)
  const [studyModalOpen, setStudyModalOpen] = useState(false);
  const [linkPageModalOpen, setLinkPageModalOpen] = useState(false);

  // Estado da Missão em Evidência no Centro (e Semanas 1 a 4 na Barra Vertical)
  const [inspectedMissionId, setInspectedMissionId] = useState<number | null>(
    null
  );
  const [expandedWeek, setExpandedWeek] = useState<number>(1);
  const [checklist, setChecklist] = useState<boolean[]>([]);
  const [savingChecklist, setSavingChecklist] = useState(false);
  const [deliveryNote, setDeliveryNote] = useState("");
  const [evidenceUrl, setEvidenceUrl] = useState("");
  const [submittingMission, setSubmittingMission] = useState(false);
  const [feedbackBanner, setFeedbackBanner] = useState<{
    type: "success" | "error";
    text: string;
  } | null>(null);

  // Estados de cópia rápida
  const [copiedId, setCopiedId] = useState<string | null>(null);

  const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

  useEffect(() => {
    const modal = searchParams?.get("modal");
    if (modal === "estudo") setStudyModalOpen(true);
    if (modal === "linkpage") setLinkPageModalOpen(true);
  }, [searchParams]);

  const fetchAllData = useCallback(async () => {
    setLoading(true);
    const token =
      typeof window !== "undefined"
        ? localStorage.getItem("orion_token") ||
          sessionStorage.getItem("orion_token")
        : null;
    const headers: Record<string, string> = token
      ? { Authorization: `Bearer ${token}` }
      : {};

    try {
      const [journeyRes, statusRes, bpRes, igRes, postsRes, lpRes] =
        await Promise.allSettled([
          fetch(`${API_URL}/api/central/journey`, { headers }),
          fetch(`${API_URL}/api/client-portal/status`, { headers }),
          fetch(`${API_URL}/api/business-memory/business-profile`, { headers }),
          fetch(`${API_URL}/api/instagram/metrics`, { headers }),
          fetch(`${API_URL}/api/instagram/posts?limit=6`, { headers }),
          fetch(`${API_URL}/api/client-portal/linkpage/stats`, { headers }),
        ]);

      if (journeyRes.status === "fulfilled" && journeyRes.value.ok) {
        setJourneyData(await journeyRes.value.json());
      }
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
    } catch {
      // Silencioso
    } finally {
      setLoading(false);
    }
  }, [API_URL]);

  useEffect(() => {
    fetchAllData();
  }, [fetchAllData]);

  const handleCopy = (id: string, text: string) => {
    if (typeof navigator !== "undefined" && navigator.clipboard && text) {
      navigator.clipboard.writeText(text);
      setCopiedId(id);
      setTimeout(() => setCopiedId(null), 1800);
    }
  };

  // Etapa ativa (Mês 1..12)
  const activeMonthNumber = selectedMonth ?? journeyData?.current_month ?? 1;
  const activePhase: JourneyPhase | null = useMemo(() => {
    if (!journeyData?.phases?.length) return null;
    return (
      journeyData.phases.find((p) => p.month === activeMonthNumber) ||
      journeyData.phases[0]
    );
  }, [journeyData, activeMonthNumber]);

  // Lista sequencial ordenada das missões do mês ativo (Semanas 1 a 4)
  const orderedMissions: JourneyMission[] = useMemo(() => {
    if (!activePhase) return [];
    const roleWeight: Record<string, number> = { principal: 1, construcao: 2, campo: 3 };
    return [...activePhase.missions].sort((a, b) => {
      if (a.week !== b.week) return a.week - b.week;
      const rwA = roleWeight[a.mission_role || ""] || 9;
      const rwB = roleWeight[b.mission_role || ""] || 9;
      if (rwA !== rwB) return rwA - rwB;
      return a.code.localeCompare(b.code, undefined, { numeric: true });
    });
  }, [activePhase]);

  // Índice da "Missão da Vez" (primeira missão ainda não concluída na sequência)
  const currentMissionIndex = useMemo(() => {
    if (orderedMissions.length === 0) return -1;
    const idx = orderedMissions.findIndex((m) => m.status !== "DONE");
    return idx === -1 ? orderedMissions.length - 1 : idx;
  }, [orderedMissions]);

  const currentUnlockedMission =
    currentMissionIndex >= 0 ? orderedMissions[currentMissionIndex] : null;

  // Missão atualmente exibida no centro (por padrão é a Missão da Vez)
  const activeCenterIndex = useMemo(() => {
    if (orderedMissions.length === 0) return -1;
    if (inspectedMissionId !== null) {
      const foundIdx = orderedMissions.findIndex(
        (m) => m.id === inspectedMissionId
      );
      if (foundIdx !== -1) return foundIdx;
    }
    return currentMissionIndex;
  }, [orderedMissions, inspectedMissionId, currentMissionIndex]);

  const centerMission =
    activeCenterIndex >= 0 ? orderedMissions[activeCenterIndex] : null;

  // Regra de pré-requisito estrita:
  // Uma missão futura pode ser visualizada ("Ver Próxima"), mas não pode ser realizada sem concluir a anterior.
  const isPhaseLocked = activePhase?.state === "locked";
  const isLockedByPrerequisite =
    isPhaseLocked ||
    (activeCenterIndex > currentMissionIndex && currentMissionIndex !== -1);
  const prerequisiteMission =
    activeCenterIndex > 0 ? orderedMissions[currentMissionIndex] : null;

  // Agrupamento das missões nas 4 Semanas da Etapa para a Barra Vertical
  const weeksData = useMemo(() => {
    return [1, 2, 3, 4].map((wNum) => {
      const items = orderedMissions.filter(
        (m) => getRelativeWeek(m.week) === wNum
      );
      const doneCount = items.filter((m) => m.status === "DONE").length;
      const hasCurrent = items.some((m) => m.id === currentUnlockedMission?.id);
      const isWeekDone = items.length > 0 && doneCount === items.length;
      const firstGlobalIdx =
        items.length > 0
          ? orderedMissions.findIndex((m) => m.id === items[0].id)
          : 999;
      const isWeekLocked =
        isPhaseLocked ||
        (items.length > 0 && firstGlobalIdx > currentMissionIndex);

      return {
        weekNumber: wNum,
        title:
          MONTH_WEEK_TITLES[activePhase?.month || 1]?.[wNum] ||
          WEEK_TITLES[wNum] ||
          `Semana ${wNum}`,
        missions: items,
        doneCount,
        totalCount: items.length,
        hasCurrent,
        isWeekDone,
        isWeekLocked,
      };
    });
  }, [
    orderedMissions,
    currentUnlockedMission?.id,
    currentMissionIndex,
    isPhaseLocked,
  ]);

  // Mantém a semana da missão inspecionada aberta na barra vertical
  useEffect(() => {
    if (centerMission) {
      setExpandedWeek(getRelativeWeek(centerMission.week));
    }
  }, [centerMission?.id]);

  // Sincroniza checklist e campos quando a missão do centro muda
  useEffect(() => {
    if (!centerMission) return;
    const stepsCount = centerMission.instructions?.length || 0;
    const saved = Array.isArray(centerMission.checklist_state)
      ? centerMission.checklist_state
      : [];
    setChecklist(
      Array.from({ length: stepsCount }, (_, i) => Boolean(saved[i]))
    );
    setDeliveryNote(centerMission.completion_note || "");
    setEvidenceUrl(centerMission.evidence_url || "");
  }, [centerMission?.id]);

  // Volumes do Dossiê Estratégico com dados reais do banco
  const studyVolumes: StudyVolume[] = useMemo(() => {
    const brand =
      businessProfile?.brand_name ||
      portalStatus?.project_name ||
      portalStatus?.client_name ||
      "Sua Marca";
    const niche =
      businessProfile?.niche ||
      portalStatus?.niche ||
      "Mercado & Autoridade";
    const audience =
      businessProfile?.target_buyer_role ||
      "Decisores e clientes que valorizam método claro, atendimento estruturado e confiança.";
    const offer =
      businessProfile?.flagship_offer_name ||
      businessProfile?.core_promise ||
      portalStatus?.strategy_summary?.promise ||
      "Oferta principal estruturada para converter autoridade em demanda qualificada.";
    const diff =
      businessProfile?.unique_mechanism ||
      portalStatus?.strategy_summary?.positioning ||
      "Método autoral aliado a diagnóstico preciso e entrega comprovada.";
    const goals =
      businessProfile?.core_desire ||
      "Previsibilidade de novos clientes qualificados e posicionamento claro.";

    const backendVolumes = portalStatus?.volumes || {};

    return [
      {
        id: "vol-1",
        roman: "I",
        title: "Posicionamento e Proposta de Valor",
        subtitle: `Como ${brand} deve se destacar com clareza em ${niche}`,
        summary:
          backendVolumes?.v1?.summary ||
          `Seu diferencial competitivo ("${diff}") deve ser a base de toda comunicação da ${brand}. O comprador não busca apenas execução técnica: busca a segurança de quem demonstra método claro.`,
        highlights: [
          `Proposta Principal: ${offer}`,
          `Diferencial de Trabalho: ${diff}`,
          `Meta Prioritária: ${goals}`,
        ],
        actionableSteps: [
          {
            label:
              "Publicar um conteúdo de apresentação explicando sua proposta e método de trabalho",
            impact: "Eleva a percepção de valor imediata",
            ctaHref: `/dashboard/conteudo?pauta=${encodeURIComponent(
              `Posicionamento: Como a ${brand} trabalha em ${niche}`
            )}`,
            ctaText: "Abrir no Estúdio",
          },
          {
            label:
              "Alinhar o título da sua Página de Links com a promessa principal do estudo",
            impact: "Aumenta a conversão de visitantes do perfil",
            ctaHref: "/dashboard/meu-negocio?modal=linkpage",
            ctaText: "Dados da Página de Links",
          },
        ],
        fullText: backendVolumes?.v1?.content || undefined,
      },
      {
        id: "vol-2",
        roman: "II",
        title: "Psicologia do Comprador & Objeções",
        subtitle: "Mapeamento de dores, objeções silenciosas e gatilhos de decisão",
        summary:
          backendVolumes?.v2?.summary ||
          `Perfil prioritário mapeado para ${brand}: ${audience}. Esse perfil rejeita promessas genéricas e responde fortemente a diagnósticos específicos e clareza sobre os próximos passos.`,
        highlights: [
          `Público Prioritário: ${audience}`,
          `Objeção Central: ${
            businessProfile?.sales_objection ||
            "Será que funciona para o meu cenário específico?"
          }`,
          "Gatilho de confiança: Demonstração de bastidores e critérios técnicos",
        ],
        actionableSteps: [
          {
            label:
              "Criar sequência de conteúdo quebrando as 3 maiores objeções do cliente ideal",
            impact: "Destrava leads indecisos no Direct e WhatsApp",
            ctaHref: `/dashboard/conteudo?pauta=${encodeURIComponent(
              `Os 3 erros silenciosos que impedem resultados reais em ${niche}`
            )}`,
            ctaText: "Gerar Roteiro",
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
          `Para evitar estagnação de alcance na ${brand}, sua linha editorial deve operar na proporção 40% Atração (Reels de tese), 40% Autoridade Profunda (Carrosséis de método e provas) e 20% Oferta Direta.`,
        highlights: [
          "Pilar 1 (40%): Visão de Mercado & Contraste — atrai novos seguidores qualificados",
          "Pilar 2 (40%): Método, Bastidores & Estudos de Caso — constrói confiança",
          "Pilar 3 (20%): Chamada para Diagnóstico / Link Page — converte audiência em cliente",
        ],
        actionableSteps: [
          {
            label:
              "Organizar as próximas entregas da semana no quadro de Projetos",
            impact: "Garante consistência sem improviso diário",
            ctaHref: "/dashboard/projetos",
            ctaText: "Abrir Projetos",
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
        title: "Canais de Conversão e Página de Links",
        subtitle: "Transformando atenção do Instagram em oportunidades comerciais",
        summary:
          backendVolumes?.v4?.summary ||
          `A página oficial da ${brand} deve funcionar como um filtro direto de conversão para "${offer}". Cada clique vindo da bio precisa encontrar provas reais, clareza de proposta e um botão de ação único.`,
        highlights: [
          "Topo da página: Promessa clara + Foto profissional + Botão principal para WhatsApp",
          "Bloco de Prova: Números, depoimentos ou resultados concretos",
          "Sem distrações: Foco total na ação comercial prioritária",
        ],
        actionableSteps: [
          {
            label:
              "Atualizar materiais, fotos e links prioritários da Página de Links",
            impact: "Eleva a taxa de clique (CTR) da bio",
            ctaHref: "/dashboard/meu-negocio?modal=linkpage",
            ctaText: "Dados da Página de Links",
          },
        ],
        fullText: backendVolumes?.v4?.content || undefined,
      },
      {
        id: "vol-5",
        roman: "V",
        title: "Plano de Crescimento & Escala Previsível",
        subtitle: "Alavancas práticas para escalar resultados com previsibilidade",
        summary:
          backendVolumes?.v5?.summary ||
          `Foco trimestral da ${brand}: ${goals}. A consistência de execução combinada à leitura semanal das métricas do Instagram e da Link Page sustenta a geração contínua de demanda.`,
        highlights: [
          "Mês 1: Fundação de posicionamento, página no ar e tração inicial",
          "Meses 2 a 6: Repetição dos formatos campeões de retenção e salvamentos",
          "Meses 7 a 12: Escala comercial, prova social acumulada e domínio do nicho",
        ],
        actionableSteps: [
          {
            label: "Executar a pauta prioritária da semana no Estúdio de Conteúdo",
            impact: "Mantém o ritmo semanal ativo",
            ctaHref: "/dashboard/conteudo",
            ctaText: "Ir para o Estúdio",
          },
        ],
        fullText: backendVolumes?.v5?.content || undefined,
      },
    ];
  }, [businessProfile, portalStatus]);

  const currentVolume = useMemo(() => {
    return (
      studyVolumes.find((v) => v.roman === activeVolumeRoman) || studyVolumes[0]
    );
  }, [studyVolumes, activeVolumeRoman]);

  // Ativos consolidados filtrados
  const filteredAssets = useMemo(() => {
    const list = journeyData?.assets || [];
    if (!searchQuery.trim()) return list;
    const q = searchQuery.toLowerCase();
    return list.filter(
      (a) =>
        a.title.toLowerCase().includes(q) ||
        a.content.toLowerCase().includes(q) ||
        a.asset_type.toLowerCase().includes(q)
    );
  }, [journeyData?.assets, searchQuery]);

  const ASSETS_PER_PAGE = 8;
  const totalAssetPages = Math.max(
    1,
    Math.ceil(filteredAssets.length / ASSETS_PER_PAGE)
  );
  const visibleAssets = filteredAssets.slice(
    assetPage * ASSETS_PER_PAGE,
    (assetPage + 1) * ASSETS_PER_PAGE
  );

  // Handlers de interação com a Missão em Evidência no Centro
  const handleToggleStep = async (idx: number) => {
    if (
      !centerMission ||
      centerMission.status === "DONE" ||
      isLockedByPrerequisite
    ) {
      return;
    }
    const next = [...checklist];
    next[idx] = !next[idx];
    setChecklist(next);
    setSavingChecklist(true);
    try {
      await apiFetch(`/api/central/missions/${centerMission.id}/checklist`, {
        method: "PATCH",
        body: JSON.stringify({ checklist: next }),
      });
    } catch {
      // mantém estado otimista
    } finally {
      setSavingChecklist(false);
    }
  };

  const handleCompleteMission = async (e: React.FormEvent) => {
    e.preventDefault();
    if (
      !centerMission ||
      centerMission.status === "DONE" ||
      isLockedByPrerequisite
    ) {
      return;
    }

    const instructions = centerMission.instructions || [];
    const checkedCount = checklist.filter(Boolean).length;
    const hasCheckedAny = checklist.some(Boolean);
    const finalNote =
      deliveryNote.trim() ||
      (hasCheckedAny
        ? `Tarefas executadas (${checkedCount}/${instructions.length} passos concluídos).`
        : "");

    if (!finalNote && !evidenceUrl.trim()) {
      setFeedbackBanner({
        type: "error",
        text: "Marque os passos ao lado ou descreva sua entrega para concluir e liberar a próxima missão.",
      });
      return;
    }

    setSubmittingMission(true);
    setFeedbackBanner(null);

    try {
      if (!hasCheckedAny && instructions.length > 0) {
        const allTrue = instructions.map(() => true);
        setChecklist(allTrue);
        await apiFetch(`/api/central/missions/${centerMission.id}/checklist`, {
          method: "PATCH",
          body: JSON.stringify({ checklist: allTrue }),
        }).catch(() => {});
      }

      await apiFetch(`/api/central/missions/${centerMission.id}/complete`, {
        method: "POST",
        body: JSON.stringify({
          note: finalNote,
          evidence_url: evidenceUrl.trim(),
          create_asset: true,
          asset_title: centerMission.title || "Entrega Consolidada",
          asset_content: finalNote || evidenceUrl.trim(),
        }),
      });

      const nextMission = orderedMissions[activeCenterIndex + 1] || null;
      setFeedbackBanner({
        type: "success",
        text: nextMission
          ? `Tarefa concluída! Próxima liberada: "${nextMission.title}".`
          : `Tarefa "${centerMission.title}" concluída com sucesso!`,
      });
      setInspectedMissionId(nextMission ? nextMission.id : null);
      setDeliveryNote("");
      setEvidenceUrl("");
      await fetchAllData();
    } catch (err: any) {
      setFeedbackBanner({
        type: "error",
        text:
          err?.message ||
          "Não foi possível registrar a entrega. Tente novamente.",
      });
    } finally {
      setSubmittingMission(false);
    }
  };

  // Métricas dos Canais
  const igFollowers =
    igMetrics?.followers_count ??
    igMetrics?.followers ??
    portalStatus?.metrics?.followers ??
    businessProfile?.instagram_real?.followers ??
    null;
  const igEngagement =
    igMetrics?.engagement_rate ??
    portalStatus?.metrics?.engagement_rate ??
    businessProfile?.instagram_real?.engagement_rate ??
    null;
  const igReach =
    igMetrics?.reach_30d ??
    igMetrics?.reach ??
    portalStatus?.metrics?.reach_30d ??
    null;
  const igProfileViews =
    igMetrics?.profile_views ??
    portalStatus?.metrics?.profile_views ??
    businessProfile?.instagram_real?.posts_count ??
    null;
  const igFullName =
    businessProfile?.instagram_real?.full_name ||
    igMetrics?.full_name ||
    businessProfile?.brand_name ||
    portalStatus?.project_name ||
    "Seu Perfil";
  const igHandle =
    businessProfile?.instagram_handle ||
    igMetrics?.username ||
    portalStatus?.social_handle ||
    "";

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

  const activeGuide =
    VOLUME_GUIDE[centerMission?.area || "fundacao"] || VOLUME_GUIDE.fundacao;

  return (
    <div className="-mt-3 -mb-20 lg:h-[calc(100dvh-156px)] lg:overflow-hidden flex flex-col gap-3.5">
      {/* =====================================================================
          LINHA 1: TÍTULO E SUBHEAD DEDICADOS (IDÊNTICO À BIBLIOTECA)
          ===================================================================== */}
      <div className="shrink-0 flex flex-col sm:flex-row sm:items-end justify-between gap-2">
        <div>
          <h1 className="font-abhaya text-3xl sm:text-4xl font-bold text-[var(--mz-text)] tracking-tight leading-none">
            Meu Negócio
          </h1>
          <p className="text-xs text-[var(--mz-muted)] mt-1.5 max-w-2xl leading-relaxed">
            Seu plano de ação semanal, estudo completo do negócio, entregas salvas e métricas reais dos seus canais.
          </p>
        </div>
      </div>

      {/* PROPOSTAS DO PRISMA PARA MEU NEGÓCIO */}
      <PrismaSuggestionsBanner onUpdated={fetchAllData} />

      {/* =====================================================================
          LINHA 2: MENU HORIZONTAL EM LINHA SEPARADA (IDÊNTICO À BIBLIOTECA)
          ===================================================================== */}
      <div className="shrink-0 space-y-2 relative z-20">
        <div className="flex flex-wrap lg:flex-nowrap items-center gap-2 sm:gap-2.5 w-full">
          {/* LADO ESQUERDO: OS 4 BOTÕES DE SEÇÃO */}
          <div className="flex items-center gap-2 shrink-0 flex-wrap sm:flex-nowrap">
            {/* BOTÃO 1: MISSÕES DA ETAPA */}
            <button
              type="button"
              onClick={() => {
                if (activeSection !== "missoes") {
                  setActiveSection("missoes");
                } else {
                  setShowMonthSelector((prev) => !prev);
                }
              }}
              className={`inline-flex items-center gap-2 px-4 py-2 rounded-full text-xs font-semibold border transition-all cursor-pointer whitespace-nowrap shrink-0 ${
                activeSection === "missoes"
                  ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] border-[var(--mz-action-bg)] shadow-xs"
                  : "bg-[var(--mz-subtle)] text-[var(--mz-text)] border-[var(--mz-rule)] hover:border-[var(--mz-gold)]"
              }`}
            >
              <Compass
                className={`w-3.5 h-3.5 ${
                  activeSection === "missoes"
                    ? "text-[var(--mz-action-accent)]"
                    : "text-[var(--mz-gold-text)]"
                }`}
              />
              <span>
                {activePhase
                  ? `Mês ${activePhase.month} · ${activePhase.name}`
                  : "Plano de Ação"}
              </span>
              {activePhase && (
                <span
                  className={`text-[10px] px-1.5 py-0.2 rounded-full font-bold ${
                    activeSection === "missoes"
                      ? "bg-white/20 text-[var(--mz-action-text)]"
                      : "bg-[var(--mz-surface-solid)] text-[var(--mz-gold-text)]"
                  }`}
                >
                  {activePhase.done}/{activePhase.total}
                </span>
              )}
              <ChevronDown
                className={`w-3 h-3 transition-transform duration-200 ${
                  showMonthSelector && activeSection === "missoes"
                    ? "rotate-180"
                    : ""
                }`}
              />
            </button>

            {/* BOTÃO 2: DOSSIÊ ESTRATÉGICO (5 VOLUMES) */}
            <button
              type="button"
              onClick={() => {
                setActiveSection("dossie");
                setShowMonthSelector(false);
              }}
              className={`inline-flex items-center gap-2 px-4 py-2 rounded-full text-xs font-semibold border transition-all cursor-pointer whitespace-nowrap shrink-0 ${
                activeSection === "dossie"
                  ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] border-[var(--mz-action-bg)] shadow-xs"
                  : "bg-[var(--mz-subtle)] text-[var(--mz-text)] border-[var(--mz-rule)] hover:border-[var(--mz-gold)]"
              }`}
            >
              <BookOpen
                className={`w-3.5 h-3.5 ${
                  activeSection === "dossie"
                    ? "text-[var(--mz-action-accent)]"
                    : "text-[var(--mz-gold-text)]"
                }`}
              />
              <span>Estudo do Negócio</span>
              <span
                className={`text-[10px] px-1.5 py-0.2 rounded-full font-bold ${
                  activeSection === "dossie"
                    ? "bg-white/20 text-[var(--mz-action-text)]"
                    : "bg-[var(--mz-surface-solid)] text-[var(--mz-gold-text)]"
                }`}
              >
                5
              </span>
            </button>

            {/* BOTÃO 3: CANAIS & TELEMETRIA */}
            <button
              type="button"
              onClick={() => {
                setActiveSection("canais");
                setShowMonthSelector(false);
              }}
              className={`inline-flex items-center gap-2 px-4 py-2 rounded-full text-xs font-semibold border transition-all cursor-pointer whitespace-nowrap shrink-0 ${
                activeSection === "canais"
                  ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] border-[var(--mz-action-bg)] shadow-xs"
                  : "bg-[var(--mz-subtle)] text-[var(--mz-text)] border-[var(--mz-rule)] hover:border-[var(--mz-gold)]"
              }`}
            >
              <TrendingUp
                className={`w-3.5 h-3.5 ${
                  activeSection === "canais"
                    ? "text-[var(--mz-action-accent)]"
                    : "text-[var(--mz-gold-text)]"
                }`}
              />
              <span>Canais e Métricas</span>
            </button>

            {/* BOTÃO 4: ATIVOS ENTREGUES */}
            <button
              type="button"
              onClick={() => {
                setActiveSection("ativos");
                setShowMonthSelector(false);
              }}
              className={`inline-flex items-center gap-1.5 px-3.5 py-2 rounded-full text-xs font-semibold border transition-all cursor-pointer whitespace-nowrap shrink-0 ${
                activeSection === "ativos"
                  ? "bg-[var(--mz-gold)] text-[#090909] border-[var(--mz-gold)] font-bold shadow-xs"
                  : "bg-[var(--mz-subtle)] text-[var(--mz-text)] border-[var(--mz-rule)] hover:border-[var(--mz-gold)]"
              }`}
            >
              <Award
                className={`w-3.5 h-3.5 ${
                  activeSection === "ativos"
                    ? "text-[#090909]"
                    : "text-[var(--mz-gold-text)]"
                }`}
              />
              <span>Entregas Salvas</span>
              <span className="text-[10px] px-1.5 py-0.2 rounded-full bg-black/10 dark:bg-white/10 font-bold">
                {journeyData?.assets?.length ?? 0}
              </span>
            </button>
          </div>

          {/* CENTRO: BARRA DE PESQUISA (OCUPA TODO O ESPAÇO VAZIO DA HORIZONTAL) */}
          <div className="relative flex-1 min-w-[200px] w-full">
            <Search className="w-3.5 h-3.5 text-[var(--mz-muted)] absolute left-3.5 top-1/2 -translate-y-1/2 pointer-events-none" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => {
                setSearchQuery(e.target.value);
                setAssetPage(0);
              }}
              placeholder="Filtrar rapidamente..."
              className="w-full rounded-full bg-[var(--mz-subtle)] border border-[var(--mz-rule)] pl-9 pr-8 py-2 text-xs text-[var(--mz-text)] placeholder:text-[var(--mz-muted)] focus:outline-none focus:border-[var(--mz-gold)] transition-colors"
            />
            {searchQuery && (
              <button
                type="button"
                onClick={() => setSearchQuery("")}
                className="absolute right-3 top-1/2 -translate-y-1/2 text-[var(--mz-muted)] hover:text-[var(--mz-text)] cursor-pointer"
              >
                <X className="w-3.5 h-3.5" />
              </button>
            )}
          </div>

          {/* LADO DIREITO: BOTÕES DE FUNDAÇÃO */}
          <div className="flex items-center gap-2 shrink-0">
            <button
              type="button"
              onClick={() => setStudyModalOpen(true)}
              className="mz-btn-primary inline-flex items-center gap-1.5 px-3.5 py-2 text-xs font-bold uppercase tracking-wider cursor-pointer shrink-0"
              title="Preencher ou atualizar Formulário de Estudo"
            >
              <FileText className="w-3.5 h-3.5 text-[var(--mz-action-accent)]" />
              <span>Estudo</span>
            </button>

            <button
              type="button"
              onClick={() => setLinkPageModalOpen(true)}
              className="mz-btn-secondary inline-flex items-center gap-1.5 px-3.5 py-2 text-xs font-semibold cursor-pointer shrink-0"
              title="Dados e Materiais da Página de Links"
            >
              <UploadCloud className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
              <span>Página de Links</span>
            </button>
          </div>
        </div>

        {/* SELETOR COMPACTO DE MÊS (QUANDO ABERTO) */}
        <AnimatePresence>
          {showMonthSelector && activeSection === "missoes" && journeyData && (
            <motion.div
              initial={{ opacity: 0, height: 0 }}
              animate={{ opacity: 1, height: "auto" }}
              exit={{ opacity: 0, height: 0 }}
              transition={{ duration: 0.15 }}
              className="overflow-hidden"
            >
              <div className="flex items-center gap-1.5 overflow-x-auto no-scrollbar pb-1">
                <span className="text-[10px] font-bold uppercase tracking-[0.14em] text-[var(--mz-gold-text)] shrink-0 mr-1">
                  Etapas (12 Meses):
                </span>
                {journeyData.phases.map((ph) => {
                  const isSelected = ph.month === activePhase?.month;
                  return (
                    <button
                      key={ph.month}
                      type="button"
                      onClick={() => {
                        setSelectedMonth(ph.month);
                        setInspectedMissionId(null);
                        setShowMonthSelector(false);
                      }}
                      className={`px-2.5 py-1 rounded-full text-[11px] font-medium transition-all cursor-pointer whitespace-nowrap shrink-0 flex items-center gap-1 ${
                        isSelected
                          ? "bg-[var(--mz-gold)] text-[#090909] font-bold"
                          : "bg-[var(--mz-subtle)] text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
                      }`}
                    >
                      <span>
                        Mês {ph.month} · {ph.name}
                      </span>
                      <span className="text-[9px] opacity-80">
                        ({ph.done}/{ph.total})
                      </span>
                    </button>
                  );
                })}
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      {/* =====================================================================
          PALCO PRINCIPAL ZERO-SCROLL (OCUPA EXATAMENTE A ALTURA DISPONÍVEL)
          ===================================================================== */}
      {loading ? (
        <div className="flex-1 mz-stage flex items-center justify-center text-xs text-[var(--mz-muted)] animate-pulse">
          Sincronizando dados reais do negócio, semanas e dossiê estratégico...
        </div>
      ) : activeSection === "missoes" ? (
        /* =================================================================
           SEÇÃO 1: COCKPIT ZERO-SCROLL DE 3 COLUNAS
           [Coluna 1 (3 cols): Barra Vertical Semanas 1 a 4]
           [Coluna 2 (5 cols): Missão da Vez em Evidência + Passos]
           [Coluna 3 (4 cols): Material de Apoio + Entrega Imediata]
           ================================================================= */
        <div className="flex-1 min-h-0 grid grid-cols-1 lg:grid-cols-12 gap-3.5 items-stretch">
          {/* COLUNA 1 (3 COLUNAS): BARRA VERTICAL DAS SEMANAS 1 A 4 */}
          <aside className="lg:col-span-3 mz-stage p-3.5 flex flex-col justify-between min-h-0">
            <div className="space-y-2.5 min-h-0 flex flex-col flex-1">
              {/* Cabeçalho da Barra Vertical */}
              <div className="pb-2 border-b border-[var(--mz-rule-subtle)] flex items-center justify-between gap-2 shrink-0">
                <div>
                  <span className="text-[9px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)] block">
                    {activePhase
                      ? `Mês ${activePhase.month} · ${activePhase.name}`
                      : "Trilha Sequencial"}
                  </span>
                  <h2 className="font-abhaya text-xl font-bold text-[var(--mz-text)] leading-none mt-0.5">
                    Semanas 1 a 4
                  </h2>
                </div>
                {activePhase && (
                  <span className="px-2 py-0.5 rounded-full bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-[10px] font-bold text-[var(--mz-gold-text)] tabular-nums">
                    {activePhase.done}/{activePhase.total}
                  </span>
                )}
              </div>

              {/* Lista das 4 Semanas */}
              <div className="space-y-1.5 flex-1 min-h-0 flex flex-col justify-start">
                {weeksData.map((w) => {
                  const isOpen = expandedWeek === w.weekNumber;
                  return (
                    <div
                      key={w.weekNumber}
                      className={`rounded-xl border transition-all overflow-hidden ${
                        w.hasCurrent
                          ? "border-[var(--mz-gold)]/60 bg-[var(--mz-subtle)]/50"
                          : "border-[var(--mz-rule)] bg-[var(--mz-subtle)]/20"
                      }`}
                    >
                      <button
                        type="button"
                        onClick={() =>
                          setExpandedWeek((prev) =>
                            prev === w.weekNumber ? 0 : w.weekNumber
                          )
                        }
                        className="w-full px-3 py-2 flex items-center justify-between gap-2 text-left cursor-pointer hover:bg-[var(--mz-subtle)]/60 transition-colors"
                      >
                        <div className="flex items-center gap-2.5 min-w-0">
                          <span
                            className={`w-6 h-6 rounded-full flex items-center justify-center text-[11px] font-bold shrink-0 ${
                              w.isWeekDone
                                ? "bg-[var(--mz-gold)] text-[#090909]"
                                : w.hasCurrent
                                ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-accent)] border border-[var(--mz-gold)]"
                                : "bg-[var(--mz-surface)] text-[var(--mz-muted)] border border-[var(--mz-rule)]"
                            }`}
                          >
                            {w.isWeekDone ? (
                              <Check className="w-3 h-3 stroke-[2.5]" />
                            ) : w.isWeekLocked ? (
                              <Lock className="w-2.5 h-2.5" />
                            ) : (
                              w.weekNumber
                            )}
                          </span>
                          <div className="min-w-0">
                            <span className="text-[9px] font-bold uppercase tracking-[0.14em] text-[var(--mz-gold-text)] block leading-none">
                              Semana 0{w.weekNumber}
                            </span>
                            <p className="text-xs font-bold text-[var(--mz-text)] truncate mt-0.5">
                              {w.title}
                            </p>
                          </div>
                        </div>

                        <div className="flex items-center gap-1.5 shrink-0">
                          <span className="text-[10px] font-bold text-[var(--mz-muted)] tabular-nums">
                            {w.doneCount}/{w.totalCount}
                          </span>
                          <ChevronDown
                            className={`w-3 h-3 text-[var(--mz-muted)] transition-transform ${
                              isOpen ? "rotate-180" : ""
                            }`}
                          />
                        </div>
                      </button>

                      {isOpen && w.missions.length > 0 && (
                        <ul className="px-2 pb-2 pt-1 space-y-1 border-t border-[var(--mz-rule-subtle)]">
                          {w.missions.map((m) => {
                            const globalIdx = orderedMissions.findIndex(
                              (item) => item.id === m.id
                            );
                            const isDone = m.status === "DONE";
                            const isUnlockedCurrent =
                              globalIdx === currentMissionIndex &&
                              !isDone &&
                              !isPhaseLocked;
                            const isSelectedInCenter =
                              centerMission?.id === m.id;

                            if (
                              searchQuery.trim() &&
                              !(m.title || "")
                                .toLowerCase()
                                .includes(searchQuery.toLowerCase())
                            ) {
                              return null;
                            }

                            return (
                              <li key={m.id}>
                                <button
                                  type="button"
                                  onClick={() => {
                                    setInspectedMissionId(m.id);
                                    setFeedbackBanner(null);
                                  }}
                                  className={`w-full text-left px-2.5 py-1.5 rounded-lg border transition-all flex items-center justify-between gap-2 cursor-pointer ${
                                    isSelectedInCenter
                                      ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] border-[var(--mz-gold)] shadow-2xs"
                                      : isUnlockedCurrent
                                      ? "bg-[var(--mz-surface)] text-[var(--mz-text)] border-[var(--mz-gold)]/50 hover:border-[var(--mz-gold)]"
                                      : "bg-transparent text-[var(--mz-muted)] border-transparent hover:bg-[var(--mz-subtle)] hover:text-[var(--mz-text)]"
                                  }`}
                                >
                                  <div className="flex items-center gap-2 min-w-0">
                                    {isDone ? (
                                      <CheckCircle2
                                        className={`w-3.5 h-3.5 shrink-0 ${
                                          isSelectedInCenter
                                            ? "text-[var(--mz-action-accent)]"
                                            : "text-[var(--mz-gold)]"
                                        }`}
                                      />
                                    ) : isUnlockedCurrent ? (
                                      <Target
                                        className={`w-3.5 h-3.5 shrink-0 ${
                                          isSelectedInCenter
                                            ? "text-[var(--mz-action-accent)]"
                                            : "text-[var(--mz-gold-text)]"
                                        }`}
                                      />
                                    ) : (
                                      <Lock className="w-3 h-3 shrink-0 opacity-60" />
                                    )}
                                    <span className="text-[11px] font-semibold truncate">
                                      {m.title}
                                    </span>
                                  </div>

                                  {isUnlockedCurrent && !isSelectedInCenter && (
                                    <span className="text-[8px] font-bold uppercase tracking-wider px-1.5 py-0.5 rounded bg-[var(--mz-gold)] text-[#090909] shrink-0">
                                      Atual
                                    </span>
                                  )}
                                </button>
                              </li>
                            );
                          })}
                        </ul>
                      )}
                    </div>
                  );
                })}
              </div>
            </div>

            {/* Atalho rápido para voltar à Tarefa Atual */}
            {currentUnlockedMission &&
              centerMission?.id !== currentUnlockedMission.id && (
                <button
                  type="button"
                  onClick={() => {
                    setInspectedMissionId(currentUnlockedMission.id);
                    setFeedbackBanner(null);
                  }}
                  className="w-full mz-btn-primary py-2 px-3 text-[11px] font-bold flex items-center justify-center gap-1.5 cursor-pointer shrink-0 mt-2"
                >
                  <Target className="w-3.5 h-3.5 text-[var(--mz-action-accent)]" />
                  <span>Ir para a Tarefa Atual</span>
                </button>
              )}
          </aside>

          {/* COLUNA 2: A TAREFA ATUAL EM EVIDÊNCIA + PASSOS */}
          {centerMission ? (
            <>
              <div className="lg:col-span-5 min-[2100px]:col-span-4 mz-stage p-4 sm:p-5 flex flex-col justify-between min-h-0">
                <div className="space-y-3 min-h-0 flex flex-col flex-1">
                  {/* Navegação Sequencial no Topo do Card Central */}
                  <div className="flex items-center justify-between gap-2 pb-2.5 border-b border-[var(--mz-rule-subtle)] shrink-0">
                    <div className="flex items-center gap-2 min-w-0">
                      <span
                        className={`px-2.5 py-0.5 rounded-full text-[9px] font-bold uppercase tracking-[0.14em] flex items-center gap-1 shrink-0 ${
                          centerMission.status === "DONE"
                            ? "bg-emerald-500/15 text-emerald-500"
                            : isLockedByPrerequisite
                            ? "bg-[var(--mz-subtle)] text-[var(--mz-muted)] border border-[var(--mz-rule)]"
                            : "bg-[var(--mz-gold)] text-[#090909]"
                        }`}
                      >
                        {centerMission.status === "DONE" ? (
                          <>
                            <CheckCircle2 className="w-3 h-3" /> Concluída
                          </>
                        ) : isLockedByPrerequisite ? (
                          <>
                            <Lock className="w-3 h-3" /> Bloqueada
                          </>
                        ) : (
                          <>
                            <Target className="w-3 h-3" /> Tarefa Atual
                          </>
                        )}
                      </span>

                      <span className="text-[11px] font-semibold text-[var(--mz-muted)] truncate tabular-nums">
                        Semana 0{getRelativeWeek(centerMission.week)} ·{" "}
                        {activeCenterIndex + 1}/{orderedMissions.length}
                      </span>
                    </div>

                    <div className="flex items-center gap-1.5 shrink-0">
                      <button
                        type="button"
                        disabled={activeCenterIndex <= 0}
                        onClick={() => {
                          const prev = orderedMissions[activeCenterIndex - 1];
                          if (prev) {
                            setInspectedMissionId(prev.id);
                            setFeedbackBanner(null);
                          }
                        }}
                        className="mz-btn-secondary px-2.5 py-1 text-[11px] font-semibold inline-flex items-center gap-1 disabled:opacity-40 cursor-pointer disabled:cursor-not-allowed"
                      >
                        <ChevronLeft className="w-3 h-3" />
                        <span>Anterior</span>
                      </button>

                      <button
                        type="button"
                        disabled={
                          activeCenterIndex >= orderedMissions.length - 1
                        }
                        onClick={() => {
                          const next = orderedMissions[activeCenterIndex + 1];
                          if (next) {
                            setInspectedMissionId(next.id);
                            setFeedbackBanner(null);
                          }
                        }}
                        className="mz-btn-secondary px-2.5 py-1 text-[11px] font-semibold inline-flex items-center gap-1 disabled:opacity-40 cursor-pointer disabled:cursor-not-allowed"
                      >
                        <span>Ver Próxima</span>
                        <ChevronRight className="w-3 h-3" />
                      </button>
                    </div>
                  </div>

                  {/* Cabeçalho da Missão */}
                  <div className="space-y-2 shrink-0">
                    <div className="flex items-center justify-between gap-2">
                      <div className="flex items-center gap-2 flex-wrap">
                        <span className="text-[9px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)]">
                          {AREA_LABEL[centerMission.area || ""] ||
                            "Execução Guiada"}
                        </span>
                        {centerMission.mission_role &&
                          MISSION_ROLE_SHORT[centerMission.mission_role] && (
                            <span className="px-2 py-0.5 rounded-full bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-[9px] font-bold uppercase tracking-wider text-[var(--mz-gold-text)]">
                              {MISSION_ROLE_SHORT[centerMission.mission_role]}
                            </span>
                          )}
                      </div>
                      {centerMission.estimated_minutes && (
                        <span className="text-[11px] font-semibold text-[var(--mz-muted)] flex items-center gap-1">
                          <Clock className="w-3 h-3 text-[var(--mz-gold-text)]" />
                          ~{centerMission.estimated_minutes} min
                        </span>
                      )}
                    </div>

                    <h2 className="font-abhaya text-2xl sm:text-3xl font-bold text-[var(--mz-text)] leading-tight line-clamp-2">
                      {centerMission.title}
                    </h2>

                    <blockquote className="font-abhaya text-sm sm:text-base italic text-[var(--mz-text)] leading-snug px-3.5 py-2 rounded-xl bg-[var(--mz-subtle)] border-l-2 border-[var(--mz-gold)] line-clamp-2">
                      &ldquo;{centerMission.context || centerMission.summary}
                      &rdquo;
                    </blockquote>
                  </div>

                  {/* Checklist Interativo de Passos da Missão */}
                  {centerMission.instructions &&
                    centerMission.instructions.length > 0 && (
                      <div className="space-y-1.5 flex-1 min-h-0 flex flex-col justify-center">
                        <div className="flex items-center justify-between">
                          <span className="text-[9px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)]">
                            Passos de Execução (
                            {checklist.filter(Boolean).length}/
                            {centerMission.instructions.length})
                          </span>
                          {savingChecklist && (
                            <span className="text-[10px] text-[var(--mz-muted)] flex items-center gap-1">
                              <RotateCw className="w-2.5 h-2.5 animate-spin" />{" "}
                              Salvando
                            </span>
                          )}
                        </div>

                        <div className="space-y-1.5">
                          {centerMission.instructions.map((step, i) => {
                            const isChecked =
                              Boolean(checklist[i]) ||
                              centerMission.status === "DONE";
                            return (
                              <button
                                key={i}
                                type="button"
                                disabled={
                                  centerMission.status === "DONE" ||
                                  isLockedByPrerequisite
                                }
                                onClick={() => handleToggleStep(i)}
                                className={`w-full text-left flex items-start gap-2.5 px-3 py-2 rounded-xl border transition-all ${
                                  isLockedByPrerequisite
                                    ? "opacity-65 cursor-not-allowed bg-[var(--mz-subtle)]/25 border-[var(--mz-rule-subtle)]"
                                    : isChecked
                                    ? "cursor-pointer bg-[var(--mz-subtle)] border-[var(--mz-gold)]/50"
                                    : "cursor-pointer bg-[var(--mz-subtle)]/30 border-[var(--mz-rule)] hover:border-[var(--mz-gold)]/45"
                                }`}
                              >
                                <span
                                  className={`w-4 h-4 rounded flex items-center justify-center shrink-0 mt-0.5 border ${
                                    isChecked
                                      ? "bg-[var(--mz-gold)] border-[var(--mz-gold)] text-[#090909]"
                                      : "border-[var(--mz-muted)] text-transparent"
                                  }`}
                                >
                                  <Check className="w-3 h-3 stroke-[3]" />
                                </span>
                                <div className="flex-1 min-w-0">
                                  <span className="text-[9px] font-bold uppercase tracking-wider text-[var(--mz-gold-text)] mr-1.5">
                                    0{i + 1}.
                                  </span>
                                  <span
                                    className={`text-xs leading-snug ${
                                      isChecked
                                        ? "line-through text-[var(--mz-muted)]"
                                        : "text-[var(--mz-text)]"
                                    }`}
                                  >
                                    {step}
                                  </span>
                                </div>
                              </button>
                            );
                          })}
                        </div>
                      </div>
                    )}
                </div>

                {/* Rodapé com Resultado Construído */}
                {centerMission.expected_result && (
                  <div className="pt-2.5 mt-2 border-t border-[var(--mz-rule-subtle)] flex items-center gap-2.5 shrink-0">
                    <Target className="w-4 h-4 text-[var(--mz-gold-text)] shrink-0" />
                    <p className="text-[11px] text-[var(--mz-muted)] truncate">
                      <strong className="text-[var(--mz-gold-text)] uppercase tracking-wider text-[9px] mr-1.5">
                        Resultado:
                      </strong>
                      <span className="text-[var(--mz-text)]">
                        {centerMission.expected_result}
                      </span>
                    </p>
                  </div>
                )}
              </div>

              {/* COLUNA 3 & 4: MATERIAL DE APOIO + ENTREGA IMEDIATA (lado a lado em 2160p) */}
              <div className="lg:col-span-4 min-[2100px]:col-span-5 flex flex-col min-[2100px]:grid min-[2100px]:grid-cols-2 gap-3.5 min-h-0">
                {/* BLOCO SUPERIOR / COLUNA 3: MATERIAL DE APOIO & MODELO PRÁTICO */}
                <div className="mz-stage p-4 flex flex-col justify-between gap-2.5 shrink-0 min-[2100px]:h-full">
                  <div className="flex items-center justify-between gap-2">
                    <div>
                      <span className="text-[9px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)] block">
                        Material de Apoio da Tarefa
                      </span>
                      <h3 className="font-abhaya text-lg font-bold text-[var(--mz-text)] leading-tight">
                        {centerMission.resource?.title || activeGuide.title}
                      </h3>
                    </div>

                    {(centerMission.resource?.body ||
                      centerMission.resource?.example) && (
                      <button
                        type="button"
                        onClick={() =>
                          handleCopy(
                            `res-${centerMission.id}`,
                            centerMission.resource?.body ||
                              centerMission.resource?.example ||
                              ""
                          )
                        }
                        className="mz-btn-secondary px-2.5 py-1 text-[11px] font-semibold inline-flex items-center gap-1 cursor-pointer shrink-0"
                      >
                        {copiedId === `res-${centerMission.id}` ? (
                          <>
                            <Check className="w-3 h-3 text-[var(--mz-gold-text)]" />{" "}
                            Copiado
                          </>
                        ) : (
                          <>
                            <Copy className="w-3 h-3" /> Copiar Modelo
                          </>
                        )}
                      </button>
                    )}
                  </div>

                  <div className="p-3 rounded-xl bg-[var(--mz-subtle)]/60 border border-[var(--mz-rule-subtle)] text-[11px] text-[var(--mz-text)] font-mono leading-relaxed line-clamp-4 whitespace-pre-line">
                    {centerMission.resource?.body ||
                      centerMission.resource?.example ||
                      activeGuide.summary}
                  </div>

                  <div className="flex items-center justify-between gap-2 pt-1">
                    <button
                      type="button"
                      onClick={() => {
                        setActiveVolumeRoman(activeGuide.roman);
                        setActiveSection("dossie");
                      }}
                      className="mz-btn-secondary px-3 py-1.5 text-[11px] font-semibold inline-flex items-center gap-1.5 cursor-pointer"
                    >
                      <BookOpen className="w-3 h-3 text-[var(--mz-gold-text)]" />
                      <span>Abrir Volume {activeGuide.roman}</span>
                    </button>

                    <Link
                      href={activeGuide.toolHref}
                      className="mz-btn-primary px-3 py-1.5 text-[11px] font-bold inline-flex items-center gap-1.5"
                    >
                      <PenTool className="w-3 h-3 text-[var(--mz-action-accent)]" />
                      <span>{activeGuide.toolLabel}</span>
                    </Link>
                  </div>
                </div>

                {/* BLOCO INFERIOR: ENTREGA DA MISSÃO OU TRAVA DE PRÉ-REQUISITO */}
                <div className="mz-stage p-4 flex-1 min-h-0 flex flex-col justify-between">
                  {feedbackBanner && (
                    <div
                      className={`p-2.5 rounded-xl border text-[11px] font-medium mb-2 flex items-center justify-between gap-2 shrink-0 ${
                        feedbackBanner.type === "success"
                          ? "bg-emerald-500/10 border-emerald-500/30 text-emerald-400"
                          : "bg-red-500/10 border-red-500/30 text-red-400"
                      }`}
                    >
                      <span className="truncate">{feedbackBanner.text}</span>
                      <button
                        type="button"
                        onClick={() => setFeedbackBanner(null)}
                        className="underline text-[10px] shrink-0 cursor-pointer"
                      >
                        OK
                      </button>
                    </div>
                  )}

                  {centerMission.status === "DONE" ? (
                    <div className="flex-1 flex flex-col justify-between gap-3">
                      <div className="space-y-2">
                        <span className="text-[10px] font-bold uppercase tracking-[0.16em] text-emerald-400 flex items-center gap-1.5">
                          <CheckCircle2 className="w-4 h-4" /> Tarefa Concluída e Salva
                        </span>
                        <p className="text-xs text-[var(--mz-text)] bg-[var(--mz-subtle)] p-3 rounded-xl border border-[var(--mz-rule)] line-clamp-4">
                          {centerMission.completion_note ||
                            "Entrega validada e registrada nas entregas salvas do negócio."}
                        </p>
                      </div>

                      {currentUnlockedMission &&
                        currentUnlockedMission.id !== centerMission.id && (
                          <button
                            type="button"
                            onClick={() =>
                              setInspectedMissionId(currentUnlockedMission.id)
                            }
                            className="w-full mz-btn-primary py-2.5 px-4 text-xs font-bold inline-flex items-center justify-center gap-2 cursor-pointer"
                          >
                            <span>Avançar para a Tarefa Atual</span>
                            <ArrowRight className="w-3.5 h-3.5" />
                          </button>
                        )}
                    </div>
                  ) : isLockedByPrerequisite && prerequisiteMission ? (
                    <div className="flex-1 flex flex-col justify-between gap-3">
                      <div className="space-y-2">
                        <div className="flex items-center gap-2 text-[var(--mz-gold-text)]">
                          <Lock className="w-4 h-4 shrink-0" />
                          <span className="text-[10px] font-bold uppercase tracking-[0.16em]">
                            Etapa Anterior Pendente
                          </span>
                        </div>
                        <p className="text-xs font-bold text-[var(--mz-text)]">
                          Conclua a tarefa anterior para liberar esta etapa
                        </p>
                        <p className="text-xs text-[var(--mz-muted)] leading-relaxed">
                          Você está visualizando previamente esta tarefa. Para
                          habilitar os passos e registrar a entrega, conclua
                          primeiro:{" "}
                          <strong className="text-[var(--mz-gold-text)]">
                            {prerequisiteMission.title}
                          </strong>
                          .
                        </p>
                      </div>

                      <button
                        type="button"
                        onClick={() => {
                          setInspectedMissionId(prerequisiteMission.id);
                          setFeedbackBanner(null);
                        }}
                        className="w-full mz-btn-primary py-2.5 px-4 text-xs font-bold inline-flex items-center justify-center gap-2 cursor-pointer"
                      >
                        <Target className="w-3.5 h-3.5 text-[var(--mz-action-accent)]" />
                        <span>Realizar Tarefa Atual Agora</span>
                      </button>
                    </div>
                  ) : (
                    <form
                      onSubmit={handleCompleteMission}
                      className="flex-1 flex flex-col justify-between gap-2.5"
                    >
                      <div className="space-y-2 flex-1 flex flex-col">
                        <div className="flex items-center justify-between gap-2">
                          <label className="text-[9px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)]">
                            Entrega da Tarefa Atual
                          </label>
                          {centerMission.completion && (
                            <span className="text-[10px] text-[var(--mz-muted)] truncate max-w-[180px]">
                              {centerMission.completion}
                            </span>
                          )}
                        </div>

                        <textarea
                          rows={3}
                          value={deliveryNote}
                          onChange={(e) => setDeliveryNote(e.target.value)}
                          placeholder="Registre o texto final, decisão ou resumo do que foi executado..."
                          className="w-full flex-1 min-h-[64px] p-2.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)] placeholder:text-[var(--mz-muted)] focus:outline-none focus:border-[var(--mz-gold)] resize-none"
                        />

                        <input
                          type="text"
                          value={evidenceUrl}
                          onChange={(e) => setEvidenceUrl(e.target.value)}
                          placeholder="Link da publicação, documento ou evidência (opcional)"
                          className="w-full px-3 py-1.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)] placeholder:text-[var(--mz-muted)] focus:outline-none focus:border-[var(--mz-gold)]"
                        />
                      </div>

                      <button
                        type="submit"
                        disabled={submittingMission}
                        className="w-full mz-btn-primary py-2.5 px-4 text-xs font-bold uppercase tracking-wider inline-flex items-center justify-center gap-2 cursor-pointer disabled:opacity-50 shrink-0"
                      >
                        <Send className="w-3.5 h-3.5 text-[var(--mz-action-accent)]" />
                        <span>
                          {submittingMission
                            ? "Consolidando..."
                            : "Entregar & Liberar Próxima"}
                        </span>
                      </button>
                    </form>
                  )}
                </div>
              </div>
            </>
          ) : (
            <div className="lg:col-span-9 mz-stage flex items-center justify-center p-8">
              <EmptyState
                icon={Compass}
                title="Nenhuma missão selecionada"
                description="Selecione uma missão na barra vertical de semanas ao lado."
              />
            </div>
          )}
        </div>
      ) : activeSection === "dossie" ? (
        /* =================================================================
           SEÇÃO 2: DOSSIÊ ESTRATÉGICO · PRISMA & 5 VOLUMES (COCKPIT ZERO-SCROLL)
           ================================================================= */
        <div className="flex-1 min-h-0 flex flex-col gap-2.5 items-stretch">
          <div className="flex items-center justify-between shrink-0">
            <div className="flex items-center gap-1.5 p-1 rounded-full bg-[var(--mz-subtle)] border border-[var(--mz-rule-subtle)]">
              <button
                type="button"
                onClick={() => setDossieSubView("prisma")}
                className={`px-4 py-1.5 rounded-full text-xs font-semibold transition-all cursor-pointer ${
                  dossieSubView === "prisma"
                    ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-xs"
                    : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
                }`}
              >
                Estudo de Público e Mercado (PRISMA)
              </button>
              <button
                type="button"
                onClick={() => setDossieSubView("volumes")}
                className={`px-4 py-1.5 rounded-full text-xs font-semibold transition-all cursor-pointer ${
                  dossieSubView === "volumes"
                    ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-xs"
                    : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
                }`}
              >
                5 Volumes do Negócio
              </button>
            </div>

            <button
              type="button"
              onClick={() => setStudyModalOpen(true)}
              className="mz-btn-secondary px-3 py-1.5 text-xs font-semibold inline-flex items-center gap-1.5 cursor-pointer shrink-0"
            >
              <FileText className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
              <span>Atualizar Questionário do Negócio</span>
            </button>
          </div>

          {dossieSubView === "prisma" ? (
            <PrismaStudyPanel onOpenBriefing={() => setStudyModalOpen(true)} />
          ) : (
            <div className="flex-1 min-h-0 grid grid-cols-1 lg:grid-cols-12 gap-3.5 items-stretch">
              {/* BARRA VERTICAL DOS 5 VOLUMES */}
              <aside className="lg:col-span-4 mz-stage p-4 flex flex-col justify-between min-h-0">
                <div className="pb-2.5 border-b border-[var(--mz-rule-subtle)] flex items-center justify-between">
                  <div>
                    <span className="text-[9px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)] block">
                      {businessProfile?.brand_name || "Estudo Oficial"}
                    </span>
                    <h2 className="font-abhaya text-xl font-bold text-[var(--mz-text)]">
                      5 Volumes Estratégicos
                    </h2>
                  </div>
                  <span className="px-2 py-0.5 rounded-full bg-[var(--mz-subtle)] text-[10px] font-bold text-[var(--mz-gold-text)]">
                    Vol. I–V
                  </span>
                </div>

                <div className="space-y-1.5 flex-1 flex flex-col justify-center py-2">
                  {studyVolumes.map((vol) => {
                    const isSelected = currentVolume?.roman === vol.roman;
                    return (
                      <button
                        key={vol.id}
                        type="button"
                        onClick={() => setActiveVolumeRoman(vol.roman)}
                        className={`w-full text-left px-3.5 py-2.5 rounded-xl border transition-all flex items-center justify-between gap-3 cursor-pointer ${
                          isSelected
                            ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] border-[var(--mz-gold)] shadow-xs"
                            : "bg-[var(--mz-subtle)]/30 text-[var(--mz-text)] border-[var(--mz-rule)] hover:border-[var(--mz-gold)]/50"
                        }`}
                      >
                        <div className="flex items-center gap-3 min-w-0">
                          <span
                            className={`w-7 h-7 rounded-full font-abhaya font-bold text-sm flex items-center justify-center shrink-0 ${
                              isSelected
                                ? "bg-[var(--mz-gold)] text-[#090909]"
                                : "bg-[var(--mz-surface)] text-[var(--mz-gold-text)] border border-[var(--mz-rule)]"
                            }`}
                          >
                            {vol.roman}
                          </span>
                          <div className="min-w-0">
                            <span className="text-[9px] font-bold uppercase tracking-[0.14em] text-[var(--mz-gold-text)] block leading-none">
                              Volume {vol.roman}
                            </span>
                            <p className="text-xs font-bold truncate mt-0.5">
                              {vol.title}
                            </p>
                          </div>
                        </div>
                        <ChevronRight className="w-3.5 h-3.5 shrink-0 opacity-70" />
                      </button>
                    );
                  })}
                </div>

                <button
                  type="button"
                  onClick={() => setStudyModalOpen(true)}
                  className="w-full mz-btn-secondary py-2 px-3 text-xs font-semibold flex items-center justify-center gap-2 cursor-pointer shrink-0"
                >
                  <FileText className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
                  <span>Atualizar Formulário de Estudo</span>
                </button>
              </aside>

              {/* PALCO CENTRAL DO VOLUME EM EVIDÊNCIA */}
              {currentVolume && (
                <div className="lg:col-span-8 mz-stage p-5 flex flex-col justify-between min-h-0">
                  <div className="space-y-3.5">
                    <div className="flex items-center justify-between gap-3 pb-3 border-b border-[var(--mz-rule-subtle)]">
                      <div>
                        <span className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)] block">
                          Volume {currentVolume.roman} · Dossiê Estratégico
                        </span>
                        <h2 className="font-abhaya text-2xl sm:text-3xl font-bold text-[var(--mz-text)] leading-tight">
                          {currentVolume.title}
                        </h2>
                      </div>

                      <button
                        type="button"
                        onClick={() =>
                          handleCopy(currentVolume.id, currentVolume.summary)
                        }
                        className="mz-btn-secondary px-3 py-1.5 text-xs font-semibold inline-flex items-center gap-1.5 cursor-pointer shrink-0"
                      >
                        {copiedId === currentVolume.id ? (
                          <>
                            <Check className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />{" "}
                            Copiado
                          </>
                        ) : (
                          <>
                            <Copy className="w-3.5 h-3.5" /> Copiar Tese
                          </>
                        )}
                      </button>
                    </div>

                    <blockquote className="font-abhaya text-base sm:text-lg italic text-[var(--mz-text)] leading-snug p-3.5 rounded-2xl bg-[var(--mz-subtle)] border-l-3 border-[var(--mz-gold)]">
                      &ldquo;{currentVolume.summary}&rdquo;
                    </blockquote>

                    <div className="grid grid-cols-1 md:grid-cols-2 gap-3.5">
                      {/* Pilares e Diretrizes */}
                      <div className="p-3.5 rounded-2xl bg-[var(--mz-subtle)]/40 border border-[var(--mz-rule)] space-y-2">
                        <span className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)] block">
                          Diretrizes Centrais do Volume {currentVolume.roman}
                        </span>
                        {currentVolume.highlights.map((h, i) => (
                          <div
                            key={i}
                            className="flex items-start gap-2 text-xs text-[var(--mz-text)]"
                          >
                            <span className="w-4 h-4 rounded-full bg-[var(--mz-gold)]/20 text-[var(--mz-gold-text)] font-bold text-[10px] flex items-center justify-center shrink-0 mt-0.5">
                              {i + 1}
                            </span>
                            <span className="leading-snug">{h}</span>
                          </div>
                        ))}
                      </div>

                      {/* Ações Práticas */}
                      <div className="p-3.5 rounded-2xl bg-[var(--mz-subtle)]/40 border border-[var(--mz-rule)] flex flex-col justify-between gap-2">
                        <div className="space-y-2">
                          <span className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)] block">
                            Execução Prática Recomendada
                          </span>
                          {currentVolume.actionableSteps.map((step, idx) => (
                            <div
                              key={idx}
                              className="p-2.5 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule-subtle)] flex items-center justify-between gap-2"
                            >
                              <div className="min-w-0">
                                <p className="text-xs font-semibold text-[var(--mz-text)] line-clamp-2">
                                  {step.label}
                                </p>
                                <span className="text-[10px] text-[var(--mz-gold-text)]">
                                  {step.impact}
                                </span>
                              </div>
                              <Link
                                href={step.ctaHref}
                                className="mz-btn-primary px-3 py-1.5 text-[11px] font-bold shrink-0"
                              >
                                {step.ctaText}
                              </Link>
                            </div>
                          ))}
                        </div>
                      </div>
                    </div>
                  </div>

                  {/* Navegação Rápida entre Volumes */}
                  <div className="pt-3 border-t border-[var(--mz-rule-subtle)] flex items-center justify-between">
                    <span className="text-xs text-[var(--mz-muted)]">
                      {currentVolume.subtitle}
                    </span>
                    <div className="flex items-center gap-2">
                      {studyVolumes.map((v) => (
                        <button
                          key={v.roman}
                          type="button"
                          onClick={() => setActiveVolumeRoman(v.roman)}
                          className={`w-7 h-7 rounded-full text-xs font-bold cursor-pointer transition-all ${
                            activeVolumeRoman === v.roman
                              ? "bg-[var(--mz-gold)] text-[#090909]"
                              : "bg-[var(--mz-subtle)] text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
                          }`}
                        >
                          {v.roman}
                        </button>
                      ))}
                    </div>
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      ) : activeSection === "canais" ? (
        /* =================================================================
           SEÇÃO 3: CANAIS & PERFORMANCE (COCKPIT ZERO-SCROLL)
           ================================================================= */
        <div className="flex-1 min-h-0 grid grid-cols-1 lg:grid-cols-12 gap-3.5 items-stretch">
          {/* BARRA VERTICAL DE CANAIS */}
          <aside className="lg:col-span-3 mz-stage p-4 flex flex-col justify-between">
            <div className="space-y-2.5">
              <div className="pb-2.5 border-b border-[var(--mz-rule-subtle)]">
                <span className="text-[9px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)] block">
                  Métricas Reais
                </span>
                <h2 className="font-abhaya text-xl font-bold text-[var(--mz-text)]">
                  Canais Conectados
                </h2>
              </div>

              <div className="space-y-1.5">
                {[
                  {
                    id: "instagram",
                    title: "Meu Instagram",
                    sub: igFullName,
                    icon: Instagram,
                  },
                  {
                    id: "linkpage",
                    title: "Página de Links",
                    sub: `${lpViews} visitas · CTR ${lpCtr}`,
                    icon: Share2,
                  },
                  {
                    id: "funil",
                    title: "Funil e Conversão",
                    sub: "Atração → Página → Clique",
                    icon: Filter,
                  },
                ].map((ch) => {
                  const Icon = ch.icon;
                  const active = channelFilter === ch.id;
                  return (
                    <button
                      key={ch.id}
                      type="button"
                      onClick={() => setChannelFilter(ch.id as ChannelFilter)}
                      className={`w-full text-left p-3 rounded-xl border transition-all flex items-center gap-3 cursor-pointer ${
                        active
                          ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] border-[var(--mz-gold)]"
                          : "bg-[var(--mz-subtle)]/30 text-[var(--mz-text)] border-[var(--mz-rule)] hover:border-[var(--mz-gold)]/50"
                      }`}
                    >
                      <Icon
                        className={`w-4 h-4 shrink-0 ${
                          active
                            ? "text-[var(--mz-action-accent)]"
                            : "text-[var(--mz-gold-text)]"
                        }`}
                      />
                      <div className="min-w-0">
                        <p className="text-xs font-bold truncate">{ch.title}</p>
                        <span className="text-[10px] opacity-75 truncate block">
                          {ch.sub}
                        </span>
                      </div>
                    </button>
                  );
                })}
              </div>
            </div>

            <Link
              href="/dashboard/configuracoes"
              className="w-full mz-btn-secondary py-2 px-3 text-xs font-semibold flex items-center justify-center gap-2"
            >
              <Instagram className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
              <span>Configurar Integração</span>
            </Link>
          </aside>

          {/* PALCO CENTRAL DE MÉTRICAS DO CANAL */}
          <div className="lg:col-span-9 flex flex-col gap-3.5 min-h-0">
            {channelFilter === "instagram" && (
              <>
                <div className="grid grid-cols-2 lg:grid-cols-4 gap-3.5 shrink-0">
                  <div className="mz-stage p-4">
                    <span className="text-[9px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)] block">
                      Perfil Conectado
                    </span>
                    <h3 className="font-abhaya text-xl font-bold text-[var(--mz-text)] truncate mt-1">
                      {igFullName}
                    </h3>
                    <span className="text-[11px] text-[var(--mz-muted)] block truncate">
                      {igHandle || "Conta Oficial"}
                    </span>
                  </div>

                  <div className="mz-stage p-4">
                    <span className="text-[9px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)] block">
                      Seguidores Reais
                    </span>
                    <p className="font-abhaya text-3xl font-bold text-[var(--mz-text)] tabular-nums mt-0.5">
                      {igFollowers !== null
                        ? Number(igFollowers).toLocaleString("pt-BR")
                        : "—"}
                    </p>
                    <span className="text-[11px] text-[var(--mz-gold-text)] block">
                      Sincronizado no banco
                    </span>
                  </div>

                  <div className="mz-stage p-4">
                    <span className="text-[9px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)] block">
                      Engajamento
                    </span>
                    <p className="font-abhaya text-3xl font-bold text-[var(--mz-text)] tabular-nums mt-0.5">
                      {igEngagement ? `${igEngagement}%` : "—"}
                    </p>
                    <span className="text-[11px] text-[var(--mz-muted)] block">
                      Interações / Base
                    </span>
                  </div>

                  <div className="mz-stage p-4">
                    <span className="text-[9px] font-bold uppercase tracking-[0.16em] text-[var(--mz-muted)] block">
                      Publicações / Alcance
                    </span>
                    <p className="font-abhaya text-3xl font-bold text-[var(--mz-text)] tabular-nums mt-0.5">
                      {igReach !== null
                        ? Number(igReach).toLocaleString("pt-BR")
                        : igProfileViews !== null
                        ? Number(igProfileViews).toLocaleString("pt-BR")
                        : igPosts.length}
                    </p>
                    <span className="text-[11px] text-[var(--mz-muted)] block">
                      Conteúdos monitorados
                    </span>
                  </div>
                </div>

                {igPosts.length > 0 ? (
                  <div className="flex-1 min-h-0 grid grid-cols-1 md:grid-cols-3 gap-3.5">
                    {igPosts.slice(0, 3).map((post: any, idx: number) => {
                      const firstLine =
                        (post.caption || post.title || "Publicação auditada")
                          .split("\n")[0]
                          .trim() || "Publicação auditada";
                      return (
                        <div
                          key={post.id || idx}
                          className="mz-stage p-4 flex flex-col justify-between"
                        >
                          <div>
                            <div className="flex items-center justify-between gap-2 mb-2">
                              <span className="px-2 py-0.5 rounded-full bg-[var(--mz-subtle)] text-[9px] font-bold uppercase tracking-[0.14em] text-[var(--mz-gold-text)]">
                                {post.media_type || post.type || "Instagram"}
                              </span>
                              <span className="text-[10px] text-[var(--mz-muted)]">
                                1ª Linha (Gancho)
                              </span>
                            </div>
                            <blockquote className="font-abhaya text-base italic text-[var(--mz-text)] leading-snug p-3 rounded-xl bg-[var(--mz-subtle)] border-l-2 border-[var(--mz-gold)] line-clamp-3">
                              &ldquo;{firstLine}&rdquo;
                            </blockquote>
                          </div>

                          <div className="pt-3 border-t border-[var(--mz-rule-subtle)] flex items-center justify-between text-xs text-[var(--mz-muted)] tabular-nums">
                            <div className="flex items-center gap-3">
                              <span className="inline-flex items-center gap-1">
                                <Heart className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
                                <strong className="text-[var(--mz-text)]">
                                  {post.like_count ?? post.likes ?? 0}
                                </strong>
                              </span>
                              <span className="inline-flex items-center gap-1">
                                <MessageCircle className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
                                <strong className="text-[var(--mz-text)]">
                                  {post.comments_count ?? post.comments ?? 0}
                                </strong>
                              </span>
                            </div>
                            <button
                              type="button"
                              onClick={() => handleCopy(`ig-${idx}`, firstLine)}
                              className="mz-btn-secondary px-2.5 py-1 text-[10px] font-semibold cursor-pointer"
                            >
                              {copiedId === `ig-${idx}` ? "Copiado" : "Copiar"}
                            </button>
                          </div>
                        </div>
                      );
                    })}
                  </div>
                ) : (
                  <div className="flex-1 mz-stage p-6 flex items-center justify-between gap-4">
                    <div>
                      <h4 className="font-abhaya text-2xl font-bold text-[var(--mz-text)]">
                        Sincronize seu @ do Instagram nas Configurações
                      </h4>
                      <p className="text-xs text-[var(--mz-muted)] mt-1">
                        Audite seus ganchos pela 1ª linha da legenda e
                        engajamento real via Apify.
                      </p>
                    </div>
                    <Link
                      href="/dashboard/configuracoes"
                      className="mz-btn-primary px-4 py-2 text-xs font-bold inline-flex items-center gap-2 shrink-0"
                    >
                      <Instagram className="w-4 h-4 text-[var(--mz-action-accent)]" />
                      <span>Configurar Instagram</span>
                    </Link>
                  </div>
                )}
              </>
            )}

            {channelFilter === "linkpage" && (
              <div className="flex-1 grid grid-cols-1 md:grid-cols-3 gap-3.5 items-stretch">
                <div className="mz-stage p-5 flex flex-col justify-center space-y-2">
                  <span className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)]">
                    Visualizações da Página
                  </span>
                  <p className="font-abhaya text-4xl font-bold text-[var(--mz-text)] tabular-nums">
                    {Number(lpViews).toLocaleString("pt-BR")}
                  </p>
                  <p className="text-xs text-[var(--mz-muted)]">
                    Visitantes únicos vindos da bio do Instagram
                  </p>
                </div>
                <div className="mz-stage p-5 flex flex-col justify-center space-y-2">
                  <span className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)]">
                    Cliques em Botões (CTA)
                  </span>
                  <p className="font-abhaya text-4xl font-bold text-[var(--mz-text)] tabular-nums">
                    {Number(lpClicks).toLocaleString("pt-BR")}
                  </p>
                  <p className="text-xs text-[var(--mz-muted)]">
                    Intenções reais de contato / WhatsApp
                  </p>
                </div>
                <div className="mz-stage p-5 flex flex-col justify-center space-y-4">
                  <div>
                    <span className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)]">
                      Taxa de Conversão (CTR)
                    </span>
                    <p className="font-abhaya text-4xl font-bold text-[var(--mz-text)] tabular-nums mt-1">
                      {lpCtr}
                    </p>
                  </div>
                  <button
                    type="button"
                    onClick={() => setLinkPageModalOpen(true)}
                    className="mz-btn-primary px-4 py-2 text-xs font-bold inline-flex items-center justify-center gap-2 cursor-pointer"
                  >
                    <UploadCloud className="w-3.5 h-3.5 text-[var(--mz-action-accent)]" />
                    <span>Briefing da Link Page</span>
                  </button>
                </div>
              </div>
            )}

            {channelFilter === "funil" && (
              <div className="flex-1 grid grid-cols-1 md:grid-cols-3 gap-3.5 items-stretch">
                <div className="mz-stage p-5 flex flex-col justify-center space-y-2">
                  <span className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)]">
                    01 · Topo de Funil (Atração)
                  </span>
                  <p className="font-abhaya text-4xl font-bold text-[var(--mz-text)] tabular-nums">
                    {igFollowers !== null
                      ? Number(igFollowers).toLocaleString("pt-BR")
                      : "—"}
                  </p>
                  <p className="text-xs text-[var(--mz-muted)]">
                    Audiência alcançada pelos ganchos do Instagram
                  </p>
                </div>
                <div className="mz-stage p-5 flex flex-col justify-center space-y-2">
                  <span className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)]">
                    02 · Meio de Funil (Consideração)
                  </span>
                  <p className="font-abhaya text-4xl font-bold text-[var(--mz-text)] tabular-nums">
                    {Number(lpViews).toLocaleString("pt-BR")}
                  </p>
                  <p className="text-xs text-[var(--mz-muted)]">
                    Visitas na Sua Página e leitura de proposta
                  </p>
                </div>
                <div className="mz-stage p-5 flex flex-col justify-center space-y-2">
                  <span className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)]">
                    03 · Fundo de Funil (Conversão)
                  </span>
                  <p className="font-abhaya text-4xl font-bold text-[var(--mz-text)] tabular-nums">
                    {Number(lpClicks).toLocaleString("pt-BR")}
                  </p>
                  <p className="text-xs text-[var(--mz-muted)]">
                    Cliques diretos para atendimento e fechamento
                  </p>
                </div>
              </div>
            )}
          </div>
        </div>
      ) : (
        /* =================================================================
           SEÇÃO 4: ATIVOS ENTREGUES DO NEGÓCIO (ZERO-SCROLL COM PAGINAÇÃO)
           ================================================================= */
        <div className="flex-1 min-h-0 flex flex-col justify-between gap-3">
          {filteredAssets.length === 0 ? (
            <div className="flex-1 mz-stage flex items-center justify-center p-8">
              <EmptyState
                icon={Award}
                title="Nenhuma entrega registrada ainda"
                description="Ao concluir e salvar cada tarefa do seu plano de ação, o resultado fica organizado aqui para consulta rápida."
                action={
                  <button
                    type="button"
                    onClick={() => setActiveSection("missoes")}
                    className="mz-btn-primary px-5 py-2 text-xs font-bold cursor-pointer"
                  >
                    Ir para a Tarefa Atual
                  </button>
                }
              />
            </div>
          ) : (
            <>
              <div className="flex-1 min-h-0 grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-3.5 items-stretch">
                {visibleAssets.map((asset) => (
                  <div
                    key={asset.id}
                    className="mz-stage p-4 flex flex-col justify-between"
                  >
                    <div>
                      <div className="flex items-center justify-between gap-2 mb-1.5">
                        <span className="px-2 py-0.5 rounded-full bg-[var(--mz-subtle)] text-[9px] font-bold uppercase tracking-[0.14em] text-[var(--mz-gold-text)]">
                          Entrega · v{asset.version}
                        </span>
                        {asset.created_at && (
                          <span className="text-[10px] text-[var(--mz-muted)]">
                            {shortDate(asset.created_at)}
                          </span>
                        )}
                      </div>
                      <h3 className="font-abhaya text-lg font-bold text-[var(--mz-text)] truncate">
                        {asset.title}
                      </h3>
                      <blockquote className="font-abhaya text-sm italic text-[var(--mz-text)] leading-snug my-2 p-2.5 rounded-xl bg-[var(--mz-subtle)] border-l-2 border-[var(--mz-gold)] line-clamp-3">
                        &ldquo;{asset.content}&rdquo;
                      </blockquote>
                    </div>

                    <div className="pt-2 border-t border-[var(--mz-rule-subtle)] flex items-center justify-end">
                      <button
                        type="button"
                        onClick={() =>
                          handleCopy(`asset-${asset.id}`, asset.content)
                        }
                        className="mz-btn-secondary inline-flex items-center gap-1 px-2.5 py-1 text-[11px] font-semibold cursor-pointer"
                      >
                        {copiedId === `asset-${asset.id}` ? (
                          <>
                            <Check className="w-3 h-3 text-[var(--mz-gold-text)]" />{" "}
                            Copiado
                          </>
                        ) : (
                          <>
                            <Copy className="w-3 h-3" /> Copiar
                          </>
                        )}
                      </button>
                    </div>
                  </div>
                ))}
              </div>

              {totalAssetPages > 1 && (
                <div className="flex items-center justify-end gap-2 shrink-0">
                  <button
                    type="button"
                    disabled={assetPage <= 0}
                    onClick={() => setAssetPage((p) => Math.max(0, p - 1))}
                    className="mz-btn-secondary px-3 py-1 text-xs font-semibold disabled:opacity-40 cursor-pointer"
                  >
                    Anterior
                  </button>
                  <span className="text-xs text-[var(--mz-muted)] tabular-nums">
                    Página {assetPage + 1} de {totalAssetPages}
                  </span>
                  <button
                    type="button"
                    disabled={assetPage >= totalAssetPages - 1}
                    onClick={() =>
                      setAssetPage((p) => Math.min(totalAssetPages - 1, p + 1))
                    }
                    className="mz-btn-secondary px-3 py-1 text-xs font-semibold disabled:opacity-40 cursor-pointer"
                  >
                    Próxima
                  </button>
                </div>
              )}
            </>
          )}
        </div>
      )}

      {/* =====================================================================
          MODAIS DE FORMULÁRIO (ESTUDO ESTRATÉGICO & BRIEFING LINK PAGE)
          ===================================================================== */}
      <StudyFormModal
        isOpen={studyModalOpen}
        onClose={() => setStudyModalOpen(false)}
        onSuccess={(msg) => {
          setStudyModalOpen(false);
          setFeedbackBanner({ type: "success", text: msg });
          fetchAllData();
        }}
      />
      <LinkPageBriefingModal
        isOpen={linkPageModalOpen}
        onClose={() => setLinkPageModalOpen(false)}
        onSuccess={(msg) => {
          setLinkPageModalOpen(false);
          setFeedbackBanner({ type: "success", text: msg });
          fetchAllData();
        }}
      />
    </div>
  );
}
