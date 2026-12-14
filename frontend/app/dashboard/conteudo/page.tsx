"use client";

import React, { useState, useEffect, useCallback, Suspense } from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import {
  PenTool,
  Copy,
  Check,
  RotateCw,
  Video,
  Layers,
  Smartphone,
  FileText,
  ArrowRight,
  ShieldCheck,
  Compass,
  CheckCircle2,
  Radar,
  Lock,
  Download,
  Plus,
  BookOpen,
  UserSearch,
  Globe2,
  Award,
  Sliders,
  Megaphone,
  ScrollText,
  Target,
  Calendar,
  BarChart3,
  Building2,
} from "lucide-react";
import PlanWizardModal from "@/components/dashboard/estudio-v3/PlanWizardModal";
import PlanHorizonsView from "@/components/dashboard/estudio-v3/PlanHorizonsView";
import CalendarMultiView from "@/components/dashboard/estudio-v3/CalendarMultiView";
import BatchProductionView from "@/components/dashboard/estudio-v3/BatchProductionView";
import LiveMetricsView from "@/components/dashboard/estudio-v3/LiveMetricsView";
import ExportsAndApprovalsView from "@/components/dashboard/estudio-v3/ExportsAndApprovalsView";
import AgencyPortfolioView from "@/components/dashboard/estudio-v3/AgencyPortfolioView";
import StudioOnboardingGuide from "@/components/dashboard/estudio-v3/StudioOnboardingGuide";
import {
  AccessibleWorkspacesSummary,
  CalendarWindowResponse,
  HorizonCode,
  PieceFormat,
  PlanningWizardContext,
  ProductionDraftBlock,
  ProductionQueueItem,
  STATUS_LABELS,
  StudioMainTab,
  StudioPlanDetail,
  StudioPlanItemRow,
  formatLabelShort,
  formatNumberBr,
  slugToPieceFormat,
} from "@/components/dashboard/estudio-v3/types";
import { exportStudioPieceToPdf } from "@/lib/exportContentPdf";
import { useActiveClient } from "@/contexts/ActiveClientContext";

interface MarkerSuggestion {
  label: string;
  pillar: string;
  suggestion: string;
}

interface StudioBlock {
  id: string;
  tag: string;
  role: "swipe_50" | "identity_50" | string;
  template_pattern: string;
  content: string;
  markers: MarkerSuggestion[];
}

interface CuratedLetterDossier {
  id?: string;
  db_id?: number;
  study_id?: number;
  study_number?: number;
  letter_number?: number;
  title?: string;
  author?: string;
  category?: string;
  framework?: string;
  unique_mechanism?: string;
  big_idea?: string;
  reusable_big_idea?: string;
  hook_variations?: Array<{ angle: string; hook: string; why_it_works: string }>;
  module_3_deliverables?: {
    big_idea?: { reusable_big_idea?: string; content?: string };
    five_hooks?: { items?: Array<{ angle: string; hook: string; why_it_works: string }> };
    editorial_line?: { pillars?: Array<{ number: number; name: string; description: string }> };
    topic_bank_24?: {
      items?: Array<{
        number: number;
        title: string;
        category: string;
        objective: string;
        suggested_format: string;
      }>;
    };
    offer_engineering?: { content?: string };
    guarantee_engineering?: { content?: string };
  };
  prisma_transposition?: {
    prisma_ready?: boolean;
    transposed_hooks?: Array<{
      number: number;
      original_angle: string;
      prisma_pillar: string;
      client_hook: string;
    }>;
    transposed_pillars?: Array<{
      number: number;
      prisma_anchor: string;
      ratio_tag: string;
      client_direction: string;
    }>;
    transposed_topics_24?: Array<{
      number: number;
      original_title: string;
      client_title: string;
      category: string;
      suggested_format: string;
      ratio_tag: string;
      primary_prisma_pillar: string;
    }>;
  };
}

interface CaptionTemplateMeta {
  id: string;
  swipe_ref: string;
  name: string;
  goal: string;
}

interface StudyDna {
  brand_name: string;
  niche: string;
  offer: string;
  persona_pain: string;
  persona_desire: string;
  persona_quote: string;
  persona_objection: string;
  market_bottleneck: string;
  common_enemy: string;
  positioning_thesis: string;
  unique_mechanism: string;
  voice_tone: string;
  cta_keyword: string;
  editorial_territories: Array<{ name: string; hook: string; angle: string }>;
}

const FORMAT_OPTIONS: Array<{
  id: PieceFormat;
  label: string;
  icon: React.ComponentType<{ className?: string }>;
}> = [
  { id: "Reels", label: "Reels", icon: Video },
  { id: "Carrossel", label: "Carrossel (12 Slides)", icon: Layers },
  { id: "Anúncio", label: "Anúncio", icon: Megaphone },
  { id: "Carta de Vendas", label: "Carta de Vendas", icon: ScrollText },
  { id: "Post Estático", label: "Post Estático", icon: FileText },
  { id: "Stories", label: "Stories", icon: Smartphone },
];

function highlightPatternMarkers(pattern: string) {
  const parts = String(pattern || "").split(/(\[[^\]]+\])/g);
  return parts.map((part, i) => {
    if (part.startsWith("[") && part.endsWith("]")) {
      return (
        <span
          key={i}
          className="px-1.5 py-0.5 mx-0.5 rounded bg-[var(--mz-gold)]/20 text-[var(--mz-gold-text)] border border-[var(--mz-gold)]/40 font-mono text-[10px] font-bold"
        >
          {part}
        </span>
      );
    }
    return <React.Fragment key={i}>{part}</React.Fragment>;
  });
}

function resolveTemplateIdForFormat(fmt: PieceFormat): string {
  if (fmt === "Carta de Vendas") return "carta_vendas_cliente";
  if (fmt === "Anúncio") return "carta_anuncio_10_etapas";
  if (fmt === "Stories") return "carta_51_stories_diagnostico";
  return "carta_01_bifurcacao";
}

