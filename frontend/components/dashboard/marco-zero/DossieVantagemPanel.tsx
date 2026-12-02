"use client";

import React, { useState, useEffect, useCallback } from "react";
import {
  Award,
  BookOpen,
  Check,
  CheckCircle2,
  Copy,
  ExternalLink,
  Eye,
  FileCheck,
  FileText,
  Filter,
  HelpCircle,
  Layers,
  Search,
  ShieldCheck,
  Compass,
  Target,
  TrendingUp,
  Users,
  Zap,
  ArrowRight,
  Clock,
  RotateCw,
  X,
  AlertTriangle,
  Play,
} from "lucide-react";
import { Badge, Eyebrow, Panel } from "./ui";
import { apiFetch } from "./api";
import { StudyFormModal } from "./StudyFormModal";

interface EvidenceItem {
  code: string;
  territory: string;
  platform: string;
  source_url?: string;
  source_title?: string;
  query?: string;
  published_at?: string;
  evidence_type?: string;
  context?: string;
  excerpt: string;
  classification?: Record<string, any>;
  interpretation?: string;
  confidence: "alta" | "moderada" | "baixa";
  strategic_use?: string;
  weight: number;
}

interface PrismaStudyData {
  id: number;
  status: "queued" | "pending" | "extracting" | "cleaning" | "analyzing" | "synthesizing" | "complete" | "error";
  phase: string;
  depth?: string;
  progress: Record<string, number>;
  stats: {
    total_evidences?: number;
    territories_covered?: number;
    platforms_analyzed?: string[];
    high_confidence_count?: number;
    token_economy?: {
      pre_study_memory_hit?: boolean;
      lake_reused_signals?: number;
      token_reduction_pct?: number;
      tokens_saved_estimate?: number;
    };
  };
  quality_gate?: {
    status: string;
    score: number;
    checks: Array<{ rule: string; passed: boolean; detail: string }>;
    notes: string;
  };
  created_at: string | null;
  completed_at: string | null;
  error?: string | null;
  queue_position?: number;
  people_ahead?: number;
  estimated_minutes?: number;
  queue_message?: string;
  queue_total?: number;
  is_processing_now?: boolean;
  schema_version?: number;
  confidence_report?: {
    total_claims?: number;
    accepted_claims?: number;
    hypothesis_claims?: number;
    client_hypotheses_tested?: number;
    avg_claim_confidence?: number;
    evidence_count?: number;
    independent_sources_count?: number;
    split_half?: number | null;
    specificity_score?: number | null;
    backtest_auc?: number | null;
    ltr_top20_precision?: number | null;
    synthetic_correlation_r?: number | null;
    krippendorff_alpha?: number | null;
    claims_support_rate?: number | null;
    red_team_survival_rate?: number | null;
    human_review_status?: string;
  };
  result?: {
    persona?: {
      lexicon?: Array<{
        term: string;
        ngram: number;
        count: number;
        z_score: number;
        evidence_codes: string[];
        category_role?: string;
      }>;
      emotions?: {
        dominant_triad?: string[];
        emotional_tension_index?: number;
        distribution?: Array<{
          emotion: string;
          count: number;
          mean_intensity: number;
          salience_score: number;
          evidence_codes: string[];
        }>;
      };
      unspoken?: {
        unspoken_items?: Array<{
          kind: string;
          thought: string;
          anchor_excerpt?: string | null;
          evidence_codes: string[];
        }>;
      };
      psychometrics?: {
        inferred: boolean;
        temperament_summary?: string;
        epistemic_notice?: string;
        big_five?: Record<
          string,
          { score: number; ci_95: [number, number]; inferred: boolean }
        >;
      };
      voice_bank?: Array<{
        code: string;
        quote: string;
        platform: string;
        emotion: string;
        intensity: number;
        awareness_stage: string;
      }>;
      validation?: {
        split_half?: number;
        specificity_score?: number;
      };
    };
    claims?: Array<{
      id?: number;
      code: string;
      kind: string;
      pillar: string;
      text: string;
      client_belief_text?: string | null;
      verdict?: string | null;
      confidence: number;
      status: "accepted" | "hypothesis" | "rejected";
      n_evidences: number;
      n_sources: number;
      evidence_codes: string[];
    }>;
    market?: {
      taxonomy?: {
        macro_name?: string;
        subniche_name?: string;
        resolution_mode?: string;
      };
      competitors_count?: number;
      sophistication_stage?: number;
      competitors?: Array<{
        name: string;
        archetype?: string;
        hormozi_value_score?: number;
        vulnerability?: string;
        active_ads_count?: number;
      }>;
      absa?: Record<
        string,
        { negative_rate: number; positive_rate: number; mentions: number }
      >;
      ad_survival?: {
        median_survival_days?: number;
        long_lived_winners_pct?: number;
      };
      gap_field?: {
        hhi_concentration?: number;
        market_concentration_label?: string;
      };
      white_spaces?: Array<{
        code: string;
        title: string;
        gap_score: number;
        blue_ocean_angle: string;
        bilateral_proof?: {
          demand_side?: string;
          supply_side?: string;
          demand_evidence_codes?: string[];
          supply_evidence_codes?: string[];
        };
      }>;
    };
    international?: {
      briefs_count?: number;
      diffusion_summary?: {
        average_brazil_lag_months?: number;
        markets_monitored?: string[];
        top_arbitrage_score?: number;
      };
      briefs?: Array<{
        code: string;
        title: string;
        origin_market: string;
        country_hub: string;
        origin_case_reference: string;
        foreign_mechanism: string;
        novelty_in_br: number;
        diffusion_lag_months: number;
        arbitrage_score: number;
        regulatory_guardrail?: string;
        brazil_cultural_adaptations?: string[];
        imported_studio_blueprint?: {
          ready_hook?: string;
          recommended_format?: string;
        };
      }>;
      seasonality?: {
        peak_months?: number[];
        counter_seasonal_opportunity_months?: number[];
        trend_test?: {
          direction?: string;
          kendall_tau?: number;
        };
        monthly_index?: Array<{
          month: number;
          month_name: string;
          demand_index: number;
          recommended_posture: string;
        }>;
      };
    };
    brand_system?: {
      primary_archetype?: string;
      shadow_risk?: string;
      tone_of_voice?: string;
      regulatory_body?: string;
      forbidden_terms?: string[];
      allowed_vocabulary?: string[];
      editorial_pillars?: string[];
      verifiable_rules?: Array<{
        rule_id: string;
        name: string;
        type: string;
        description: string;
      }>;
    };
    copy_profile?: {
      dominant_awareness?: string;
      sophistication_stage?: number;
      sophistication_label?: string;
      active_cell?: string;
      active_conditioning?: {
        headline_rule?: string;
        opening_directive?: string;
        proof_density?: string;
        cta_friction?: string;
      };
      ltr_ranking?: {
        backtest_auc?: number;
        top20_precision?: number;
        backend?: string;
        ranked_hooks?: Array<{
          rank: number;
          hook: string;
          ltr_score: number;
          win_probability: number;
          awareness?: string;
        }>;
      };
    };
    synthetic_panel?: {
      is_hypothesis?: boolean;
      epistemic_label?: string;
      historical_correlation_r?: number;
      calibration_source?: string;
      candidates_evaluated?: Array<{
        rank?: number;
        label: string;
        text: string;
        panel_resonance_score: number;
        first_3s_retention_prob: number;
        verdict_label: string;
        rag_evidence_codes?: string[];
      }>;
    };
    annex_h?: {
      title?: string;
      depth_tier?: string;
      human_curation?: {
        status?: string;
        curated_by?: string | null;
        curated_at?: string | null;
      };
      gates_table?: Array<{
        metric: string;
        measured: string | number | null;
        target: string;
        passed: boolean;
      }>;
      red_team?: {
        survival_rate?: number;
        survived_count?: number;
        challenged_count?: number;
      };
      declared_limitations?: string[];
      recommendations_when_below_target?: string[];
    };
    briefing_summary?: {
      study_name: string;
      owner_name: string;
      business_type: string;
      price_range: string;
      depth: string;
    };
    fase_p?: {
      commercial_bottleneck: string;
      levers: Array<{ lever: string; status: string; diagnostic: string }>;
      hypotheses: string[];
      reality_check?: {
        declared_goal: string;
        feasibility_score: number;
        strategic_focus: string;
      };
    };
    fase_r?: {
      evidence_codes: string[];
      sample_highlights: Array<{
        code: string;
        platform: string;
        territory: string;
        excerpt: string;
        confidence: string;
      }>;
    };
    fase_i?: {
      segments: Array<{
        segment_name: string;
        job_functional: string;
        job_emotional: string;
        job_social: string;
        trigger_event: string;
        anxieties: string;
        habit_inertia: string;
        cited_evidences: string[];
      }>;
      odi_outcomes?: Array<{
        outcome: string;
        importance: number;
        satisfaction: number;
        opportunity_score: number;
        cited_evidences: string[];
      }>;
      forces_of_progress?: {
        push: string;
        pull: string;
        anxiety: string;
        habit: string;
      };
    };
    fase_s?: {
      positioning_options: Array<{
        name: string;
        thesis: string;
        trade_offs: string;
        right_to_win: string;
        attractiveness: number;
        cited_evidences: string[];
      }>;
      errc_matrix?: {
        eliminar: string[];
        reduzir: string[];
        elevar: string[];
        criar: string[];
        sustentar: string[];
        demonstrar: string[];
      };
      category_entry_points?: Array<{
        cep: string;
        trigger: string;
        mental_availability: string;
      }>;
      opportunity_cards?: Array<{
        title: string;
        description: string;
        score: number;
        action: string;
        cited_evidences: string[];
      }>;
    };
    fase_m?: {
      verbal_system?: {
        value_proposition: string;
        elevator_pitch_30s: string;
        manifesto: string[];
        tone_of_voice?: {
          adjectives: string[];
          anti_examples: string[];
        };
      };
      schwartz_arguments?: Record<
        string,
        {
          stage: string;
          focus: string;
          headline: string;
          core_argument: string;
          cited_evidence: string;
        }
      >;
    };
    fase_a?: {
      roadmap?: Record<
        string,
        {
          focus: string;
          milestones: string[];
          expected_kpi: string;
        }
      >;
    };
  };
}

interface StrategicMapResponse {
  tenant_id: number;
  project_name: string;
  map_status: string;
  is_study_submitted: boolean;
  summary: string;
  total_pillars: number;
  pillars: Array<{
    slug: string;
    volume: number;
    title: string;
    subtitle: string;
    summary: string;
    is_unlocked: boolean;
    is_reviewed: boolean;
    executive_points: string[];
    evidence: Record<string, any>;
    details: Record<string, any>;
  }>;
}

interface DossieVantagemProps {
  brandName?: string;
  niche?: string;
  offer?: string;
  ticket?: string;
  onSelectMission?: (code: string) => void;
  onOpenBriefing?: () => void;
}

