"use client";

import React, { useState, useEffect } from "react";
import Link from "next/link";
import {
  CheckCircle2,
  Lock,
  Target,
  Compass,
  BookOpen,
  Copy,
  Check,
  ArrowRight,
  Clock,
  Layers,
  PenTool,
  FileText,
  Send,
  RotateCw,
  Award,
  ExternalLink,
  HelpCircle,
  ShieldCheck,
  Kanban,
  Package,
  HeartHandshake,
  Rocket,
  Sliders,
} from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";
import { useApi, apiFetch } from "./api";
import {
  Panel,
  Badge,
  ScoreRing,
  Skeleton,
  EmptyState,
  shortDate,
} from "./ui";
import { DossieVantagemPanel } from "./DossieVantagemPanel";
import { DiscoveryMap } from "./DiscoveryMap";
import { ConversionMap } from "./ConversionMap";
import { TrustPanel } from "./TrustPanel";
import { OpportunitiesPipeline } from "./OpportunitiesPipeline";
import { OfferLabPanel } from "./OfferLabPanel";
import { RelationshipCyclePanel } from "./RelationshipCyclePanel";
import { AcquisitionExperimentPanel } from "./AcquisitionExperimentPanel";
import { OptimizationHubPanel } from "./OptimizationHubPanel";
import { AnnualRetrospectivePanel } from "./AnnualRetrospectivePanel";

interface JourneyResource {
  title?: string;
  body?: string;
  example?: string;
  type?: string;
  url?: string;
  // 6-component architecture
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
  // New structured fields
  why_now?: string | null;
  what_to_do?: string | null;
  how_to_do?: string | null;
  deliverable?: string | null;
  completion_criteria_detail?: string | null;
  next_step_unlocks?: string | null;
  mission_role?: "principal" | "construcao" | "campo" | null;
  intensity_tier?: "essencial" | "regular" | "intensiva" | null;
  implementation_intention?: string | null;
  business_type_adaptations?: Record<string, string> | null;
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
    month2_assets?: { id: number; type: string; title: string; content_preview: string }[];
    month3_assets?: { id: number; type: string; title: string; content_preview: string }[];
    month4_assets?: { id: number; type: string; title: string; content_preview: string }[];
    month5_assets?: { id: number; type: string; title: string; content_preview: string }[];
    month6_assets?: { id: number; type: string; title: string; content_preview: string }[];
    month7_assets?: { id: number; type: string; title: string; content_preview: string }[];
    month8_assets?: { id: number; type: string; title: string; content_preview: string }[];
    month9_assets?: { id: number; type: string; title: string; content_preview: string }[];
    month10_assets?: { id: number; type: string; title: string; content_preview: string }[];
    month11_assets?: { id: number; type: string; title: string; content_preview: string }[];
    month12_assets?: { id: number; type: string; title: string; content_preview: string }[];
    month1_missions_completed: { code: string; title: string | null; completed_at: string | null; has_evidence: boolean }[];
    month2_missions_completed?: { code: string; title: string | null; completed_at: string | null; has_evidence: boolean }[];
    month3_missions_completed?: { code: string; title: string | null; completed_at: string | null; has_evidence: boolean }[];
    month4_missions_completed?: { code: string; title: string | null; completed_at: string | null; has_evidence: boolean }[];
    month5_missions_completed?: { code: string; title: string | null; completed_at: string | null; has_evidence: boolean }[];
    month6_missions_completed?: { code: string; title: string | null; completed_at: string | null; has_evidence: boolean }[];
    month7_missions_completed?: { code: string; title: string | null; completed_at: string | null; has_evidence: boolean }[];
    month8_missions_completed?: { code: string; title: string | null; completed_at: string | null; has_evidence: boolean }[];
    month9_missions_completed?: { code: string; title: string | null; completed_at: string | null; has_evidence: boolean }[];
    month10_missions_completed?: { code: string; title: string | null; completed_at: string | null; has_evidence: boolean }[];
    month11_missions_completed?: { code: string; title: string | null; completed_at: string | null; has_evidence: boolean }[];
    month12_missions_completed?: { code: string; title: string | null; completed_at: string | null; has_evidence: boolean }[];
    briefing_hypotheses: Record<string, string | null>;
    prisma_study: { id: number; completed_at: string | null; has_persona: boolean; has_competitors: boolean; has_positioning: boolean; has_editorial: boolean } | null;
    month2_transfer_to_month_3?: {
      positioning?: string | null;
      priority_ceps?: string | string[] | null;
      validated_message?: string | null;
      objection?: string | null;
    };
    month3_transfer_to_month_4?: {
      editorial_mission?: string | null;
      priority_territories?: string[];
      active_series?: string | null;
      validated_formats?: string | null;
      workflow_installed?: string | null;
    };
    month4_transfer_to_month_5?: {
      primary_channel?: string | null;
      discovery_asset?: string | null;
      origin_tracking?: string | null;
      open_question?: string | null;
    };
    month5_transfer_to_month_6?: {
      priority_action?: string | null;
      primary_intervention?: string | null;
      baseline_conversion?: string | null;
      residual_objections?: string | null;
      open_question?: string | null;
    };
    month6_transfer_to_month_7?: {
      validated_evidence_library?: string | null;
      case_study_and_demo?: string | null;
      objection_matrix?: string | null;
      transparency_faq?: string | null;
      feedback_protocol?: string | null;
      residual_pipeline_doubts?: string | null;
      open_question?: string | null;
    };
    month7_transfer_to_month_8?: {
      active_pipeline_summary?: string | null;
      conversion_rate_signals?: string | null;
      loss_reasons_breakdown?: string | null;
      unmet_customer_requests?: string | null;
      open_question?: string | null;
    };
    month8_transfer_to_month_9?: {
      consolidated_offer_v2?: string | null;
      financial_viability_signals?: string | null;
      operational_capacity?: string | null;
      expectations_to_deliver?: string | null;
      open_question?: string | null;
    };
    month9_transfer_to_month_10?: {
      post_sale_journey_v1?: string | null;
      open_issues_status?: string | null;
      time_to_value_result?: string | null;
      readiness_gate_verdict?: string | null;
      open_question?: string | null;
    };
    month10_transfer_to_month_11?: {
      acquisition_experiment_summary?: string | null;
      cost_per_qualified_lead?: string | null;
      top_creative_angle?: string | null;
      final_channel_decision?: string | null;
      open_question?: string | null;
    };
    month11_transfer_to_month_12?: {
      operational_history_summary?: string | null;
      signals_map_status?: string | null;
      mcp_matrix_decision?: string | null;
      learning_library_status?: string | null;
      open_question?: string | null;
    };
    month12_transfer_to_cycle_2?: {
      annual_retrospective_summary?: string | null;
      strategic_memory_vault?: string | null;
      primary_commercial_goal?: string | null;
      first_mission_cycle_2?: string | null;
      open_question?: string | null;
    };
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
    transfer_to_month_2?: string[];
    transfer_to_month_3?: string[];
    transfer_to_month_4?: string[];
    transfer_to_month_5?: string[];
    transfer_to_month_6?: string[];
    transfer_to_month_7?: string[];
    transfer_to_month_8?: string[];
    transfer_to_month_9?: string[];
    transfer_to_month_10?: string[];
    transfer_to_month_11?: string[];
    transfer_to_month_12?: string[];
    transfer_to_cycle_2?: string[];
    four_movements?: string[];
    four_levels_of_analysis?: { level: string; what: string; examples: string }[];
    evidence_classifications?: { classification: string; definition: string }[];
    strategic_memory_assets?: { asset: string; preserves: string }[];
    mcp_categories?: { category: string; description: string; rule: string }[];
    signal_categories?: { signal: string; meaning: string; action: string }[];
    pattern_maturity_levels?: { level: string; criteria: string }[];
    three_verdicts?: { verdict: string; badge: string; desc: string }[];
    readiness_dimensions?: { dimension: string; condition: string }[];
    creative_angles?: { angle: string; desc: string }[];
    decision_outcomes?: { outcome: string; when: string }[];
    discovery_territories?: { territory: string; desc: string }[];
    channel_evaluation_criteria?: { criterion: string; question: string }[];
    friction_categories?: { category: string; description: string; diagnosis: string }[];
    diagnostic_signals_matrix?: { signal: string; diagnosis: string; action: string }[];
    evidence_types?: { type: string; desc: string }[];
    trust_dimensions?: { dimension: string; question: string }[];
    pipeline_stages?: { stage: string; criteria_entry: string; criteria_exit: string }[];
    loss_reasons?: { category: string; description: string; feed_to_m8: string }[];
    regulatory_guidelines?: { domain: string; rule: string }[];
    four_concepts?: { concept: string; meaning: string }[];
    three_dimensions?: { dimension: string; perspective: string; desc: string }[];
    offer_architectures?: { structure: string; when: string }[];
    test_variables?: { variable: string; scope: string }[];
    decision_options?: { decision: string; when: string }[];
    post_sale_moments?: { moment: string; focus: string; outcome: string }[];
    three_concepts?: { concept: string; meaning: string; application: string }[];
    communication_types?: { type: string; timing: string; content: string }[];
    adaptations_by_model?: { model: string; focus: string; caution: string }[];
    what_not_to_do?: string[];
  } | null;
  all_month_metas?: Record<string, any>;
  blocker_responses?: Record<string, { type: string; response: string; action: string }>;
}

const AREA_LABEL: Record<string, string> = {
  fundacao: "Fundação & Presença",
  oferta: "Oferta & Posicionamento",
  persona: "Público & Objeções",
  copy: "Narrativa & Conversão",
  editorial: "Conteúdo Autoral",
  ativacao: "Ativação Comercial",
  medicao: "Métricas & Escala",
  // Month 2+ areas
  voz_cliente: "Voz do Cliente",
  posicionamento: "Posicionamento",
  autoridade: "Autoridade & Provas",
  captacao: "Captação & Contatos",
  escala: "Escala & Crescimento",
  descoberta: "Descoberta & Canais",
  conversao: "Conversão & Jornada",
  ciclo: "Ciclo de Melhoria",
  previsibilidade: "Previsibilidade",
  pos_venda: "Pós-Venda & Relacionamento",
  onboarding: "Onboarding & Ativação",
  retencao: "Retenção & Continuidade",
};

const MISSION_ROLE_LABEL: Record<string, { label: string; tone: string }> = {
  principal: { label: "Missão Principal", tone: "gold" },
  construcao: { label: "Missão de Construção", tone: "steel" },
  campo: { label: "Missão de Campo", tone: "steel" },
};

const INTENSITY_ROUTES = [
  { key: "essencial", label: "Essencial", desc: "Apenas missões principais (~15-20 min/semana)" },
  { key: "regular", label: "Regular", desc: "Principais + construção (~40-60 min/semana)" },
  { key: "intensiva", label: "Intensiva", desc: "Todas as missões (~90-120 min/semana)" },
] as const;

const VOLUME_GUIDE: Record<
  string,
  { roman: string; title: string; summary: string; toolHref: string; toolLabel: string }