function StudioMarcoZeroV3App() {
  const searchParams = useSearchParams();
  const initialPauta = searchParams.get("pauta") || "";
  const initialLetterId = searchParams.get("letter_id") || searchParams.get("ref_id") || "";
  const initialFormatParam = searchParams.get("format") || "";
  const rawTabParam = searchParams.get("tab") || "";

  const resolvedInitialTab: StudioMainTab =
    rawTabParam === "agency"
      ? "agency"
      : rawTabParam === "audit" || rawTabParam === "metrics"
        ? "metrics"
        : rawTabParam === "calendar"
          ? "calendar"
          : rawTabParam === "export"
            ? "export"
            : initialPauta || initialLetterId || initialFormatParam || rawTabParam === "production"
              ? "production"
              : "plan";

  const [mainTab, setMainTab] = useState<StudioMainTab>(resolvedInitialTab);
  const [productionMode, setProductionMode] = useState<"batch" | "standalone">(
    initialPauta || initialLetterId || initialFormatParam ? "standalone" : "batch"
  );
  const { activeTenantId, selectClient } = useActiveClient();
  const [loadingWorkspace, setLoadingWorkspace] = useState(true);
  const [workspacesSummary, setWorkspacesSummary] = useState<AccessibleWorkspacesSummary | null>(null);
  const [selectedTenantId, setSelectedTenantId] = useState<number | null>(activeTenantId);

  useEffect(() => {
    if (activeTenantId !== null && activeTenantId !== selectedTenantId) {
      setSelectedTenantId(activeTenantId);
    }
  }, [activeTenantId, selectedTenantId]);

  const handleSelectTenant = useCallback(
    (tid: number) => {
      if (!Number.isFinite(tid) || tid <= 0) return;
      setSelectedTenantId(tid);
      if (tid !== activeTenantId) {
        selectClient(tid);
      }
    },
    [activeTenantId, selectClient]
  );

  // Gate PRISMA & Contexto Base
  const [studioUnlocked, setStudioUnlocked] = useState(false);
  const [prerequisites, setPrerequisites] = useState<{
    form_completed: boolean;
    study_delivered: boolean;
    study_status: string;
    missing_message?: string | null;
  }>({
    form_completed: false,
    study_delivered: false,
    study_status: "not_started",
  });
  const [studyDna, setStudyDna] = useState<StudyDna | null>(null);
  const [wizardContext, setWizardContext] = useState<PlanningWizardContext | null>(null);
  const [calendarWindow, setCalendarWindow] = useState<CalendarWindowResponse | null>(null);
  const [wizardOpen, setWizardOpen] = useState(false);

  // Estado dos Planos em 4 Horizontes & Calendário
  const [plansByHorizon, setPlansByHorizon] = useState<Partial<Record<HorizonCode, StudioPlanDetail>>>({});
  const [activeHorizon, setActiveHorizon] = useState<HorizonCode>("12m");
  const [ruleWarnings, setRuleWarnings] = useState<string[]>([]);

  // Catálogos Swipe File & Legendas para a aba Produção
  const [captionTemplates, setCaptionTemplates] = useState<CaptionTemplateMeta[]>([]);
  const [swipeHighlights, setSwipeHighlights] = useState<
    Array<{ id: string; db_id?: number; study_number?: number; title: string; author: string }>
  >([]);
  const [watchingCount, setWatchingCount] = useState(0);
  const [leftProductionRail, setLeftProductionRail] = useState<"plan_queue" | "topics24">("plan_queue");
  const [dossierQuickTab, setDossierQuickTab] = useState<"hooks" | "pillars" | "offer" | "guarantee">("hooks");

  // Estado da Peça Ativa na Aba Produção
  const [activePlanItemId, setActivePlanItemId] = useState<number | null>(null);
  const [activePieceId, setActivePieceId] = useState<number | null>(null);
  const [activeTrackingCode, setActiveTrackingCode] = useState<string | null>(null);
  const [pieceTitle, setPieceTitle] = useState("");
  const [pieceFormat, setPieceFormat] = useState<PieceFormat>("Reels");
  const [piecePillar, setPiecePillar] = useState("Autoridade Estratégica");
  const [pieceObjective, setPieceObjective] = useState("Gerar alcance qualificado e conversas comerciais");
  const [pieceDateLabel, setPieceDateLabel] = useState("Item do Plano");
  const [pieceRatioTag, setPieceRatioTag] = useState("60% Marca");
  const [pieceRationale, setPieceRationale] = useState("");

  const [selectedContentTemplateId, setSelectedContentTemplateId] = useState("carta_01_bifurcacao");
  const [selectedCaptionTemplateId, setSelectedCaptionTemplateId] = useState("legenda_01_contraste");
  const [selectedSwipeLetterId, setSelectedSwipeLetterId] = useState<string>("");

  const [swipeLetterLabel, setSwipeLetterLabel] = useState("Swipe File Marco Zero");
  const [templatePrinciple, setTemplatePrinciple] = useState("");
  const [blocks, setBlocks] = useState<StudioBlock[]>([]);
  const [curatedDossier, setCuratedDossier] = useState<CuratedLetterDossier | null>(null);

  const [captionTemplateName, setCaptionTemplateName] = useState("Legenda Swipe File");
  const [captionHook, setCaptionHook] = useState("");
  const [captionBody, setCaptionBody] = useState("");
  const [captionCta, setCaptionCta] = useState("");

  const [applyingTemplate, setApplyingTemplate] = useState(false);
  const [markingReady, setMarkingReady] = useState(false);
  const [exportingPdf, setExportingPdf] = useState(false);
  const [copiedAll, setCopiedAll] = useState(false);
  const [readyAlert, setReadyAlert] = useState<{
    trackingCode: string;
    watchedHook: string;
    message: string;
  } | null>(null);

  const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

  const getAuthHeaders = useCallback((): Record<string, string> => {
    const token =
      typeof window !== "undefined"
        ? localStorage.getItem("orion_token") || sessionStorage.getItem("orion_token")
        : null;
    return {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
    };
  }, []);

  const applyTemplateToWorkbench = useCallback(
    async (opts: {
      title: string;
      format: PieceFormat;
      pillar: string;
      contentTplId: string;
      captionTplId: string;
      swipeId?: string;
    }) => {
      setApplyingTemplate(true);
      setReadyAlert(null);
      try {
        const res = await fetch(`${API_URL}/api/content/apply-template`, {
          method: "POST",
          headers: getAuthHeaders(),
          body: JSON.stringify({
            title: opts.title,
            format: opts.format,
            pillar: opts.pillar,
            content_template_id: opts.contentTplId,
            caption_template_id: opts.captionTplId,
            swipe_letter_id: opts.swipeId || null,
          }),
        });
        if (res.ok) {
          const data = await res.json();
          if (data.content) {
            setSwipeLetterLabel(data.content.swipe_letter || "Swipe File");
            setTemplatePrinciple(data.content.principle || "");
            setBlocks(data.content.blocks || []);
            setCuratedDossier(data.content.curated_dossier || null);
          }
          if (data.caption) {
            setCaptionTemplateName(data.caption.caption_template_name || "Legenda Swipe File");
            setCaptionHook(data.caption.hook_line || "");
            setCaptionBody(data.caption.body || "");
            setCaptionCta(data.caption.cta_line || "");
          }
        }
      } catch {
        // erro silencioso de rede
      } finally {
        setApplyingTemplate(false);
      }
    },
    [API_URL, getAuthHeaders]
  );

  // Carrega um StudioPlanItem real diretamente na Bancada de Produção
  const loadPlanItemIntoProduction = useCallback(
    (item: StudioPlanItemRow, switchTab = true) => {
      const fmt = slugToPieceFormat(item.format);
      const tplId = resolveTemplateIdForFormat(fmt);
      const swipeId = item.swipe_library_item_id ? `db-${item.swipe_library_item_id}` : "";

      setActivePlanItemId(item.id);
      setActivePieceId(null);
      setActiveTrackingCode(null);
      setPieceTitle(item.title);
      setPieceFormat(fmt);
      setPiecePillar(item.pillar_name);
      setPieceDateLabel(`${item.scheduled_date} · Slot #${item.slot_order}`);
      setPieceRatioTag(item.role_family === "brand" ? "Construção de Marca" : "Ativação Comercial");
      setPieceObjective(`Meta: ${item.target_kpi} · Consciência: ${item.awareness_stage}`);
      setPieceRationale(item.strategic_rationale || "");
      setSelectedContentTemplateId(tplId);
      if (swipeId) setSelectedSwipeLetterId(swipeId);

      applyTemplateToWorkbench({
        title: item.title,
        format: fmt,
        pillar: item.pillar_name,
        contentTplId: tplId,
        captionTplId: selectedCaptionTemplateId,
        swipeId: swipeId || selectedSwipeLetterId || undefined,
      });

      if (switchTab) {
        setProductionMode("batch");
        setMainTab("production");
      }
    },
    [applyTemplateToWorkbench, selectedCaptionTemplateId, selectedSwipeLetterId]
  );

  const loadWorkspacesSummary = useCallback(async () => {
    try {
      const res = await fetch(`${API_URL}/api/studio/agency/workspaces`, {
        headers: getAuthHeaders(),
      });
      if (res.ok) {
        const data: AccessibleWorkspacesSummary = await res.json();
        setWorkspacesSummary(data);
        if (!selectedTenantId && !activeTenantId && data.workspaces.length > 0) {
          handleSelectTenant(data.workspaces[0].tenant_id);
        }
        return data;
      }
    } catch {
      // silencioso
    }
    return null;
  }, [API_URL, activeTenantId, getAuthHeaders, handleSelectTenant, selectedTenantId]);

  // Carrega os planos existentes do workspace e hidrata o plano imediato (1m) com seus itens
  const loadExistingPlans = useCallback(
    async (tenantIdOverride?: number | null) => {
      const tid = tenantIdOverride !== undefined ? tenantIdOverride : selectedTenantId;
      const qs = tid ? `?tenant_id=${tid}` : "";
      const listRes = await fetch(`${API_URL}/api/studio/plans${qs}`, {
        headers: getAuthHeaders(),
      });
      if (!listRes.ok) {
        setPlansByHorizon({});
        return {};
      }

      const listData = await listRes.json();
      const plans: StudioPlanDetail[] = listData.plans || [];
      const byH: Partial<Record<HorizonCode, StudioPlanDetail>> = {};

      for (const p of plans) {
        if (!byH[p.horizon]) {
          byH[p.horizon] = p;
        }
      }

      // Carrega os itens detalhados do plano imediato (1m) se existir
      if (byH["1m"]) {
        const detailRes = await fetch(`${API_URL}/api/studio/plans/${byH["1m"].id}${qs}`, {
          headers: getAuthHeaders(),
        });
        if (detailRes.ok) {
          byH["1m"] = await detailRes.json();
        }
      }

      setPlansByHorizon(byH);
      if (byH["12m"]) setActiveHorizon("12m");
      else if (byH["6m"]) setActiveHorizon("6m");
      else if (byH["3m"]) setActiveHorizon("3m");
      else if (byH["1m"]) setActiveHorizon("1m");

      return byH;
    },
    [API_URL, getAuthHeaders, selectedTenantId]
  );

  const loadCalendarWindow = useCallback(
    async (tenantIdOverride?: number | null) => {
      const tid = tenantIdOverride !== undefined ? tenantIdOverride : selectedTenantId;
      const qs = tid ? `&tenant_id=${tid}` : "";
      const calRes = await fetch(`${API_URL}/api/studio/calendar/window?months=12${qs}`, {
        headers: getAuthHeaders(),
      });
      if (calRes.ok) {
        setCalendarWindow(await calRes.json());
      }
    },
    [API_URL, getAuthHeaders, selectedTenantId]
  );

  const bootstrapStudioV3 = useCallback(async () => {
    setLoadingWorkspace(true);
    try {
      const wsSummary = await loadWorkspacesSummary();
      const activeTid =
        selectedTenantId ?? activeTenantId ?? wsSummary?.workspaces?.[0]?.tenant_id ?? null;
      const tidAnd = activeTid ? `&tenant_id=${activeTid}` : "";
      const tidQ = activeTid ? `?tenant_id=${activeTid}` : "";

      const [wsRes, ctxRes] = await Promise.all([
        fetch(`${API_URL}/api/content/studio-workspace?cadence=crescimento_5x${tidAnd}`, {
          headers: getAuthHeaders(),
        }),
        fetch(`${API_URL}/api/studio/plans/context${tidQ}`, {
          headers: getAuthHeaders(),
        }),
      ]);

      let unlocked = false;
      let loadedDna: StudyDna | null = null;
      let loadedSwipes: Array<{ id: string; db_id?: number; study_number?: number; title: string; author: string }> = [];

      if (wsRes.ok) {
        const wsData = await wsRes.json();
        unlocked = Boolean(wsData.studio_unlocked);
        loadedDna = wsData.study_dna || null;
        loadedSwipes = wsData.swipe_highlights || [];
        setStudioUnlocked(unlocked);
        setPrerequisites(
          wsData.prerequisites || {
            form_completed: false,
            study_delivered: false,
            study_status: "not_started",
          }
        );
        setStudyDna(loadedDna);
        setCaptionTemplates(wsData.caption_templates || []);
        setSwipeHighlights(loadedSwipes);
        setWatchingCount((wsData.watching_pieces || []).length);
        if (loadedSwipes.length > 0 && !selectedSwipeLetterId) {
          setSelectedSwipeLetterId(loadedSwipes[0].id);
        }
      }

      if (ctxRes.ok) {
        setWizardContext(await ctxRes.json());
      }

      if (unlocked) {
        const [, byH] = await Promise.all([
          loadCalendarWindow(activeTid),
          loadExistingPlans(activeTid),
        ]);
        const hasAnyPlan = Object.keys(byH).length > 0;

        if (!hasAnyPlan && !initialPauta && !initialLetterId) {
          setWizardOpen(true);
        }

        // Inicializa a bancada de Produção: ou pelo link da Biblioteca (?pauta / ?letter_id) ou pelo 1º item real do Plano 1m
        if (initialPauta || initialLetterId || initialFormatParam) {
          const validFormats: PieceFormat[] = [
            "Reels",
            "Carrossel",
            "Anúncio",
            "Carta de Vendas",
            "Post Estático",
            "Stories",
          ];
          const fmt: PieceFormat = validFormats.includes(initialFormatParam as PieceFormat)
            ? (initialFormatParam as PieceFormat)
            : "Reels";
          const tplId = resolveTemplateIdForFormat(fmt);
          const titleToUse =
            initialPauta ||
            (fmt === "Carta de Vendas"
              ? `Carta de Vendas · ${loadedDna?.brand_name || "Sua Oferta"}`
              : `Modelagem Direta · ${loadedDna?.brand_name || "Sua Marca"}`);
          setPieceTitle(titleToUse);
          setPieceFormat(fmt);
          setSelectedContentTemplateId(tplId);
          if (initialLetterId) setSelectedSwipeLetterId(initialLetterId);
          applyTemplateToWorkbench({
            title: titleToUse,
            format: fmt,
            pillar: "Modelagem Direta do Swipe File",
            contentTplId: tplId,
            captionTplId: "legenda_01_contraste",
            swipeId: initialLetterId || loadedSwipes[0]?.id,
          });
        } else if (byH["1m"]?.items && byH["1m"].items.length > 0) {
          loadPlanItemIntoProduction(byH["1m"].items[0], false);
        }
      }
    } catch {
      // erro de conexão
    } finally {
      setLoadingWorkspace(false);
    }
  }, [
    API_URL,
    activeTenantId,
    applyTemplateToWorkbench,
    getAuthHeaders,
    initialFormatParam,
    initialLetterId,
    initialPauta,
    loadCalendarWindow,
    loadExistingPlans,
    loadPlanItemIntoProduction,
    loadWorkspacesSummary,
    selectedSwipeLetterId,
    selectedTenantId,
  ]);

  useEffect(() => {
    bootstrapStudioV3();
  }, [bootstrapStudioV3]);

  // Ações de Calendário e Plano
  const handleAddCustomCalendarDate = async (payload: {
    title: string;
    event_date: string;
    prep_days_before: number;
  }) => {
    const res = await fetch(`${API_URL}/api/studio/calendar/custom-events`, {
      method: "POST",
      headers: getAuthHeaders(),
      body: JSON.stringify({
        title: payload.title,
        event_date: payload.event_date,
        prep_days_before: payload.prep_days_before,
        recurring_annually: false,
        tenant_id: selectedTenantId || undefined,
      }),
    });
    if (res.ok) {
      await loadCalendarWindow();
    }
  };

  const handleGeneratePlanFromWizard = async (payload: {
    primary_objective: string;
    start_date: string;
    root_horizon: HorizonCode;
    business_model: string;
    operation_mode: string;
    cadence_per_week: number;
    custom_brand_pct: number | null;
    product_name: string;
    offer_price_brl: number | null;
    target_followers_12m: number;
    target_leads_12m: number;
    target_revenue_brl_12m: number;
    muted_calendar_slugs: string[];
  }) => {
    const res = await fetch(`${API_URL}/api/studio/plans/generate`, {
      method: "POST",
      headers: getAuthHeaders(),
      body: JSON.stringify({
        ...payload,
        tenant_id: selectedTenantId || undefined,
      }),
    });
    if (res.ok) {
      const suite = await res.json();
      const plansMap: Partial<Record<HorizonCode, StudioPlanDetail>> = suite.plans_by_horizon || {};
      setPlansByHorizon(plansMap);
      setActiveHorizon(payload.root_horizon);
      setWizardOpen(false);
      setRuleWarnings([]);
      await loadCalendarWindow();
      const firstItem = plansMap["1m"]?.items?.[0];
      if (firstItem) {
        loadPlanItemIntoProduction(firstItem, false);
      }
      setMainTab("plan");
    }
  };

  const handleDeriveNextSlice = async (
    parentPlanId: number,
    targetHorizon: HorizonCode,
    sliceStartDate: string
  ) => {
    const res = await fetch(`${API_URL}/api/studio/plans/${parentPlanId}/derive`, {
      method: "POST",
      headers: getAuthHeaders(),
      body: JSON.stringify({
        target_horizon: targetHorizon,
        slice_start_date: sliceStartDate,
      }),
    });
    if (res.ok) {
      const derived: StudioPlanDetail = await res.json();
      setPlansByHorizon((prev) => ({ ...prev, [targetHorizon]: derived }));
      setActiveHorizon(targetHorizon);
    }
  };

  const handleReschedulePlanItem = async (itemId: number, newDateIso: string) => {
    // Atualização otimista na visão de 1m
    setPlansByHorizon((prev) => {
      const curr1m = prev["1m"];
      if (!curr1m?.items) return prev;
      return {
        ...prev,
        "1m": {
          ...curr1m,
          items: curr1m.items.map((it) =>
            it.id === itemId ? { ...it, scheduled_date: newDateIso } : it
          ),
        },
      };
    });

    const res = await fetch(`${API_URL}/api/studio/plans/items/${itemId}`, {
      method: "PATCH",
      headers: getAuthHeaders(),
      body: JSON.stringify({ scheduled_date: newDateIso }),
    });
    if (res.ok) {
      const data = await res.json();
      setRuleWarnings(data.warnings || []);
      if (data.quality_audit) {
        setPlansByHorizon((prev) => {
          const curr1m = prev["1m"];
          if (!curr1m) return prev;
          return { ...prev, "1m": { ...curr1m, quality_audit: data.quality_audit } };
        });
      }
    }
  };

  // Ações da Bancada de Produção
  const handleBlockContentChange = (blockId: string, newText: string) => {
    setBlocks((prev) => prev.map((b) => (b.id === blockId ? { ...b, content: newText } : b)));
  };

  const handleInsertMarkerSuggestion = (blockId: string, suggestionText: string) => {
    setBlocks((prev) =>
      prev.map((b) => {
        if (b.id !== blockId) return b;
        if (/\[[^\]]+\]/.test(b.content)) {
          return { ...b, content: b.content.replace(/\[[^\]]+\]/, suggestionText) };
        }
        return { ...b, content: `${b.content.trim()} ${suggestionText}`.trim() };
      })
    );
  };

  const assembledScript = blocks
    .map((b, idx) => `[${idx + 1}. ${b.tag}]\n${b.content.trim()}`)
    .join("\n\n");

  const assembledCaption = [captionHook.trim(), captionBody.trim(), captionCta.trim()]
    .filter(Boolean)
    .join("\n\n");

  const handleExportPiecePdf = async () => {
    setExportingPdf(true);
    try {
      await exportStudioPieceToPdf({
        brandName: studyDna?.brand_name || "Sua Marca",
        niche: studyDna?.niche || "Posicionamento Autoral",
        pieceTitle,
        dayLabel: pieceDateLabel,
        format: pieceFormat,
        pillar: piecePillar,
        ratioTag: pieceRatioTag,
        swipeLetterLabel,
        templatePrinciple,
        captionTemplateName,
        trackingCode: activeTrackingCode,
        studyDna: studyDna || undefined,
        blocks,
        captionHook,
        assembledCaption,
      });
    } finally {
      setExportingPdf(false);
    }
  };

  const handlePrintPlanExecutiveSummary = () => {
    if (typeof window === "undefined") return;
    const plan = plansByHorizon[activeHorizon] || plansByHorizon["12m"] || plansByHorizon["1m"];
    const items = plansByHorizon["1m"]?.items || [];
    if (!plan) return;

    const win = window.open("", "_blank", "width=920,height=960");
    if (!win) return;

    const goalsRows = plan.goals
      .map(
        (g) =>
          `<tr>
            <td style="padding:8px;border-bottom:1px solid #E5DEC9;"><strong>${g.label}</strong></td>
            <td style="padding:8px;border-bottom:1px solid #E5DEC9;">${g.family === "brand" ? "Marca (Longo Prazo)" : "Ativação (Curto Prazo)"}</td>
            <td style="padding:8px;border-bottom:1px solid #E5DEC9;">${formatNumberBr(g.current_value, g.unit)} / ${formatNumberBr(g.target_value, g.unit)}</td>
            <td style="padding:8px;border-bottom:1px solid #E5DEC9;">${g.achievement_pct}%</td>
          </tr>`
      )
      .join("");

    const itemsRows = items
      .map(
        (it) =>
          `<tr>
            <td style="padding:7px;border-bottom:1px solid #E5DEC9;font-family:monospace;">${it.scheduled_date}</td>
            <td style="padding:7px;border-bottom:1px solid #E5DEC9;">${formatLabelShort(it.format)}</td>
            <td style="padding:7px;border-bottom:1px solid #E5DEC9;">${it.role_family === "brand" ? "Marca" : "Ativação"}</td>
            <td style="padding:7px;border-bottom:1px solid #E5DEC9;"><strong>${it.title}</strong></td>
            <td style="padding:7px;border-bottom:1px solid #E5DEC9;">${it.swipe_study_label || ""}</td>
          </tr>`
      )
      .join("");

    win.document.write(`<!DOCTYPE html>
      <html>
      <head><title>Plano Estratégico Marco Zero - ${plan.title}</title></head>
      <body style="font-family:Georgia,serif;background:#FAF8F4;color:#261810;padding:36px;">
        <div style="border-bottom:2px solid #261810;padding-bottom:14px;margin-bottom:20px;">
          <div style="font-size:11px;letter-spacing:0.18em;color:#8A6832;text-transform:uppercase;font-family:monospace;">MARCO ZERO · PLANO ESTRATÉGICO DE CONTEÚDO</div>
          <h1 style="margin:6px 0 4px 0;font-size:26px;">${plan.title}</h1>
          <div style="font-size:13px;color:#6E5D4F;">Objetivo: ${plan.primary_objective} · Período: ${plan.start_date} a ${plan.end_date} · Mix: ${plan.brand_mix_pct}% Marca / ${plan.activation_mix_pct}% Ativação</div>
        </div>
        <h2 style="font-size:18px;margin-top:20px;">1. Metas Planejadas vs. Realizadas</h2>
        <table style="width:100%;border-collapse:collapse;font-size:12.5px;background:#FFFFFF;border:1px solid #E5DEC9;">
          <thead><tr style="background:#F3EFE6;text-align:left;"><th style="padding:8px;">Indicador</th><th style="padding:8px;">Família</th><th style="padding:8px;">Progresso</th><th style="padding:8px;">%</th></tr></thead>
          <tbody>${goalsRows}</tbody>
        </table>
        <h2 style="font-size:18px;margin-top:24px;">2. Calendário Imediato Peça a Peça (${items.length} conteúdos)</h2>
        <table style="width:100%;border-collapse:collapse;font-size:12px;background:#FFFFFF;border:1px solid #E5DEC9;">
          <thead><tr style="background:#F3EFE6;text-align:left;"><th style="padding:7px;">Data</th><th style="padding:7px;">Formato</th><th style="padding:7px;">Papel</th><th style="padding:7px;">Pauta</th><th style="padding:7px;">Swipe File</th></tr></thead>
          <tbody>${itemsRows}</tbody>
        </table>
        <script>window.onload=function(){window.print();}</script>
      </body>
      </html>`);
    win.document.close();
  };

  const handleCopyCompletePiece = () => {
    const fullText = [
      `PEÇA: ${pieceTitle} (${pieceFormat} · ${piecePillar})`,
      `SWIPE FILE: ${swipeLetterLabel}`,
      "",
      "=== ROTEIRO MOLDADO ===",
      assembledScript,
      "",
      `=== LEGENDA OFICIAL (${captionTemplateName}) ===`,
      assembledCaption,
    ].join("\n");
    navigator.clipboard.writeText(fullText);
    setCopiedAll(true);
    setTimeout(() => setCopiedAll(false), 2200);
  };

  const handleMarkContentReady = async () => {
    if (!pieceTitle.trim() || blocks.length === 0) return;
    setMarkingReady(true);
    setReadyAlert(null);

    try {
      const res = await fetch(`${API_URL}/api/content/mark-ready`, {
        method: "POST",
        headers: getAuthHeaders(),
        body: JSON.stringify({
          piece_id: activePieceId,
          plan_item_id: activePlanItemId,
          title: pieceTitle.trim(),
          format: pieceFormat,
          pillar: piecePillar,
          objective: pieceObjective,
          content_template_id: selectedContentTemplateId,
          content_template_name: swipeLetterLabel,
          caption_template_id: selectedCaptionTemplateId,
          caption_template_name: captionTemplateName,
          swipe_letter_label: swipeLetterLabel,
          script_blocks: blocks,
          assembled_script: assembledScript,
          caption_hook: captionHook.trim(),
          assembled_caption: assembledCaption,
          cta: captionCta.trim(),
        }),
      });

      if (res.ok) {
        const data = await res.json();
        setActivePieceId(data.piece_id);
        setActiveTrackingCode(data.tracking_code);
        setWatchingCount((c) => c + 1);

        if (activePlanItemId) {
          setPlansByHorizon((prev) => {
            const curr1m = prev["1m"];
            if (!curr1m?.items) return prev;
            return {
              ...prev,
              "1m": {
                ...curr1m,
                items: curr1m.items.map((it) =>
                  it.id === activePlanItemId
                    ? { ...it, status: "ready_monitoring", title: pieceTitle.trim() }
                    : it
                ),
              },
            };
          });
        }

        setReadyAlert({
          trackingCode: data.tracking_code,
          watchedHook: data.watched_hook,
          message: data.message,
        });
      }
    } catch {
      // ignore
    } finally {
      setMarkingReady(false);
    }
  };

  if (loadingWorkspace) {
    return (
      <div className="py-24 flex flex-col items-center justify-center gap-3">
        <RotateCw className="w-7 h-7 text-[var(--mz-gold)] animate-spin" />
        <p className="text-xs font-medium text-[var(--mz-muted)]">
          Carregando Estúdio Marco Zero v3 (Planos em 4 Horizontes, Calendário Comercial e Swipe File)...
        </p>
      </div>
    );
  }

  const showWorkspaceBar =
    Boolean(workspacesSummary?.agency_mode_enabled) ||
    (workspacesSummary?.workspaces?.length || 0) > 1;
  const activeWsMeta = workspacesSummary?.workspaces?.find(
    (w) => w.tenant_id === selectedTenantId
  );

  // =========================================================================
  // GATE PRISMA OBRIGATÓRIO (PRESERVANDO ACESSO À ABA AGÊNCIA SE HABILITADA)
  // =========================================================================
  if (!studioUnlocked && mainTab !== "agency") {
    return (
      <div className="max-w-4xl mx-auto py-8 space-y-6">
        {showWorkspaceBar && workspacesSummary && (
          <div className="p-4 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] flex flex-wrap items-center justify-between gap-3">
            <div className="flex items-center gap-2.5">
              <Building2 className="w-4 h-4 text-[var(--mz-gold-text)]" />
              <span className="font-mono text-[10px] font-bold uppercase text-[var(--mz-muted)]">
                Cliente Ativo:
              </span>
              <select
                value={selectedTenantId || ""}
                onChange={(e) => handleSelectTenant(Number(e.target.value))}
                aria-label="Alternar cliente ativo no Estúdio"
                className="px-3 py-1.5 rounded-xl bg-[var(--mz-bg)] border border-[var(--mz-rule)] text-xs font-bold text-[var(--mz-text)]"
              >
                {workspacesSummary.workspaces.map((w) => (
                  <option key={w.tenant_id} value={w.tenant_id}>
                    {w.name} ({w.my_role_label})
                  </option>
                ))}
              </select>
            </div>
            {workspacesSummary.agency_mode_enabled && (
              <button
                type="button"
                onClick={() => setMainTab("agency")}
                className="mz-btn-secondary px-3.5 py-1.5 text-xs font-bold inline-flex items-center gap-1.5 cursor-pointer"
              >
                <Building2 className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
                <span>Abrir Portfólio da Agência</span>
              </button>
            )}
          </div>
        )}
        <div className="p-8 sm:p-10 rounded-3xl bg-[var(--mz-surface)] border border-[var(--mz-gold)]/40 shadow-[0_24px_60px_-20px_rgba(38,24,16,0.18)] space-y-6">
          <div className="space-y-2 max-w-2xl">
            <span className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-[var(--mz-gold)]/15 border border-[var(--mz-gold)]/35 font-mono text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-gold-text)]">
              <Lock className="w-3 h-3" /> Protocolo de Integração Marco Zero
            </span>
            <h1 className="font-abhaya text-3xl sm:text-4xl font-bold text-[var(--mz-text)] leading-tight">
              O Planejamento Estratégico nasce do seu Estudo PRISMA
            </h1>
            <p className="text-xs sm:text-sm text-[var(--mz-muted)] leading-relaxed">
              Para construir seus planos de <strong className="text-[var(--mz-text)]">12, 6, 3 e 1 mês</strong> cruzando CEPs reais, sazonalidade e as cartas clássicas do <strong className="text-[var(--mz-text)]">Swipe File</strong>, conclua as duas etapas abaixo:
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div
              className={`p-5 rounded-2xl border flex flex-col justify-between gap-4 ${
                prerequisites.form_completed
                  ? "bg-emerald-500/5 border-emerald-500/30"
                  : "bg-[var(--mz-subtle)] border-[var(--mz-gold)]/45"
              }`}
            >
              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <span className="font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--mz-gold-text)]">
                    PRÉ-REQUISITO 01
                  </span>
                  {prerequisites.form_completed ? (
                    <span className="inline-flex items-center gap-1 text-[11px] font-bold text-emerald-600">
                      <CheckCircle2 className="w-3.5 h-3.5" /> Preenchido
                    </span>
                  ) : (
                    <span className="text-[11px] font-semibold text-[var(--mz-gold-text)]">Pendente</span>
                  )}
                </div>
                <h3 className="font-abhaya text-xl font-bold text-[var(--mz-text)]">
                  Formulário de Diagnóstico do Negócio
                </h3>
                <p className="text-xs text-[var(--mz-muted)] leading-relaxed">
                  Mapeia sua oferta, mecanismo único, concorrentes, inimigo em comum e voz da marca.
                </p>
              </div>
              <Link
                href="/dashboard/meu-negocio"
                className="mz-btn-primary px-4 py-2.5 text-xs font-bold inline-flex items-center justify-center gap-2"
              >
                <span>{prerequisites.form_completed ? "Revisar em Meu Negócio" : "Preencher Formulário"}</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </Link>
            </div>

            <div
              className={`p-5 rounded-2xl border flex flex-col justify-between gap-4 ${
                prerequisites.study_delivered
                  ? "bg-emerald-500/5 border-emerald-500/30"
                  : "bg-[var(--mz-subtle)] border-[var(--mz-rule)]"
              }`}
            >
              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <span className="font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--mz-gold-text)]">
                    PRÉ-REQUISITO 02
                  </span>
                  {prerequisites.study_delivered ? (
                    <span className="inline-flex items-center gap-1 text-[11px] font-bold text-emerald-600">
                      <CheckCircle2 className="w-3.5 h-3.5" /> Entregue
                    </span>
                  ) : (
                    <span className="text-[11px] font-semibold text-[var(--mz-muted)]">
                      Status: {prerequisites.study_status === "not_started" ? "Não iniciado" : prerequisites.study_status}
                    </span>
                  )}
                </div>
                <h3 className="font-abhaya text-xl font-bold text-[var(--mz-text)]">
                  Estudo PRISMA (Persona, Mercado, Branding &amp; Estratégia)
                </h3>
                <p className="text-xs text-[var(--mz-muted)] leading-relaxed">
                  Extrai os CEPs, dores reais (VoC), argumentos de Schwartz e territórios editoriais.
                </p>
              </div>
              <Link
                href="/dashboard/persona"
                className="mz-btn-secondary px-4 py-2.5 text-xs font-bold inline-flex items-center justify-center gap-2"
              >
                <span>Gerar / Acompanhar Estudo PRISMA</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </Link>
            </div>
          </div>
        </div>
      </div>
    );
  }

  const immediateItems: StudioPlanItemRow[] = plansByHorizon["1m"]?.items || [];
  const annualCampaigns =
    plansByHorizon["12m"]?.campaigns ||
    plansByHorizon["6m"]?.campaigns ||
    plansByHorizon["3m"]?.campaigns ||
    plansByHorizon["1m"]?.campaigns ||
    [];
  const hasAnyPlan = Object.keys(plansByHorizon).length > 0;

  return (
    <div className="space-y-6 pb-20">
      {/* ASSISTENTE GUIADO DE 5 PERGUNTAS */}
      <PlanWizardModal
        open={wizardOpen}
        canClose={hasAnyPlan}
        onClose={() => setWizardOpen(false)}
        wizardContext={wizardContext}
        calendarEvents={calendarWindow?.events || []}
        defaultBrandName={studyDna?.brand_name || "Sua Marca"}
        defaultOffer={studyDna?.offer || ""}
        onAddCustomDate={handleAddCustomCalendarDate}
        onGeneratePlan={handleGeneratePlanFromWizard}
      />

      {/* SELETOR MULTI-CLIENTE / PAPEL ATIVO (MODO AGÊNCIA OU MÚLTIPLOS WORKSPACES) */}
      {showWorkspaceBar && workspacesSummary && (
        <div className="p-3.5 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] flex flex-wrap items-center justify-between gap-3">
          <div className="flex flex-wrap items-center gap-2.5">
            <Building2 className="w-4 h-4 text-[var(--mz-gold-text)]" />
            <label
              htmlFor="studio-client-selector"
              className="font-mono text-[10px] font-bold uppercase tracking-[0.14em] text-[var(--mz-muted)]"
            >
              Cliente em Operação:
            </label>
            <select
              id="studio-client-selector"
              value={selectedTenantId || ""}
              onChange={(e) => handleSelectTenant(Number(e.target.value))}
              className="px-3 py-1.5 rounded-xl bg-[var(--mz-bg)] border border-[var(--mz-rule)] text-xs font-bold text-[var(--mz-text)]"
            >
              {workspacesSummary.workspaces.map((w) => (
                <option key={w.tenant_id} value={w.tenant_id}>
                  {w.name} · {w.niche}
                </option>
              ))}
            </select>
            {activeWsMeta && (
              <span className="px-2.5 py-0.5 rounded-full bg-[var(--mz-subtle)] border border-[var(--mz-rule)] font-mono text-[9.5px] font-bold text-[var(--mz-gold-text)]">
                Papel: {activeWsMeta.my_role_label}
              </span>
            )}
          </div>
          {workspacesSummary.agency_mode_enabled && mainTab !== "agency" && (
            <button
              type="button"
              onClick={() => setMainTab("agency")}
              className="text-xs font-bold text-[var(--mz-text)] inline-flex items-center gap-1.5 hover:underline cursor-pointer"
            >
              <span>Ver Carteira Completa ({workspacesSummary.workspaces.length})</span>
              <ArrowRight className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
            </button>
          )}
        </div>
      )}

      {/* =====================================================================
          CABEÇALHO E NAVEGAÇÃO OFICIAL (PLANO · CALENDÁRIO · PRODUÇÃO · MÉTRICAS · EXPORTAR · AGÊNCIA)
          ===================================================================== */}
      <header className="flex flex-col xl:flex-row xl:items-end justify-between gap-5 pb-5 border-b border-[var(--mz-rule)]">
        <div className="space-y-1.5 max-w-3xl">
          <div className="inline-flex items-center gap-2 font-mono text-[10px] font-semibold uppercase tracking-[0.18em] text-[var(--mz-gold-text)]">
            <Compass className="w-3.5 h-3.5" />
            ESTÚDIO MARCO ZERO V3 · PLANEJAMENTO EM 4 HORIZONTES, CALENDÁRIO E SWIPE FILE
          </div>
          <h1 className="font-abhaya text-3xl sm:text-5xl font-bold text-[var(--mz-text)] tracking-tight leading-none">
            Estúdio Estratégico
          </h1>
          <p className="text-xs sm:text-sm text-[var(--mz-muted)] leading-relaxed">
            Planeje em <strong className="text-[var(--mz-text)]">12, 6, 3 e 1 mês</strong> respeitando sazonalidade, ciclos de venda e CEPs do seu{" "}
            <strong className="text-[var(--mz-text)]">Estudo PRISMA</strong>, produza peça por peça com o{" "}
            <strong className="text-[var(--mz-text)]">Swipe File</strong> e valide o avanço pelas métricas reais.
          </p>
        </div>

        <nav
          role="tablist"
          aria-label="Navegação principal do Estúdio Estratégico"
          className="flex flex-wrap items-center gap-1.5 p-1.5 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] shrink-0"
        >
          {(
            [
              { id: "plan", label: "Plano", icon: Target },
              { id: "calendar", label: "Calendário", icon: Calendar, badge: immediateItems.length || undefined },
              { id: "production", label: "Produção", icon: PenTool },
              { id: "metrics", label: "Métricas", icon: BarChart3, badge: watchingCount || undefined },
              { id: "export", label: "Exportar", icon: Download },
              ...(workspacesSummary?.agency_mode_enabled
                ? [
                    {
                      id: "agency" as StudioMainTab,
                      label: "Agência",
                      icon: Building2,
                      badge: workspacesSummary.workspaces.length || undefined,
                    },
                  ]
                : []),
            ] as Array<{
              id: StudioMainTab;
              label: string;
              icon: React.ComponentType<{ className?: string }>;
              badge?: number;
            }>
          ).map((tab) => {
            const Icon = tab.icon;
            const active = mainTab === tab.id;
            return (
              <button
                key={tab.id}
                type="button"
                role="tab"
                aria-selected={active}
                onClick={() => setMainTab(tab.id)}
                className={`px-3.5 py-2 rounded-xl text-xs font-bold transition-all cursor-pointer inline-flex items-center gap-1.5 focus-visible:ring-2 focus-visible:ring-[#8A6832] ${
                  active
                    ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-xs"
                    : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
                }`}
              >
                <Icon className="w-3.5 h-3.5" />
                <span>{tab.label}</span>
                {tab.badge ? (
                  <span className="px-1.5 py-0.2 rounded-full bg-[var(--mz-gold)] text-[#090909] font-mono text-[10px] font-bold">
                    {tab.badge}
                  </span>
                ) : null}
              </button>
            );
          })}
        </nav>
      </header>

      {/* GUIA RÁPIDO CONTEXTUAL NO PRODUTO (AUTÔNOMO VS. AGÊNCIA — FASE 8) */}
      {mainTab !== "agency" && (
        <StudioOnboardingGuide
          operatingMode={workspacesSummary?.operating_mode || "autonomous"}
          myRoleLabel={activeWsMeta?.my_role_label}
          hasPlan={hasAnyPlan}
          producedCount={
            immediateItems.filter((it) => it.status !== "planned" && it.status !== "briefing").length
          }
          publishedOrMonitoredCount={
            immediateItems.filter((it) =>
              ["ready_monitoring", "published"].includes(it.status)
            ).length
          }
          onNavigateTab={(t) => setMainTab(t)}
          onOpenWizard={() => setWizardOpen(true)}
        />
      )}

      {/* GAVETA COMPACTA DE CONSULTA RÁPIDA AO DNA PRISMA */}
      {studyDna && (
        <details className="p-4 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)]">
          <summary className="flex items-center justify-between gap-3 cursor-pointer list-none">
            <div className="flex items-center gap-2">
              <ShieldCheck className="w-4 h-4 text-[var(--mz-gold-text)]" />
              <span className="font-mono text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)]">
                DNA DO ESTUDO PRISMA ({studyDna.brand_name} · {studyDna.niche}) — CONSULTAR PILARES
              </span>
            </div>
            <button
              type="button"
              onClick={(e) => {
                e.preventDefault();
                setWizardOpen(true);
              }}
              className="mz-btn-secondary px-3 py-1.5 text-[11px] font-bold inline-flex items-center gap-1 cursor-pointer"
            >
              <Plus className="w-3 h-3" />
              <span>Novo Plano (5 Passos)</span>
            </button>
          </summary>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 text-xs mt-3.5 pt-3.5 border-t border-[var(--mz-rule-subtle)]">
            <div className="p-3 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
              <div className="flex items-center gap-1.5 font-mono text-[9.5px] font-bold uppercase text-[var(--mz-gold-text)]">
                <UserSearch className="w-3 h-3" /> 01 · Persona (Dor VoC)
              </div>
              <p className="text-[var(--mz-text)] font-medium mt-1 line-clamp-2">{studyDna.persona_pain}</p>
            </div>
            <div className="p-3 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
              <div className="flex items-center gap-1.5 font-mono text-[9.5px] font-bold uppercase text-[var(--mz-gold-text)]">
                <Globe2 className="w-3 h-3" /> 02 · Mercado (Gargalo)
              </div>
              <p className="text-[var(--mz-text)] font-medium mt-1 line-clamp-2">{studyDna.market_bottleneck}</p>
            </div>
            <div className="p-3 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
              <div className="flex items-center gap-1.5 font-mono text-[9.5px] font-bold uppercase text-[var(--mz-gold-text)]">
                <Award className="w-3 h-3" /> 03 · Inimigo em Comum
              </div>
              <p className="text-[var(--mz-text)] font-medium mt-1 line-clamp-2">{studyDna.common_enemy}</p>
            </div>
            <div className="p-3 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
              <div className="flex items-center gap-1.5 font-mono text-[9.5px] font-bold uppercase text-[var(--mz-gold-text)]">
                <Compass className="w-3 h-3" /> 04 · Mecanismo &amp; CTA
              </div>
              <p className="text-[var(--mz-text)] font-medium mt-1 line-clamp-2">
                {studyDna.unique_mechanism} · CTA: <strong className="font-mono text-[var(--mz-gold-text)]">{studyDna.cta_keyword}</strong>
              </p>
            </div>
          </div>
        </details>
      )}

      {/* =====================================================================
          ABA 1: PLANO (4 HORIZONTES: 12M -> 6M -> 3M -> 1M)
          ===================================================================== */}
      {mainTab === "plan" && (
        <PlanHorizonsView
          plansByHorizon={plansByHorizon}
          activeHorizon={activeHorizon}
          onSelectHorizon={setActiveHorizon}
          immediateItems={immediateItems}
          onOpenItemInProduction={(it) => loadPlanItemIntoProduction(it, true)}
          onGoToCalendar={() => setMainTab("calendar")}
          onOpenNewPlanWizard={() => setWizardOpen(true)}
          onDeriveNextSlice={handleDeriveNextSlice}
        />
      )}

      {/* =====================================================================
          ABA 2: CALENDÁRIO (5 VISÕES + DRAG & DROP COM VALIDAÇÃO)
          ===================================================================== */}
      {mainTab === "calendar" && (
        <CalendarMultiView
          items={immediateItems}
          annualCampaigns={annualCampaigns}
          calendarWindow={calendarWindow}
          cadencePerWeek={plansByHorizon["1m"]?.cadence_per_week || 5}
          ruleWarnings={ruleWarnings}
          onClearWarnings={() => setRuleWarnings([])}
          onRescheduleItem={handleReschedulePlanItem}
          onOpenItemInProduction={(it) => loadPlanItemIntoProduction(it, true)}
          onAddCustomDate={handleAddCustomCalendarDate}
        />
      )}

      {/* =====================================================================
          ABA 3: PRODUÇÃO (ESTEIRA EM LOTE SEMANAL OU PEÇA AVULSA)
          ===================================================================== */}
      {mainTab === "production" && (
        <div className="space-y-4">
          <div className="flex items-center justify-between gap-3 flex-wrap">
            <div className="inline-flex p-1 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
              <button
                type="button"
                onClick={() => setProductionMode("batch")}
                className={`px-3.5 py-1.5 rounded-lg text-xs font-bold cursor-pointer ${
                  productionMode === "batch"
                    ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)]"
                    : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
                }`}
              >
                Esteira em Lote Semanal (Plano)
              </button>
              <button
                type="button"
                onClick={() => setProductionMode("standalone")}
                className={`px-3.5 py-1.5 rounded-lg text-xs font-bold cursor-pointer ${
                  productionMode === "standalone"
                    ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)]"
                    : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
                }`}
              >
                Peça Avulsa / 24 Pautas Swipe
              </button>
            </div>
          </div>

          {productionMode === "batch" ? (
            <BatchProductionView
              planId={plansByHorizon["1m"]?.id || null}
              initialFocusItemId={activePlanItemId}
              apiUrl={API_URL}
              getAuthHeaders={getAuthHeaders}
              swipeHighlights={swipeHighlights}
              onOpenWizardIfEmpty={() => setWizardOpen(true)}
              onExportPiecePdf={async (
                qItem: ProductionQueueItem,
                qBlocks: ProductionDraftBlock[],
                cHook: string,
                cBody: string,
                cCta: string
              ) => {
                await exportStudioPieceToPdf({
                  brandName: studyDna?.brand_name || "Sua Marca",
                  niche: studyDna?.niche || "Posicionamento Autoral",
                  pieceTitle: qItem.title,
                  dayLabel: qItem.scheduled_date,
                  format: qItem.display_format,
                  pillar: qItem.pillar_name,
                  ratioTag: qItem.role_family === "brand" ? "60% Marca" : "40% Ativação",
                  swipeLetterLabel: qItem.swipe_study_label || "Swipe File",
                  captionTemplateName: qItem.draft.caption_template_name || "Legenda Swipe File",
                  trackingCode: qItem.tracking_code,
                  studyDna: studyDna || undefined,
                  blocks: qBlocks,
                  captionHook: cHook,
                  assembledCaption: [cHook, cBody, cCta].filter(Boolean).join("\n\n"),
                });
              }}
              onItemStatusChanged={(itemId, newStatus, newTitle) => {
                setPlansByHorizon((prev) => {
                  const curr1m = prev["1m"];
                  if (!curr1m?.items) return prev;
                  return {
                    ...prev,
                    "1m": {
                      ...curr1m,
                      items: curr1m.items.map((it) =>
                        it.id === itemId ? { ...it, status: newStatus, title: newTitle } : it
                      ),
                    },
                  };
                });
                if (newStatus === "ready_monitoring") {
                  setWatchingCount((c) => c + 1);
                }
              }}
            />
          ) : (
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
          {/* COLUNA LATERAL: FILA DO PLANO IMEDIATO (1M) + 24 PAUTAS DA CARTA */}
          <aside className="lg:col-span-4 2xl:col-span-3 space-y-4 lg:sticky lg:top-20">
            <div className="p-5 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-4">
              <div>
                <span className="font-mono text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)] block">
                  FILA DE CONFECÇÃO DO PERÍODO
                </span>
                <h2 className="font-abhaya text-2xl font-bold text-[var(--mz-text)]">
                  Conteúdos do Plano
                </h2>
              </div>

              <div className="grid grid-cols-2 gap-1 p-1 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
                <button
                  type="button"
                  onClick={() => setLeftProductionRail("plan_queue")}
                  className={`py-1.5 px-2 rounded-lg text-[11px] font-bold cursor-pointer ${
                    leftProductionRail === "plan_queue"
                      ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)]"
                      : "text-[var(--mz-muted)]"
                  }`}
                >
                  Calendário ({immediateItems.length})
                </button>
                <button
                  type="button"
                  onClick={() => setLeftProductionRail("topics24")}
                  className={`py-1.5 px-2 rounded-lg text-[11px] font-bold cursor-pointer ${
                    leftProductionRail === "topics24"
                      ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)]"
                      : "text-[var(--mz-muted)]"
                  }`}
                >
                  24 Pautas Swipe ({curatedDossier?.module_3_deliverables?.topic_bank_24?.items?.length || 0})
                </button>
              </div>

              {leftProductionRail === "plan_queue" ? (
                immediateItems.length === 0 ? (
                  <div className="p-4 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] space-y-2 text-xs text-[var(--mz-muted)]">
                    <p>Nenhum item no calendário imediato ainda.</p>
                    <button
                      type="button"
                      onClick={() => setWizardOpen(true)}
                      className="mz-btn-primary w-full py-2 text-xs font-bold cursor-pointer"
                    >
                      Gerar Plano Estratégico
                    </button>
                  </div>
                ) : (
                  <div className="space-y-2 max-h-[68vh] overflow-y-auto custom-scrollbar pr-1">
                    {immediateItems.map((it) => {
                      const selected = activePlanItemId === it.id;
                      const stMeta = STATUS_LABELS[it.status] || STATUS_LABELS.planned;
                      return (
                        <button
                          key={it.id}
                          type="button"
                          onClick={() => loadPlanItemIntoProduction(it, false)}
                          className={`w-full text-left p-3.5 rounded-xl border transition-all cursor-pointer block ${
                            selected
                              ? "bg-[var(--mz-subtle)] border-[var(--mz-gold)] shadow-sm"
                              : "bg-[var(--mz-surface)] hover:bg-[var(--mz-subtle)]/60 border-[var(--mz-rule)]"
                          }`}
                        >
                          <div className="flex items-center justify-between gap-2 mb-1">
                            <span className="font-mono text-[10px] font-bold text-[var(--mz-gold-text)]">
                              {it.scheduled_date}
                            </span>
                            <span className={`px-2 py-0.5 rounded-full font-mono text-[9px] font-bold ${stMeta.badgeClass}`}>
                              {stMeta.label}
                            </span>
                          </div>
                          <p className="text-xs font-bold text-[var(--mz-text)] line-clamp-2 leading-snug">
                            {it.title}
                          </p>
                          <div className="flex items-center gap-2 mt-2">
                            <span className="px-2 py-0.5 rounded bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] font-mono text-[9px] font-bold uppercase">
                              {formatLabelShort(it.format)}
                            </span>
                            <span className="text-[10.5px] text-[var(--mz-muted)] truncate">
                              {it.role_family === "brand" ? "Marca" : "Ativação"} · {it.content_tier.toUpperCase()}
                            </span>
                          </div>
                        </button>
                      );
                    })}
                  </div>
                )
              ) : (
                <div className="space-y-2 max-h-[68vh] overflow-y-auto custom-scrollbar pr-1">
                  {(curatedDossier?.prisma_transposition?.transposed_topics_24 || []).map((tp) => (
                    <button
                      key={tp.number}
                      type="button"
                      onClick={() => {
                        const fmt = (
                          ["Reels", "Carrossel", "Anúncio", "Carta de Vendas", "Post Estático", "Stories"].includes(
                            tp.suggested_format
                          )
                            ? tp.suggested_format
                            : "Carrossel"
                        ) as PieceFormat;
                        const tplId = resolveTemplateIdForFormat(fmt);
                        setPieceTitle(tp.client_title);
                        setPieceFormat(fmt);
                        setPiecePillar(`${tp.category} · ${tp.primary_prisma_pillar}`);
                        setPieceRatioTag(tp.ratio_tag || "60% Marca");
                        setSelectedContentTemplateId(tplId);
                        applyTemplateToWorkbench({
                          title: tp.client_title,
                          format: fmt,
                          pillar: tp.category,
                          contentTplId: tplId,
                          captionTplId: selectedCaptionTemplateId,
                          swipeId: selectedSwipeLetterId,
                        });
                      }}
                      className="w-full text-left p-3 rounded-xl bg-[var(--mz-surface)] hover:bg-[var(--mz-subtle)] border border-[var(--mz-rule)] hover:border-[var(--mz-gold)] transition-all cursor-pointer space-y-1"
                    >
                      <div className="flex items-center justify-between gap-2">
                        <span className="font-mono text-[9.5px] font-bold uppercase text-[var(--mz-gold-text)]">
                          #{String(tp.number).padStart(2, "0")} · {tp.category}
                        </span>
                        <span className="px-1.5 py-0.5 rounded bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] font-mono text-[9px] font-bold uppercase">
                          {tp.suggested_format}
                        </span>
                      </div>
                      <p className="text-xs font-bold text-[var(--mz-text)] line-clamp-2">{tp.client_title}</p>
                    </button>
                  ))}
                </div>
              )}
            </div>
          </aside>

          {/* COLUNAS CENTRAIS DE CONFECÇÃO */}
          <div className="lg:col-span-8 2xl:col-span-9 grid grid-cols-1 2xl:grid-cols-9 gap-6 items-start">
            <div className="2xl:col-span-5 space-y-6">
              {/* CONFIGURAÇÃO DA PEÇA */}
              <div className="p-6 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-4">
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-4 border-b border-[var(--mz-rule)]">
                  <div>
                    <span className="font-mono text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)] block">
                      {pieceDateLabel} · {pieceRatioTag}
                    </span>
                    <h2 className="font-abhaya text-2xl font-bold text-[var(--mz-text)]">
                      Confecção da Peça
                    </h2>
                  </div>

                  <div className="flex flex-wrap items-center gap-1.5">
                    {FORMAT_OPTIONS.map((f) => {
                      const Icon = f.icon;
                      const active = pieceFormat === f.id;
                      return (
                        <button
                          key={f.id}
                          type="button"
                          onClick={() => {
                            const nextTpl = resolveTemplateIdForFormat(f.id);
                            setPieceFormat(f.id);
                            setSelectedContentTemplateId(nextTpl);
                            applyTemplateToWorkbench({
                              title: pieceTitle,
                              format: f.id,
                              pillar: piecePillar,
                              contentTplId: nextTpl,
                              captionTplId: selectedCaptionTemplateId,
                              swipeId: selectedSwipeLetterId,
                            });
                          }}
                          className={`px-2.5 py-1.5 rounded-xl text-xs font-bold inline-flex items-center gap-1.5 border cursor-pointer ${
                            active
                              ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] border-[var(--mz-action-bg)]"
                              : "bg-[var(--mz-subtle)] text-[var(--mz-muted)] border-[var(--mz-rule)]"
                          }`}
                        >
                          <Icon className="w-3.5 h-3.5" />
                          <span>{f.id}</span>
                        </button>
                      );
                    })}
                  </div>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-12 gap-3">
                  <div className="sm:col-span-8">
                    <label className="block font-mono text-[10px] font-bold uppercase text-[var(--mz-muted)] mb-1">
                      Título / Pauta
                    </label>
                    <input
                      type="text"
                      value={pieceTitle}
                      onChange={(e) => setPieceTitle(e.target.value)}
                      className="w-full px-3.5 py-2.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs sm:text-sm font-semibold text-[var(--mz-text)]"
                    />
                  </div>
                  <div className="sm:col-span-4">
                    <label className="block font-mono text-[10px] font-bold uppercase text-[var(--mz-muted)] mb-1">
                      Pilar / Território
                    </label>
                    <input
                      type="text"
                      value={piecePillar}
                      onChange={(e) => setPiecePillar(e.target.value)}
                      className="w-full px-3.5 py-2.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs sm:text-sm font-medium text-[var(--mz-text)]"
                    />
                  </div>
                </div>

                {pieceRationale && (
                  <div className="p-3 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs text-[var(--mz-muted)]">
                    <strong className="text-[var(--mz-text)]">Motivo Estratégico no Plano:</strong> {pieceRationale}
                  </div>
                )}

                {/* SELETOR DE CARTA DO SWIPE FILE */}
                <div className="pt-2 border-t border-[var(--mz-rule)] space-y-3">
                  <div className="flex items-center justify-between gap-2 flex-wrap">
                    <span className="font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--mz-gold-text)] flex items-center gap-1.5">
                      <BookOpen className="w-3.5 h-3.5" /> Carta do Swipe File Conectada
                    </span>
                    {swipeHighlights.length > 0 && (
                      <select
                        value={selectedSwipeLetterId}
                        onChange={(e) => {
                          const swId = e.target.value;
                          setSelectedSwipeLetterId(swId);
                          applyTemplateToWorkbench({
                            title: pieceTitle,
                            format: pieceFormat,
                            pillar: piecePillar,
                            contentTplId: selectedContentTemplateId,
                            captionTplId: selectedCaptionTemplateId,
                            swipeId: swId,
                          });
                        }}
                        className="px-3 py-1.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-gold)]/50 text-xs font-bold text-[var(--mz-text)] max-w-[320px] truncate cursor-pointer"
                      >
                        {swipeHighlights.map((sw) => (
                          <option key={sw.id} value={sw.id}>
                            {sw.study_number ? `Estudo #${sw.study_number} · ` : ""}
                            {sw.title}
                          </option>
                        ))}
                      </select>
                    )}
                  </div>

                  {curatedDossier && (
                    <div className="p-3.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-gold)]/40 space-y-2.5">
                      <div className="flex items-center gap-1.5 flex-wrap">
                        {(
                          [
                            { id: "hooks", label: "5 Ganchos" },
                            { id: "pillars", label: "8 Pilares" },
                            { id: "offer", label: "Oferta" },
                            { id: "guarantee", label: "Garantia" },
                          ] as const
                        ).map((qt) => (
                          <button
                            key={qt.id}
                            type="button"
                            onClick={() => setDossierQuickTab(qt.id)}
                            className={`px-2.5 py-1 rounded-full text-[10.5px] font-bold border cursor-pointer ${
                              dossierQuickTab === qt.id
                                ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] border-[var(--mz-action-bg)]"
                                : "bg-[var(--mz-surface)] text-[var(--mz-muted)] border-[var(--mz-rule)]"
                            }`}
                          >
                            {qt.label}
                          </button>
                        ))}
                      </div>

                      {dossierQuickTab === "hooks" && (
                        <div className="grid grid-cols-1 gap-1.5">
                          {(curatedDossier.prisma_transposition?.transposed_hooks || []).slice(0, 5).map((th) => (
                            <button
                              key={th.number}
                              type="button"
                              onClick={() => {
                                setCaptionHook(th.client_hook);
                                if (blocks.length > 0) handleBlockContentChange(blocks[0].id, th.client_hook);
                              }}
                              className="p-2 rounded-lg bg-[var(--mz-surface)] hover:bg-[var(--mz-gold)]/15 border border-[var(--mz-rule)] text-left text-xs cursor-pointer"
                            >
                              <span className="font-mono text-[9px] font-bold text-[var(--mz-gold-text)] block">
                                Gancho 0{th.number} · {th.prisma_pillar}
                              </span>
                              <span className="font-semibold text-[var(--mz-text)] line-clamp-2">&ldquo;{th.client_hook}&rdquo;</span>
                            </button>
                          ))}
                        </div>
                      )}

                      {dossierQuickTab === "pillars" && (
                        <div className="grid grid-cols-1 sm:grid-cols-2 gap-1.5">
                          {(curatedDossier.prisma_transposition?.transposed_pillars || []).map((tp) => (
                            <div key={tp.number} className="p-2 rounded-lg bg-[var(--mz-surface)] border border-[var(--mz-rule)] text-[11px]">
                              <strong className="text-[var(--mz-gold-text)]">{tp.prisma_anchor}:</strong> {tp.client_direction}
                            </div>
                          ))}
                        </div>
                      )}

                      {dossierQuickTab === "offer" && (
                        <p className="text-xs text-[var(--mz-text)] whitespace-pre-line max-h-36 overflow-y-auto">
                          {curatedDossier.module_3_deliverables?.offer_engineering?.content || "Disponível no dossiê."}
                        </p>
                      )}

                      {dossierQuickTab === "guarantee" && (
                        <p className="text-xs text-[var(--mz-text)] whitespace-pre-line max-h-36 overflow-y-auto">
                          {curatedDossier.module_3_deliverables?.guarantee_engineering?.content || "Disponível no dossiê."}
                        </p>
                      )}
                    </div>
                  )}
                </div>
              </div>

              {/* BLOCOS ESTRUTURADOS DO ROTEIRO / CARROSSEL / ANÚNCIO */}
              <div className="p-6 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-4">
                <div className="flex items-center justify-between">
                  <div>
                    <span className="font-mono text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)] block">
                      ESTRUTURA MOLDADA · {swipeLetterLabel}
                    </span>
                    <h3 className="font-abhaya text-2xl font-bold text-[var(--mz-text)]">
                      Blocos de {pieceFormat}
                    </h3>
                  </div>
                  {applyingTemplate && (
                    <span className="inline-flex items-center gap-1.5 text-xs font-semibold text-[var(--mz-gold-text)]">
                      <RotateCw className="w-3.5 h-3.5 animate-spin" /> Moldando...
                    </span>
                  )}
                </div>

                <div className="space-y-3.5">
                  {blocks.map((block, idx) => {
                    const isIdentity50 = block.role === "identity_50";
                    return (
                      <div
                        key={block.id}
                        className={`p-4 rounded-2xl border space-y-2.5 ${
                          isIdentity50
                            ? "bg-[var(--mz-gold)]/8 border-[var(--mz-gold)]/50"
                            : "bg-[var(--mz-subtle)] border-[var(--mz-rule)]"
                        }`}
                      >
                        <div className="flex items-center justify-between gap-2">
                          <span className="font-mono text-[10px] font-bold uppercase text-[var(--mz-text)]">
                            0{idx + 1} · {block.tag}
                          </span>
                          <span className="font-mono text-[9px] font-bold uppercase px-2 py-0.5 rounded-full bg-[var(--mz-surface)] border border-[var(--mz-rule)] text-[var(--mz-gold-text)]">
                            {isIdentity50 ? "Moldagem PRISMA" : "Estrutura Swipe File"}
                          </span>
                        </div>

                        {block.template_pattern && block.template_pattern !== block.content && (
                          <div className="p-2 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] text-[11px] text-[var(--mz-muted)]">
                            {highlightPatternMarkers(block.template_pattern)}
                          </div>
                        )}

                        <textarea
                          rows={isIdentity50 ? 4 : 3}
                          value={block.content}
                          onChange={(e) => handleBlockContentChange(block.id, e.target.value)}
                          className="w-full p-3 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] text-xs sm:text-sm text-[var(--mz-text)] font-medium leading-relaxed resize-y"
                        />

                        {block.markers && block.markers.length > 0 && (
                          <details className="text-xs">
                            <summary className="font-mono text-[9.5px] font-bold uppercase text-[var(--mz-muted)] cursor-pointer inline-flex items-center gap-1">
                              <Sliders className="w-3 h-3 text-[var(--mz-gold-text)]" /> Inserir dados do Estudo ({block.markers.length})
                            </summary>
                            <div className="flex flex-wrap gap-1.5 mt-2">
                              {block.markers.map((m, mIdx) => (
                                <button
                                  key={mIdx}
                                  type="button"
                                  onClick={() => handleInsertMarkerSuggestion(block.id, m.suggestion)}
                                  className="px-2 py-1 rounded-lg bg-[var(--mz-surface)] border border-[var(--mz-rule)] text-[11px] text-[var(--mz-text)] cursor-pointer truncate max-w-[260px]"
                                >
                                  <strong className="text-[var(--mz-gold-text)]">{m.pillar}:</strong> {m.suggestion}
                                </button>
                              ))}
                            </div>
                          </details>
                        )}
                      </div>
                    );
                  })}
                </div>
              </div>
            </div>

            {/* COLUNA DIREITA: LEGENDA + FINALIZAÇÃO */}
            <div className="2xl:col-span-4 space-y-6 2xl:sticky 2xl:top-20">
              <div className="p-6 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-4">
                <div>
                  <span className="font-mono text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)] block">
                    LEGENDA E RASTREIO AUTOMÁTICO
                  </span>
                  <h3 className="font-abhaya text-2xl font-bold text-[var(--mz-text)]">
                    Legenda Oficial
                  </h3>
                </div>

                <div className="grid grid-cols-1 gap-2">
                  {captionTemplates.slice(0, 4).map((ct) => (
                    <button
                      key={ct.id}
                      type="button"
                      onClick={() => {
                        setSelectedCaptionTemplateId(ct.id);
                        applyTemplateToWorkbench({
                          title: pieceTitle,
                          format: pieceFormat,
                          pillar: piecePillar,
                          contentTplId: selectedContentTemplateId,
                          captionTplId: ct.id,
                          swipeId: selectedSwipeLetterId,
                        });
                      }}
                      className={`p-2.5 rounded-xl border text-left cursor-pointer ${
                        ct.id === selectedCaptionTemplateId
                          ? "bg-[var(--mz-subtle)] border-[var(--mz-gold)]"
                          : "bg-[var(--mz-surface)] border-[var(--mz-rule)]"
                      }`}
                    >
                      <span className="text-xs font-bold text-[var(--mz-text)] block">{ct.name}</span>
                      <span className="text-[10.5px] text-[var(--mz-muted)] line-clamp-1">{ct.goal}</span>
                    </button>
                  ))}
                </div>

                <div className="p-3.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-gold)]/45 space-y-1.5">
                  <label className="font-mono text-[9.5px] font-bold uppercase text-[var(--mz-gold-text)] flex items-center gap-1.5">
                    <Radar className="w-3.5 h-3.5" /> 1ª Linha Monitorada pelo Radar
                  </label>
                  <input
                    type="text"
                    value={captionHook}
                    onChange={(e) => setCaptionHook(e.target.value)}
                    className="w-full px-3 py-2 rounded-lg bg-[var(--mz-surface)] border border-[var(--mz-rule)] text-xs font-bold text-[var(--mz-text)]"
                  />
                </div>

                <textarea
                  rows={6}
                  value={captionBody}
                  onChange={(e) => setCaptionBody(e.target.value)}
                  className="w-full p-3 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)] leading-relaxed resize-y"
                />

                <input
                  type="text"
                  value={captionCta}
                  onChange={(e) => setCaptionCta(e.target.value)}
                  placeholder="CTA Final"
                  className="w-full px-3 py-2 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs font-semibold text-[var(--mz-text)]"
                />
              </div>

              {readyAlert && (
                <div className="p-4 rounded-2xl bg-[var(--mz-gold)]/15 border border-[var(--mz-gold)] space-y-2">
                  <span className="font-mono text-[10px] font-bold uppercase text-[var(--mz-gold-text)] block">
                    PEÇA VINCULADA AO PLANO · {readyAlert.trackingCode}
                  </span>
                  <p className="text-xs font-semibold text-[var(--mz-text)]">{readyAlert.message}</p>
                </div>
              )}

              <div className="p-5 rounded-2xl bg-[var(--mz-surface)] border border-[var(--mz-gold)]/45 shadow-lg space-y-2.5">
                <div className="grid grid-cols-2 gap-2">
                  <button
                    type="button"
                    onClick={handleExportPiecePdf}
                    disabled={exportingPdf || blocks.length === 0}
                    className="mz-btn-secondary py-2.5 px-3 text-xs font-bold inline-flex items-center justify-center gap-1.5 cursor-pointer disabled:opacity-50"
                  >
                    <Download className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
                    <span>{exportingPdf ? "Gerando..." : "PDF da Peça"}</span>
                  </button>
                  <button
                    type="button"
                    onClick={handleCopyCompletePiece}
                    className="mz-btn-secondary py-2.5 px-3 text-xs font-bold inline-flex items-center justify-center gap-1.5 cursor-pointer"
                  >
                    {copiedAll ? <Check className="w-3.5 h-3.5 text-emerald-600" /> : <Copy className="w-3.5 h-3.5" />}
                    <span>{copiedAll ? "Copiado!" : "Copiar Tudo"}</span>
                  </button>
                </div>

                <button
                  type="button"
                  onClick={handleMarkContentReady}
                  disabled={markingReady || blocks.length === 0}
                  className="w-full mz-btn-primary py-3.5 px-5 text-xs font-bold uppercase tracking-wider inline-flex items-center justify-center gap-2 cursor-pointer disabled:opacity-50"
                >
                  <CheckCircle2 className="w-4 h-4" />
                  <span>{markingReady ? "Salvando..." : "Concluir Peça & Monitorar Publicação"}</span>
                </button>
              </div>
            </div>
          </div>
        </div>
          )}
        </div>
      )}

      {/* =====================================================================
          ABA 4: MÉTRICAS (SEMÁFORO DO PLANO + RADAR DE ATRIBUIÇÃO EM TEMPO REAL)
          ===================================================================== */}
      {mainTab === "metrics" && (
        <LiveMetricsView
          plansByHorizon={plansByHorizon}
          apiUrl={API_URL}
          getAuthHeaders={getAuthHeaders}
          onOpenWizardIfEmpty={() => setWizardOpen(true)}
          onPlanRecalibrated={async () => {
            await loadExistingPlans();
          }}
        />
      )}

      {/* =====================================================================
          ABA 5: EXPORTAR & APROVAÇÃO (PDFS EXECUTIVOS, LINK PÚBLICO & MENSAL)
          ===================================================================== */}
      {mainTab === "export" && (
        <ExportsAndApprovalsView
          plansByHorizon={plansByHorizon}
          apiUrl={API_URL}
          getAuthHeaders={getAuthHeaders}
          activePieceTitle={pieceTitle}
          canExportActiveBenchPiece={blocks.length > 0}
          exportingBenchPdf={exportingPdf}
          onExportActiveBenchPiecePdf={handleExportPiecePdf}
          onOpenWizardIfEmpty={() => setWizardOpen(true)}
          onApprovalStateChanged={async () => {
            await loadExistingPlans();
          }}
        />
      )}

      {/* =====================================================================
          ABA 6: MODO AGÊNCIA (CARTEIRA MULTI-CLIENTE, EQUIPE, FILA & MODELOS)
          ===================================================================== */}
      {mainTab === "agency" && (
        <AgencyPortfolioView
          apiUrl={API_URL}
          getAuthHeaders={getAuthHeaders}
          activeTenantId={selectedTenantId}
          activeRootPlanId={
            plansByHorizon["12m"]?.id ||
            plansByHorizon["6m"]?.id ||
            plansByHorizon["3m"]?.id ||
            plansByHorizon["1m"]?.id ||
            null
          }
          workspacesSummary={workspacesSummary}
          onSelectClientWorkspace={(tid, targetTab) => {
            handleSelectTenant(tid);
            setMainTab(targetTab || "plan");
          }}
          onWorkspacesChanged={async () => {
            await loadWorkspacesSummary();
          }}
        />
      )}
    </div>
  );
}

export default function ContentStudioPage() {
  return (
    <Suspense
      fallback={
        <div className="py-20 text-center text-xs text-[var(--mz-muted)]">
          Carregando Estúdio Estratégico Marco Zero...
        </div>
      }
    >
      <StudioMarcoZeroV3App />
    </Suspense>
  );
}