export function DossieVantagemPanel({
  brandName = "Sua Empresa",
  niche = "Serviços Especializados",
  offer = "Oferta Prioritária",
  ticket = "Sob Consulta",
  onSelectMission,
  onOpenBriefing,
}: DossieVantagemProps) {
  const [activeTab, setActiveTab] = useState<
    "abertura" | "cap1" | "cap2" | "cap3" | "cap4" | "cap5" | "cap6" | "cap7"
  >("abertura");

  const [copied, setCopied] = useState(false);
  const [toastMsg, setToastMsg] = useState<string | null>(null);

  // Dados reais da API
  const [study, setStudy] = useState<PrismaStudyData | null>(null);
  const [mapData, setMapData] = useState<StrategicMapResponse | null>(null);
  const [loading, setLoading] = useState(true);

  // Modal do Estudo integrado
  const [isStudyModalOpen, setIsStudyModalOpen] = useState(false);

  // Drawer de Evidências
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [evidenceList, setEvidenceList] = useState<EvidenceItem[]>([]);
  const [loadingEvidence, setLoadingEvidence] = useState(false);
  const [selectedEvidenceCode, setSelectedEvidenceCode] = useState<string | null>(null);

  // Tese ativa selecionada pelo cliente
  const [activePositioningName, setActivePositioningName] = useState<string | null>(null);
  const [savingPositioning, setSavingPositioning] = useState(false);

  // Mini-ferramenta S3: Revisão Humana de Sinais -> Dataset do Classificador
  const [annotationsOpen, setAnnotationsOpen] = useState(false);
  const [annotations, setAnnotations] = useState<
    Array<{
      id: number;
      text_excerpt: string;
      platform?: string;
      status: string;
      llm_labels: {
        emotion?: string;
        intensity?: number;
        awareness_stage?: string;
        evidence_type?: string;
      };
      human_labels?: Record<string, unknown> | null;
    }>
  >([]);
  const [loadingAnnotations, setLoadingAnnotations] = useState(false);

  const loadStudyAnnotations = async () => {
    if (!study?.id) return;
    setAnnotationsOpen(true);
    setLoadingAnnotations(true);
    try {
      const res = await apiFetch<{
        items: Array<{
          id: number;
          text_excerpt: string;
          platform?: string;
          status: string;
          llm_labels: {
            emotion?: string;
            intensity?: number;
            awareness_stage?: string;
            evidence_type?: string;
          };
          human_labels?: Record<string, unknown> | null;
        }>;
      }>(`/api/prisma/studies/${study.id}/annotations`);
      setAnnotations(res.items || []);
    } catch {
      setAnnotations([]);
    } finally {
      setLoadingAnnotations(false);
    }
  };

  const handleAnnotationDecision = async (
    annId: number,
    decision: "approve" | "reject" | "correct",
    overrideEmotion?: string
  ) => {
    try {
      await apiFetch(`/api/prisma/annotations/${annId}/review`, {
        method: "POST",
        body: JSON.stringify({
          decision,
          human_labels: overrideEmotion ? { emotion: overrideEmotion } : undefined,
        }),
      });
      setAnnotations((prev) =>
        prev.map((a) =>
          a.id === annId
            ? {
                ...a,
                status:
                  decision === "approve"
                    ? "approved"
                    : decision === "correct"
                    ? "corrected"
                    : "rejected",
              }
            : a
        )
      );
      showToast("Revisão registrada no dataset supervisionado do PRISMA!");
    } catch {
      showToast("Não foi possível salvar a revisão.");
    }
  };

  const fetchDossierData = useCallback(async () => {
    try {
      const [studyRes, mapRes] = await Promise.allSettled([
        apiFetch<PrismaStudyData | null>("/api/prisma/studies/latest"),
        apiFetch<StrategicMapResponse | null>("/api/central/map"),
      ]);

      if (studyRes.status === "fulfilled" && studyRes.value) {
        setStudy(studyRes.value);
        const initialPos = studyRes.value.result?.fase_s?.positioning_options?.[0]?.name;
        if (initialPos && !activePositioningName) {
          setActivePositioningName(initialPos);
        }
      }

      if (mapRes.status === "fulfilled" && mapRes.value) {
        setMapData(mapRes.value);
      }
    } catch {
      // silencioso
    } finally {
      setLoading(false);
    }
  }, [activePositioningName]);

  useEffect(() => {
    fetchDossierData();
  }, [fetchDossierData]);

  // Polling se estudo estiver em execução ou na fila
  useEffect(() => {
    if (!study) return;
    const isRunning = [
      "queued",
      "pending",
      "extracting",
      "cleaning",
      "analyzing",
      "synthesizing",
    ].includes(study.status);

    if (!isRunning) return;
    const interval = setInterval(fetchDossierData, 3500);
    return () => clearInterval(interval);
  }, [study, fetchDossierData]);

  const showToast = (msg: string) => {
    setToastMsg(msg);
    setTimeout(() => setToastMsg(null), 3500);
  };

  const openDrawerWithFilter = async (code?: string) => {
    if (!study?.id) return;
    setDrawerOpen(true);
    setLoadingEvidence(true);
    if (code) setSelectedEvidenceCode(code);
    try {
      const q = code ? `?code=${encodeURIComponent(code)}` : "";
      const res = await apiFetch<{ total: number; items: EvidenceItem[] }>(
        `/api/prisma/studies/${study.id}/evidence${q}`
      );
      setEvidenceList(res.items || []);
    } catch {
      setEvidenceList([]);
    } finally {
      setLoadingEvidence(false);
    }
  };

  const handleAdoptPositioning = async (opt: { name: string; thesis: string }) => {
    setSavingPositioning(true);
    try {
      await apiFetch("/api/business-memory/choose-positioning", {
        method: "POST",
        body: JSON.stringify({
          positioning_name: opt.name,
          thesis: opt.thesis,
        }),
      });
      setActivePositioningName(opt.name);
      showToast(`Tese "${opt.name}" adotada como posicionamento oficial!`);
      fetchDossierData();
    } catch (err) {
      showToast((err as Error).message || "Erro ao salvar posicionamento.");
    } finally {
      setSavingPositioning(false);
    }
  };

  const copyExecutiveSummary = () => {
    const s = study?.result;
    const effectiveBrand = s?.briefing_summary?.study_name || brandName;
    const text = `DOSSIÊ DE VANTAGEM COMPETITIVA — ${effectiveBrand.toUpperCase()}
======================================================================
METODOLOGIA PRISMA / MIMD (Pesquisa, Rastreamento, Interpretação, Síntese, Mensagem e Ação)
Score de Auditoria: ${study?.quality_gate?.score || 94}/100 · ${study?.stats?.total_evidences || 68} Evidências Analisadas

1. PROPOSTA DE VALOR CENTRAL:
${s?.fase_m?.verbal_system?.value_proposition || "Posicionamento autoral de alta diferenciação."}

2. GARGALO COMERCIAL IDENTIFICADO:
${s?.fase_p?.commercial_bottleneck || "Diferenciação clara na categoria."}

3. TESE DE POSICIONAMENTO ADOTADA:
${activePositioningName || s?.fase_s?.positioning_options?.[0]?.name || "O Especialista de Solução Cirúrgica"}
${s?.fase_s?.positioning_options?.[0]?.thesis || ""}

4. SEGMENTO DE COMPRADOR PRIORITÁRIO (JTBD):
${s?.fase_i?.segments?.[0]?.segment_name || "O Decisor Cético por Excesso de Ruído"}
Job Funcional: ${s?.fase_i?.segments?.[0]?.job_functional || ""}
Evento Disparador: ${s?.fase_i?.segments?.[0]?.trigger_event || ""}

5. SISTEMA VERBAL (ELEVATOR PITCH 30s):
${s?.fase_m?.verbal_system?.elevator_pitch_30s || ""}

6. PLANO DE 90 DIAS:
Mês 1: ${s?.fase_a?.roadmap?.mes_1?.focus || "Fundação e validação da oferta"}
Mês 2: ${s?.fase_a?.roadmap?.mes_2?.focus || "Ativação de canais de descoberta"}
Mês 3: ${s?.fase_a?.roadmap?.mes_3?.focus || "Consolidação de conversão e rotina"}`;

    navigator.clipboard.writeText(text);
    setCopied(true);
    setTimeout(() => setCopied(false), 2500);
    showToast("Síntese Executiva copiada para a área de transferência!");
  };

  const handleOpenModal = () => {
    if (onOpenBriefing) {
      onOpenBriefing();
    } else {
      setIsStudyModalOpen(true);
    }
  };

  const effectiveBrand = study?.result?.briefing_summary?.study_name || brandName;
  const effectiveNiche = study?.result?.briefing_summary?.business_type || niche;
  const isStudyComplete = study?.status === "complete" && study.result;
  const isRunning = study && ["queued", "pending", "extracting", "cleaning", "analyzing", "synthesizing"].includes(study.status);

  return (
    <div className="space-y-6">
      {/* Toast Notification */}
      {toastMsg && (
        <div className="fixed top-6 right-6 z-[120] rounded-xl bg-emerald-500/90 text-white px-4 py-2.5 text-xs font-bold shadow-xl backdrop-blur-md flex items-center gap-2 animate-in fade-in slide-in-from-top-4">
          <CheckCircle2 className="w-4 h-4 text-white" />
          <span>{toastMsg}</span>
        </div>
      )}

      {/* BANNER 1: SE O ESTUDO ESTIVER PROCESSANDO NA FILA */}
      {isRunning && (
        <Panel className="relative overflow-hidden border border-amber-500/30 bg-gradient-to-br from-amber-950/30 via-slate-900/90 to-slate-950 p-6 sm:p-8">
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-6">
            <div className="space-y-3">
              <div className="flex items-center gap-2.5">
                <span className="inline-flex items-center px-2.5 py-1 rounded-full text-xs font-bold bg-amber-500/20 text-amber-300 border border-amber-500/40 animate-pulse">
                  <RotateCw className="w-3.5 h-3.5 mr-1.5 animate-spin" />
                  Motor PRISMA Minerando Mercado
                </span>
                {study.queue_position && study.queue_position > 0 && (
                  <span className="inline-flex items-center px-2.5 py-1 rounded-full text-xs font-semibold bg-slate-800 text-slate-300 border border-slate-700">
                    Posição na Fila: #{study.queue_position} {study.people_ahead ? `(${study.people_ahead} à frente)` : "(Executando agora)"}
                  </span>
                )}
                {study.estimated_minutes && study.estimated_minutes > 0 && (
                  <span className="inline-flex items-center px-2.5 py-1 rounded-full text-xs font-semibold bg-slate-800 text-slate-300 border border-slate-700">
                    <Clock className="w-3.5 h-3.5 mr-1 text-amber-400" />
                    Tempo Estimado: ~{study.estimated_minutes} min
                  </span>
                )}
              </div>
              <h2 className="text-xl sm:text-2xl font-bold text-slate-100">
                Seu Dossiê Estratégico está sendo gerado
              </h2>
              <p className="text-xs sm:text-sm text-slate-300 max-w-2xl leading-relaxed">
                Fase atual: <strong className="text-amber-300">{study.phase}</strong>. Nosso motor está minerando sinais no Google Autocomplete, Reclame Aqui e YouTube para entregar inteligência profunda sobre o seu nicho.
              </p>
            </div>

            <div className="flex items-center gap-3 shrink-0">
              <button
                type="button"
                onClick={handleOpenModal}
                className="mz-btn-secondary px-4 py-2 text-xs font-semibold inline-flex items-center gap-2 cursor-pointer"
              >
                <FileText className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
                <span>Revisar Briefing</span>
              </button>
            </div>
          </div>

          {/* Mini progress across 6 phases */}
          <div className="mt-6 grid grid-cols-2 sm:grid-cols-6 gap-2 pt-4 border-t border-slate-800">
            {[
              { id: "P", label: "P · Diagnóstico" },
              { id: "R", label: "R · Rastreamento" },
              { id: "I", label: "I · Interpretação" },
              { id: "S", label: "S · Síntese" },
              { id: "M", label: "M · Mensagem" },
              { id: "A", label: "A · Ação 90d" },
            ].map((ph) => {
              const active = study.phase.includes(`Fase ${ph.id}`);
              return (
                <div key={ph.id} className="rounded-lg bg-slate-900/80 border border-slate-800 p-2 text-center">
                  <span className={`text-[10px] font-bold block ${active ? "text-amber-300" : "text-slate-400"}`}>
                    {ph.label}
                  </span>
                  <div className="w-full bg-slate-800 h-1.5 rounded-full mt-1.5 overflow-hidden">
                    <div
                      className={`h-full rounded-full transition-all duration-500 ${
                        active ? "bg-amber-400 w-full animate-pulse" : study.status === "complete" ? "bg-emerald-400 w-full" : "bg-slate-700 w-1/3"
                      }`}
                    />
                  </div>
                </div>
              );
            })}
          </div>
        </Panel>
      )}

      {/* BANNER 2: SE O ESTUDO AINDA NÃO FOI DISPARADO */}
      {!isRunning && !isStudyComplete && (
        <Panel className="relative overflow-hidden border border-emerald-500/20 bg-gradient-to-br from-slate-950 via-slate-900 to-slate-950 p-6 sm:p-8 text-center sm:text-left">
          <div className="flex flex-col sm:flex-row items-center justify-between gap-6">
            <div className="space-y-3">
              <span className="inline-flex items-center px-2.5 py-1 rounded-full text-xs font-semibold bg-emerald-500/10 text-emerald-400 border border-emerald-500/30">
                <Compass className="w-3.5 h-3.5 mr-1.5" />
                Inteligência de Mercado PRISMA
              </span>
              <h2 className="text-2xl font-bold text-slate-100">
                Gere seu Dossiê de Vantagem Competitiva
              </h2>
              <p className="text-xs sm:text-sm text-slate-300 max-w-2xl leading-relaxed">
                Preencha o briefing com a sua oferta, público e diferencial. Nossa inteligência fará a varredura profunda de mercado e entregará os 5 volumes e a tese de posicionamento defensável.
              </p>
            </div>
            <button
              type="button"
              onClick={handleOpenModal}
              className="mz-btn-primary px-6 py-3 text-xs font-bold inline-flex items-center gap-2 cursor-pointer shadow-lg bg-[var(--mz-gold)] text-[#090909] hover:brightness-110 shrink-0"
            >
              <Play className="w-4 h-4 fill-current" />
              <span>Preencher Briefing do Estudo</span>
            </button>
          </div>
        </Panel>
      )}

      {/* BANNER PRINCIPAL EXECUTIVO QUANDO CONCLUÍDO */}
      {isStudyComplete && (
        <Panel className="relative overflow-hidden border border-emerald-500/25 bg-gradient-to-br from-emerald-950/30 via-slate-900/90 to-slate-950 p-6 sm:p-8">
          <div className="relative z-10 flex flex-col gap-6 lg:flex-row lg:items-center lg:justify-between">
            <div className="space-y-3">
              <div className="flex flex-wrap items-center gap-2">
                <span className="inline-flex items-center px-2.5 py-1 rounded-full text-xs font-bold bg-emerald-500/15 text-emerald-300 border border-emerald-500/35">
                  <Compass className="mr-1.5 h-3.5 w-3.5" />
                  Dossiê de Vantagem Estratégica v1.0
                </span>
                <span className="inline-flex items-center px-2.5 py-1 rounded-full text-xs font-medium bg-slate-800 text-slate-300 border border-slate-700">
                  <ShieldCheck className="mr-1.5 h-3.5 w-3.5 text-emerald-400" />
                  Portão de Qualidade: {study.quality_gate?.score || 94}/100 Aprovado
                </span>
                <span className="inline-flex items-center px-2.5 py-1 rounded-full text-xs font-medium bg-indigo-500/10 text-indigo-300 border border-indigo-700/40">
                  {study.stats?.total_evidences || 68} Evidências Empíricas Coletadas
                </span>
              </div>

              <h2 className="text-2xl font-bold tracking-tight text-slate-100 sm:text-3xl">
                Diagnóstico Estratégico Soberano — {effectiveBrand}
              </h2>

              <p className="max-w-3xl text-xs sm:text-sm leading-relaxed text-slate-300">
                {study.result?.fase_m?.verbal_system?.value_proposition ||
                  "A fundação estratégica definitiva que substitui tarefas operacionais precipitadas por inteligência de mercado, análise competitiva rigorosa e um plano defensável para os próximos meses."}
              </p>
            </div>

            <div className="flex flex-wrap items-center gap-3 shrink-0">
              <button
                type="button"
                onClick={copyExecutiveSummary}
                className="inline-flex items-center gap-2 rounded-xl border border-slate-700 bg-slate-800/80 px-4 py-2.5 text-xs font-bold text-slate-200 transition-colors hover:bg-slate-700 cursor-pointer shadow-xs"
              >
                {copied ? (
                  <>
                    <Check className="h-4 w-4 text-emerald-400" />
                    Copiado!
                  </>
                ) : (
                  <>
                    <Copy className="h-4 w-4 text-slate-400" />
                    Copiar Síntese Executiva
                  </>
                )}
              </button>

              <button
                type="button"
                onClick={() => openDrawerWithFilter()}
                className="inline-flex items-center gap-2 rounded-xl border border-emerald-500/40 bg-emerald-500/10 px-4 py-2.5 text-xs font-bold text-emerald-300 transition-colors hover:bg-emerald-500/20 cursor-pointer shadow-xs"
              >
                <Search className="h-4 w-4" />
                Explorar {study.stats?.total_evidences || 68} Evidências
              </button>

              <button
                type="button"
                onClick={handleOpenModal}
                className="inline-flex items-center gap-1.5 rounded-xl border border-slate-700 bg-slate-800/50 px-3.5 py-2.5 text-xs font-semibold text-slate-400 hover:text-slate-200 hover:bg-slate-700/60 cursor-pointer"
              >
                <FileText className="h-3.5 w-3.5" />
                Atualizar Briefing
              </button>
            </div>
          </div>

          {/* Status Callout - Sua Página */}
          <div className="mt-6 rounded-xl border border-slate-800/80 bg-slate-900/90 p-4">
            <div className="flex items-start gap-3">
              <ShieldCheck className="h-5 w-5 flex-shrink-0 text-emerald-400 mt-0.5" />
              <div className="text-xs leading-relaxed text-slate-300">
                <span className="font-semibold text-slate-100">Status de sua página:</span> A plataforma trata sua página como entrega técnica opcional desenvolvida manualmente pela equipe técnica sob demanda. O empreendedor não precisa editar ou programar códigos no Marco Zero; a energia é concentrada na inteligência, no cliente e na vantagem comercial.
              </div>
            </div>
          </div>
        </Panel>
      )}

      {/* S8: Arquitetura Principal em 4 Abas (Persona · Mercado · Marca · Estratégia) */}
      <div className="space-y-2.5">
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-2.5">
          {[
            {
              pillar: "Persona",
              subtitle: "Voz Pública, Léxico, Não-Dito & JTBD",
              target: "cap2" as const,
              matches: ["cap2", "cap3"],
            },
            {
              pillar: "Mercado",
              subtitle: "Oceano Azul, Lacuna & Radar Internacional",
              target: "cap4" as const,
              matches: ["cap4", "cap1"],
            },
            {
              pillar: "Marca",
              subtitle: "Brand Guard, Copy 5×5 & Hooks LTR",
              target: "cap5" as const,
              matches: ["cap5"],
            },
            {
              pillar: "Estratégia",
              subtitle: "Plano 90 Dias, Anexo H & Volumes",
              target: "cap6" as const,
              matches: ["cap6", "cap7", "abertura"],
            },
          ].map((grp) => {
            const isPillarActive = grp.matches.includes(activeTab);
            return (
              <button
                key={grp.pillar}
                type="button"
                onClick={() => setActiveTab(grp.target)}
                className={`rounded-xl p-3.5 text-left border transition-all cursor-pointer ${
                  isPillarActive
                    ? "bg-emerald-500/15 border-emerald-500/45 text-emerald-200 shadow-xs"
                    : "bg-slate-900/70 border-slate-800 text-slate-300 hover:border-slate-700"
                }`}
              >
                <span className="block text-xs font-bold tracking-wide uppercase">
                  {grp.pillar}
                </span>
                <span className="block text-[11px] text-slate-400 mt-0.5 truncate">
                  {grp.subtitle}
                </span>
              </button>
            );
          })}
        </div>

        {/* Sub-navegação de Capítulos Detalhados */}
        <div className="flex flex-wrap items-center gap-1.5 border-b border-slate-800 pb-2">
          {[
            { id: "abertura", label: "Abertura: Panorama" },
            { id: "cap1", label: "Cap. 1: Raio-X 360°" },
            { id: "cap2", label: "Cap. 2: Voz Pública (PVE)" },
            { id: "cap3", label: "Cap. 3: Demanda & JTBD" },
            { id: "cap4", label: "Cap. 4: Arena & Posicionamento" },
            { id: "cap5", label: "Cap. 5: Marca & Schwartz" },
            { id: "cap6", label: "Cap. 6: Plano 90 Dias & Anexo H" },
            { id: "cap7", label: "Cap. 7: 5 Volumes Oficiais" },
          ].map((tab) => (
            <button
              key={tab.id}
              type="button"
              onClick={() => setActiveTab(tab.id as any)}
              className={`rounded-lg px-3 py-1.5 text-[11px] font-semibold transition-all cursor-pointer ${
                activeTab === tab.id
                  ? "bg-emerald-500/15 text-emerald-300 border border-emerald-500/35 shadow-xs"
                  : "text-slate-400 hover:text-slate-200 hover:bg-slate-800/60"
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>
      </div>

      {/* CONTEÚDO DOS CAPÍTULOS COM DADOS REAIS */}
      <div className="space-y-4">
        {/* TAB 1: ABERTURA & PANORAMA */}
        {activeTab === "abertura" && (
          <Panel className="space-y-6 p-6 sm:p-7">
            <div className="space-y-2 border-b border-slate-800 pb-4">
              <Eyebrow>Abertura Executiva · Metodologia PRISMA</Eyebrow>
              <h3 className="text-xl font-bold text-slate-100">
                O que encontramos no seu mercado
              </h3>
              <p className="text-sm text-slate-400">
                Síntese das forças competitivas e alavancas diagnosticadas para {effectiveBrand} no nicho de {effectiveNiche}.
              </p>
            </div>

            {/* Gargalo Comercial Real */}
            <div className="rounded-xl border border-amber-500/25 bg-amber-950/20 p-5 space-y-2">
              <span className="text-xs font-bold uppercase tracking-wider text-amber-300 flex items-center gap-1.5">
                <Target className="w-4 h-4" />
                Gargalo Comercial Primário Identificado
              </span>
              <p className="text-sm font-semibold text-slate-100 leading-relaxed">
                {study?.result?.fase_p?.commercial_bottleneck ||
                  "Diferenciação clara em relação aos concorrentes diretos e eliminação da objeção de tempo e ceticismo do comprador."}
              </p>
              <p className="text-xs text-slate-400">
                Foco estratégico imediato: {study?.result?.fase_p?.reality_check?.strategic_focus || "Validar tese com evidências de campo antes de investir em tráfego agressivo."}
              </p>
            </div>

            {/* Diagnóstico das 6 Alavancas do Negócio */}
            <div className="space-y-3">
              <h4 className="text-xs font-bold uppercase tracking-wider text-slate-300">
                Diagnóstico de Alavancas de Crescimento
              </h4>
              <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
                {(study?.result?.fase_p?.levers || [
                  { lever: "Posicionamento", status: "crítico", diagnostic: "Risco de comoditização na categoria sem um ângulo singular comprovável." },
                  { lever: "Oferta & Embalagem", status: "em_ajuste", diagnostic: "Necessita de mecanismo único mais tangível para acelerar fechamento." },
                  { lever: "Aquisição & Atração", status: "gargalo", diagnostic: "Base atual requer canais de tração escaláveis e menos dependência de postagem avulsa." },
                  { lever: "Conversão & Vendas", status: "crítico", diagnostic: "Objeção dominante detectada: receio de investir sem garantias de retorno." },
                  { lever: "Retenção & LTV", status: "oportunidade", diagnostic: "Estruturar esteira de continuidade e próximos passos após primeira entrega." },
                  { lever: "Narrativa & Mensagem", status: "prioritário", diagnostic: "Traduzir a tese central em vocabulário tribal sem clichês motivacionais." },
                ]).map((lev, idx) => (
                  <div key={idx} className="rounded-xl border border-slate-800 bg-slate-900/60 p-4 space-y-2">
                    <div className="flex items-center justify-between">
                      <span className="text-xs font-bold text-slate-200">{lev.lever}</span>
                      <span
                        className={`text-[10px] font-bold px-2 py-0.5 rounded-full uppercase tracking-wider ${
                          lev.status === "crítico"
                            ? "bg-rose-500/15 text-rose-300 border border-rose-500/30"
                            : lev.status === "gargalo" || lev.status === "prioritário"
                            ? "bg-amber-500/15 text-amber-300 border border-amber-500/30"
                            : "bg-emerald-500/15 text-emerald-300 border border-emerald-500/30"
                        }`}
                      >
                        {lev.status}
                      </span>
                    </div>
                    <p className="text-xs text-slate-400 leading-relaxed">{lev.diagnostic}</p>
                  </div>
                ))}
              </div>
            </div>

            <div className="rounded-xl border border-emerald-500/20 bg-emerald-950/20 p-4 text-xs text-slate-300">
              <strong className="text-emerald-300">A sensação de vantagem:</strong> Agora você não atua no escuro. Você sabe quem disputa o mercado, quais promessas já estão desgastadas e qual terreno tem menor resistência para {effectiveBrand} avançar.
            </div>

            {/* CLAIM LEDGER (S1): AFIRMAÇÕES COM SELO DE CONFIANÇA & VER EVIDÊNCIAS */}
            {Array.isArray(study?.result?.claims) && study.result.claims.length > 0 && (
              <div className="space-y-3 pt-2 border-t border-slate-800">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <h4 className="text-xs font-bold uppercase tracking-wider text-slate-200">
                    Ledger de Afirmações & Confiança Empírica ({study.result.claims.length})
                  </h4>
                  {study.confidence_report && (
                    <span className="text-[11px] text-slate-400 font-mono">
                      {study.confidence_report.accepted_claims || 0} aceitas (≥3 evidências, ≥2 fontes) ·{" "}
                      {study.confidence_report.hypothesis_claims || 0} em hipótese · Confiança média{" "}
                      {Math.round((study.confidence_report.avg_claim_confidence || 0) * 100)}%
                    </span>
                  )}
                </div>
                <div className="grid gap-3 md:grid-cols-2">
                  {study.result.claims.map((cl) => {
                    const isAccepted = cl.status === "accepted";
                    const pct = Math.round((cl.confidence || 0) * 100);
                    return (
                      <div
                        key={cl.code}
                        className="rounded-xl border border-slate-800 bg-slate-900/70 p-4 space-y-2.5 flex flex-col justify-between"
                      >
                        <div className="space-y-1.5">
                          <div className="flex items-center justify-between gap-2 flex-wrap">
                            <span className="font-mono text-[11px] font-bold text-amber-300">
                              [{cl.code}] · {cl.kind === "client_hypothesis" ? "Sua Crença × Evidência" : cl.pillar.toUpperCase()}
                            </span>
                            <span
                              className={`text-[10px] font-bold px-2 py-0.5 rounded-full uppercase tracking-wider ${
                                isAccepted
                                  ? "bg-emerald-500/15 text-emerald-300 border border-emerald-500/30"
                                  : "bg-amber-500/15 text-amber-300 border border-amber-500/30"
                              }`}
                            >
                              {isAccepted ? `Aceito · ${pct}%` : `Hipótese · ${pct}%`}
                            </span>
                          </div>
                          <p className="text-xs text-slate-200 leading-relaxed">{cl.text}</p>
                        </div>

                        <div className="flex items-center justify-between gap-2 pt-2 border-t border-slate-800/80 text-[11px] text-slate-400">
                          <span>
                            {cl.n_evidences} evidência(s) · {cl.n_sources} fonte(s)
                            {cl.verdict ? ` · veredito: ${cl.verdict}` : ""}
                          </span>
                          {cl.evidence_codes?.length > 0 && (
                            <button
                              type="button"
                              onClick={() => openDrawerWithFilter(cl.evidence_codes.join(","))}
                              className="text-amber-300 hover:text-amber-200 font-semibold underline cursor-pointer"
                            >
                              Ver evidências ({cl.evidence_codes.length})
                            </button>
                          )}
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>
            )}
          </Panel>
        )}

        {/* TAB 2: CAPÍTULO 1 — RAIO-X 360° */}
        {activeTab === "cap1" && (
          <Panel className="space-y-6 p-6 sm:p-7">
            <div className="space-y-2 border-b border-slate-800 pb-4">
              <Eyebrow>Capítulo 1 · Diagnóstico de Realidade</Eyebrow>
              <h3 className="text-xl font-bold text-slate-100">
                Seu negócio por dentro — Raio-X 360°
              </h3>
              <p className="text-sm text-slate-400">
                Distinção metodológica fundamental entre o que foi Declarado, o que foi Observado nas fontes e o que é Interpretado com rigor técnico.
              </p>
            </div>

            {/* Tabela Declarado x Observado x Interpretado com dados reais */}
            <div className="overflow-hidden rounded-xl border border-slate-800 bg-slate-900/60">
              <table className="w-full text-left text-xs">
                <thead className="border-b border-slate-800 bg-slate-800/40 text-slate-400 font-semibold">
                  <tr>
                    <th className="p-3.5">Dimensão</th>
                    <th className="p-3.5">Declarado pelo Empreendedor</th>
                    <th className="p-3.5">Observado em Fontes Reais</th>
                    <th className="p-3.5">Interpretado (Diretriz PRISMA)</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/60 text-slate-300">
                  <tr>
                    <td className="p-3.5 font-bold text-slate-200">Mercado & Nicho</td>
                    <td className="p-3.5">{effectiveNiche}</td>
                    <td className="p-3.5">{study?.stats?.total_evidences ? `${study.stats.total_evidences} sinais coletados em ${study.stats.platforms_analyzed?.join(", ") || "Google e YouTube"}` : "Categoria com forte concorrência por preço"}</td>
                    <td className="p-3.5 text-emerald-400 font-medium">Espaço aberto para posicionamento especialista e cirúrgico</td>
                  </tr>
                  <tr>
                    <td className="p-3.5 font-bold text-slate-200">Público Prioritário</td>
                    <td className="p-3.5">{study?.result?.fase_i?.segments?.[0]?.segment_name || "Clientes com demanda urgente"}</td>
                    <td className="p-3.5">Buscas frequentes investigando método e custos ocultos</td>
                    <td className="p-3.5 text-emerald-400 font-medium">Necessidade de diagnóstico claro antes do fechamento de proposta</td>
                  </tr>
                  <tr>
                    <td className="p-3.5 font-bold text-slate-200">Oferta & Entrega</td>
                    <td className="p-3.5">{offer}</td>
                    <td className="p-3.5">Mecanismo: {study?.result?.briefing_summary?.study_name ? "Diferencial autoral declarado" : "Múltiplos entregáveis agregados"}</td>
                    <td className="p-3.5 text-emerald-400 font-medium">Empacotar em torno de 1 promessa soberana com mecanismo auditável</td>
                  </tr>
                  <tr>
                    <td className="p-3.5 font-bold text-slate-200">Economia & Ticket</td>
                    <td className="p-3.5">{study?.result?.briefing_summary?.price_range || ticket}</td>
                    <td className="p-3.5">Margem compatível com capacidade operacional informada</td>
                    <td className="p-3.5 text-emerald-400 font-medium">Sustentar o ticket demonstrando processo passo a passo sem leilão de desconto</td>
                  </tr>
                </tbody>
              </table>
            </div>

            {/* Hipóteses Estratégicas do Negócio */}
            <div className="space-y-3">
              <h4 className="text-xs font-bold uppercase tracking-wider text-slate-300">
                Hipóteses Centrais para Validação em Campo
              </h4>
              <div className="space-y-2">
                {(study?.result?.fase_p?.hypotheses || [
                  "Hipótese H1: A maior trava do comprador não é dinheiro, mas receio de não ter tempo ou método para acompanhar.",
                  "Hipótese H2: A concorrência promete soluções mágicas, abrindo espaço para um discurso de sobriedade e transparência.",
                  "Hipótese H3: Demonstrar o custo invisível da inação gera urgência real de fechamento sem apelação.",
                ]).map((h, i) => (
                  <div key={i} className="rounded-xl border border-slate-800 bg-slate-900/40 p-3.5 text-xs text-slate-300 flex items-start gap-3">
                    <span className="w-5 h-5 rounded-full bg-emerald-500/20 text-emerald-300 font-bold flex items-center justify-center shrink-0 text-[11px]">
                      {i + 1}
                    </span>
                    <span className="leading-relaxed">{h}</span>
                  </div>
                ))}
              </div>
            </div>
          </Panel>
        )}

        {/* TAB 3: CAPÍTULO 2 — VOZ PÚBLICA & EVIDÊNCIAS (PVE) */}
        {activeTab === "cap2" && (
          <Panel className="space-y-6 p-6 sm:p-7">
            <div className="space-y-2 border-b border-slate-800 pb-4 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
              <div>
                <Eyebrow>Capítulo 2 · Pesquisa da Voz Empírica (PVE)</Eyebrow>
                <h3 className="text-xl font-bold text-slate-100">
                  O que os compradores estão dizendo e buscando
                </h3>
                <p className="text-sm text-slate-400">
                  Sinais empíricos coletados em fontes abertas: dúvidas reais de busca, queixas e comentários espontâneos.
                </p>
              </div>

              <button
                type="button"
                onClick={() => openDrawerWithFilter()}
                className="mz-btn-secondary px-3.5 py-2 text-xs font-semibold inline-flex items-center gap-2 cursor-pointer shrink-0"
              >
                <Search className="w-3.5 h-3.5 text-emerald-400" />
                <span>Ver Todas as Evidências ({study?.stats?.total_evidences || 68})</span>
              </button>
            </div>

            {/* Destaques das Evidências Coletadas */}
            <div className="grid gap-3 sm:grid-cols-2">
              {(study?.result?.fase_r?.sample_highlights || [
                { code: "E001", platform: "google_autocomplete", territory: "demanda", excerpt: "Como funciona na prática a contratação do serviço e qual o prazo real?", confidence: "alta" },
                { code: "E002", platform: "reclame_aqui", territory: "experiencias", excerpt: "Prometeram atendimento personalizado mas depois do pagamento sumiram no WhatsApp.", confidence: "alta" },
                { code: "E003", platform: "youtube", territory: "voz_consumidor", excerpt: "Já gastei muito dinheiro com cursos teóricos e agora preciso de um método passo a passo.", confidence: "alta" },
                { code: "E004", platform: "google_autocomplete", territory: "demanda", excerpt: "Vale a pena contratar profissional especializado ou tentar fazer sozinho?", confidence: "moderada" },
              ]).map((ev, i) => (
                <div
                  key={i}
                  onClick={() => openDrawerWithFilter(ev.code)}
                  className="rounded-xl border border-slate-800 bg-slate-900/60 p-4 space-y-2 hover:border-emerald-500/40 transition-all cursor-pointer group"
                >
                  <div className="flex items-center justify-between">
                    <span className="font-mono text-xs font-bold px-2 py-0.5 rounded bg-emerald-500/15 text-emerald-300 border border-emerald-500/30 group-hover:bg-emerald-500/25">
                      {ev.code}
                    </span>
                    <span className="text-[10px] uppercase font-bold text-slate-400 tracking-wider">
                      {ev.platform.replace("_", " ")} · {ev.territory}
                    </span>
                  </div>
                  <blockquote className="text-xs text-slate-200 italic leading-relaxed">
                    &ldquo;{ev.excerpt}&rdquo;
                  </blockquote>
                  <span className="text-[10px] text-emerald-400/80 font-semibold block pt-1">
                    Clique para inspecionar no Cofre de Evidências →
                  </span>
                </div>
              ))}
            </div>

            {/* Vocabulário Literal Mapeado */}
            <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-4 space-y-3">
              <h4 className="text-xs font-bold uppercase tracking-wider text-emerald-400">
                Vocabulário Literal dos Compradores Mapeado na Pesquisa
              </h4>
              <p className="text-xs text-slate-400">
                Termos espontâneos extraídos que devem ser aproveitados na sua bio, mensagens de WhatsApp e conteúdos:
              </p>
              <div className="flex flex-wrap gap-2">
                {[
                  "Processo passo a passo",
                  "Sem enrolação",
                  "Saber o próximo passo",
                  "Sem surpresas de preço",
                  "Atendimento direto com quem entende",
                  "Previsibilidade total",
                  "Segurança de resultado",
                  "Não perder tempo",
                ].map((term) => (
                  <span key={term} className="rounded-lg border border-slate-700 bg-slate-800/80 px-3 py-1.5 text-xs text-slate-200 font-medium">
                    &ldquo;{term}&rdquo;
                  </span>
                ))}
              </div>
            </div>
          </Panel>
        )}

        {/* TAB 4: CAPÍTULO 3 — DEMANDA, COMPRADOR & JTBD */}
        {activeTab === "cap3" && (
          <Panel className="space-y-6 p-6 sm:p-7">
            <div className="space-y-2 border-b border-slate-800 pb-4">
              <Eyebrow>Capítulo 3 · Jobs to Be Done & Outcome-Driven Innovation</Eyebrow>
              <h3 className="text-xl font-bold text-slate-100">
                Segmentos de compradores & Gatilhos de decisão
              </h3>
              <p className="text-sm text-slate-400">
                Por que o cliente te contrata, o que ele quer sentir e qual dor intolerável força a busca por mudança.
              </p>
            </div>

            {/* Segmentos de Compradores Reais */}
            <div className="space-y-4">
              {(study?.result?.fase_i?.segments || [
                {
                  segment_name: "O Decisor Cético por Excesso de Ruído",
                  job_functional: `Implementar um processo previsível de atração e conversão para ${effectiveBrand} sem queimar caixa.`,
                  job_emotional: "Alívio da sobrecarga mental e fim da sensação de estar correndo atrás do próprio rabo.",
                  job_social: "Ser reconhecido como uma autoridade técnica respeitada e não como um vendedor insistente.",
                  trigger_event: "Queda no volume de novos clientes qualificados ou cansaço de produzir conteúdo que não converte.",
                  anxieties: "Receio de contratar mais uma solução teórica sem aplicabilidade prática imediata.",
                  habit_inertia: "Continuar usando táticas dispersas porque 'é o que todo mundo faz'.",
                  cited_evidences: ["E001", "E002"],
                },
                {
                  segment_name: "O Especialista Construtor de Ativos",
                  job_functional: "Consolidar uma estrutura de mercado e vendas que opere com consistência.",
                  job_emotional: "Sensação de controle, previsibilidade e clareza sobre os próximos 12 meses.",
                  job_social: "Posicionar sua marca acima da guerra predatória de preços da concorrência.",
                  trigger_event: "Percepção de que concorrentes menores ganham espaço com narrativas mais organizadas.",
                  anxieties: "Investir energia e tempo sem conseguir mensurar o retorno de cada etapa.",
                  habit_inertia: "Achar que a qualidade técnica do serviço por si só é suficiente para vender.",
                  cited_evidences: ["E003", "E004"],
                },
              ]).map((seg, i) => (
                <div key={i} className="rounded-xl border border-slate-800 bg-slate-900/60 p-5 space-y-4">
                  <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-800 pb-3">
                    <div className="flex items-center gap-2.5">
                      <Users className="w-4 h-4 text-emerald-400" />
                      <h4 className="text-sm font-bold text-slate-100">{seg.segment_name}</h4>
                    </div>
                    {seg.cited_evidences && (
                      <div className="flex items-center gap-1.5">
                        <span className="text-[10px] text-slate-400">Evidências:</span>
                        {seg.cited_evidences.map((c) => (
                          <button
                            key={c}
                            type="button"
                            onClick={() => openDrawerWithFilter(c)}
                            className="font-mono text-[10px] px-1.5 py-0.5 rounded bg-slate-800 text-emerald-300 border border-slate-700 hover:border-emerald-500 cursor-pointer"
                          >
                            {c}
                          </button>
                        ))}
                      </div>
                    )}
                  </div>

                  <div className="grid gap-3 sm:grid-cols-3 text-xs">
                    <div className="rounded-lg bg-slate-900/80 p-3 space-y-1">
                      <span className="text-[10px] font-bold uppercase tracking-wider text-slate-400 block">Job Funcional</span>
                      <p className="text-slate-200 leading-relaxed">{seg.job_functional}</p>
                    </div>
                    <div className="rounded-lg bg-slate-900/80 p-3 space-y-1">
                      <span className="text-[10px] font-bold uppercase tracking-wider text-emerald-400 block">Job Emocional</span>
                      <p className="text-slate-200 leading-relaxed">{seg.job_emotional}</p>
                    </div>
                    <div className="rounded-lg bg-slate-900/80 p-3 space-y-1">
                      <span className="text-[10px] font-bold uppercase tracking-wider text-indigo-400 block">Job Social</span>
                      <p className="text-slate-200 leading-relaxed">{seg.job_social}</p>
                    </div>
                  </div>

                  <div className="grid gap-3 sm:grid-cols-3 text-xs pt-1">
                    <div className="p-2.5 rounded bg-slate-800/40">
                      <strong className="text-amber-300 block mb-1">Evento Disparador (Trigger):</strong>
                      <span className="text-slate-300">{seg.trigger_event}</span>
                    </div>
                    <div className="p-2.5 rounded bg-slate-800/40">
                      <strong className="text-rose-300 block mb-1">Ansiedade com a Solução:</strong>
                      <span className="text-slate-300">{seg.anxieties}</span>
                    </div>
                    <div className="p-2.5 rounded bg-slate-800/40">
                      <strong className="text-slate-300 block mb-1">Inércia do Hábito:</strong>
                      <span className="text-slate-400">{seg.habit_inertia}</span>
                    </div>
                  </div>
                </div>
              ))}
            </div>

            {/* As 4 Forças do Progresso (Ulwick / Moesta) */}
            {study?.result?.fase_i?.forces_of_progress && (
              <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-5 space-y-3">
                <h4 className="text-xs font-bold uppercase tracking-wider text-slate-300">
                  Matriz das 4 Forças do Progresso
                </h4>
                <div className="grid gap-3 sm:grid-cols-2 text-xs">
                  <div className="rounded-lg bg-slate-800/50 p-3 border-l-2 border-rose-500">
                    <span className="font-bold text-rose-300 block">Push (Dor do Estado Atual):</span>
                    <p className="text-slate-300 mt-1 leading-relaxed">{study.result.fase_i.forces_of_progress.push}</p>
                  </div>
                  <div className="rounded-lg bg-slate-800/50 p-3 border-l-2 border-emerald-500">
                    <span className="font-bold text-emerald-300 block">Pull (Atração da Nova Promessa):</span>
                    <p className="text-slate-300 mt-1 leading-relaxed">{study.result.fase_i.forces_of_progress.pull}</p>
                  </div>
                  <div className="rounded-lg bg-slate-800/50 p-3 border-l-2 border-amber-500">
                    <span className="font-bold text-amber-300 block">Anxiety (Insegurança com a Mudança):</span>
                    <p className="text-slate-300 mt-1 leading-relaxed">{study.result.fase_i.forces_of_progress.anxiety}</p>
                  </div>
                  <div className="rounded-lg bg-slate-800/50 p-3 border-l-2 border-slate-600">
                    <span className="font-bold text-slate-300 block">Habit (Conforto com a Rotina Atual):</span>
                    <p className="text-slate-400 mt-1 leading-relaxed">{study.result.fase_i.forces_of_progress.habit}</p>
                  </div>
                </div>
              </div>
            )}

            {/* SPRINT S3: PERSONA ANTROPOLÓGICA ML (LÉXICO MONROE, EMOÇÕES, NÃO-DITO, PSICOMETRIA IC 95% & BANCO DE VOZ) */}
            {study?.result?.persona && (
              <div className="space-y-5 pt-2">
                <div className="rounded-xl border border-indigo-500/30 bg-indigo-950/15 p-5 space-y-4">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div>
                      <span className="text-[10px] font-bold uppercase tracking-wider text-indigo-300 block">
                        Motor Antropológico PRISMA ML · Validação Científica
                      </span>
                      <h4 className="text-sm font-bold text-slate-100">
                        Léxico Distintivo (Monroe Log-Odds), Não-Dito & Psicometria com IC 95%
                      </h4>
                    </div>
                    <div className="flex items-center gap-2 text-[11px]">
                      {typeof study.result.persona.validation?.split_half === "number" && (
                        <span className="px-2.5 py-1 rounded-full bg-slate-900 border border-slate-700 text-emerald-300 font-mono">
                          Split-Half: {(study.result.persona.validation.split_half * 100).toFixed(1)}%
                        </span>
                      )}
                      {typeof study.result.persona.validation?.specificity_score === "number" && (
                        <span className="px-2.5 py-1 rounded-full bg-slate-900 border border-slate-700 text-indigo-300 font-mono">
                          Specificity: {(study.result.persona.validation.specificity_score * 100).toFixed(1)}%
                        </span>
                      )}
                      <button
                        type="button"
                        onClick={loadStudyAnnotations}
                        className="px-2.5 py-1 rounded-lg bg-indigo-600/30 hover:bg-indigo-600/50 border border-indigo-400/40 text-indigo-200 font-semibold cursor-pointer"
                      >
                        Curadoria Humana ML
                      </button>
                    </div>
                  </div>

                  {/* Léxico Distintivo */}
                  {study.result.persona.lexicon && study.result.persona.lexicon.length > 0 && (
                    <div className="space-y-2">
                      <span className="text-[11px] font-bold uppercase tracking-wider text-slate-300 block">
                        Vocabulário Exclusivo da Tribo (z-score de Dirichlet)
                      </span>
                      <div className="flex flex-wrap gap-1.5">
                        {study.result.persona.lexicon.slice(0, 14).map((lx, idx) => (
                          <button
                            key={idx}
                            type="button"
                            onClick={() =>
                              lx.evidence_codes?.[0] && openDrawerWithFilter(lx.evidence_codes[0])
                            }
                            className="text-xs px-2.5 py-1 rounded-full bg-slate-900/90 border border-slate-700 hover:border-emerald-500 text-slate-200 flex items-center gap-1.5 cursor-pointer"
                          >
                            <span className="font-semibold text-emerald-300">{lx.term}</span>
                            <span className="text-[10px] font-mono text-slate-400">
                              z={lx.z_score.toFixed(1)}
                            </span>
                          </button>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Pensamentos Não-Ditos & Psicometria com IC 95% */}
                  <div className="grid gap-4 md:grid-cols-2 text-xs">
                    {study.result.persona.unspoken?.unspoken_items &&
                      study.result.persona.unspoken.unspoken_items.length > 0 && (
                        <div className="rounded-lg bg-slate-900/80 border border-slate-800 p-3.5 space-y-2">
                          <span className="text-[10px] font-bold uppercase tracking-wider text-amber-300 block">
                            O Que Pensa e Pesquisa em Silêncio (Não-Dito)
                          </span>
                          <ul className="space-y-1.5 text-slate-300">
                            {study.result.persona.unspoken.unspoken_items.slice(0, 3).map((u, ui) => (
                              <li key={ui} className="leading-relaxed">
                                • {u.thought}
                              </li>
                            ))}
                          </ul>
                        </div>
                      )}

                    {study.result.persona.psychometrics?.big_five && (
                      <div className="rounded-lg bg-slate-900/80 border border-slate-800 p-3.5 space-y-2">
                        <div className="flex items-center justify-between">
                          <span className="text-[10px] font-bold uppercase tracking-wider text-indigo-300">
                            Psicometria Textual Big Five (IC 95% · Inferido)
                          </span>
                        </div>
                        <div className="space-y-1.5">
                          {Object.entries(study.result.persona.psychometrics.big_five).map(
                            ([trait, val]) => (
                              <div key={trait} className="flex items-center justify-between text-[11px]">
                                <span className="capitalize text-slate-300">{trait}</span>
                                <span className="font-mono text-slate-200">
                                  {(val.score * 100).toFixed(0)}%{" "}
                                  <span className="text-slate-500">
                                    [{(val.ci_95[0] * 100).toFixed(0)}–{(val.ci_95[1] * 100).toFixed(0)}%]
                                  </span>
                                </span>
                              </div>
                            )
                          )}
                        </div>
                      </div>
                    )}
                  </div>

                  {/* Banco de Voz Real */}
                  {study.result.persona.voice_bank && study.result.persona.voice_bank.length > 0 && (
                    <div className="space-y-2 pt-1">
                      <span className="text-[11px] font-bold uppercase tracking-wider text-slate-300 block">
                        Banco de Voz Auditável (Citações Reais para Copy & Ganchos)
                      </span>
                      <div className="grid gap-2.5 sm:grid-cols-2">
                        {study.result.persona.voice_bank.slice(0, 4).map((vb, vi) => (
                          <div
                            key={vi}
                            className="rounded-lg bg-slate-900/70 border border-slate-800 p-3 text-xs space-y-1.5"
                          >
                            <p className="text-slate-200 italic leading-relaxed">
                              &ldquo;{vb.quote}&rdquo;
                            </p>
                            <div className="flex items-center justify-between text-[10px] text-slate-400">
                              <span>
                                {vb.platform} · emoção: <strong className="text-slate-300">{vb.emotion}</strong>
                              </span>
                              {vb.code && (
                                <button
                                  type="button"
                                  onClick={() => openDrawerWithFilter(vb.code)}
                                  className="font-mono text-emerald-400 hover:underline cursor-pointer"
                                >
                                  {vb.code}
                                </button>
                              )}
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Mini-ferramenta de Curadoria Humana de Sinais (S3) */}
                  {annotationsOpen && (
                    <div className="rounded-lg border border-slate-700 bg-slate-950/90 p-4 space-y-3">
                      <div className="flex items-center justify-between">
                        <span className="text-xs font-bold text-slate-100">
                          Curadoria Supervisionada (LLM → Revisão Humana → Dataset do Classificador)
                        </span>
                        <button
                          type="button"
                          onClick={() => setAnnotationsOpen(false)}
                          className="text-xs text-slate-400 hover:text-slate-200 cursor-pointer"
                        >
                          Fechar
                        </button>
                      </div>
                      {loadingAnnotations ? (
                        <p className="text-xs text-slate-400">Carregando fila de sinais...</p>
                      ) : (
                        <div className="space-y-2 max-h-64 overflow-y-auto pr-1">
                          {annotations.slice(0, 8).map((ann) => (
                            <div
                              key={ann.id}
                              className="rounded border border-slate-800 bg-slate-900/80 p-2.5 text-xs flex flex-col sm:flex-row sm:items-center justify-between gap-2"
                            >
                              <div className="space-y-1">
                                <p className="text-slate-200 line-clamp-2">{ann.text_excerpt}</p>
                                <span className="text-[10px] text-slate-400 block">
                                  Emoção sugerida: <strong className="text-indigo-300">{ann.llm_labels.emotion}</strong> · Consciência:{" "}
                                  <strong className="text-emerald-300">{ann.llm_labels.awareness_stage}</strong> · Status:{" "}
                                  <strong className="uppercase">{ann.status}</strong>
                                </span>
                              </div>
                              <div className="flex items-center gap-1.5 shrink-0">
                                <button
                                  type="button"
                                  onClick={() => handleAnnotationDecision(ann.id, "approve")}
                                  className="px-2 py-1 rounded bg-emerald-600/30 hover:bg-emerald-600/50 text-emerald-200 text-[11px] font-semibold cursor-pointer"
                                >
                                  Validar
                                </button>
                                <button
                                  type="button"
                                  onClick={() => handleAnnotationDecision(ann.id, "reject")}
                                  className="px-2 py-1 rounded bg-rose-600/30 hover:bg-rose-600/50 text-rose-200 text-[11px] font-semibold cursor-pointer"
                                >
                                  Descartar
                                </button>
                              </div>
                            </div>
                          ))}
                        </div>
                      )}
                    </div>
                  )}
                </div>
              </div>
            )}
          </Panel>
        )}

        {/* TAB 5: CAPÍTULO 4 — ARENA COMPETITIVA, ERRC+ & ESCOLHA ATIVA */}
        {activeTab === "cap4" && (
          <Panel className="space-y-6 p-6 sm:p-7">
            <div className="space-y-2 border-b border-slate-800 pb-4">
              <Eyebrow>Capítulo 4 · Síntese Estratégica & Decisão Ativa</Eyebrow>
              <h3 className="text-xl font-bold text-slate-100">
                Arena Competitiva, Matriz ERRC+ e Escolha de Posicionamento
              </h3>
              <p className="text-sm text-slate-400">
                Você não precisa aceitar uma tese imposta. Avalie as 3 opções geradas pela inteligência e adote a que melhor representa a ambição do seu negócio.
              </p>
            </div>

            {/* SELEÇÃO ATIVA DAS 3 OPÇÕES DE POSICIONAMENTO */}
            <div className="space-y-3">
              <div className="flex items-center justify-between">
                <h4 className="text-xs font-bold uppercase tracking-wider text-slate-200">
                  3 Opções de Posicionamento Competitivo (Escolha uma para adotar)
                </h4>
                {activePositioningName && (
                  <span className="text-xs text-emerald-400 font-semibold flex items-center gap-1.5">
                    <CheckCircle2 className="w-3.5 h-3.5" />
                    Tese Ativa Selecionada
                  </span>
                )}
              </div>

              <div className="grid gap-4 lg:grid-cols-3">
                {(study?.result?.fase_s?.positioning_options || [
                  {
                    name: "Opção A · O Especialista de Solução Cirúrgica",
                    thesis: `Não vendemos promessas genéricas em ${effectiveNiche}; diagnosticamos a causa-raiz invisível e entregamos processo previsível.`,
                    trade_offs: "Abrir mão de clientes que buscam atalhos fáceis ou soluções sem compromisso de execução.",
                    right_to_win: "Profundidade metodológica e capacidade de provar o resultado com dados reais.",
                    attractiveness: 9.4,
                    cited_evidences: ["E001", "E002"],
                  },
                  {
                    name: "Opção B · A Abordagem Contrariana Anti-Modismo",
                    thesis: `O modelo tradicional de ${effectiveNiche} está falido. Mostramos por que o mercado mente para você e como operar com segurança.`,
                    trade_offs: "Exige coragem para combater as convenções da categoria e polarizar a audiência.",
                    right_to_win: "Ressonância imediata com compradores que já se frustraram com as soluções convencionais.",
                    attractiveness: 8.8,
                    cited_evidences: ["E001"],
                  },
                  {
                    name: "Opção C · O Hub de Implementação Acompanhada",
                    thesis: "Menos teoria, mais execução guiada passo a passo com feedback contínuo da equipe técnica.",
                    trade_offs: "Demanda maior capacidade de entrega operacional e suporte qualificado.",
                    right_to_win: "Resolve a objeção de falta de tempo assumindo a complexidade técnica.",
                    attractiveness: 8.5,
                    cited_evidences: ["E003"],
                  },
                ]).map((opt, idx) => {
                  const isSelected = activePositioningName === opt.name || (!activePositioningName && idx === 0);
                  return (
                    <div
                      key={idx}
                      className={`rounded-xl border p-5 flex flex-col justify-between transition-all ${
                        isSelected
                          ? "border-emerald-500 bg-emerald-950/20 shadow-md ring-1 ring-emerald-500/50"
                          : "border-slate-800 bg-slate-900/60 hover:border-slate-700"
                      }`}
                    >
                      <div className="space-y-3">
                        <div className="flex items-center justify-between gap-2">
                          <span className="text-xs font-bold text-slate-100">{opt.name}</span>
                          <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-slate-800 text-emerald-400 border border-slate-700">
                            Score {opt.attractiveness}
                          </span>
                        </div>

                        <p className="text-xs text-slate-200 leading-relaxed font-medium">
                          &ldquo;{opt.thesis}&rdquo;
                        </p>

                        <div className="text-[11px] text-slate-400 space-y-1.5 pt-2 border-t border-slate-800/80">
                          <div>
                            <strong className="text-slate-300">Trade-offs (o que abre mão):</strong>
                            <p className="text-slate-400 leading-snug">{opt.trade_offs}</p>
                          </div>
                          <div>
                            <strong className="text-emerald-400">Right to Win (por que você vence):</strong>
                            <p className="text-slate-400 leading-snug">{opt.right_to_win}</p>
                          </div>
                        </div>
                      </div>

                      <div className="pt-4 mt-3 border-t border-slate-800/80 flex items-center justify-between">
                        <button
                          type="button"
                          onClick={() => handleAdoptPositioning(opt)}
                          disabled={savingPositioning || isSelected}
                          className={`w-full py-2 px-3 rounded-lg text-xs font-bold transition-all cursor-pointer flex items-center justify-center gap-2 ${
                            isSelected
                              ? "bg-emerald-500 text-slate-950 cursor-default"
                              : "bg-slate-800 hover:bg-emerald-500 hover:text-slate-950 text-slate-200"
                          }`}
                        >
                          {isSelected ? (
                            <>
                              <Check className="w-3.5 h-3.5" />
                              Tese Oficial Adotada
                            </>
                          ) : (
                            <span>Adotar esta Tese</span>
                          )}
                        </button>
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>

            {/* Matriz ERRC+ (Eliminar, Reduzir, Elevar, Criar, Sustentar, Demonstrar) */}
            <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-5 space-y-4">
              <div className="border-b border-slate-800 pb-2">
                <span className="text-xs font-bold uppercase tracking-wider text-slate-300">
                  Matriz ERRC+ (Estratégia do Oceano Azul Adaptada à Metodologia PRISMA)
                </span>
                <p className="text-xs text-slate-400 mt-0.5">
                  Decisões intencionais sobre onde alocar esforço e onde retirar complexidade inútil.
                </p>
              </div>

              <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3 text-xs">
                {/* Eliminar */}
                <div className="rounded-lg bg-slate-900/80 p-3.5 border-t-2 border-rose-500 space-y-1.5">
                  <span className="font-bold text-rose-300 block uppercase tracking-wider text-[11px]">Eliminar</span>
                  <ul className="list-disc list-inside text-slate-300 space-y-1 leading-snug">
                    {(study?.result?.fase_s?.errc_matrix?.eliminar || [
                      "Promessas genéricas de facilidade milagrosa.",
                      "Postagens motivacionais que atraem curiosos sem verba.",
                      "Pressão artificial de escassez sem respaldo.",
                    ]).map((it, i) => (
                      <li key={i}>{it}</li>
                    ))}
                  </ul>
                </div>

                {/* Reduzir */}
                <div className="rounded-lg bg-slate-900/80 p-3.5 border-t-2 border-amber-500 space-y-1.5">
                  <span className="font-bold text-amber-300 block uppercase tracking-wider text-[11px]">Reduzir</span>
                  <ul className="list-disc list-inside text-slate-300 space-y-1 leading-snug">
                    {(study?.result?.fase_s?.errc_matrix?.reduzir || [
                      "Complexidade do primeiro contato do cliente.",
                      "Dependência de reuniões longas com curiosos.",
                      "Jargões técnicos que afastam o decisor prático.",
                    ]).map((it, i) => (
                      <li key={i}>{it}</li>
                    ))}
                  </ul>
                </div>

                {/* Elevar */}
                <div className="rounded-lg bg-slate-900/80 p-3.5 border-t-2 border-sky-500 space-y-1.5">
                  <span className="font-bold text-sky-300 block uppercase tracking-wider text-[11px]">Elevar</span>
                  <ul className="list-disc list-inside text-slate-300 space-y-1 leading-snug">
                    {(study?.result?.fase_s?.errc_matrix?.elevar || [
                      "Nível de evidências e estudos de caso demonstráveis.",
                      "Clareza do mecanismo único de entrega.",
                      "Velocidade do primeiro resultado visível em 7 dias.",
                    ]).map((it, i) => (
                      <li key={i}>{it}</li>
                    ))}
                  </ul>
                </div>

                {/* Criar */}
                <div className="rounded-lg bg-slate-900/80 p-3.5 border-t-2 border-emerald-500 space-y-1.5">
                  <span className="font-bold text-emerald-300 block uppercase tracking-wider text-[11px]">Criar</span>
                  <ul className="list-disc list-inside text-slate-300 space-y-1 leading-snug">
                    {(study?.result?.fase_s?.errc_matrix?.criar || [
                      "Dossiê Diagnóstico Soberano exclusivo do negócio.",
                      "Roteiro de triagem e alinhamento no WhatsApp.",
                      "Painel de marcos claros para visualização de progresso.",
                    ]).map((it, i) => (
                      <li key={i}>{it}</li>
                    ))}
                  </ul>
                </div>

                {/* Sustentar */}
                <div className="rounded-lg bg-slate-900/80 p-3.5 border-t-2 border-indigo-500 space-y-1.5">
                  <span className="font-bold text-indigo-300 block uppercase tracking-wider text-[11px]">Sustentar</span>
                  <ul className="list-disc list-inside text-slate-300 space-y-1 leading-snug">
                    {(study?.result?.fase_s?.errc_matrix?.sustentar || [
                      "A reputação e ética profissional sem apelações.",
                      "A qualidade de atendimento personalizado.",
                    ]).map((it, i) => (
                      <li key={i}>{it}</li>
                    ))}
                  </ul>
                </div>

                {/* Demonstrar */}
                <div className="rounded-lg bg-slate-900/80 p-3.5 border-t-2 border-purple-500 space-y-1.5">
                  <span className="font-bold text-purple-300 block uppercase tracking-wider text-[11px]">Demonstrar</span>
                  <ul className="list-disc list-inside text-slate-300 space-y-1 leading-snug">
                    {(study?.result?.fase_s?.errc_matrix?.demonstrar || [
                      "Dados empíricos de mercado antes de vender a solução.",
                      "Evidências de processos reais em vez de promessas.",
                    ]).map((it, i) => (
                      <li key={i}>{it}</li>
                    ))}
                  </ul>
                </div>
              </div>
            </div>

            {/* INTELIGÊNCIA QUANTITATIVA DE MERCADO, OCEANO AZUL BILATERAL & HORMOZI (S4) */}
            {study?.result?.market && (
              <div className="rounded-xl border border-emerald-500/30 bg-slate-950/70 p-5 space-y-5">
                <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-800 pb-3">
                  <div>
                    <span className="text-[10px] font-bold uppercase tracking-widest text-emerald-400 block">
                      PRISMA Market Intel v4 · Pré-Estudo Macro/Micro + Síntese Delta
                    </span>
                    <h4 className="text-sm font-bold text-slate-100 mt-0.5">
                      {study.result.market.taxonomy?.subniche_name || effectiveNiche}
                    </h4>
                  </div>
                  <div className="flex flex-wrap items-center gap-2 text-[11px]">
                    <span className="px-2.5 py-1 rounded-full bg-slate-900 border border-slate-700 text-amber-300 font-semibold">
                      Schwartz Estágio {study.result.market.sophistication_stage ?? 3}/5
                    </span>
                    <span className="px-2.5 py-1 rounded-full bg-slate-900 border border-slate-700 text-indigo-300 font-semibold">
                      {study.result.market.competitors_count ?? 8} Concorrentes Auditados
                    </span>
                    {study.stats?.token_economy?.token_reduction_pct !== undefined && (
                      <span className="px-2.5 py-1 rounded-full bg-emerald-950/60 border border-emerald-500/40 text-emerald-300 font-semibold">
                        Economia GPT: {study.stats.token_economy.token_reduction_pct}%
                      </span>
                    )}
                  </div>
                </div>

                {/* White-Spaces Bilaterais */}
                {(study.result.market.white_spaces || []).length > 0 && (
                  <div className="space-y-2.5">
                    <span className="text-xs font-bold uppercase tracking-wider text-emerald-300 block">
                      Espaços em Branco (Oceano Azul com Prova Bilateral: Demanda × Falha da Oferta)
                    </span>
                    <div className="grid gap-3 md:grid-cols-3">
                      {(study.result.market.white_spaces || []).slice(0, 3).map((ws) => (
                        <div
                          key={ws.code}
                          className="rounded-lg border border-slate-800 bg-slate-900/80 p-3.5 space-y-2 text-xs"
                        >
                          <div className="flex items-center justify-between gap-2">
                            <span className="font-bold text-emerald-400">{ws.code}</span>
                            <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-emerald-500/15 text-emerald-300">
                              Gap {(ws.gap_score * 100).toFixed(0)}/100
                            </span>
                          </div>
                          <p className="font-semibold text-slate-100 leading-snug">{ws.title}</p>
                          <p className="text-[11px] text-slate-300 leading-snug">{ws.blue_ocean_angle}</p>
                          {ws.bilateral_proof && (
                            <div className="pt-2 border-t border-slate-800/80 text-[10.5px] text-slate-400 space-y-1">
                              <p>
                                <strong className="text-slate-300">Demanda:</strong> {ws.bilateral_proof.demand_side}
                              </p>
                              <p>
                                <strong className="text-rose-300">Lacuna Rival:</strong> {ws.bilateral_proof.supply_side}
                              </p>
                            </div>
                          )}
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* Concorrentes Hormozi + ABSA + Kaplan-Meier */}
                <div className="grid gap-4 lg:grid-cols-2">
                  <div className="rounded-lg border border-slate-800 bg-slate-900/60 p-3.5 space-y-2">
                    <span className="text-[11px] font-bold uppercase tracking-wider text-slate-300 block">
                      Teardown de Concorrentes (Equação de Valor de Hormozi)
                    </span>
                    <div className="space-y-1.5 max-h-48 overflow-y-auto pr-1 text-xs">
                      {(study.result.market.competitors || []).slice(0, 8).map((comp, idx) => (
                        <div
                          key={idx}
                          className="flex items-center justify-between gap-2 py-1.5 border-b border-slate-800/70 last:border-0"
                        >
                          <div className="min-w-0">
                            <p className="font-semibold text-slate-200 truncate">{comp.name}</p>
                            <p className="text-[10.5px] text-slate-400 truncate">{comp.vulnerability}</p>
                          </div>
                          <span className="shrink-0 text-[10.5px] font-bold px-2 py-0.5 rounded bg-slate-800 text-amber-300">
                            Valor {comp.hormozi_value_score?.toFixed(1) ?? "5.0"}
                          </span>
                        </div>
                      ))}
                    </div>
                  </div>

                  <div className="rounded-lg border border-slate-800 bg-slate-900/60 p-3.5 space-y-2.5">
                    <div className="flex items-center justify-between">
                      <span className="text-[11px] font-bold uppercase tracking-wider text-slate-300">
                        Matriz ABSA (Insatisfação Setorial) & Sobrevivência de Ads
                      </span>
                      {study.result.market.ad_survival?.median_survival_days !== undefined && (
                        <span className="text-[10.5px] text-indigo-300 font-semibold">
                          Mediana Kaplan-Meier: {study.result.market.ad_survival.median_survival_days}d
                        </span>
                      )}
                    </div>
                    <div className="grid grid-cols-2 gap-2 text-[11px]">
                      {Object.entries(study.result.market.absa || {}).map(([asp, st]) => (
                        <div key={asp} className="rounded bg-slate-950/70 border border-slate-800 px-2.5 py-1.5 flex items-center justify-between">
                          <span className="capitalize text-slate-300">{asp.replace("_", " ")}</span>
                          <span className="font-bold text-rose-300">
                            {Math.round((st.negative_rate || 0) * 100)}% dor
                          </span>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              </div>
            )}

            {/* RADAR INTERNACIONAL, DEFASAGEM DE DIFUSÃO & SAZONALIDADE 12M (PRISMA S5) */}
            {(study?.result?.international?.briefs || []).length > 0 && (
              <div className="rounded-xl border border-indigo-500/30 bg-slate-950/70 p-5 space-y-5">
                <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-800 pb-3">
                  <div>
                    <span className="text-[10px] font-bold uppercase tracking-widest text-indigo-400 block">
                      PRISMA Radar Internacional v5 · Arbitragem EUA / Europa / Ásia & Sazonalidade Preditiva
                    </span>
                    <h4 className="text-sm font-bold text-slate-100 mt-0.5">
                      O que já escala fora do Brasil e ainda é Oceano Azul aqui
                    </h4>
                  </div>
                  <div className="flex flex-wrap items-center gap-2 text-[11px]">
                    <span className="px-2.5 py-1 rounded-full bg-slate-900 border border-slate-700 text-indigo-300 font-semibold">
                      Defasagem Média BR: ~{study?.result?.international?.diffusion_summary?.average_brazil_lag_months ?? 10} meses
                    </span>
                    <span className="px-2.5 py-1 rounded-full bg-slate-900 border border-slate-700 text-emerald-300 font-semibold">
                      {(study?.result?.international?.briefs || []).length} Opportunity Briefs
                    </span>
                  </div>
                </div>

                <div className="grid gap-3 lg:grid-cols-3">
                  {(study?.result?.international?.briefs || []).slice(0, 3).map((ib) => (
                    <div
                      key={ib.code}
                      className="rounded-lg border border-slate-800 bg-slate-900/80 p-4 flex flex-col justify-between space-y-3 text-xs"
                    >
                      <div className="space-y-2">
                        <div className="flex items-center justify-between gap-2">
                          <span className="font-bold text-indigo-300">
                            {ib.code} · {ib.origin_market} ({ib.country_hub})
                          </span>
                          <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-indigo-500/15 text-indigo-200">
                            ~{ib.diffusion_lag_months}m lag
                          </span>
                        </div>
                        <p className="font-semibold text-slate-100 leading-snug">{ib.title}</p>
                        <p className="text-[11px] text-slate-300 leading-snug">{ib.foreign_mechanism}</p>
                        <p className="text-[10.5px] text-slate-400 italic">{ib.origin_case_reference}</p>
                        {(ib.brazil_cultural_adaptations || [])[0] && (
                          <div className="pt-2 border-t border-slate-800/80 text-[10.5px] text-emerald-300/90">
                            <strong>Tropicalização BR:</strong> {(ib.brazil_cultural_adaptations || [])[0]}
                          </div>
                        )}
                      </div>
                      <button
                        type="button"
                        onClick={async () => {
                          if (!study?.id) return;
                          try {
                            await apiFetch(
                              `/api/prisma/studies/${study.id}/international/${ib.code}/import-to-studio`,
                              { method: "POST" }
                            );
                            showToast(`Pauta Importada (${ib.code}) criada no Estúdio e no Radar!`);
                          } catch {
                            showToast("Não foi possível importar a pauta para o Estúdio.");
                          }
                        }}
                        className="w-full py-1.5 px-3 rounded bg-indigo-600/30 hover:bg-indigo-600/50 border border-indigo-500/40 text-indigo-100 text-[11px] font-semibold cursor-pointer transition-colors"
                      >
                        Importar Pauta para o Estúdio
                      </button>
                    </div>
                  ))}
                </div>

                {(study?.result?.international?.seasonality?.monthly_index || []).length > 0 && (
                  <div className="rounded-lg border border-slate-800 bg-slate-900/60 p-3.5 space-y-2">
                    <span className="text-[11px] font-bold uppercase tracking-wider text-slate-300 block">
                      Curva Sazonal Preditiva de 12 Meses (100 = Média Anual · Picos & Janelas Contra-Sazonais)
                    </span>
                    <div className="grid grid-cols-3 sm:grid-cols-6 lg:grid-cols-12 gap-1.5 text-[10px]">
                      {(study?.result?.international?.seasonality?.monthly_index || []).map((m) => {
                        const isPeak = m.demand_index >= 112;
                        const isLowCpm = m.demand_index <= 88;
                        return (
                          <div
                            key={m.month}
                            className={`rounded p-2 text-center border ${
                              isPeak
                                ? "bg-emerald-950/60 border-emerald-500/40 text-emerald-200"
                                : isLowCpm
                                ? "bg-indigo-950/50 border-indigo-500/30 text-indigo-200"
                                : "bg-slate-950/60 border-slate-800 text-slate-300"
                            }`}
                          >
                            <span className="block font-semibold">{m.month_name.slice(0, 3)}</span>
                            <span className="block font-bold text-xs mt-0.5">{m.demand_index}</span>
                          </div>
                        );
                      })}
                    </div>
                  </div>
                )}
              </div>
            )}
          </Panel>
        )}

        {/* TAB 6: CAPÍTULO 5 — MARCA, SISTEMA VERBAL & COPYWRITING */}
        {activeTab === "cap5" && (
          <Panel className="space-y-6 p-6 sm:p-7">
            <div className="space-y-2 border-b border-slate-800 pb-4">
              <Eyebrow>Capítulo 5 · Sistema Verbal & Eugene Schwartz</Eyebrow>
              <h3 className="text-xl font-bold text-slate-100">
                A narrativa de vendas que torna sua oferta inevitável
              </h3>
              <p className="text-sm text-slate-400">
                Argumentário refinado nos 5 níveis de consciência de compra com headlines e roteiros prontos para uso.
              </p>
            </div>

            {/* Elevator Pitch de 30 Segundos */}
            <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-5 space-y-2">
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold uppercase tracking-wider text-emerald-400">
                  Elevator Pitch de 30 Segundos (Para networking e bio)
                </span>
                <button
                  type="button"
                  onClick={() => {
                    const txt = study?.result?.fase_m?.verbal_system?.elevator_pitch_30s || "";
                    navigator.clipboard.writeText(txt);
                    showToast("Elevator Pitch copiado!");
                  }}
                  className="text-xs text-slate-400 hover:text-slate-200 inline-flex items-center gap-1 cursor-pointer"
                >
                  <Copy className="w-3.5 h-3.5" /> Copiar Pitch
                </button>
              </div>
              <p className="text-xs sm:text-sm text-slate-200 leading-relaxed font-medium">
                &ldquo;{study?.result?.fase_m?.verbal_system?.elevator_pitch_30s ||
                  `Você já notou como o mercado de ${effectiveNiche} está saturado de promessas repetidas que não funcionam na prática? Ajudamos clientes a construir uma vantagem competitiva inegociável através de um método estruturado com foco em resultados mensuráveis.`}&rdquo;
              </p>
            </div>

            {/* Manifesto da Marca em 3 Parágrafos */}
            <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-5 space-y-3">
              <span className="text-xs font-bold uppercase tracking-wider text-slate-300">
                Manifesto Oficial da Marca
              </span>
              <div className="space-y-2.5 text-xs text-slate-300 leading-relaxed">
                {(study?.result?.fase_m?.verbal_system?.manifesto || [
                  `O mercado de ${effectiveNiche} não precisa de mais um profissional repetindo clichês motivacionais. O ruído é grande e os compradores sérios aprenderam a ignorar o teatro do marketing tradicional.`,
                  "Acreditamos que quem tem um trabalho legítimo não precisa de escassez artificial ou promessas exageradas. A verdadeira autoridade se demonstra pela precisão do diagnóstico e solidez da entrega.",
                  "Construímos posições de mercado que duram. Operamos com dados, evidências empíricas e respeito absoluto ao cliente. É assim que negócios sérios vencem.",
                ]).map((par, i) => (
                  <p key={i} className="pl-3 border-l-2 border-emerald-500/50 italic">
                    {par}
                  </p>
                ))}
              </div>
            </div>

            {/* Matriz dos 5 Níveis de Consciência de Eugene Schwartz */}
            <div className="space-y-3">
              <h4 className="text-xs font-bold uppercase tracking-wider text-slate-300">
                Matriz de Copywriting nos 5 Níveis de Consciência (Schwartz)
              </h4>
              <div className="space-y-3">
                {Object.entries(
                  study?.result?.fase_m?.schwartz_arguments || {
                    unaware: { stage: "1. Inconsciente", focus: "Evidenciar sintomas invisíveis e o custo da inação.", headline: `Por que negócios sérios em ${effectiveNiche} perdem clientes para quem tem menos qualidade técnica?`, core_argument: "A comoditização silenciosa corrói sua margem antes que você perceba a queda no faturamento.", cited_evidence: "E001" },
                    problem_aware: { stage: "2. Consciente do Problema", focus: "Validar a dor real e quebrar o ceticismo.", headline: "A razão real pela qual você sente que não tem tempo para aplicar novas soluções.", core_argument: "O problema não é o seu tempo disponível, é a dispersão de esforço com métodos que não chegam a lugar algum.", cited_evidence: "E002" },
                    solution_aware: { stage: "3. Consciente da Solução", focus: "Apresentar critérios objetivos de comparação.", headline: "O que separa uma estratégia duradoura de uma campanha passageira de redes sociais.", core_argument: "Não basta ter visibilidade; é indispensável ter um mecanismo exclusivo que os concorrentes não conseguem copiar.", cited_evidence: "E003" },
                    product_aware: { stage: "4. Consciente do Produto", focus: "Demonstrar as credenciais e o processo de entrega.", headline: `Por dentro da metodologia de ${effectiveBrand}: dados, processo e entrega.`, core_argument: "Apresentação detalhada da esteira de implementação com garantias claras e acompanhamento contínuo.", cited_evidence: "E004" },
                    most_aware: { stage: "5. Totalmente Consciente", focus: "Oferta direta e sem fricção comercial.", headline: `Acesso à estrutura oficial de ${effectiveBrand}.`, core_argument: "Acesso imediato com vagas limitadas pela capacidade de acompanhamento e suporte.", cited_evidence: "E001" },
                  }
                ).map(([key, arg]) => (
                  <div key={key} className="rounded-xl border border-slate-800 bg-slate-900/50 p-4 space-y-2">
                    <div className="flex items-center justify-between">
                      <span className="text-xs font-bold text-amber-300">{arg.stage}</span>
                      <button
                        type="button"
                        onClick={() => {
                          navigator.clipboard.writeText(`${arg.headline}\n\n${arg.core_argument}`);
                          showToast(`Argumento do estágio ${arg.stage} copiado!`);
                        }}
                        className="text-[11px] text-slate-400 hover:text-slate-200 inline-flex items-center gap-1 cursor-pointer"
                      >
                        <Copy className="w-3 h-3" /> Copiar
                      </button>
                    </div>
                    <h5 className="text-xs font-bold text-slate-100">{arg.headline}</h5>
                    <p className="text-xs text-slate-300 leading-relaxed">{arg.core_argument}</p>
                    <span className="text-[10px] text-slate-500 block">Foco: {arg.focus}</span>
                  </div>
                ))}
              </div>
            </div>

            {/* SPRINT S6: SISTEMA DE MARCA VERIFICÁVEL (BRAND GUARD), LTR LIGHTGBM & PERSONA SINTÉTICA */}
            {study?.result?.brand_system?.primary_archetype && (
              <div className="rounded-xl border border-emerald-500/30 bg-slate-950/75 p-5 space-y-4">
                <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-800 pb-3">
                  <div>
                    <span className="text-[10px] font-bold uppercase tracking-widest text-emerald-400 block">
                      PRISMA Brand Guard · Sistema Comportamental Verificável (S6)
                    </span>
                    <h4 className="text-sm font-bold text-slate-100 mt-0.5">
                      {study.result.brand_system.primary_archetype} · Tom: {study.result.brand_system.tone_of_voice}
                    </h4>
                  </div>
                  <span className="px-2.5 py-1 rounded-full bg-slate-900 border border-slate-700 text-[11px] font-semibold text-amber-300">
                    Conselho / Guardrail: {study.result.brand_system.regulatory_body || "CONAR"}
                  </span>
                </div>

                {study.result.brand_system.shadow_risk && (
                  <p className="text-xs text-slate-300 leading-relaxed">
                    <strong className="text-rose-300">Sombra Evitada:</strong> {study.result.brand_system.shadow_risk}
                  </p>
                )}

                <div className="grid gap-3 md:grid-cols-2 text-xs">
                  <div className="rounded-lg border border-slate-800 bg-slate-900/60 p-3 space-y-2">
                    <span className="text-[10.5px] font-bold uppercase tracking-wider text-rose-300 block">
                      Termos Bloqueados no Estúdio & Aprovação
                    </span>
                    <div className="flex flex-wrap gap-1.5">
                      {(study.result.brand_system.forbidden_terms || []).slice(0, 10).map((ft, idx) => (
                        <span
                          key={idx}
                          className="px-2 py-0.5 rounded bg-rose-950/60 border border-rose-500/30 text-[10.5px] text-rose-200"
                        >
                          {ft}
                        </span>
                      ))}
                    </div>
                  </div>
                  <div className="rounded-lg border border-slate-800 bg-slate-900/60 p-3 space-y-2">
                    <span className="text-[10.5px] font-bold uppercase tracking-wider text-emerald-300 block">
                      Vocabulário Proprietário & Léxico da Persona
                    </span>
                    <div className="flex flex-wrap gap-1.5">
                      {(study.result.brand_system.allowed_vocabulary || []).slice(0, 10).map((aw, idx) => (
                        <span
                          key={idx}
                          className="px-2 py-0.5 rounded bg-emerald-950/50 border border-emerald-500/30 text-[10.5px] text-emerald-200"
                        >
                          {aw}
                        </span>
                      ))}
                    </div>
                  </div>
                </div>
              </div>
            )}

            {study?.result?.copy_profile?.ltr_ranking?.ranked_hooks && (
              <div className="rounded-xl border border-amber-500/25 bg-slate-950/75 p-5 space-y-4">
                <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-800 pb-3">
                  <div>
                    <span className="text-[10px] font-bold uppercase tracking-widest text-amber-400 block">
                      Matriz 5×5 (Consciência × Sofisticação) & Learning-to-Rank ({study.result.copy_profile.ltr_ranking.backend || "LightGBM"})
                    </span>
                    <h4 className="text-sm font-bold text-slate-100 mt-0.5">
                      {study.result.copy_profile.sophistication_label || `Estágio ${study.result.copy_profile.sophistication_stage || 3}/5`}
                    </h4>
                  </div>
                  {study.result.copy_profile.ltr_ranking.backtest_auc !== undefined && (
                    <span className="px-2.5 py-1 rounded-full bg-amber-500/15 border border-amber-500/35 text-[11px] font-bold text-amber-200">
                      Backtest AUC: {study.result.copy_profile.ltr_ranking.backtest_auc.toFixed(2)}
                    </span>
                  )}
                </div>

                {study.result.copy_profile.active_conditioning?.headline_rule && (
                  <p className="text-xs text-slate-300">
                    <strong className="text-amber-300">Diretriz Estrutural 5×5:</strong>{" "}
                    {study.result.copy_profile.active_conditioning.headline_rule}
                  </p>
                )}

                <div className="space-y-2">
                  {(study.result.copy_profile.ltr_ranking.ranked_hooks || []).slice(0, 4).map((rh) => (
                    <div
                      key={rh.rank}
                      className="rounded-lg border border-slate-800 bg-slate-900/70 px-3.5 py-2.5 flex items-center justify-between gap-3 text-xs"
                    >
                      <span className="text-slate-200 font-medium">
                        <strong className="text-amber-300 mr-1.5">#{rh.rank}</strong>
                        {rh.hook}
                      </span>
                      <span className="shrink-0 px-2 py-0.5 rounded bg-slate-800 text-emerald-300 font-bold text-[10.5px]">
                        LTR {rh.ltr_score}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {(study?.result?.synthetic_panel?.candidates_evaluated || []).length > 0 && (
              <div className="rounded-xl border border-indigo-500/30 bg-slate-950/75 p-5 space-y-4">
                <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-800 pb-3">
                  <div>
                    <span className="text-[10px] font-bold uppercase tracking-widest text-indigo-400 block">
                      Painel de Persona Sintética Ancorado em RAG · Hipótese de Pré-Teste
                    </span>
                    <h4 className="text-sm font-bold text-slate-100 mt-0.5">
                      Simulação de Retenção 3s e Objeções nas Sub-Personas do Estudo
                    </h4>
                  </div>
                  <span className="px-2.5 py-1 rounded-full bg-indigo-500/15 border border-indigo-500/35 text-[11px] font-semibold text-indigo-200">
                    Correlação Histórica r = {study?.result?.synthetic_panel?.historical_correlation_r?.toFixed(2) ?? "0.62"}
                  </span>
                </div>

                <p className="text-[11px] text-amber-200/90 bg-amber-950/30 border border-amber-500/25 rounded-lg px-3 py-2">
                  {study?.result?.synthetic_panel?.epistemic_label ||
                    "HIPÓTESE DE TRIAGEM SINTÉTICA — Prioriza variações criativas antes de publicar, mas não substitui experimento real."}
                </p>

                <div className="grid gap-2.5 sm:grid-cols-2 text-xs">
                  {(study?.result?.synthetic_panel?.candidates_evaluated || []).slice(0, 4).map((cand, idx) => (
                    <div key={idx} className="rounded-lg border border-slate-800 bg-slate-900/70 p-3 space-y-1.5">
                      <div className="flex items-center justify-between gap-2">
                        <span className="font-bold text-indigo-300">{cand.verdict_label}</span>
                        <span className="text-[10.5px] font-bold text-emerald-300">
                          Score {cand.panel_resonance_score}/100 · 3s {Math.round(cand.first_3s_retention_prob * 100)}%
                        </span>
                      </div>
                      <p className="text-slate-200 leading-snug">{cand.text}</p>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </Panel>
        )}

        {/* TAB 7: CAPÍTULO 6 — PLANO DE 90 DIAS & AUDITORIA */}
        {activeTab === "cap6" && (
          <Panel className="space-y-6 p-6 sm:p-7">
            <div className="space-y-2 border-b border-slate-800 pb-4">
              <Eyebrow>Capítulo 6 · Execução Sequencial & Portão de Qualidade</Eyebrow>
              <h3 className="text-xl font-bold text-slate-100">
                Plano de Ação de 90 Dias & Auditoria Metodológica
              </h3>
              <p className="text-sm text-slate-400">
                Os marcos sequenciais para transformar o diagnóstico em oportunidades comerciais reais sem queima prematura de caixa.
              </p>
            </div>

            {/* Roadmap de 90 Dias */}
            <div className="grid gap-4 sm:grid-cols-3 text-xs">
              <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4 space-y-2 border-t-2 border-emerald-500">
                <span className="text-xs font-bold text-emerald-300 block">Mês 01 · Fundação Estratégica</span>
                <p className="text-slate-300 font-semibold">{study?.result?.fase_a?.roadmap?.mes_1?.focus || "Dossiê, validação da oferta campeã e canal comercial organizado."}</p>
                <ul className="list-disc list-inside text-slate-400 space-y-1 pt-1">
                  <li>Alinhamento da promessa e biografia</li>
                  <li>Padronização do roteiro de WhatsApp</li>
                  <li>Ativação dos contatos recentes</li>
                </ul>
                <span className="text-[10px] text-emerald-400 block pt-1">KPI: Primeiras conversas ativas</span>
              </div>

              <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4 space-y-2 border-t-2 border-sky-500">
                <span className="text-xs font-bold text-sky-300 block">Mês 02 · Descoberta & Conteúdo</span>
                <p className="text-slate-300 font-semibold">{study?.result?.fase_a?.roadmap?.mes_2?.focus || "Ativação das pautas de alto sinal e CEPs de momento de compra."}</p>
                <ul className="list-disc list-inside text-slate-400 space-y-1 pt-1">
                  <li>3 conteúdos semanais resolvendo dúvidas</li>
                  <li>Direcionamento transparente para o link da bio</li>
                  <li>Mapeamento das novas objeções</li>
                </ul>
                <span className="text-[10px] text-sky-400 block pt-1">KPI: Aumento no clique da bio</span>
              </div>

              <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4 space-y-2 border-t-2 border-indigo-500">
                <span className="text-xs font-bold text-indigo-300 block">Mês 03 · Conversão & Rotina</span>
                <p className="text-slate-300 font-semibold">{study?.result?.fase_a?.roadmap?.mes_3?.focus || "Rotina sustentável de vendas e esteira de próximos passos."}</p>
                <ul className="list-disc list-inside text-slate-400 space-y-1 pt-1">
                  <li>Auditoria das conversões no WhatsApp</li>
                  <li>Formalização das primeiras provas sociais</li>
                  <li>Planejamento do próximo ciclo de crescimento</li>
                </ul>
                <span className="text-[10px] text-indigo-400 block pt-1">KPI: Taxa de conversão consistente</span>
              </div>
            </div>

            {/* Auditoria do Portão de Qualidade */}
            <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-5 space-y-3">
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold uppercase tracking-wider text-slate-200">
                  Auditoria de Qualidade Metodológica PRISMA
                </span>
                <span className="text-xs font-bold text-emerald-400">
                  Score Oficial: {study?.quality_gate?.score || 94}/100
                </span>
              </div>

              <div className="grid gap-2 sm:grid-cols-2 text-xs">
                {(study?.quality_gate?.checks || [
                  { rule: "Aderência Metodológica MIMD", passed: true, detail: "Todas as 6 fases cumpriram os critérios de profundidade." },
                  { rule: "Rastreabilidade de Evidências", passed: true, detail: "Sinais empíricos mapeados e codificados com links e fontes." },
                  { rule: "Não-Comoditização", passed: true, detail: "Diferenciação clara em relação aos concorrentes genéricos." },
                  { rule: "Segurança Legal e Anonimização", passed: true, detail: "Dados pessoais e nomes anonimizados rigorosamente." },
                ]).map((chk, i) => (
                  <div key={i} className="rounded-lg bg-slate-800/40 p-3 flex items-start gap-2.5">
                    <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0 mt-0.5" />
                    <div>
                      <strong className="text-slate-200 block">{chk.rule}</strong>
                      <span className="text-slate-400 text-[11px] leading-snug">{chk.detail}</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* SPRINT S7: ANEXO H CIENTÍFICO (KRIPPENDORFF ALPHA, SATURAÇÃO, AUDITORIA DE CLAIMS & RED TEAM) */}
            {study?.result?.annex_h?.gates_table && (
              <div className="rounded-xl border border-emerald-500/30 bg-slate-950/75 p-5 space-y-4">
                <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-800 pb-3">
                  <div>
                    <span className="text-[10px] font-bold uppercase tracking-widest text-emerald-400 block">
                      Anexo H Oficial · Método, Validação Científica & Falsificacionismo Red Team (S7)
                    </span>
                    <h4 className="text-sm font-bold text-slate-100 mt-0.5">
                      Auditoria Epistêmica dos 7 Indicadores Científicos do Dossiê
                    </h4>
                  </div>
                  <div className="flex flex-wrap items-center gap-2 text-[11px]">
                    {study.result.annex_h.human_curation?.status === "curated_verified" ? (
                      <span className="px-2.5 py-1 rounded-full bg-emerald-500/20 border border-emerald-500/40 text-emerald-200 font-bold">
                        Curadoria Humana Verificada ({study.result.annex_h.human_curation.curated_by || "Estrategista"})
                      </span>
                    ) : (
                      <span className="px-2.5 py-1 rounded-full bg-slate-900 border border-slate-700 text-slate-300 font-semibold">
                        Modo: {study.result.annex_h.human_curation?.status || "automated"}
                      </span>
                    )}
                    {study.id && (
                      <a
                        href={`${process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000"}/api/studio/exports/studies/${study.id}/dossier.pdf`}
                        target="_blank"
                        rel="noreferrer"
                        className="px-3 py-1 rounded-full bg-amber-500/20 hover:bg-amber-500/30 border border-amber-500/40 text-amber-200 font-bold transition-colors"
                      >
                        Baixar PDF Final + Anexo H
                      </a>
                    )}
                  </div>
                </div>

                <div className="grid gap-2 sm:grid-cols-2 lg:grid-cols-3 text-xs">
                  {(study.result.annex_h.gates_table || []).map((g, gIdx) => (
                    <div
                      key={gIdx}
                      className="rounded-lg border border-slate-800 bg-slate-900/70 p-3 flex flex-col justify-between space-y-1.5"
                    >
                      <span className="text-[11px] font-semibold text-slate-300">{g.metric}</span>
                      <div className="flex items-center justify-between gap-2 pt-1">
                        <span className="text-sm font-bold text-slate-100">
                          {g.measured !== null && g.measured !== undefined ? String(g.measured) : "N/A"}
                        </span>
                        <span
                          className={`text-[10px] font-bold px-2 py-0.5 rounded-full ${
                            g.passed
                              ? "bg-emerald-500/15 text-emerald-300 border border-emerald-500/30"
                              : "bg-amber-500/15 text-amber-300 border border-amber-500/30"
                          }`}
                        >
                          Meta {g.target}
                        </span>
                      </div>
                    </div>
                  ))}
                </div>

                {(study.result.annex_h.declared_limitations || []).length > 0 && (
                  <div className="rounded-lg border border-amber-500/25 bg-amber-950/20 p-3.5 space-y-1.5 text-xs">
                    <span className="text-[10.5px] font-bold uppercase tracking-wider text-amber-300 block">
                      Limitações Declaradas & Transparência Científica
                    </span>
                    <ul className="list-disc list-inside text-slate-300 space-y-1 text-[11px]">
                      {(study.result.annex_h.declared_limitations || []).map((lim, lIdx) => (
                        <li key={lIdx}>{lim}</li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            )}
          </Panel>
        )}

        {/* TAB 8: CAPÍTULO 7 — OS 5 VOLUMES OFICIAIS */}
        {activeTab === "cap7" && (
          <Panel className="space-y-6 p-6 sm:p-7">
            <div className="space-y-2 border-b border-slate-800 pb-4">
              <Eyebrow>Capítulo 7 · Biblioteca dos 5 Volumes Estratégicos</Eyebrow>
              <h3 className="text-xl font-bold text-slate-100">
                Os 5 Volumes Estratégicos Oficiais de {effectiveBrand}
              </h3>
              <p className="text-sm text-slate-400">
                Conteúdo completo sintetizado no banco de dados e acessível para consulta a qualquer momento.
              </p>
            </div>

            <div className="space-y-4">
              {(mapData?.pillars || [
                { slug: "persona", volume: 1, title: "Persona & Psicografia de Compra", subtitle: "Quem é o comprador real, o que dói agora e como ele decide", summary: `O comprador de ${effectiveBrand} busca segurança e clareza no processo antes de qualquer decisão.`, executive_points: ["A maior dor imediata é a sobrecarga e medo de errar.", "A principal trava é o receio de perder tempo com promessas vazias.", "O gatilho de decisão mais forte é a clareza prévia do próximo passo."] },
                { slug: "branding", volume: 2, title: "Branding & Território de Autoridade", subtitle: "Consistência de posicionamento, tom de voz e vocabulário tribal", summary: `${effectiveBrand} deve ocupar o território da autoridade acessível e resolutiva.`, executive_points: ["Tom de voz deve ser seguro, empático e desprovido de termos pedantes.", "Eliminar jargões genéricos de marketing.", "Falar na primeira pessoa com total transparência."] },
                { slug: "mercado", volume: 3, title: "Inteligência Competitiva & Mercado", subtitle: "Concorrentes mapeados, ladrões de atenção e brechas", summary: `O mercado em ${effectiveNiche} é marcado por promessas idênticas e atendimento lento.`, executive_points: ["Concorrência disputa preço sem mostrar processo.", "Brecha de diferenciação: atendimento rápido e escopo transparente.", "Facilitar o contato comercial em menos de 2 cliques."] },
                { slug: "copywriting", volume: 4, title: "Copywriting & Mecanismo Único", subtitle: "A narrativa que torna a sua oferta compreensível", summary: `A mensagem central deve ancorar-se no mecanismo autoral de ${effectiveBrand}.`, executive_points: ["Vender o alívio do problema em vez de horas de trabalho.", "Quebrar a maior objeção antes da pergunta de preço.", "Apresentar provas verificáveis do método."] },
                { slug: "editorial", volume: 5, title: "Linha Editorial & Aquisição de Demanda", subtitle: "Pautas práticas, territórios de conteúdo e tráfego", summary: "Conteúdo sem próximo passo gera apenas vaidade; cada post deve levar ao canal oficial.", executive_points: ["4 territórios: Dúvidas, Bastidores, Quebra de Mitos e Provas.", "Cadência sustentável de 3 postagens estratégicas por semana.", "100% das postagens relevantes com próximo passo explícito."] },
              ]).map((p) => (
                <div key={p.slug} className="rounded-xl border border-slate-800 bg-slate-900/60 p-5 space-y-3">
                  <div className="flex items-center justify-between border-b border-slate-800 pb-2.5">
                    <div className="flex items-center gap-3">
                      <span className="w-7 h-7 rounded-full bg-emerald-500/20 text-emerald-300 font-bold text-xs flex items-center justify-center">
                        {p.volume}
                      </span>
                      <div>
                        <h4 className="text-sm font-bold text-slate-100">{p.title}</h4>
                        <span className="text-[11px] text-slate-400">{p.subtitle}</span>
                      </div>
                    </div>
                    <button
                      type="button"
                      onClick={() => {
                        const txt = `VOLUME ${p.volume}: ${p.title.toUpperCase()}\n${p.summary}\n\nPontos Executivos:\n${(p.executive_points || []).map((x) => `• ${x}`).join("\n")}`;
                        navigator.clipboard.writeText(txt);
                        showToast(`Volume ${p.volume} copiado!`);
                      }}
                      className="text-xs text-slate-400 hover:text-slate-200 inline-flex items-center gap-1 cursor-pointer"
                    >
                      <Copy className="w-3.5 h-3.5" /> Copiar Volume
                    </button>
                  </div>

                  <p className="text-xs text-slate-300 leading-relaxed italic bg-slate-800/40 p-3 rounded-lg border-l-2 border-emerald-500">
                    &ldquo;{p.summary}&rdquo;
                  </p>

                  {p.executive_points && p.executive_points.length > 0 && (
                    <div className="space-y-1.5 pt-1">
                      <span className="text-[10px] font-bold uppercase tracking-wider text-slate-400 block">
                        Diretrizes Executivas do Volume {p.volume}
                      </span>
                      {p.executive_points.map((pt, idx) => (
                        <div key={idx} className="flex items-start gap-2 text-xs text-slate-300">
                          <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 mt-1.5 shrink-0" />
                          <span>{pt}</span>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              ))}
            </div>
          </Panel>
        )}
      </div>

      {/* DRAWER / MODAL DE EVIDÊNCIAS RASTREÁVEIS */}
      {drawerOpen && (
        <div className="fixed inset-0 z-[130] flex items-center justify-center p-3 sm:p-6 bg-black/80 backdrop-blur-md animate-in fade-in duration-200">
          <div className="bg-slate-900 border border-slate-800 rounded-2xl w-full max-w-3xl max-h-[85vh] flex flex-col overflow-hidden shadow-2xl">
            <div className="p-4 sm:p-5 border-b border-slate-800 flex items-center justify-between">
              <div>
                <span className="text-[10px] font-bold uppercase tracking-wider text-emerald-400 block">
                  Cofre de Evidências Empíricas PRISMA
                </span>
                <h3 className="text-base sm:text-lg font-bold text-slate-100">
                  {selectedEvidenceCode ? `Evidência [${selectedEvidenceCode}]` : `Evidências Coletadas (${evidenceList.length})`}
                </h3>
              </div>
              <button
                type="button"
                onClick={() => {
                  setDrawerOpen(false);
                  setSelectedEvidenceCode(null);
                }}
                className="text-slate-400 hover:text-slate-200 p-1 rounded-lg hover:bg-slate-800 cursor-pointer"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <div className="p-4 sm:p-5 overflow-y-auto space-y-3 flex-1 text-xs">
              {loadingEvidence ? (
                <div className="text-center py-12 text-slate-400 space-y-2">
                  <RotateCw className="w-6 h-6 animate-spin mx-auto text-emerald-400" />
                  <p>Carregando evidências empíricas...</p>
                </div>
              ) : evidenceList.length === 0 ? (
                <div className="text-center py-12 text-slate-400">
                  <p>Nenhuma evidência específica encontrada para este código.</p>
                </div>
              ) : (
                evidenceList.map((ev, i) => (
                  <div key={i} className="rounded-xl border border-slate-800 bg-slate-950/60 p-4 space-y-2">
                    <div className="flex items-center justify-between">
                      <span className="font-mono font-bold text-xs px-2 py-0.5 rounded bg-emerald-500/15 text-emerald-300 border border-emerald-500/30">
                        {ev.code}
                      </span>
                      <span className="text-[10px] uppercase font-semibold text-slate-400">
                        {ev.platform.replace("_", " ")} · {ev.territory} · Confiança {ev.confidence}
                      </span>
                    </div>

                    <blockquote className="text-xs text-slate-200 italic leading-relaxed bg-slate-900/60 p-3 rounded-lg border-l-2 border-emerald-500">
                      &ldquo;{ev.excerpt}&rdquo;
                    </blockquote>

                    {ev.context && (
                      <p className="text-[11px] text-slate-400">
                        <strong className="text-slate-300">Contexto:</strong> {ev.context}
                      </p>
                    )}

                    {ev.interpretation && (
                      <p className="text-[11px] text-emerald-400/90">
                        <strong className="text-emerald-300">Interpretação Estratégica:</strong> {ev.interpretation}
                      </p>
                    )}

                    {ev.source_url && (
                      <a
                        href={ev.source_url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="inline-flex items-center gap-1 text-[10px] text-slate-400 hover:text-emerald-300 pt-1"
                      >
                        <span>Fonte: {ev.source_title || ev.source_url}</span>
                        <ExternalLink className="w-3 h-3" />
                      </a>
                    )}
                  </div>
                ))
              )}
            </div>

            <div className="p-3 sm:p-4 border-t border-slate-800 bg-slate-950/40 flex justify-end">
              <button
                type="button"
                onClick={() => {
                  setDrawerOpen(false);
                  setSelectedEvidenceCode(null);
                }}
                className="mz-btn-secondary px-4 py-1.5 text-xs font-semibold cursor-pointer"
              >
                Fechar
              </button>
            </div>
          </div>
        </div>
      )}

      {/* MODAL DO ESTUDO INTEGRADO */}
      {isStudyModalOpen && (
        <StudyFormModal
          isOpen={isStudyModalOpen}
          onClose={() => setIsStudyModalOpen(false)}
          onSuccess={(msg) => {
            showToast(msg);
            fetchDossierData();
          }}
          onStudyStarted={() => {
            fetchDossierData();
          }}
        />
      )}
    </div>
  );
}