> = {
  fundacao: {
    roman: "IV",
    title: "Volume IV · Ecossistema de Conversão & Link Page",
    summary:
      "Diretrizes para alinhar bio, promessa central, prova social e botão de ação único na sua sua página.",
    toolHref: "/dashboard/meu-negocio?modal=linkpage",
    toolLabel: "Abrir Briefing da Link Page",
  },
  oferta: {
    roman: "I",
    title: "Volume I · Posicionamento & Tese de Autoridade",
    summary:
      "Estrutura da sua proposta de valor, mecanismo único e diferenciação soberana no seu mercado.",
    toolHref: "/dashboard/meu-negocio?modal=estudo",
    toolLabel: "Revisar Formulário de Estudo",
  },
  persona: {
    roman: "II",
    title: "Volume II · Psicologia do Comprador & Objeções",
    summary:
      "Mapeamento das dores silenciosas, objeções recorrentes e critérios de decisão do cliente ideal.",
    toolHref: "/dashboard/conteudo",
    toolLabel: "Criar Conteúdo Quebra-Objeção",
  },
  copy: {
    roman: "IV",
    title: "Volume IV · Narrativa Comercial & Chamadas de Ação",
    summary:
      "Argumentos de conversão direta, clareza de proposta e condução para diagnóstico ou WhatsApp.",
    toolHref: "/dashboard/conteudo",
    toolLabel: "Abrir Estúdio de Conteúdo",
  },
  editorial: {
    roman: "III",
    title: "Volume III · Arquitetura Editorial & Pilares",
    summary:
      "Distribuição recomendada: 40% Atração (Tese), 40% Autoridade (Método & Bastidores) e 20% Oferta Direta.",
    toolHref: "/dashboard/conteudo",
    toolLabel: "Executar no Estúdio de Conteúdo",
  },
  ativacao: {
    roman: "V",
    title: "Volume V · Plano de Crescimento & Rotina Comercial",
    summary:
      "Roteiros práticos de ativação de conversas, repescagem de oportunidades e fechamento.",
    toolHref: "/dashboard/projetos",
    toolLabel: "Abrir Quadro de Projetos",
  },
  medicao: {
    roman: "V",
    title: "Volume V · Leitura de Métricas & Escala",
    summary:
      "Consolidação dos formatos campeões de retenção, cliques na bio e geração de demanda qualificada.",
    toolHref: "/dashboard/projetos",
    toolLabel: "Ver Kanban de Execução",
  },
};

export function JourneyTrail({
  onOpenDossier,
}: {
  onOpenDossier?: () => void;
}) {
  const { data, loading, error, reload } =
    useApi<JourneyResponse>("/api/central/journey");

  const [selectedMonth, setSelectedMonth] = useState<number | null>(null);
  const [selectedMissionId, setSelectedMissionId] = useState<number | null>(
    null
  );

  // Estado interativo da Missão da Vez
  const [checklist, setChecklist] = useState<boolean[]>([]);
  const [savingChecklist, setSavingChecklist] = useState(false);
  const [deliveryNote, setDeliveryNote] = useState("");
  const [evidenceUrl, setEvidenceUrl] = useState("");
  const [submittingMission, setSubmittingMission] = useState(false);
  const [copiedResource, setCopiedResource] = useState(false);
  const [intensityRoute, setIntensityRoute] = useState<"essencial" | "regular" | "intensiva">("regular");
  const [showContinuityDrawer, setShowContinuityDrawer] = useState(false);
  const [month1ViewMode, setMonth1ViewMode] = useState<"missions" | "dossie">("missions");
  const [month4ViewMode, setMonth4ViewMode] = useState<"missions" | "discovery_map">("missions");
  const [month5ViewMode, setMonth5ViewMode] = useState<"missions" | "conversion_map">("missions");
  const [month6ViewMode, setMonth6ViewMode] = useState<"missions" | "trust_panel">("missions");
  const [month7ViewMode, setMonth7ViewMode] = useState<"missions" | "pipeline">("missions");
  const [month8ViewMode, setMonth8ViewMode] = useState<"missions" | "offer_lab">("missions");
  const [month9ViewMode, setMonth9ViewMode] = useState<"missions" | "relationship_cycle">("missions");
  const [month10ViewMode, setMonth10ViewMode] = useState<"missions" | "experiment_center">("missions");
  const [month11ViewMode, setMonth11ViewMode] = useState<"missions" | "optimization_hub">("missions");
  const [month12ViewMode, setMonth12ViewMode] = useState<"missions" | "retrospective">("missions");
  const [feedbackBanner, setFeedbackBanner] = useState<{
    type: "success" | "error";
    text: string;
  } | null>(null);

  useEffect(() => {
    if (data?.intensity_route) {
      setIntensityRoute(data.intensity_route);
    }
  }, [data?.intensity_route]);

  const handleSelectIntensity = async (route: "essencial" | "regular" | "intensiva") => {
    setIntensityRoute(route);
    try {
      await apiFetch("/api/central/journey/intensity", {
        method: "POST",
        body: JSON.stringify({ route }),
      });
    } catch {
      // mantém seleção otimista
    }
  };

  const activeMonthNumber = selectedMonth ?? data?.current_month ?? 1;
  const activePhase =
    data?.phases.find((p) => p.month === activeMonthNumber) ||
    data?.phases[0] ||
    null;

  const currentMonthMeta =
    data?.all_month_metas?.[String(activeMonthNumber)] ||
    (activeMonthNumber === 4
      ? data?.all_month_metas?.["4"]
      : activeMonthNumber === 3
      ? data?.all_month_metas?.["3"]
      : data?.month_meta);

  // Determina a missão em foco no cockpit:
  // 1) Se o usuário clicou em uma missão específica da etapa ativa, usa ela;
  // 2) Se a etapa ativa é o mês atual e há next_action nesse mês, usa next_action;
  // 3) Caso contrário, usa a primeira missão pendente da etapa ativa (ou a primeira da lista).
  const focusedMission: JourneyMission | null = React.useMemo(() => {
    if (!activePhase) return null;
    if (selectedMissionId) {
      const found = activePhase.missions.find(
        (m) => m.id === selectedMissionId
      );
      if (found) return found;
    }
    if (
      data?.next_action &&
      activePhase.missions.some((m) => m.id === data.next_action?.id)
    ) {
      return (
        activePhase.missions.find((m) => m.id === data.next_action?.id) ||
        data.next_action
      );
    }
    return (
      activePhase.missions.find(
        (m) => m.status === "CURRENT" || m.status === "IN_PROGRESS"
      ) ||
      activePhase.missions.find((m) => m.status !== "DONE") ||
      activePhase.missions[0] ||
      null
    );
  }, [activePhase, selectedMissionId, data?.next_action]);

  // Sincroniza checklist e campos quando a missão em foco muda
  useEffect(() => {
    if (!focusedMission) return;
    const stepsCount = focusedMission.instructions?.length || 0;
    const saved = Array.isArray(focusedMission.checklist_state)
      ? focusedMission.checklist_state
      : [];
    const normalized = Array.from({ length: stepsCount }, (_, i) =>
      Boolean(saved[i])
    );
    setChecklist(normalized);
    setDeliveryNote(focusedMission.completion_note || "");
    setEvidenceUrl(focusedMission.evidence_url || "");
  }, [focusedMission?.id]);

  if (loading) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-52" />
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          <Skeleton className="h-96 lg:col-span-7" />
          <Skeleton className="h-96 lg:col-span-5" />
        </div>
      </div>
    );
  }

  if (error || !data || !activePhase) {
    return (
      <EmptyState
        title="Não foi possível carregar sua etapa atual"
        description={error || "Tente novamente em instantes."}
      />
    );
  }

  const instructions = focusedMission?.instructions || [];
  const checkedCount = checklist.filter(Boolean).length;
  const isMissionDone = focusedMission?.status === "DONE";
  const isPhaseLocked = activePhase.state === "locked";

  const supportVolume =
    VOLUME_GUIDE[focusedMission?.area || "fundacao"] || VOLUME_GUIDE.fundacao;

  const handleToggleStep = async (idx: number) => {
    if (!focusedMission || isMissionDone || isPhaseLocked) return;
    const next = [...checklist];
    next[idx] = !next[idx];
    setChecklist(next);
    setSavingChecklist(true);
    try {
      await apiFetch(`/api/central/missions/${focusedMission.id}/checklist`, {
        method: "PATCH",
        body: JSON.stringify({ checklist: next }),
      });
    } catch {
      // mantém estado otimista na UI
    } finally {
      setSavingChecklist(false);
    }
  };

  const handleCompleteMission = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!focusedMission || isMissionDone || isPhaseLocked) return;

    const hasCheckedAny = checklist.some(Boolean);
    const finalNote =
      deliveryNote.trim() ||
      (hasCheckedAny
        ? `Tarefas executadas (${checkedCount}/${instructions.length} passos concluídos).`
        : "");

    if (!finalNote && !evidenceUrl.trim()) {
      setFeedbackBanner({
        type: "error",
        text: "Marque os passos executados acima ou descreva brevemente sua entrega para concluir a missão.",
      });
      return;
    }

    setSubmittingMission(true);
    setFeedbackBanner(null);

    try {
      // Se nenhum passo foi marcado mas o usuário preencheu a entrega, marca todos como concluídos
      if (!hasCheckedAny && instructions.length > 0) {
        const allTrue = instructions.map(() => true);
        setChecklist(allTrue);
        await apiFetch(`/api/central/missions/${focusedMission.id}/checklist`, {
          method: "PATCH",
          body: JSON.stringify({ checklist: allTrue }),
        }).catch(() => {});
      }

      await apiFetch(`/api/central/missions/${focusedMission.id}/complete`, {
        method: "POST",
        body: JSON.stringify({
          note: finalNote,
          evidence_url: evidenceUrl.trim(),
          create_asset: true,
          asset_title: focusedMission.title || "Entrega Consolidada",
          asset_content: finalNote || evidenceUrl.trim(),
        }),
      });

      setFeedbackBanner({
        type: "success",
        text: `Missão "${focusedMission.title}" entregue com sucesso! Avançando para o próximo passo...`,
      });
      setSelectedMissionId(null);
      setDeliveryNote("");
      setEvidenceUrl("");
      reload();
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

  const handleCopyResource = () => {
    const textToCopy =
      focusedMission?.resource?.body ||
      focusedMission?.resource?.example ||
      "";
    if (!textToCopy || typeof navigator === "undefined") return;
    navigator.clipboard.writeText(textToCopy);
    setCopiedResource(true);
    setTimeout(() => setCopiedResource(false), 2200);
  };

  return (
    <div className="space-y-7 animate-fade-in-up">
      {/* =====================================================================
          1. PALCO DA ETAPA ATUAL (ONDE O CLIENTE ESTÁ INSERIDO)
          ===================================================================== */}
      <section className="mz-stage-gold p-6 sm:p-8 relative overflow-hidden">
        <div
          aria-hidden
          className="pointer-events-none absolute -top-24 -right-24 w-80 h-80 rounded-full opacity-25 blur-3xl"
          style={{
            background:
              "radial-gradient(circle, var(--mz-gold) 0%, transparent 70%)",
          }}
        />

        <div className="relative z-10 flex flex-col lg:flex-row lg:items-center justify-between gap-6 pb-6 border-b border-[var(--mz-rule)]">
          <div className="space-y-2 max-w-3xl">
            <div className="flex items-center gap-2.5 flex-wrap">
              <Badge tone="gold">
                Etapa {activePhase.month} de 12 ·{" "}
                {activePhase.state === "done"
                  ? "Etapa Concluída"
                  : activePhase.state === "locked"
                  ? `Libera em ${shortDate(activePhase.unlock_date)}`
                  : "Etapa Atual em Execução"}
              </Badge>
              <span className="text-[11px] font-semibold text-[var(--mz-muted)]">
                Dia {data.day} · {data.overall.done} de {data.overall.total}{" "}
                missões cumpridas na jornada
              </span>
            </div>

            <h2 className="font-abhaya text-2xl sm:text-4xl font-bold text-[var(--mz-text)] tracking-tight leading-tight">
              Mês {activePhase.month} — {activePhase.name}
            </h2>

            <p className="text-xs sm:text-sm text-[var(--mz-muted)] leading-relaxed">
              <strong className="text-[var(--mz-gold-text)] font-semibold">
                Objetivo desta etapa:
              </strong>{" "}
              {activePhase.goal}
            </p>
          </div>

          {/* Progresso da Etapa Atual + Rota de Intensidade */}
          <div className="flex flex-col sm:flex-row items-stretch sm:items-center gap-3 shrink-0">
            <div className="bg-[var(--mz-subtle)]/80 border border-[var(--mz-rule)] px-4 py-3 rounded-2xl space-y-1.5">
              <span className="text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-gold-text)] block">
                Ritmo Semanal (Rota)
              </span>
              <div className="flex items-center gap-1.5">
                {INTENSITY_ROUTES.map((rt) => {
                  const active = intensityRoute === rt.key;
                  return (
                    <button
                      key={rt.key}
                      type="button"
                      onClick={() => handleSelectIntensity(rt.key)}
                      title={rt.desc}
                      className={`px-2.5 py-1 rounded-lg text-[10px] font-bold uppercase tracking-wider border transition-all cursor-pointer ${
                        active
                          ? "bg-[var(--mz-action-bg)] border-[var(--mz-gold)] text-[var(--mz-action-text)]"
                          : "bg-[var(--mz-surface)] border-[var(--mz-rule)] text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
                      }`}
                    >
                      {rt.label}
                    </button>
                  );
                })}
              </div>
              <button
                type="button"
                onClick={() => setShowContinuityDrawer((v) => !v)}
                className="text-[10px] font-bold text-[var(--mz-gold-text)] hover:underline cursor-pointer block pt-0.5"
              >
                {showContinuityDrawer
                  ? "Ocultar Continuidade & Antes/Depois"
                  : "Ver Continuidade (PRISMA + Mês 1) & Antes/Depois"}
              </button>
            </div>

            <div className="flex items-center gap-4 shrink-0 bg-[var(--mz-subtle)]/80 border border-[var(--mz-rule)] px-5 py-3.5 rounded-2xl">
              <ScoreRing score={activePhase.percent} size={54} label="Etapa" />
              <div>
                <span className="text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-gold-text)] block">
                  Execução da Etapa {activePhase.month}
                </span>
                <p className="font-abhaya text-2xl font-bold text-[var(--mz-text)] leading-none mt-1">
                  {activePhase.done} de {activePhase.total} missões
                </p>
                <span className="text-[11px] text-[var(--mz-muted)] block mt-1">
                  Foco: {activePhase.focus}
                </span>
              </div>
            </div>
          </div>
        </div>

        {/* Painel Expansível: Continuidade (PRISMA + Mês 1 + Mês 2) & Evolução Antes vs. Depois */}
        {showContinuityDrawer && (
          <div className="relative z-10 mt-5 pt-5 border-t border-[var(--mz-rule)] grid grid-cols-1 lg:grid-cols-12 gap-5">
            <div className="lg:col-span-5 p-4 rounded-2xl bg-[var(--mz-subtle)]/90 border border-[var(--mz-rule)] space-y-3">
              <div className="flex items-center justify-between gap-2">
                <span className="text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-gold-text)]">
                  Regra de Continuidade · PRISMA + MARCO
                </span>
                <Badge tone="gold">
                  {activeMonthNumber >= 12
                    ? "Base do Mês 11 + Ciclo 2"
                    : activeMonthNumber >= 11
                    ? "Base do Mês 10 Recebida"
                    : activeMonthNumber >= 10
                    ? "Base do Mês 9 Recebida"
                    : activeMonthNumber >= 9
                    ? "Base do Mês 8 Recebida"
                    : activeMonthNumber >= 8
                    ? "Base do Mês 7 Recebida"
                    : activeMonthNumber >= 7
                    ? "Base do Mês 6 Recebida"
                    : activeMonthNumber >= 6
                    ? "Base do Mês 5 Recebida"
                    : activeMonthNumber >= 5
                    ? "Base do Mês 4 Recebida"
                    : activeMonthNumber >= 4
                    ? "Base do Mês 3 Recebida"
                    : activeMonthNumber === 3
                    ? "Base do Mês 2 Recebida"
                    : activeMonthNumber === 2
                    ? "Base do Mês 1 Recebida"
                    : data.continuity_panel?.prisma_study
                    ? "PRISMA Conectado"
                    : "Fundação Inicial"}
                </Badge>
              </div>
              <p className="text-xs text-[var(--mz-muted)] italic">
                &ldquo;{data.continuity_panel?.continuity_rule || "Nenhuma missão começa sem mostrar o que já foi construído, e nenhuma missão termina sem registrar o que mudou."}&rdquo;
              </p>
              <div className="space-y-1.5 text-xs">
                {activeMonthNumber >= 12 && data.continuity_panel?.month11_transfer_to_month_12 ? (
                  <>
                    <div>
                      <strong className="text-[var(--mz-gold-text)]">Histórico operacional (Mês 11):</strong>{" "}
                      <span className="text-[var(--mz-text)]">
                        {data.continuity_panel.month11_transfer_to_month_12.operational_history_summary}
                      </span>
                    </div>
                    <div>
                      <strong className="text-[var(--mz-gold-text)]">Mapa de sinais:</strong>{" "}
                      <span className="text-[var(--mz-text)]">
                        {data.continuity_panel.month11_transfer_to_month_12.signals_map_status}
                      </span>
                    </div>
                    <div>
                      <strong className="text-[var(--mz-gold-text)]">Decisões Matriz MCP:</strong>{" "}
                      <span className="text-[var(--mz-text)]">
                        {data.continuity_panel.month11_transfer_to_month_12.mcp_matrix_decision}
                      </span>
                    </div>
                    <div>
                      <strong className="text-[var(--mz-gold-text)]">Biblioteca de aprendizados:</strong>{" "}
                      <span className="text-[var(--mz-text)]">
                        {data.continuity_panel.month11_transfer_to_month_12.learning_library_status}
                      </span>
                    </div>
                    <div>
                      <strong className="text-[var(--mz-gold-text)]">Diretriz para o Mês 12:</strong>{" "}
                      <span className="text-[var(--mz-text)]">
                        {data.continuity_panel.month11_transfer_to_month_12.open_question}
                      </span>
                    </div>
                    {data.continuity_panel?.month12_transfer_to_cycle_2 && (
                      <div className="pt-2.5 mt-2.5 border-t border-[var(--mz-rule)] space-y-1">
                        <span className="text-[10px] font-bold uppercase tracking-wider text-[var(--mz-gold-text)] block">
                          Passagem para o Ciclo 2 (Ano 2)
                        </span>
                        <div>
                          <strong className="text-[var(--mz-gold-text)]">Retrospectiva:</strong>{" "}
                          <span className="text-[var(--mz-text)]">
                            {data.continuity_panel.month12_transfer_to_cycle_2.annual_retrospective_summary}
                          </span>
                        </div>
                        <div>
                          <strong className="text-[var(--mz-gold-text)]">Memória Estratégica:</strong>{" "}
                          <span className="text-[var(--mz-text)]">
                            {data.continuity_panel.month12_transfer_to_cycle_2.strategic_memory_vault}
                          </span>
                        </div>
                        <div>
                          <strong className="text-[var(--mz-gold-text)]">Meta Ano 2:</strong>{" "}
                          <span className="text-[var(--mz-text)]">
                            {data.continuity_panel.month12_transfer_to_cycle_2.primary_commercial_goal}
                          </span>
                        </div>
                        <div>
                          <strong className="text-[var(--mz-gold-text)]">Primeira Missão Ciclo 2:</strong>{" "}
                          <span className="text-[var(--mz-text)]">
                            {data.continuity_panel.month12_transfer_to_cycle_2.first_mission_cycle_2}
                          </span>
                        </div>
                      </div>
                    )}
                  </>
                ) : activeMonthNumber >= 11 && data.continuity_panel?.month10_transfer_to_month_11 ? (
                  <>
                    <div>
                      <strong className="text-[var(--mz-gold-text)]">Aquisição testada (Mês 10):</strong>{" "}
                      <span className="text-[var(--mz-text)]">
                        {data.continuity_panel.month10_transfer_to_month_11.acquisition_experiment_summary}
                      </span>
                    </div>
                    <div>
                      <strong className="text-[var(--mz-gold-text)]">Custo por lead qualificado:</strong>{" "}
                      <span className="text-[var(--mz-text)]">
                        {data.continuity_panel.month10_transfer_to_month_11.cost_per_qualified_lead}
                      </span>
                    </div>
                    <div>
                      <strong className="text-[var(--mz-gold-text)]">Ângulo campeão:</strong>{" "}
                      <span className="text-[var(--mz-text)]">
                        {data.continuity_panel.month10_transfer_to_month_11.top_creative_angle}
                      </span>
                    </div>
                    <div>
                      <strong className="text-[var(--mz-gold-text)]">Decisão executiva:</strong>{" "}
                      <span className="text-[var(--mz-text)]">
                        {data.continuity_panel.month10_transfer_to_month_11.final_channel_decision}
                      </span>
                    </div>
                    <div>
                      <strong className="text-[var(--mz-gold-text)]">Diretriz para o Mês 11:</strong>{" "}
                      <span className="text-[var(--mz-text)]">
                        {data.continuity_panel.month10_transfer_to_month_11.open_question}
                      </span>
                    </div>
                  </>
                ) : activeMonthNumber >= 10 && data.continuity_panel?.month9_transfer_to_month_10 ? (
                  <>
                    <div>
                      <strong className="text-[var(--mz-gold-text)]">Pós-venda instalado (Mês 9):</strong>{" "}
                      <span className="text-[var(--mz-text)]">
                        {data.continuity_panel.month9_transfer_to_month_10.post_sale_journey_v1}
                      </span>
                    </div>
                    <div>
                      <strong className="text-[var(--mz-gold-text)]">Resolução de pendências:</strong>{" "}
                      <span className="text-[var(--mz-text)]">
                        {data.continuity_panel.month9_transfer_to_month_10.open_issues_status}
                      </span>
                    </div>
                    <div>
                      <strong className="text-[var(--mz-gold-text)]">Primeiro valor percebido:</strong>{" "}
                      <span className="text-[var(--mz-text)]">
                        {data.continuity_panel.month9_transfer_to_month_10.time_to_value_result}
                      </span>
                    </div>
                    <div>
                      <strong className="text-[var(--mz-gold-text)]">Portão de Prontidão:</strong>{" "}
                      <span className="text-[var(--mz-text)]">
                        {data.continuity_panel.month9_transfer_to_month_10.readiness_gate_verdict}
                      </span>
                    </div>
                    <div>
                      <strong className="text-[var(--mz-gold-text)]">Diretriz para o Mês 10:</strong>{" "}
                      <span className="text-[var(--mz-text)]">
                        {data.continuity_panel.month9_transfer_to_month_10.open_question}
                      </span>
                    </div>
                  </>
                ) : activeMonthNumber >= 9 && data.continuity_panel?.month8_transfer_to_month_9 ? (
                  <>
                    <div>
                      <strong className="text-[var(--mz-gold-text)]">Oferta v2.0 consolidada (Mês 8):</strong>{" "}
                      <span className="text-[var(--mz-text)]">
                        {data.continuity_panel.month8_transfer_to_month_9.consolidated_offer_v2}
                      </span>
                    </div>
                    <div>
                      <strong className="text-[var(--mz-gold-text)]">Viabilidade & Margem:</strong>{" "}
                      <span className="text-[var(--mz-text)]">
                        {data.continuity_panel.month8_transfer_to_month_9.financial_viability_signals}
                      </span>
                    </div>
                    <div>
                      <strong className="text-[var(--mz-gold-text)]">Capacidade operacional:</strong>{" "}
                      <span className="text-[var(--mz-text)]">
                        {data.continuity_panel.month8_transfer_to_month_9.operational_capacity}
                      </span>
                    </div>
                    <div>
                      <strong className="text-[var(--mz-gold-text)]">Promessas para entrega:</strong>{" "}
                      <span className="text-[var(--mz-text)]">
                        {data.continuity_panel.month8_transfer_to_month_9.expectations_to_deliver}
                      </span>
                    </div>
                    <div>
                      <strong className="text-[var(--mz-gold-text)]">Diretriz para o Mês 9:</strong>{" "}
                      <span className="text-[var(--mz-text)]">
                        {data.continuity_panel.month8_transfer_to_month_9.open_question}
                      </span>
                    </div>
                  </>
                ) : activeMonthNumber >= 8 && data.continuity_panel?.month7_transfer_to_month_8 ? (
                  <>
                    <div>
                      <strong className="text-[var(--mz-gold-text)]">Pipeline comercial (Mês 7):</strong>{" "}
                      <span className="text-[var(--mz-text)]">
                        {data.continuity_panel.month7_transfer_to_month_8.active_pipeline_summary}
                      </span>
                    </div>
                    <div>
                      <strong className="text-[var(--mz-gold-text)]">Sinais de avanço:</strong>{" "}
                      <span className="text-[var(--mz-text)]">
                        {data.continuity_panel.month7_transfer_to_month_8.conversion_rate_signals}
                      </span>
                    </div>
                    <div>
                      <strong className="text-[var(--mz-gold-text)]">Motivos de perda factual:</strong>{" "}
                      <span className="text-[var(--mz-text)]">
                        {data.continuity_panel.month7_transfer_to_month_8.loss_reasons_breakdown}
                      </span>
                    </div>
                    <div>
                      <strong className="text-[var(--mz-gold-text)]">Pedidos não atendidos:</strong>{" "}
                      <span className="text-[var(--mz-text)]">
                        {data.continuity_panel.month7_transfer_to_month_8.unmet_customer_requests}
                      </span>
                    </div>
                    <div>
                      <strong className="text-[var(--mz-gold-text)]">Diretriz para o Mês 8:</strong>{" "}
                      <span className="text-[var(--mz-text)]">
                        {data.continuity_panel.month7_transfer_to_month_8.open_question}
                      </span>
                    </div>
                  </>
                ) : activeMonthNumber >= 7 && data.continuity_panel?.month6_transfer_to_month_7 ? (
                  <>
                    <div>
                      <strong className="text-[var(--mz-gold-text)]">Acervo de provas (Mês 6):</strong>{" "}
                      <span className="text-[var(--mz-text)]">
                        {data.continuity_panel.month6_transfer_to_month_7.validated_evidence_library}
                      </span>
                    </div>
                    <div>
                      <strong className="text-[var(--mz-gold-text)]">Estudo de caso e demonstração:</strong>{" "}
                      <span className="text-[var(--mz-text)]">
                        {data.continuity_panel.month6_transfer_to_month_7.case_study_and_demo}
                      </span>
                    </div>
                    <div>
                      <strong className="text-[var(--mz-gold-text)]">Matriz de objeções:</strong>{" "}
                      <span className="text-[var(--mz-text)]">
                        {data.continuity_panel.month6_transfer_to_month_7.objection_matrix}
                      </span>
                    </div>
                    <div>
                      <strong className="text-[var(--mz-gold-text)]">FAQ & Transparência:</strong>{" "}
                      <span className="text-[var(--mz-text)]">
                        {data.continuity_panel.month6_transfer_to_month_7.transparency_faq}
                      </span>
                    </div>
                    <div>
                      <strong className="text-[var(--mz-gold-text)]">Diretriz para o Mês 7:</strong>{" "}
                      <span className="text-[var(--mz-text)]">
                        {data.continuity_panel.month6_transfer_to_month_7.open_question}
                      </span>
                    </div>
                  </>
                ) : activeMonthNumber >= 6 && data.continuity_panel?.month5_transfer_to_month_6 ? (
                  <>
                    <div>
                      <strong className="text-[var(--mz-gold-text)]">Ação prioritária (Mês 5):</strong>{" "}
                      <span className="text-[var(--mz-text)]">
                        {data.continuity_panel.month5_transfer_to_month_6.priority_action}
                      </span>
                    </div>
                    <div>
                      <strong className="text-[var(--mz-gold-text)]">Intervenção de conversão:</strong>{" "}
                      <span className="text-[var(--mz-text)]">
                        {data.continuity_panel.month5_transfer_to_month_6.primary_intervention}
                      </span>
                    </div>
                    <div>
                      <strong className="text-[var(--mz-gold-text)]">Base de conversão:</strong>{" "}
                      <span className="text-[var(--mz-text)]">
                        {data.continuity_panel.month5_transfer_to_month_6.baseline_conversion}
                      </span>
                    </div>
                    <div>
                      <strong className="text-[var(--mz-gold-text)]">Inventário de dúvidas:</strong>{" "}
                      <span className="text-[var(--mz-text)]">
                        {data.continuity_panel.month5_transfer_to_month_6.residual_objections}
                      </span>
                    </div>
                  </>
                ) : activeMonthNumber >= 5 && data.continuity_panel?.month4_transfer_to_month_5 ? (
                  <>
                    <div>
                      <strong className="text-[var(--mz-gold-text)]">Canal de descoberta (Mês 4):</strong>{" "}
                      <span className="text-[var(--mz-text)]">
                        {data.continuity_panel.month4_transfer_to_month_5.primary_channel}
                      </span>
                    </div>
                    <div>
                      <strong className="text-[var(--mz-gold-text)]">Ativo de descoberta:</strong>{" "}
                      <span className="text-[var(--mz-text)]">
                        {data.continuity_panel.month4_transfer_to_month_5.discovery_asset}
                      </span>
                    </div>
                    <div>
                      <strong className="text-[var(--mz-gold-text)]">Rastreamento de origem:</strong>{" "}
                      <span className="text-[var(--mz-text)]">
                        {data.continuity_panel.month4_transfer_to_month_5.origin_tracking}
                      </span>
                    </div>
                    <div>
                      <strong className="text-[var(--mz-gold-text)]">Diretriz para o Mês 5:</strong>{" "}
                      <span className="text-[var(--mz-text)]">
                        {data.continuity_panel.month4_transfer_to_month_5.open_question}
                      </span>
                    </div>
                  </>
                ) : activeMonthNumber === 4 && data.continuity_panel?.month3_transfer_to_month_4 ? (
                  <>
                    <div>
                      <strong className="text-[var(--mz-gold-text)]">Missão editorial:</strong>{" "}
                      <span className="text-[var(--mz-text)]">
                        {data.continuity_panel.month3_transfer_to_month_4.editorial_mission}
                      </span>
                    </div>
                    <div>
                      <strong className="text-[var(--mz-gold-text)]">Territórios editoriais:</strong>{" "}
                      <span className="text-[var(--mz-text)]">
                        {Array.isArray(data.continuity_panel.month3_transfer_to_month_4.priority_territories)
                          ? data.continuity_panel.month3_transfer_to_month_4.priority_territories.join(" · ")
                          : data.continuity_panel.month3_transfer_to_month_4.priority_territories}
                      </span>
                    </div>
                    <div>
                      <strong className="text-[var(--mz-gold-text)]">Série e formatos ativos:</strong>{" "}
                      <span className="text-[var(--mz-text)]">
                        {data.continuity_panel.month3_transfer_to_month_4.active_series} (
                        {data.continuity_panel.month3_transfer_to_month_4.validated_formats})
                      </span>
                    </div>
                    <div>
                      <strong className="text-[var(--mz-gold-text)]">Fluxo operacional:</strong>{" "}
                      <span className="text-[var(--mz-text)]">
                        {data.continuity_panel.month3_transfer_to_month_4.workflow_installed}
                      </span>
                    </div>
                  </>
                ) : activeMonthNumber === 3 && data.continuity_panel?.month2_transfer_to_month_3 ? (
                  <>
                    <div>
                      <strong className="text-[var(--mz-gold-text)]">Posicionamento validado:</strong>{" "}
                      <span className="text-[var(--mz-text)]">
                        {data.continuity_panel.month2_transfer_to_month_3.positioning}
                      </span>
                    </div>
                    <div>
                      <strong className="text-[var(--mz-gold-text)]">Situações de compra (CEPs):</strong>{" "}
                      <span className="text-[var(--mz-text)]">
                        {data.continuity_panel.month2_transfer_to_month_3.priority_ceps}
                      </span>
                    </div>
                    <div>
                      <strong className="text-[var(--mz-gold-text)]">Mensagem de abertura:</strong>{" "}
                      <span className="text-[var(--mz-text)]">
                        {data.continuity_panel.month2_transfer_to_month_3.validated_message}
                      </span>
                    </div>
                  </>
                ) : (
                  <>
                    <div>
                      <strong className="text-[var(--mz-gold-text)]">Oferta prioritária:</strong>{" "}
                      <span className="text-[var(--mz-text)]">
                        {data.continuity_panel?.briefing_hypotheses?.offer}
                      </span>
                    </div>
                    <div>
                      <strong className="text-[var(--mz-gold-text)]">Público inicial:</strong>{" "}
                      <span className="text-[var(--mz-text)]">
                        {data.continuity_panel?.briefing_hypotheses?.target_audience}
                      </span>
                    </div>
                    <div>
                      <strong className="text-[var(--mz-gold-text)]">Objeção mapeada:</strong>{" "}
                      <span className="text-[var(--mz-text)]">
                        {data.continuity_panel?.briefing_hypotheses?.main_objection}
                      </span>
                    </div>
                  </>
                )}
              </div>
            </div>

            <div className="lg:col-span-7 p-4 rounded-2xl bg-[var(--mz-subtle)]/90 border border-[var(--mz-rule)] space-y-3">
              <span className="text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-gold-text)] block">
                Evolução Esperada no Mês {activeMonthNumber} · Antes vs. Depois & Passagem de Bastão
              </span>
              {currentMonthMeta?.before_after && (
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                  {currentMonthMeta.before_after.slice(0, 4).map((item: any, idx: number) => (
                    <div
                      key={idx}
                      className="p-2.5 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] text-[11px] space-y-1"
                    >
                      <span className="font-bold uppercase tracking-wider text-[var(--mz-gold-text)] block">
                        {item.dimension}
                      </span>
                      <p className="text-[var(--mz-muted)] line-through">
                        Antes: {item.before}
                      </p>
                      <p className="text-[var(--mz-text)] font-medium">
                        Depois: {item.after}
                      </p>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        )}

        {/* Seletor Compacto de Etapas (Meses 1 a 12 sem poluição visual) */}
        <div className="relative z-10 pt-5">
          <div className="flex items-center justify-between mb-2.5">
            <span className="text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-muted)]">
              Linha do Tempo de 12 Meses (Clique para inspecionar uma etapa)
            </span>
            {selectedMonth && selectedMonth !== data.current_month && (
              <button
                type="button"
                onClick={() => {
                  setSelectedMonth(data.current_month);
                  setSelectedMissionId(null);
                }}
                className="text-[11px] font-bold text-[var(--mz-gold-text)] hover:underline cursor-pointer"
              >
                Voltar para minha Etapa Atual (Mês {data.current_month}) &rarr;
              </button>
            )}
          </div>

          <div className="grid grid-cols-4 sm:grid-cols-6 lg:grid-cols-12 gap-2">
            {data.phases.map((phase) => {
              const isSelected = phase.month === activePhase.month;
              const isCurrent = phase.month === data.current_month;
              const isDone = phase.state === "done";
              const isLocked = phase.state === "locked";

              return (
                <button
                  key={phase.month}
                  type="button"
                  onClick={() => {
                    setSelectedMonth(phase.month);
                    setSelectedMissionId(null);
                    setFeedbackBanner(null);
                  }}
                  title={`Mês ${phase.month}: ${phase.name} (${phase.done}/${phase.total})`}
                  className={`group relative px-2.5 py-2.5 rounded-xl border text-left transition-all cursor-pointer flex flex-col justify-between ${
                    isSelected
                      ? "bg-[var(--mz-action-bg)] border-[var(--mz-gold)] text-[var(--mz-action-text)] shadow-sm"
                      : isDone
                      ? "bg-[var(--mz-subtle)] border-[var(--mz-gold)]/40 text-[var(--mz-text)] hover:border-[var(--mz-gold)]"
                      : isCurrent
                      ? "bg-[var(--mz-subtle)] border-[var(--mz-gold)]/60 text-[var(--mz-text)]"
                      : "bg-[var(--mz-subtle)]/50 border-[var(--mz-rule)] text-[var(--mz-muted)] opacity-75 hover:opacity-100"
                  }`}
                >
                  <div className="flex items-center justify-between gap-1">
                    <span
                      className={`text-[10px] font-bold uppercase tracking-wider ${
                        isSelected
                          ? "text-[var(--mz-action-accent)]"
                          : isDone || isCurrent
                          ? "text-[var(--mz-gold-text)]"
                          : "text-[var(--mz-muted)]"
                      }`}
                    >
                      Mês {phase.month}
                    </span>
                    {isDone ? (
                      <CheckCircle2 className="w-3.5 h-3.5 text-[var(--mz-gold)] shrink-0" />
                    ) : isLocked ? (
                      <Lock className="w-3 h-3 opacity-60 shrink-0" />
                    ) : (
                      <span className="w-2 h-2 rounded-full bg-[var(--mz-gold)] shrink-0" />
                    )}
                  </div>
                  <p className="text-[11px] font-semibold truncate mt-1">
                    {phase.name}
                  </p>
                </button>
              );
            })}
          </div>
        </div>
      </section>

      {/* Banner de Feedback de Entrega */}
      <AnimatePresence>
        {feedbackBanner && (
          <motion.div
            initial={{ opacity: 0, y: -6 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -6 }}
            className={`p-4 rounded-2xl border flex items-center justify-between gap-3 text-xs sm:text-sm font-medium ${
              feedbackBanner.type === "success"
                ? "bg-emerald-500/10 border-emerald-500/30 text-emerald-400"
                : "bg-red-500/10 border-red-500/30 text-red-400"
            }`}
          >
            <div className="flex items-center gap-2.5">
              <CheckCircle2 className="w-4 h-4 shrink-0" />
              <span>{feedbackBanner.text}</span>
            </div>
            <button
              type="button"
              onClick={() => setFeedbackBanner(null)}
              className="text-xs underline opacity-80 hover:opacity-100 cursor-pointer"
            >
              Fechar
            </button>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Seletor de Modo de Visualização do Mês 4 (Trilha vs. Mapa de Descoberta) */}
      {activePhase?.month === 1 && (
        <div className="flex items-center gap-1.5 p-1 rounded-lg bg-[var(--mz-card-bg)] border border-[var(--mz-border)] w-fit mb-4">
          <button
            onClick={() => setMonth1ViewMode("missions")}
            className={`px-3 py-1.5 text-xs font-semibold rounded-md transition-all cursor-pointer ${
              month1ViewMode === "missions"
                ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-sm"
                : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
            }`}
          >
            Trilha de Missões (12)
          </button>
          <button
            onClick={() => setMonth1ViewMode("dossie")}
            className={`px-3 py-1.5 text-xs font-semibold rounded-md transition-all cursor-pointer flex items-center gap-1.5 ${
              month1ViewMode === "dossie"
                ? "bg-emerald-500 text-black shadow-sm font-bold"
                : "text-emerald-400 hover:text-[var(--mz-text)]"
            }`}
          >
            <Layers className="w-3.5 h-3.5" />
            Dossiê de Vantagem
          </button>
        </div>
      )}

      {activePhase?.month === 4 && (
        <div className="flex flex-wrap items-center justify-between gap-3 p-2.5 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={() => setMonth4ViewMode("missions")}
              className={`px-4 py-2 text-xs rounded-xl font-bold transition-all cursor-pointer ${
                month4ViewMode === "missions"
                  ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-sm"
                  : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
              }`}
            >
              Trilha de Missões (12 Missões · Semanas 13 a 16)
            </button>
            <button
              type="button"
              onClick={() => setMonth4ViewMode("discovery_map")}
              className={`px-4 py-2 text-xs rounded-xl font-bold transition-all cursor-pointer flex items-center gap-1.5 ${
                month4ViewMode === "discovery_map"
                  ? "bg-[var(--mz-gold)] text-black shadow-sm"
                  : "text-[var(--mz-gold-text)] hover:text-[var(--mz-text)]"
              }`}
            >
              <Compass className="w-3.5 h-3.5" />
              Mapa de Descoberta do Negócio
            </button>
          </div>
          <span className="text-[11px] text-[var(--mz-muted)] hidden md:inline pr-2">
            5 Territórios Estratégicos · 1 Canal Primário · Rastreamento de Origem
          </span>
        </div>
      )}

      {/* Seletor de Modo de Visualização do Mês 5 (Trilha vs. Mapa de Conversão) */}
      {activePhase?.month === 5 && (
        <div className="flex flex-wrap items-center justify-between gap-3 p-2.5 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={() => setMonth5ViewMode("missions")}
              className={`px-4 py-2 text-xs rounded-xl font-bold transition-all cursor-pointer ${
                month5ViewMode === "missions"
                  ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-sm"
                  : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
              }`}
            >
              Trilha de Missões (12 Missões · Semanas 17 a 20)
            </button>
            <button
              type="button"
              onClick={() => setMonth5ViewMode("conversion_map")}
              className={`px-4 py-2 text-xs rounded-xl font-bold transition-all cursor-pointer flex items-center gap-1.5 ${
                month5ViewMode === "conversion_map"
                  ? "bg-[var(--mz-gold)] text-black shadow-sm"
                  : "text-[var(--mz-gold-text)] hover:text-[var(--mz-text)]"
              }`}
            >
              <Layers className="w-3.5 h-3.5" />
              Mapa de Conversão do Negócio
            </button>
          </div>
          <span className="text-[11px] text-[var(--mz-muted)] hidden md:inline pr-2">
            Jornada do Comprador · 6 Categorias de Fricção · 1 Intervenção Prioritária
          </span>
        </div>
      )}

      {/* Seletor de Modo de Visualização do Mês 6 (Trilha vs. Painel de Confiança) */}
      {activePhase?.month === 6 && (
        <div className="flex flex-wrap items-center justify-between gap-3 p-2.5 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={() => setMonth6ViewMode("missions")}
              className={`px-4 py-2 text-xs rounded-xl font-bold transition-all cursor-pointer ${
                month6ViewMode === "missions"
                  ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-sm"
                  : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
              }`}
            >
              Trilha de Missões (12 Missões · Semanas 21 a 24)
            </button>
            <button
              type="button"
              onClick={() => setMonth6ViewMode("trust_panel")}
              className={`px-4 py-2 text-xs rounded-xl font-bold transition-all cursor-pointer flex items-center gap-1.5 ${
                month6ViewMode === "trust_panel"
                  ? "bg-[var(--mz-gold)] text-black shadow-sm"
                  : "text-[var(--mz-gold-text)] hover:text-[var(--mz-text)]"
              }`}
            >
              <ShieldCheck className="w-3.5 h-3.5" />
              Painel de Confiança & Biblioteca de Evidências
            </button>
          </div>
          <span className="text-[11px] text-[var(--mz-muted)] hidden md:inline pr-2">
            Acervo Comprobatório · CDC & CONAR · FAQ de Transparência
          </span>
        </div>
      )}

      {/* Seletor de Modo de Visualização do Mês 7 (Trilha vs. Oportunidades em Movimento) */}
      {activePhase?.month === 7 && (
        <div className="flex flex-wrap items-center justify-between gap-3 p-2.5 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={() => setMonth7ViewMode("missions")}
              className={`px-4 py-2 text-xs rounded-xl font-bold transition-all cursor-pointer ${
                month7ViewMode === "missions"
                  ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-sm"
                  : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
              }`}
            >
              Trilha de Missões (12 Missões · Semanas 25 a 28)
            </button>
            <button
              type="button"
              onClick={() => setMonth7ViewMode("pipeline")}
              className={`px-4 py-2 text-xs rounded-xl font-bold transition-all cursor-pointer flex items-center gap-1.5 ${
                month7ViewMode === "pipeline"
                  ? "bg-[var(--mz-gold)] text-black shadow-sm"
                  : "text-[var(--mz-gold-text)] hover:text-[var(--mz-text)]"
              }`}
            >
              <Kanban className="w-3.5 h-3.5" />
              Oportunidades em Movimento (Pipeline Visual & Respostas)
            </button>
          </div>
          <span className="text-[11px] text-[var(--mz-muted)] hidden md:inline pr-2">
            Quadro Kanban · 10 Roteiros Comerciais · Relatório de Perdas · Compliance LGPD/WhatsApp
          </span>
        </div>
      )}

      {/* Seletor de Modo de Visualização do Mês 8 (Trilha vs. Laboratório de Ofertas) */}
      {activePhase?.month === 8 && (
        <div className="flex flex-wrap items-center justify-between gap-3 p-2.5 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={() => setMonth8ViewMode("missions")}
              className={`px-4 py-2 text-xs rounded-xl font-bold transition-all cursor-pointer ${
                month8ViewMode === "missions"
                  ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-sm"
                  : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
              }`}
            >
              Trilha de Missões (12 Missões · Semanas 29 a 32)
            </button>
            <button
              type="button"
              onClick={() => setMonth8ViewMode("offer_lab")}
              className={`px-4 py-2 text-xs rounded-xl font-bold transition-all cursor-pointer flex items-center gap-1.5 ${
                month8ViewMode === "offer_lab"
                  ? "bg-[var(--mz-gold)] text-black shadow-sm"
                  : "text-[var(--mz-gold-text)] hover:text-[var(--mz-text)]"
              }`}
            >
              <Package className="w-3.5 h-3.5" />
              Laboratório de Ofertas (Ficha v2.0 & Margem de Contribuição)
            </button>
          </div>
          <span className="text-[11px] text-[var(--mz-muted)] hidden md:inline pr-2">
            Ficha Comercial CDC · Simulador Financeiro · Teste de Variável · Transição M09
          </span>
        </div>
      )}

      {/* Seletor de Modo de Visualização do Mês 9 (Trilha vs. Ciclo de Relacionamento & Pós-Venda) */}
      {activePhase?.month === 9 && (
        <div className="flex flex-wrap items-center justify-between gap-3 p-2.5 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={() => setMonth9ViewMode("missions")}
              className={`px-4 py-2 text-xs rounded-xl font-bold transition-all cursor-pointer ${
                month9ViewMode === "missions"
                  ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-sm"
                  : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
              }`}
            >
              Trilha de Missões (12 Missões · Semanas 33 a 36)
            </button>
            <button
              type="button"
              onClick={() => setMonth9ViewMode("relationship_cycle")}
              className={`px-4 py-2 text-xs rounded-xl font-bold transition-all cursor-pointer flex items-center gap-1.5 ${
                month9ViewMode === "relationship_cycle"
                  ? "bg-[var(--mz-gold)] text-black shadow-sm"
                  : "text-[var(--mz-gold-text)] hover:text-[var(--mz-text)]"
              }`}
            >
              <HeartHandshake className="w-3.5 h-3.5" />
              Ciclo de Relacionamento & Pós-Venda
            </button>
          </div>
          <span className="text-[11px] text-[var(--mz-muted)] hidden md:inline pr-2">
            Quadro do Ciclo · Roteiros Onboarding · Central de Pendências · Portão M10
          </span>
        </div>
      )}

      {/* Seletor de Modo de Visualização do Mês 10 (Trilha vs. Central de Experimentos de Aquisição) */}
      {activePhase?.month === 10 && (
        <div className="flex flex-wrap items-center justify-between gap-3 p-2.5 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={() => setMonth10ViewMode("missions")}
              className={`px-4 py-2 text-xs rounded-xl font-bold transition-all cursor-pointer ${
                month10ViewMode === "missions"
                  ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-sm"
                  : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
              }`}
            >
              Trilha de Missões (12 Missões · Semanas 37 a 40)
            </button>
            <button
              type="button"
              onClick={() => setMonth10ViewMode("experiment_center")}
              className={`px-4 py-2 text-xs rounded-xl font-bold transition-all cursor-pointer flex items-center gap-1.5 ${
                month10ViewMode === "experiment_center"
                  ? "bg-[var(--mz-gold)] text-black shadow-sm"
                  : "text-[var(--mz-gold-text)] hover:text-[var(--mz-text)]"
              }`}
            >
              <Rocket className="w-3.5 h-3.5" />
              Central de Experimentos de Aquisição
            </button>
          </div>
          <span className="text-[11px] text-[var(--mz-muted)] hidden md:inline pr-2">
            Portão de Prontidão · Cartão de Experimento · Estúdio de Ângulos · CAC & Funil
          </span>
        </div>
      )}

      {/* Seletor de Modo de Visualização do Mês 11 (Trilha vs. Centro de Otimização & Eficiência) */}
      {activePhase?.month === 11 && (
        <div className="flex flex-wrap items-center justify-between gap-3 p-2.5 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={() => setMonth11ViewMode("missions")}
              className={`px-4 py-2 text-xs rounded-xl font-bold transition-all cursor-pointer ${
                month11ViewMode === "missions"
                  ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-sm"
                  : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
              }`}
            >
              Trilha de Missões (12 Missões · Semanas 41 a 44)
            </button>
            <button
              type="button"
              onClick={() => setMonth11ViewMode("optimization_hub")}
              className={`px-4 py-2 text-xs rounded-xl font-bold transition-all cursor-pointer flex items-center gap-1.5 ${
                month11ViewMode === "optimization_hub"
                  ? "bg-[var(--mz-gold)] text-black shadow-sm"
                  : "text-[var(--mz-gold-text)] hover:text-[var(--mz-text)]"
              }`}
            >
              <Sliders className="w-3.5 h-3.5" />
              Centro de Otimização & Eficiência
            </button>
          </div>
          <span className="text-[11px] text-[var(--mz-muted)] hidden md:inline pr-2">
            Auditoria & Sinais · Laboratório de Replicação · Matriz MCP · Biblioteca de Aprendizados
          </span>
        </div>
      )}

      {/* Seletor de Modo de Visualização do Mês 12 (Trilha vs. Retrospectiva Marco Zero) */}
      {activePhase?.month === 12 && (
        <div className="flex flex-wrap items-center justify-between gap-3 p-2.5 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)]">
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={() => setMonth12ViewMode("missions")}
              className={`px-4 py-2 text-xs rounded-xl font-bold transition-all cursor-pointer ${
                month12ViewMode === "missions"
                  ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-text)] shadow-sm"
                  : "text-[var(--mz-muted)] hover:text-[var(--mz-text)]"
              }`}
            >
              Trilha de Missões (12 Missões · Semanas 45 a 48)
            </button>
            <button
              type="button"
              onClick={() => setMonth12ViewMode("retrospective")}
              className={`px-4 py-2 text-xs rounded-xl font-bold transition-all cursor-pointer flex items-center gap-1.5 ${
                month12ViewMode === "retrospective"
                  ? "bg-[var(--mz-gold)] text-black shadow-sm"
                  : "text-[var(--mz-gold-text)] hover:text-[var(--mz-text)]"
              }`}
            >
              <Award className="w-3.5 h-3.5" />
              Retrospectiva Marco Zero & Memória Estratégica
            </button>
          </div>
          <span className="text-[11px] text-[var(--mz-muted)] hidden md:inline pr-2">
            Linha do Tempo · Matriz de Evidências · Plano Ano 2 · Cofre da Memória
          </span>
        </div>
      )}

      {activePhase?.month === 1 && month1ViewMode === "dossie" ? (
        <DossieVantagemPanel
          brandName={data.continuity_panel?.briefing_hypotheses?.brand || data.continuity_panel?.briefing_hypotheses?.offer || "sua empresa"}
          niche={data.continuity_panel?.briefing_hypotheses?.niche || "Serviços Especializados"}
          offer={data.continuity_panel?.briefing_hypotheses?.offer || "Oferta Prioritária"}
          ticket={data.continuity_panel?.briefing_hypotheses?.ticket || "Sob Consulta"}
          onSelectMission={(code) => {
            const m = activePhase.missions.find((x) => x.code === code);
            if (m) setSelectedMissionId(m.id);
            setMonth1ViewMode("missions");
          }}
        />
      ) : activePhase?.month === 4 && month4ViewMode === "discovery_map" ? (
        <DiscoveryMap
          brandName={data.continuity_panel?.briefing_hypotheses?.offer || "sua empresa"}
          buyerSituation={
            (data.continuity_panel?.month2_transfer_to_month_3?.priority_ceps as string) ||
            undefined
          }
          offerName={data.continuity_panel?.briefing_hypotheses?.offer || undefined}
        />
      ) : activePhase?.month === 5 && month5ViewMode === "conversion_map" ? (
        <ConversionMap
          brandName={data.continuity_panel?.briefing_hypotheses?.offer || "sua empresa"}
          buyerSituation={
            (data.continuity_panel?.month2_transfer_to_month_3?.priority_ceps as string) ||
            undefined
          }
          primaryOffer={data.continuity_panel?.briefing_hypotheses?.offer || undefined}
          initialPriorityAction={
            data.continuity_panel?.month5_transfer_to_month_6?.priority_action ||
            "Conversa comercial direta com triagem no WhatsApp"
          }
        />
      ) : activePhase?.month === 6 && month6ViewMode === "trust_panel" ? (
        <TrustPanel
          brandName={data.continuity_panel?.briefing_hypotheses?.offer || "sua empresa"}
          buyerSituation={
            (data.continuity_panel?.month2_transfer_to_month_3?.priority_ceps as string) ||
            undefined
          }
          primaryOffer={data.continuity_panel?.briefing_hypotheses?.offer || undefined}
          priorityDecisionPoint={
            data.continuity_panel?.month5_transfer_to_month_6?.priority_action ||
            "Página da oferta e momento anterior ao envio da proposta comercial"
          }
        />
      ) : activePhase?.month === 7 && month7ViewMode === "pipeline" ? (
        <OpportunitiesPipeline
          brandName={data.continuity_panel?.briefing_hypotheses?.offer || "Vrtice"}
          primaryOffer={data.continuity_panel?.briefing_hypotheses?.offer || undefined}
          buyerSituation={
            (data.continuity_panel?.month2_transfer_to_month_3?.priority_ceps as string) ||
            undefined
          }
        />
      ) : activePhase?.month === 8 && month8ViewMode === "offer_lab" ? (
        <OfferLabPanel
          brandName={data.continuity_panel?.briefing_hypotheses?.offer || "Vrtice"}
          primaryOffer={data.continuity_panel?.briefing_hypotheses?.offer || undefined}
          buyerSituation={
            (data.continuity_panel?.month2_transfer_to_month_3?.priority_ceps as string) ||
            undefined
          }
        />
      ) : activePhase?.month === 9 && month9ViewMode === "relationship_cycle" ? (
        <RelationshipCyclePanel
          brandName={data.continuity_panel?.briefing_hypotheses?.offer || "Vrtice"}
          primaryOffer={data.continuity_panel?.briefing_hypotheses?.offer || undefined}
          buyerSituation={
            (data.continuity_panel?.month2_transfer_to_month_3?.priority_ceps as string) ||
            undefined
          }
        />
      ) : activePhase?.month === 10 && month10ViewMode === "experiment_center" ? (
        <AcquisitionExperimentPanel
          brandName={data.continuity_panel?.briefing_hypotheses?.offer || "Vrtice"}
          primaryOffer={data.continuity_panel?.briefing_hypotheses?.offer || undefined}
          buyerSituation={
            (data.continuity_panel?.month2_transfer_to_month_3?.priority_ceps as string) ||
            undefined
          }
        />
      ) : activePhase?.month === 11 && month11ViewMode === "optimization_hub" ? (
        <OptimizationHubPanel
          brandName={data.continuity_panel?.briefing_hypotheses?.offer || "Vrtice"}
          primaryOffer={data.continuity_panel?.briefing_hypotheses?.offer || undefined}
          buyerSituation={
            (data.continuity_panel?.month2_transfer_to_month_3?.priority_ceps as string) ||
            undefined
          }
        />
      ) : activePhase?.month === 12 && month12ViewMode === "retrospective" ? (
        <AnnualRetrospectivePanel
          brandName={data.continuity_panel?.briefing_hypotheses?.offer || "Vrtice"}
          primaryOffer={data.continuity_panel?.briefing_hypotheses?.offer || undefined}
          buyerSituation={
            (data.continuity_panel?.month2_transfer_to_month_3?.priority_ceps as string) ||
            undefined
          }
        />
      ) : (
        /* =====================================================================
           2. COCKPIT PRINCIPAL: FOCO NA MISSÃO DA VEZ + MATERIAL DE APOIO + ENTREGA
           ===================================================================== */
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-7 items-start">
        {/* COLUNA ESQUERDA (7 COLUNAS): A MISSÃO DA VEZ, TAREFAS E ENTREGA */}
        <div className="lg:col-span-7 space-y-6">
          {focusedMission ? (
            <Panel variant="default">
              {/* Cabeçalho da Missão da Vez */}
              <div className="flex flex-wrap items-center justify-between gap-3 pb-5 border-b border-[var(--mz-rule)]">
                <div className="flex items-center gap-2 flex-wrap">
                  <Badge tone={isMissionDone ? "steel" : "gold"}>
                    {isMissionDone
                      ? "Missão Concluída"
                      : focusedMission.id === data.next_action?.id
                      ? "Missão da Vez · Em Foco"
                      : `Missão da Etapa ${activePhase.month}`}
                  </Badge>
                  {focusedMission.mission_role &&
                    MISSION_ROLE_LABEL[focusedMission.mission_role] && (
                      <Badge
                        tone={
                          MISSION_ROLE_LABEL[focusedMission.mission_role]
                            .tone as "gold" | "steel"
                        }
                      >
                        {MISSION_ROLE_LABEL[focusedMission.mission_role].label}
                      </Badge>
                    )}
                  <span className="text-[11px] font-bold uppercase tracking-wider text-[var(--mz-muted)]">
                    {AREA_LABEL[focusedMission.area || ""] ||
                      "Execução Guiada"}{" "}
                    · Semana {((focusedMission.week - 1) % 4) + 1} do Mês{" "}
                    {activePhase.month}
                  </span>
                </div>

                {focusedMission.estimated_minutes && (
                  <span className="inline-flex items-center gap-1.5 text-xs font-semibold text-[var(--mz-gold-text)] bg-[var(--mz-subtle)] px-3 py-1 rounded-full border border-[var(--mz-rule)]">
                    <Clock className="w-3.5 h-3.5" />~
                    {focusedMission.estimated_minutes} min para executar
                  </span>
                )}
              </div>

              {/* Título & Contexto Estratégico da Missão */}
              <div className="py-5 space-y-3">
                <h3 className="font-abhaya text-2xl sm:text-4xl font-bold text-[var(--mz-text)] leading-tight">
                  {focusedMission.title}
                </h3>

                {(focusedMission.context || focusedMission.summary) && (
                  <p className="text-xs sm:text-sm text-[var(--mz-muted)] leading-relaxed border-l-2 border-[var(--mz-gold)] pl-4 py-0.5">
                    {focusedMission.context || focusedMission.summary}
                  </p>
                )}

                {(focusedMission.deliverable ||
                  focusedMission.expected_result) && (
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 pt-1">
                    <div className="p-3.5 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] flex items-start gap-3">
                      <Target className="w-4 h-4 text-[var(--mz-gold-text)] shrink-0 mt-0.5" />
                      <div className="text-xs">
                        <span className="font-bold uppercase tracking-wider text-[var(--mz-gold-text)] block mb-0.5">
                          O que ficará pronto (Ativo)
                        </span>
                        <span className="text-[var(--mz-text)] font-medium">
                          {focusedMission.deliverable ||
                            focusedMission.expected_result}
                        </span>
                      </div>
                    </div>

                    {focusedMission.next_step_unlocks && (
                      <div className="p-3.5 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] flex items-start gap-3">
                        <ArrowRight className="w-4 h-4 text-[var(--mz-gold-text)] shrink-0 mt-0.5" />
                        <div className="text-xs">
                          <span className="font-bold uppercase tracking-wider text-[var(--mz-gold-text)] block mb-0.5">
                            O que esta entrega desbloqueia
                          </span>
                          <span className="text-[var(--mz-text)] font-medium">
                            {focusedMission.next_step_unlocks}
                          </span>
                        </div>
                      </div>
                    )}
                  </div>
                )}

                {focusedMission.implementation_intention && (
                  <div className="p-3 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] text-xs text-[var(--mz-muted)]">
                    <strong className="text-[var(--mz-gold-text)] uppercase tracking-wider text-[10px] block mb-0.5">
                      Intenção de Implementação (Se imprevistos acontecerem):
                    </strong>
                    {focusedMission.implementation_intention}
                  </div>
                )}
              </div>

              {/* Tarefas da Vez (Checklist Passo a Passo) */}
              {instructions.length > 0 && (
                <div className="pt-2 pb-6 border-b border-[var(--mz-rule)] space-y-3.5">
                  <div className="flex items-center justify-between">
                    <span className="text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-gold-text)]">
                      Tarefas & Passos de Execução ({checkedCount} de{" "}
                      {instructions.length} cumpridas)
                    </span>
                    {savingChecklist && (
                      <span className="text-[11px] text-[var(--mz-muted)] flex items-center gap-1">
                        <RotateCw className="w-3 h-3 animate-spin" /> Salvando...
                      </span>
                    )}
                  </div>

                  <div className="space-y-2.5">
                    {instructions.map((stepText, idx) => {
                      const isChecked = Boolean(checklist[idx]) || isMissionDone;
                      return (
                        <button
                          key={idx}
                          type="button"
                          disabled={isMissionDone || isPhaseLocked}
                          onClick={() => handleToggleStep(idx)}
                          className={`w-full text-left p-3.5 sm:p-4 rounded-2xl border transition-all flex items-start gap-3.5 cursor-pointer disabled:cursor-default ${
                            isChecked
                              ? "bg-[var(--mz-subtle)]/90 border-[var(--mz-gold)]/50"
                              : "bg-[var(--mz-subtle)]/40 border-[var(--mz-rule)] hover:border-[var(--mz-gold)]/40"
                          }`}
                        >
                          <span
                            className={`w-5 h-5 rounded-md flex items-center justify-center shrink-0 mt-0.5 border transition-colors ${
                              isChecked
                                ? "bg-[var(--mz-gold)] border-[var(--mz-gold)] text-[#090909]"
                                : "border-[var(--mz-muted)] text-transparent"
                            }`}
                          >
                            <Check className="w-3.5 h-3.5 stroke-[3]" />
                          </span>

                          <div className="flex-1 min-w-0">
                            <span className="text-[10px] font-bold uppercase tracking-wider text-[var(--mz-gold-text)] block mb-0.5">
                              Passo 0{idx + 1}
                            </span>
                            <p
                              className={`text-xs sm:text-sm leading-relaxed font-medium ${
                                isChecked
                                  ? "line-through text-[var(--mz-muted)]"
                                  : "text-[var(--mz-text)]"
                              }`}
                            >
                              {stepText}
                            </p>
                          </div>
                        </button>
                      );
                    })}
                  </div>
                </div>
              )}

              {/* Bloco de Entrega da Missão */}
              <div className="pt-6">
                {isPhaseLocked ? (
                  <div className="p-5 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] flex items-center justify-between gap-4">
                    <div className="flex items-center gap-3">
                      <Lock className="w-5 h-5 text-[var(--mz-gold-text)] shrink-0" />
                      <div>
                        <p className="text-xs sm:text-sm font-bold text-[var(--mz-text)]">
                          Esta etapa será liberada ao concluir as missões da Etapa{" "}
                          {data.current_month}
                        </p>
                        <p className="text-xs text-[var(--mz-muted)] mt-0.5">
                          Cumpra a missão da vez na sua etapa atual para avançar
                          automaticamente.
                        </p>
                      </div>
                    </div>
                    <button
                      type="button"
                      onClick={() => {
                        setSelectedMonth(data.current_month);
                        setSelectedMissionId(null);
                      }}
                      className="mz-btn-primary px-4 py-2.5 text-xs font-bold shrink-0 cursor-pointer"
                    >
                      Ir para Etapa Atual
                    </button>
                  </div>
                ) : isMissionDone ? (
                  <div className="p-5 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-gold)]/40 space-y-3">
                    <div className="flex items-center justify-between gap-2">
                      <span className="inline-flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-[var(--mz-gold-text)]">
                        <CheckCircle2 className="w-4 h-4" /> Missão Entregue &
                        Consolidada
                      </span>
                      {data.next_action &&
                        data.next_action.id !== focusedMission.id && (
                          <button
                            type="button"
                            onClick={() => {
                              setSelectedMonth(data.current_month);
                              setSelectedMissionId(data.next_action!.id);
                            }}
                            className="mz-btn-primary px-4 py-2 text-xs font-bold inline-flex items-center gap-1.5 cursor-pointer"
                          >
                            <span>Ir para a Próxima Missão da Vez</span>
                            <ArrowRight className="w-3.5 h-3.5" />
                          </button>
                        )}
                    </div>
                    {focusedMission.completion_note && (
                      <p className="text-xs sm:text-sm text-[var(--mz-text)] bg-[var(--mz-surface)] p-3.5 rounded-xl border border-[var(--mz-rule)]">
                        {focusedMission.completion_note}
                      </p>
                    )}
                  </div>
                ) : (
                  <form onSubmit={handleCompleteMission} className="space-y-4">
                    <div>
                      <div className="flex items-center justify-between mb-1.5">
                        <label className="text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-gold-text)]">
                          Entrega da Missão · Registre o que você executou
                        </label>
                        {focusedMission.completion && (
                          <span className="text-[11px] text-[var(--mz-muted)]">
                            Critério: {focusedMission.completion}
                          </span>
                        )}
                      </div>
                      <textarea
                        rows={3}
                        value={deliveryNote}
                        onChange={(e) => setDeliveryNote(e.target.value)}
                        placeholder="Cole aqui o texto final, resumo da decisão tomada ou observações da sua entrega para registrar como ativo do seu negócio..."
                        className="w-full p-3.5 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs sm:text-sm text-[var(--mz-text)] placeholder:text-[var(--mz-muted)] focus:outline-none focus:border-[var(--mz-gold)] transition-colors"
                      />
                    </div>

                    <div className="flex flex-col sm:flex-row items-stretch sm:items-center justify-between gap-3">
                      <input
                        type="text"
                        value={evidenceUrl}
                        onChange={(e) => setEvidenceUrl(e.target.value)}
                        placeholder="Link da publicação, documento ou página (opcional)"
                        className="flex-1 px-3.5 py-2.5 rounded-xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] text-xs text-[var(--mz-text)] placeholder:text-[var(--mz-muted)] focus:outline-none focus:border-[var(--mz-gold)]"
                      />

                      <button
                        type="submit"
                        disabled={submittingMission}
                        className="mz-btn-primary px-6 py-3 text-xs font-bold uppercase tracking-[0.14em] inline-flex items-center justify-center gap-2 shrink-0 cursor-pointer disabled:opacity-50"
                      >
                        {submittingMission ? (
                          <>
                            <RotateCw className="w-4 h-4 animate-spin" />
                            <span>Consolidando...</span>
                          </>
                        ) : (
                          <>
                            <Send className="w-3.5 h-3.5 text-[var(--mz-action-accent)]" />
                            <span>Entregar Missão & Avançar</span>
                          </>
                        )}
                      </button>
                    </div>
                  </form>
                )}
              </div>
            </Panel>
          ) : null}
        </div>

        {/* COLUNA DIREITA (5 COLUNAS): MATERIAL DE APOIO + FILA DA ETAPA ATUAL */}
        <div className="lg:col-span-5 space-y-6">
          {/* 1. MATERIAL DE APOIO AO QUAL O CLIENTE TEM ACESSO */}
          <Panel variant="default">
            <div className="flex items-center justify-between gap-2 pb-4 border-b border-[var(--mz-rule)]">
              <div>
                <span className="text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-gold-text)] block">
                  Insumos & Ferramentas para Executar
                </span>
                <h3 className="font-abhaya text-2xl font-bold text-[var(--mz-text)] mt-0.5">
                  Material de Apoio da Missão
                </h3>
              </div>
              <BookOpen className="w-5 h-5 text-[var(--mz-gold-text)] shrink-0" />
            </div>

            <div className="pt-4 space-y-4">
              {/* Modelo / Template Copiável da Missão */}
              {(focusedMission?.resource?.body ||
                focusedMission?.resource?.example) && (
                <div className="p-4 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] space-y-2.5">
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)]">
                      {focusedMission.resource.title ||
                        "Modelo Prático pronto para uso"}
                    </span>
                    <button
                      type="button"
                      onClick={handleCopyResource}
                      className="inline-flex items-center gap-1.5 text-[11px] font-bold text-[var(--mz-gold-text)] hover:text-[var(--mz-text)] transition-colors cursor-pointer"
                    >
                      {copiedResource ? (
                        <>
                          <Check className="w-3.5 h-3.5 text-emerald-400" />
                          <span className="text-emerald-400">Copiado!</span>
                        </>
                      ) : (
                        <>
                          <Copy className="w-3.5 h-3.5" />
                          <span>Copiar Modelo</span>
                        </>
                      )}
                    </button>
                  </div>
                  <p className="text-xs text-[var(--mz-text)] leading-relaxed whitespace-pre-line font-mono bg-[var(--mz-surface)] p-3 rounded-xl border border-[var(--mz-rule)]">
                    {focusedMission.resource.body ||
                      focusedMission.resource.example}
                  </p>
                </div>
              )}

              {/* Volume do Dossiê Estratégico Relacionado */}
              <div className="p-4 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] space-y-3">
                <div className="flex items-center gap-2 text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)]">
                  <Compass className="w-3.5 h-3.5" />
                  <span>Referência no seu Dossiê Estratégico</span>
                </div>
                <h4 className="font-abhaya text-lg font-bold text-[var(--mz-text)] leading-snug">
                  {supportVolume.title}
                </h4>
                <p className="text-xs text-[var(--mz-muted)] leading-relaxed">
                  {supportVolume.summary}
                </p>

                <div className="pt-1 flex flex-wrap items-center gap-2.5">
                  {onOpenDossier && (
                    <button
                      type="button"
                      onClick={onOpenDossier}
                      className="mz-btn-secondary px-3.5 py-2 text-xs font-bold inline-flex items-center gap-1.5 cursor-pointer"
                    >
                      <BookOpen className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
                      <span>Ler Dossiê Completo</span>
                    </button>
                  )}

                  <Link
                    href={supportVolume.toolHref}
                    className="mz-btn-primary px-3.5 py-2 text-xs font-bold inline-flex items-center gap-1.5"
                  >
                    <PenTool className="w-3.5 h-3.5 text-[var(--mz-action-accent)]" />
                    <span>{supportVolume.toolLabel}</span>
                  </Link>
                </div>
              </div>
            </div>
          </Panel>

          {/* 2. MISSÕES DESTA ETAPA (SEM POLUIÇÃO VISUAL DE OUTROS MESES) */}
          <Panel variant="default">
            <div className="flex items-center justify-between gap-2 pb-4 border-b border-[var(--mz-rule)]">
              <div>
                <span className="text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-gold-text)] block">
                  Mês {activePhase.month} · {activePhase.done} de{" "}
                  {activePhase.total} concluídas
                </span>
                <h3 className="font-abhaya text-2xl font-bold text-[var(--mz-text)] mt-0.5">
                  Missões desta Etapa
                </h3>
              </div>
              <Layers className="w-5 h-5 text-[var(--mz-gold-text)] shrink-0" />
            </div>

            <ul className="pt-4 space-y-2.5">
              {activePhase.missions.map((m, idx) => {
                const isSelected = focusedMission?.id === m.id;
                const isDone = m.status === "DONE";
                const isCurrentFocus =
                  m.id === data.next_action?.id ||
                  m.status === "CURRENT" ||
                  m.status === "IN_PROGRESS";

                return (
                  <li key={m.id}>
                    <button
                      type="button"
                      onClick={() => {
                        setSelectedMissionId(m.id);
                        setFeedbackBanner(null);
                      }}
                      className={`w-full text-left p-3.5 rounded-2xl border transition-all flex items-center justify-between gap-3 cursor-pointer ${
                        isSelected
                          ? "bg-[var(--mz-subtle)] border-[var(--mz-gold)] shadow-sm"
                          : "bg-[var(--mz-subtle)]/45 border-[var(--mz-rule)] hover:border-[var(--mz-gold)]/40"
                      }`}
                    >
                      <div className="flex items-center gap-3 min-w-0">
                        <span
                          className={`w-7 h-7 rounded-full flex items-center justify-center text-xs font-bold shrink-0 ${
                            isDone
                              ? "bg-[var(--mz-gold)] text-[#090909]"
                              : isCurrentFocus
                              ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-accent)] border border-[var(--mz-gold)]"
                              : "bg-[var(--mz-surface)] text-[var(--mz-muted)] border border-[var(--mz-rule)]"
                          }`}
                        >
                          {isDone ? (
                            <Check className="w-3.5 h-3.5 stroke-[2.5]" />
                          ) : (
                            idx + 1
                          )}
                        </span>

                        <div className="min-w-0">
                          <p className="text-xs sm:text-sm font-bold text-[var(--mz-text)] truncate">
                            {m.title}
                          </p>
                          <p className="text-[11px] text-[var(--mz-muted)]">
                            Semana {m.week}
                            {m.estimated_minutes
                              ? ` · ~${m.estimated_minutes} min`
                              : ""}
                          </p>
                        </div>
                      </div>

                      <span
                        className={`shrink-0 px-2.5 py-1 rounded-full text-[10px] font-bold uppercase tracking-wider ${
                          isDone
                            ? "bg-[var(--mz-gold-soft)] text-[var(--mz-gold-text)]"
                            : isCurrentFocus
                            ? "bg-[var(--mz-action-bg)] text-[var(--mz-action-accent)] border border-[var(--mz-gold)]/40"
                            : "bg-[var(--mz-surface)] text-[var(--mz-muted)]"
                        }`}
                      >
                        {isDone
                          ? "Concluída"
                          : isCurrentFocus
                          ? "Da Vez"
                          : "Na Fila"}
                      </span>
                    </button>
                  </li>
                );
              })}
            </ul>
          </Panel>

          {/* 3. PATRIMÔNIO & ATIVOS CONSTRUÍDOS PELAS ENTREGAS */}
          {data.assets && data.assets.length > 0 && (
            <Panel variant="default">
              <div className="flex items-center justify-between gap-2 pb-4 border-b border-[var(--mz-rule)]">
                <div>
                  <span className="text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-gold-text)] block">
                    Resultados Consolidados ({data.assets.length})
                  </span>
                  <h3 className="font-abhaya text-2xl font-bold text-[var(--mz-text)] mt-0.5">
                    Ativos Entregues do Negócio
                  </h3>
                </div>
                <Award className="w-5 h-5 text-[var(--mz-gold-text)] shrink-0" />
              </div>

              <div className="pt-4 space-y-2.5 max-h-64 overflow-y-auto pr-1">
                {data.assets.slice(0, 6).map((asset) => (
                  <div
                    key={asset.id}
                    className="p-3.5 rounded-2xl bg-[var(--mz-subtle)] border border-[var(--mz-rule)] space-y-1"
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className="text-xs font-bold text-[var(--mz-text)] truncate">
                        {asset.title}
                      </span>
                      <span className="text-[10px] font-bold uppercase tracking-wider text-[var(--mz-gold-text)] shrink-0">
                        v{asset.version}
                      </span>
                    </div>
                    <p className="text-xs text-[var(--mz-muted)] line-clamp-2">
                      {asset.content}
                    </p>
                  </div>
                ))}
              </div>
            </Panel>
          )}
        </div>
      </div>
      )}
    </div>
  );
}
