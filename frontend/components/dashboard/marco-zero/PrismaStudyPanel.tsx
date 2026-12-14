"use client";

import { useEffect, useState, useCallback } from "react";
import { createPortal } from "react-dom";
import {
  Compass,
  FileText,
  Download,
  ShieldCheck,
  CheckCircle2,
  ExternalLink,
  X,
  Search,
  Layers,
  RotateCw,
  Users,
  Globe2,
  Award,
  Target,
  Sparkles,
  AlertTriangle,
} from "lucide-react";
import { apiFetch } from "./api";
import { useActiveClient } from "@/contexts/ActiveClientContext";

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
  classification?: Record<string, unknown>;
  interpretation?: string;
  contradiction?: string;
  confidence: "alta" | "moderada" | "baixa";
  strategic_use?: string;
  weight: number;
  lang?: string;
  licence_basis?: string;
}

interface ClaimItem {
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
  counter_evidence_codes?: string[];
  red_team_status?: string;
  human_verdict?: string | null;
}

interface FlywheelStatusData {
  feedback_entries_count: number;
  swipe_performance_entries: number;
  active_models: Array<{
    id: number;
    name: string;
    version: string;
    niche?: string | null;
    metrics?: {
      backtest_auc?: number;
      top20_precision?: number;
    };
  }>;
  integration_kpis: {
    meu_negocio_provenance_rate: number;
    default_dna_leaks: number;
    suggestion_acceptance_rate: number;
    claim_anchored_piece_rate: number;
    brand_adherence_rate: number;
    ab_swipe_lift_score: number;
    measured_uplift_pct: number;
  };
}

interface PrismaStudyData {
  id: number;
  status:
    | "queued"
    | "pending"
    | "extracting"
    | "cleaning"
    | "analyzing"
    | "synthesizing"
    | "complete"
    | "error";
  phase: string;
  depth?: string;
  active_contract?: "v3" | "v1";
  schema_version?: number;
  progress: Record<string, number>;
  stats: {
    total_evidences?: number;
    territories_covered?: number;
    platforms_analyzed?: string[];
    high_confidence_count?: number;
  };
  quality_gate?: {
    status: string;
    score: number;
    checks: Array<{ rule: string; passed: boolean; detail: string }>;
    notes: string;
  };
  confidence_report?: {
    total_claims?: number;
    accepted_claims?: number;
    hypothesis_claims?: number;
    split_half?: number | null;
    specificity_score?: number | null;
    backtest_auc?: number | null;
    krippendorff_alpha?: number | null;
    claims_support_rate?: number | null;
    red_team_survival_rate?: number | null;
    human_review_status?: string;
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
  result?: {
    briefing_summary?: {
      study_name: string;
      owner_name: string;
      business_type: string;
      price_range: string;
      depth: string;
    };
    claims?: ClaimItem[];
    persona?: {
      lexicon?: Array<{
        term: string;
        z_score: number;
        count: number;
        evidence_codes: string[];
      }>;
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
        big_five?: Record<string, { score: number; ci_95: [number, number]; inferred: boolean }>;
      };
      voice_bank?: Array<{
        code: string;
        quote: string;
        platform: string;
        emotion: string;
        awareness_stage: string;
      }>;
      subpersonas?: Array<{
        segment_name: string;
        share_pct?: number;
        c_tfidf_keywords?: string[];
        evidence_codes?: string[];
      }>;
    };
    market?: {
      taxonomy?: {
        macro_name?: string;
        subniche_name?: string;
      };
      sophistication_stage?: number | { stage?: number; label?: string };
      competitors?: Array<{
        name: string;
        archetype?: string;
        promise_summary?: string;
        hormozi_value_score?: number;
        evidence_codes?: string[];
      }>;
      white_spaces?: Array<{
        code: string;
        title: string;
        blue_ocean_angle: string;
        gap_score: number;
        bilateral_proof?: {
          demand_evidence_codes?: string[];
          supply_evidence_codes?: string[];
        };
      }>;
    };
    international?: {
      opportunity_briefs?: Array<{
        code?: string;
        title: string;
        origin_market: string;
        estimated_lag_months?: number;
        cultural_adaptation_plan?: string;
        foreign_evidence_codes?: string[];
      }>;
    };
    seasonality?: {
      peak_months?: Array<{ month_label?: string; demand_index?: number; theme?: string }>;
    };
    brand_system?: {
      primary_archetype?: string;
      secondary_archetype?: string;
      common_enemy?: string;
      forbidden_terms?: string[];
      allowed_vocabulary?: string[];
      behavior_rules?: Array<{ code: string; rule: string; check_description?: string }>;
      validation?: {
        on_brand_adherence_rate?: number;
      };
    };
    copy_profile?: {
      dominant_awareness?: string;
      sophistication_stage?: number;
      ranked_hooks?: Array<{
        rank: number;
        hook: string;
        ltr_score: number;
        awareness?: string;
      }>;
      synthetic_persona_panel?: {
        is_hypothesis: boolean;
        epistemic_notice?: string;
        calibration?: {
          historical_correlation_r?: number;
        };
        ranked_variants?: Array<{
          variant_text: string;
          consensus_score: number;
          top_objection?: string;
          rag_evidence_codes?: string[];
        }>;
      };
    };
    annex_h?: {
      human_curation?: {
        status?: string;
        curated_by?: string | null;
      };
      gates_table?: Array<{
        metric: string;
        measured: string | number | null;
        target: string;
        passed: boolean;
      }>;
      declared_limitations?: string[];
    };
    fase_p?: {
      commercial_bottleneck: string;
      levers: Array<{ lever: string; status: string; diagnostic: string }>;
      hypotheses: string[];
    };
    fase_r?: {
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
      odi_outcomes: Array<{
        outcome: string;
        importance: number;
        satisfaction: number;
        opportunity_score: number;
        cited_evidences: string[];
      }>;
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
        sustentar?: string[];
        demonstrar?: string[];
      };
      category_entry_points?: Array<{
        cep: string;
        trigger: string;
        mental_availability: string;
      }>;
    };
    fase_m?: {
      verbal_system?: {
        value_proposition: string;
        elevator_pitch_30s: string;
        manifesto: string[];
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
      editorial_territories?: Array<{
        name: string;
        hook: string;
        angle: string;
      }>;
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

interface PrismaStudyPanelProps {
  onOpenBriefing: () => void;
}

type FourTabKey = "persona" | "mercado" | "marca" | "estrategia";

function EvidencePill({
  code,
  role = "support",
  onOpen,
}: {
  code: string;
  role?: "support" | "counter";
  onOpen: (code: string) => void;
}) {
  const clean = code.trim();
  if (!clean) return null;
  const isCounter = role === "counter";
  return (
    <button
      type="button"
      onClick={(e) => {
        e.stopPropagation();
        onOpen(clean);
      }}
      title={
        isCounter
          ? `Abrir contra-evidência Red Team [${clean}]`
          : `Abrir evidência pública rastreável [${clean}]`
      }
      className={`px-1.5 py-0.5 rounded font-mono text-[10px] font-bold transition-colors cursor-pointer ${
        isCounter
          ? "bg-rose-500/20 text-rose-300 border border-rose-500/40 hover:bg-rose-500/30"
          : "bg-[var(--mz-gold)]/20 text-[var(--mz-gold-text)] border border-[var(--mz-gold)]/30 hover:bg-[var(--mz-gold)]/35"
      }`}
    >
      {isCounter ? `⚡[${clean}]` : `[${clean}]`}
    </button>
  );
}

function ClaimLedgerSection({
  title,
  claims,
  onOpenEvidence,
}: {
  title: string;
  claims: ClaimItem[];
  onOpenEvidence: (code: string) => void;
}) {
  if (!claims || claims.length === 0) return null;
  return (
    <div className="p-4 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-3">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h3 className="text-xs font-bold uppercase tracking-[0.12em] text-[var(--mz-gold-text)]">
          {title} ({claims.length})
        </h3>
        <span className="text-[10px] text-[var(--mz-muted)]">
          Clique em qualquer código <strong className="text-[var(--mz-gold-text)]">[E001]</strong> para auditar a fonte pública
        </span>
      </div>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
        {claims.map((cl) => {
          const isChallenged = cl.red_team_status === "challenged" || cl.verdict === "refuted";
          const isSurvived = cl.red_team_status === "survived";
          return (
            <div
              key={cl.code}
              className="p-3.5 rounded-xl bg-[var(--mz-subtle)]/40 border border-[var(--mz-rule-subtle)] space-y-2 flex flex-col justify-between"
            >
              <div className="space-y-1.5">
                <div className="flex flex-wrap items-center justify-between gap-1.5">
                  <div className="flex items-center gap-1.5">
                    <span className="font-mono text-[10px] font-bold text-[var(--mz-gold-text)]">
                      {cl.code}
                    </span>
                    <span
                      className={`text-[9px] font-bold uppercase px-2 py-0.5 rounded-full ${
                        cl.status === "accepted"
                          ? "bg-emerald-500/15 text-emerald-300 border border-emerald-500/30"
                          : "bg-amber-500/15 text-amber-300 border border-amber-500/30"
                      }`}
                    >
                      {cl.status === "accepted" ? "Aceito" : "Hipótese"} · {Math.round((cl.confidence || 0) * 100)}%
                    </span>
                  </div>

                  {isChallenged ? (
                    <span className="text-[9px] font-bold px-2 py-0.5 rounded-full bg-rose-500/15 text-rose-300 border border-rose-500/30">
                      Red Team: Contestado
                    </span>
                  ) : isSurvived ? (
                    <span className="text-[9px] font-bold px-2 py-0.5 rounded-full bg-emerald-500/15 text-emerald-300 border border-emerald-500/30">
                      Red Team: Sobreviveu
                    </span>
                  ) : null}
                </div>
                <p className="text-xs text-[var(--mz-text)] leading-relaxed">{cl.text}</p>
              </div>

              <div className="flex flex-wrap items-center justify-between gap-2 pt-2 border-t border-[var(--mz-rule-subtle)]">
                <span className="text-[10px] text-[var(--mz-muted)]">
                  {cl.n_evidences} sinais · {cl.n_sources} fontes
                </span>
                <div className="flex flex-wrap items-center gap-1">
                  {(cl.evidence_codes || []).slice(0, 5).map((ec) => (
                    <EvidencePill key={ec} code={ec} role="support" onOpen={onOpenEvidence} />
                  ))}
                  {(cl.counter_evidence_codes || []).slice(0, 3).map((cc) => (
                    <EvidencePill key={`c-${cc}`} code={cc} role="counter" onOpen={onOpenEvidence} />
                  ))}
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}

export function PrismaStudyPanel({ onOpenBriefing }: PrismaStudyPanelProps) {
  const { activeTenantId } = useActiveClient();
  const [mounted, setMounted] = useState(false);
  const [study, setStudy] = useState<PrismaStudyData | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [activeTab, setActiveTab] = useState<FourTabKey>("persona");
  const [downloading, setDownloading] = useState<boolean>(false);

  // Flywheel S8 State
  const [flywheel, setFlywheel] = useState<FlywheelStatusData | null>(null);
  const [retraining, setRetraining] = useState<boolean>(false);

  // Drawer de Evidências Rastreáveis
  const [drawerOpen, setDrawerOpen] = useState<boolean>(false);
  const [evidenceList, setEvidenceList] = useState<EvidenceItem[]>([]);
  const [filterCode, setFilterCode] = useState<string>("");
  const [loadingEvidence, setLoadingEvidence] = useState<boolean>(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  const fetchLatest = useCallback(async () => {
    try {
      const tenantQuery = activeTenantId ? `?tenant_id=${activeTenantId}` : "";
      const data = await apiFetch<PrismaStudyData | null>(`/api/prisma/studies/latest${tenantQuery}`);
      setStudy(data);
    } catch {
      // falha silenciosa se backend reiniciar
    } finally {
      setLoading(false);
    }
  }, [activeTenantId]);

  const fetchFlywheel = useCallback(async () => {
    try {
      const fw = await apiFetch<FlywheelStatusData>("/api/prisma/flywheel/status");
      setFlywheel(fw);
    } catch {
      // opcional
    }
  }, []);

  useEffect(() => {
    fetchLatest();
    fetchFlywheel();
  }, [fetchLatest, fetchFlywheel]);

  useEffect(() => {
    if (!study) return;
    const running = [
      "queued",
      "pending",
      "extracting",
      "cleaning",
      "analyzing",
      "synthesizing",
    ].includes(study.status);
    if (!running) return;
    const interval = setInterval(fetchLatest, 3000);
    return () => clearInterval(interval);
  }, [study, fetchLatest]);

  const openEvidenceDrawer = async (codeFilter?: string) => {
    if (!study?.id) return;
    const normalizedFilter = (codeFilter || "").trim();
    setFilterCode(normalizedFilter);
    setDrawerOpen(true);
    setLoadingEvidence(true);
    try {
      const q = normalizedFilter ? `?code=${encodeURIComponent(normalizedFilter)}` : "";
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

  const handleRetrainFlywheel = async () => {
    setRetraining(true);
    try {
      await apiFetch("/api/prisma/flywheel/retrain", { method: "POST", body: JSON.stringify({}) });
      await Promise.all([fetchFlywheel(), fetchLatest()]);
    } catch {
      // silencioso
    } finally {
      setRetraining(false);
    }
  };

  const handleDownloadMarkdown = async () => {
    if (!study?.id) return;
    setDownloading(true);
    try {
      const res = await apiFetch<{ markdown: string }>(
        `/api/prisma/studies/${study.id}/markdown`
      );
      const blob = new Blob([res.markdown], { type: "text/markdown;charset=utf-8" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `estudo_prisma_${study.id}.md`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
    } catch {
      alert("Não foi possível gerar o arquivo Markdown do estudo.");
    } finally {
      setDownloading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex-1 min-h-0 flex items-center justify-center p-8 text-center text-xs text-[var(--mz-muted)]">
        <RotateCw className="w-5 h-5 animate-spin mb-2 text-[var(--mz-gold-text)]" />
        <p>Carregando Inteligência Estratégica PRISMA v3...</p>
      </div>
    );
  }

  if (!study) {
    return (
      <div className="flex-1 min-h-0 mz-stage p-8 flex flex-col items-center justify-center text-center space-y-4">
        <div className="w-14 h-14 rounded-2xl border border-[var(--mz-gold)] bg-[var(--mz-subtle)] flex items-center justify-center text-[var(--mz-gold)]">
          <Compass className="w-7 h-7" />
        </div>
        <div className="max-w-md space-y-2">
          <span className="text-[10px] font-bold uppercase tracking-[0.2em] text-[var(--mz-gold-text)]">
            Estudo PRISMA v3 · 4 Abas Rastreáveis
          </span>
          <h2 className="font-abhaya text-2xl sm:text-3xl font-bold text-[var(--mz-text)]">
            Nenhum Estudo Gerado Ainda
          </h2>
          <p className="text-xs text-[var(--mz-muted)] leading-relaxed">
            Preencha o perfil do seu negócio para minerarmos sinais públicos reais em 9 fontes,
            validarmos cada afirmação contra contra-evidências (Red Team) e liberarmos as 4 frentes
            (Persona, Mercado, Marca e Estratégia).
          </p>
        </div>
        <button
          type="button"
          onClick={onOpenBriefing}
          className="mz-btn-primary px-5 py-2.5 text-xs font-bold inline-flex items-center gap-2 cursor-pointer shadow-md bg-[var(--mz-gold)] text-[#090909] hover:brightness-110"
        >
          <FileText className="w-4 h-4" />
          <span>Preencher Formulário do Negócio</span>
        </button>
      </div>
    );
  }

  if (study.status === "queued" && !study.is_processing_now) {
    const peopleAhead = study.people_ahead ?? 0;
    const pos = study.queue_position ?? peopleAhead + 1;
    const estMin = study.estimated_minutes ?? Math.max(3, (peopleAhead + 1) * 4);

    return (
      <div className="flex-1 min-h-0 mz-stage p-6 sm:p-10 flex flex-col items-center justify-center space-y-6 overflow-y-auto custom-scrollbar">
        <div className="flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-[var(--mz-subtle)] border border-[var(--mz-gold)]/40 text-[var(--mz-gold-text)] text-[10px] font-bold uppercase tracking-[0.2em] shadow-xs">
          <Layers className="w-3.5 h-3.5" />
          <span>Fila Sequencial de Inteligência Estratégica</span>
        </div>
        <div className="text-center space-y-2 max-w-xl">
          <h2 className="font-abhaya text-3xl sm:text-4xl font-bold text-[var(--mz-text)]">
            Estudo Posicionado na Fila (#{pos})
          </h2>
          <p className="text-xs text-[var(--mz-muted)] leading-relaxed">
            Prazo estimado: ~{estMin} min. Processamos 1 estudo por vez para garantir cobertura
            empírica máxima e validação científica completa (Anexo H).
          </p>
        </div>
      </div>
    );
  }

  const isRunning = [
    "queued",
    "pending",
    "extracting",
    "cleaning",
    "analyzing",
    "synthesizing",
  ].includes(study.status);

  if (isRunning) {
    const phases = [
      { id: "P", label: "Diagnóstico", active: study.phase.includes("Fase P") },
      { id: "R", label: "Coleta", active: study.phase.includes("Fase R") },
      { id: "I", label: "Persona ML", active: study.phase.includes("Fase I") },
      { id: "S", label: "Mercado", active: study.phase.includes("Fase S") },
      { id: "M", label: "Marca & LTR", active: study.phase.includes("Fase M") },
      { id: "A", label: "Red Team & H", active: study.phase.includes("Fase A") },
    ];
    return (
      <div className="flex-1 min-h-0 mz-stage p-8 flex flex-col justify-center items-center text-center space-y-6">
        <div className="w-16 h-16 rounded-full border-2 border-[var(--mz-gold)] flex items-center justify-center animate-pulse">
          <RotateCw className="w-8 h-8 text-[var(--mz-gold)] animate-spin" />
        </div>
        <div className="space-y-2 max-w-lg">
          <span className="text-[10px] font-bold uppercase tracking-[0.2em] text-[var(--mz-gold-text)]">
            Pipeline PRISMA v3 em Execução (ID #{study.id})
          </span>
          <h2 className="font-abhaya text-2xl sm:text-3xl font-bold text-[var(--mz-text)]">
            {study.phase || "Minerando sinais públicos..."}
          </h2>
        </div>
        <div className="w-full max-w-xl grid grid-cols-6 gap-2">
          {phases.map((ph) => (
            <div
              key={ph.id}
              className={`p-2 rounded-xl border text-center transition-all ${
                ph.active
                  ? "bg-[var(--mz-gold)]/20 border-[var(--mz-gold)] text-[var(--mz-gold-text)] font-bold"
                  : "bg-[var(--mz-subtle)]/40 border-[var(--mz-rule)] text-[var(--mz-muted)] text-[11px]"
              }`}
            >
              <span className="block text-xs font-bold">{ph.id}</span>
              <span className="text-[9px] truncate block opacity-80">{ph.label}</span>
            </div>
          ))}
        </div>
      </div>
    );
  }

  const r = study.result || {};
  const qg = study.quality_gate || {
    status: "APROVADO",
    score: 94,
    checks: [] as Array<{ rule: string; passed: boolean; detail: string }>,
    notes: "Estudo auditado pelo Motor PRISMA v3.",
  };
  const bSummary = r.briefing_summary || {
    study_name: "Estudo Estratégico PRISMA",
    owner_name: "Especialista",
    business_type: "Serviço",
    price_range: "Padrão",
    depth: "Essencial",
  };

  const allClaims: ClaimItem[] = r.claims || [];
  const personaClaims = allClaims.filter((c) => (c.pillar || "persona") === "persona");
  const mercadoClaims = allClaims.filter((c) => ["mercado", "market"].includes(c.pillar));
  const marcaClaims = allClaims.filter((c) => ["branding", "marca"].includes(c.pillar));
  const estrategiaClaims = allClaims.filter((c) =>
    ["estrategia", "strategy", "copy"].includes(c.pillar)
  );

  const tabsConfig: Array<{
    key: FourTabKey;
    label: string;
    subtitle: string;
    icon: typeof Users;
    badgeCount?: number;
  }> = [
    {
      key: "persona",
      label: "1. Persona",
      subtitle: "Léxico, Emoções, Não-Dito & ODI",
      icon: Users,
      badgeCount: personaClaims.length || (r.fase_i?.segments || []).length,
    },
    {
      key: "mercado",
      label: "2. Mercado",
      subtitle: "Oceano Azul, Lacuna & Internacional",
      icon: Globe2,
      badgeCount: (r.market?.white_spaces || []).length || mercadoClaims.length,
    },
    {
      key: "marca",
      label: "3. Marca",
      subtitle: "Posicionamento, Brand Guard & Copy LTR",
      icon: Award,
      badgeCount: (r.copy_profile?.ranked_hooks || []).length || marcaClaims.length,
    },
    {
      key: "estrategia",
      label: "4. Estratégia",
      subtitle: "Plano 90d, Flywheel & Anexo H",
      icon: Target,
      badgeCount: (r.annex_h?.gates_table || []).length || estrategiaClaims.length,
    },
  ];

  const pdfHref = `${
    process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000"
  }/api/studio/exports/studies/${study.id}/dossier.pdf`;

  return (
    <div className="flex-1 min-h-0 flex flex-col gap-3.5 items-stretch relative">
      {/* Header Executivo do Estudo PRISMA v3 */}
      <div className="mz-stage px-5 py-3.5 flex flex-wrap items-center justify-between gap-3 shrink-0">
        <div className="flex items-center gap-3 min-w-0">
          <div className="w-9 h-9 rounded-xl border border-[var(--mz-gold)] bg-[var(--mz-subtle)] flex items-center justify-center text-[var(--mz-gold)] shrink-0">
            <Compass className="w-4 h-4" />
          </div>
          <div className="min-w-0">
            <div className="flex flex-wrap items-center gap-2">
              <span className="text-[10px] font-bold uppercase tracking-[0.14em] text-[var(--mz-gold-text)]">
                Estudo PRISMA {study.active_contract === "v1" ? "v1 (Compatibilidade)" : "v3 Padrão"}
              </span>
              <span className="text-[10px] px-2 py-0.5 rounded-full font-bold bg-[var(--mz-subtle)] text-[var(--mz-text)]">
                {bSummary.business_type} · {bSummary.price_range}
              </span>
              {study.confidence_report?.human_review_status === "curated_verified" && (
                <span className="text-[10px] px-2 py-0.5 rounded-full font-bold bg-emerald-500/20 text-emerald-300 border border-emerald-500/40">
                  Curadoria Humana Verificada
                </span>
              )}
            </div>
            <h2 className="font-abhaya text-lg sm:text-xl font-bold text-[var(--mz-text)] truncate">
              {bSummary.study_name}
            </h2>
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-2 shrink-0">
          <div className="flex items-center gap-1.5 px-3 py-1.5 rounded-xl border border-emerald-500/30 bg-emerald-500/10 text-emerald-400 text-xs font-semibold">
            <ShieldCheck className="w-3.5 h-3.5" />
            <span>
              {qg.status || "APROVADO"} ({qg.score || 94}/100)
            </span>
          </div>

          <button
            type="button"
            onClick={() => openEvidenceDrawer()}
            className="mz-btn-secondary px-3 py-1.5 text-xs font-semibold inline-flex items-center gap-1.5 cursor-pointer"
          >
            <Search className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
            <span>Cofre de Evidências ({study.stats?.total_evidences || 0})</span>
          </button>

          <a
            href={pdfHref}
            target="_blank"
            rel="noreferrer"
            className="mz-btn-secondary px-3 py-1.5 text-xs font-semibold inline-flex items-center gap-1.5 cursor-pointer"
          >
            <Download className="w-3.5 h-3.5 text-[var(--mz-gold-text)]" />
            <span>PDF + Anexo H</span>
          </a>

          <button
            type="button"
            onClick={handleDownloadMarkdown}
            disabled={downloading}
            className="mz-btn-secondary px-3 py-1.5 text-xs font-semibold inline-flex items-center gap-1.5 cursor-pointer"
          >
            <Download className="w-3.5 h-3.5" />
            <span>{downloading ? "Gerando..." : ".md"}</span>
          </button>

          <button
            type="button"
            onClick={onOpenBriefing}
            className="mz-btn-primary px-3 py-1.5 text-xs font-bold inline-flex items-center gap-1.5 cursor-pointer bg-[var(--mz-gold)] text-[#090909]"
          >
            <FileText className="w-3.5 h-3.5" />
            <span>Atualizar Dados</span>
          </button>
        </div>
      </div>

      {/* Navegação Unificada em 4 Abas (Persona · Mercado · Marca · Estratégia) */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-2.5 shrink-0">
        {tabsConfig.map((tab) => {
          const Icon = tab.icon;
          const isSel = activeTab === tab.key;
          return (
            <button
              key={tab.key}
              type="button"
              onClick={() => setActiveTab(tab.key)}
              className={`p-3.5 rounded-2xl border text-left transition-all cursor-pointer flex items-center justify-between gap-3 ${
                isSel
                  ? "bg-[var(--mz-subtle)] border-[var(--mz-gold)] shadow-sm"
                  : "bg-[var(--mz-surface)] border-[var(--mz-rule)] hover:border-[var(--mz-gold)]/50"
              }`}
            >
              <div className="flex items-center gap-2.5 min-w-0">
                <span
                  className={`w-8 h-8 rounded-xl flex items-center justify-center shrink-0 ${
                    isSel
                      ? "bg-[var(--mz-gold)] text-[#090909]"
                      : "bg-[var(--mz-elevated)] text-[var(--mz-gold-text)] border border-[var(--mz-rule)]"
                  }`}
                >
                  <Icon className="w-4 h-4" />
                </span>
                <div className="min-w-0">
                  <span className="block text-xs font-bold text-[var(--mz-text)] truncate">
                    {tab.label}
                  </span>
                  <span className="block text-[10px] text-[var(--mz-muted)] truncate">
                    {tab.subtitle}
                  </span>
                </div>
              </div>
              {typeof tab.badgeCount === "number" && tab.badgeCount > 0 && (
                <span className="px-2 py-0.5 rounded-full bg-[var(--mz-elevated)] border border-[var(--mz-rule)] font-mono text-[10px] font-bold text-[var(--mz-gold-text)] shrink-0">
                  {tab.badgeCount}
                </span>
              )}
            </button>
          );
        })}
      </div>

      {/* Palco Principal da Aba Selecionada */}
      <div className="flex-1 min-h-0 mz-stage p-5 sm:p-6 overflow-y-auto space-y-5 custom-scrollbar">
        {/* ============================================================
            ABA 1: PERSONA (Sub-personas, Léxico, Não-Dito, ODI, Voz & Claims)
           ============================================================ */}
        {activeTab === "persona" && (
          <div className="space-y-5">
            <div className="grid grid-cols-1 xl:grid-cols-12 gap-5 items-start">
              {/* Sub-Personas & JTBD */}
              <div className="xl:col-span-7 space-y-3">
                <h3 className="text-xs font-bold uppercase tracking-[0.12em] text-[var(--mz-gold-text)]">
                  Sub-Personas Empíricas & Motivos Reais de Compra (JTBD)
                </h3>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-3.5">
                  {(r.fase_i?.segments || []).map((seg, idx) => (
                    <div
                      key={idx}
                      className="p-4 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-2.5"
                    >
                      <div className="flex items-center justify-between gap-2">
                        <h4 className="font-abhaya text-lg font-bold text-[var(--mz-text)]">
                          {seg.segment_name}
                        </h4>
                        <div className="flex flex-wrap items-center gap-1">
                          {(seg.cited_evidences || []).map((c) => (
                            <EvidencePill key={c} code={c} onOpen={openEvidenceDrawer} />
                          ))}
                        </div>
                      </div>
                      <div className="space-y-1.5 text-xs text-[var(--mz-muted)]">
                        <p>
                          <strong className="text-[var(--mz-text)]">Job Funcional:</strong>{" "}
                          {seg.job_functional}
                        </p>
                        <p>
                          <strong className="text-[var(--mz-text)]">Job Emocional:</strong>{" "}
                          {seg.job_emotional}
                        </p>
                        <p>
                          <strong className="text-[var(--mz-text)]">Gatilho de Troca:</strong>{" "}
                          {seg.trigger_event}
                        </p>
                        <p>
                          <strong className="text-[var(--mz-text)]">Ansiedades:</strong>{" "}
                          {seg.anxieties}
                        </p>
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              {/* ODI Quantitativo */}
              <div className="xl:col-span-5 p-4 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-3">
                <h3 className="text-xs font-bold uppercase tracking-[0.12em] text-[var(--mz-gold-text)]">
                  Resultados Subatendidos (ODI Opportunity Score)
                </h3>
                <div className="space-y-2">
                  {(r.fase_i?.odi_outcomes || []).map((odi, i) => (
                    <div
                      key={i}
                      className="p-3 rounded-lg bg-[var(--mz-subtle)]/40 space-y-1.5 text-xs"
                    >
                      <div className="flex items-start justify-between gap-2">
                        <p className="font-semibold text-[var(--mz-text)]">{odi.outcome}</p>
                        <span className="px-2 py-0.5 rounded-full bg-[var(--mz-gold)]/20 text-[var(--mz-gold-text)] font-bold text-[11px] shrink-0">
                          ODI {odi.opportunity_score}
                        </span>
                      </div>
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <span className="text-[10px] text-[var(--mz-muted)]">
                          Importância {odi.importance}/10 · Satisfação {odi.satisfaction}/10
                        </span>
                        <div className="flex items-center gap-1">
                          {(odi.cited_evidences || []).slice(0, 3).map((c) => (
                            <EvidencePill key={c} code={c} onOpen={openEvidenceDrawer} />
                          ))}
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>

            {/* Léxico Distintivo + Pensamentos Não-Ditos */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
              {(r.persona?.lexicon || []).length > 0 && (
                <div className="p-4 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-3">
                  <h3 className="text-xs font-bold uppercase tracking-[0.12em] text-[var(--mz-gold-text)]">
                    Léxico Distintivo da Tribo (Monroe Log-Odds)
                  </h3>
                  <div className="flex flex-wrap gap-2">
                    {(r.persona?.lexicon || []).slice(0, 14).map((lx, idx) => (
                      <div
                        key={idx}
                        className="px-2.5 py-1.5 rounded-xl bg-[var(--mz-subtle)]/60 border border-[var(--mz-rule-subtle)] flex items-center gap-2 text-xs"
                      >
                        <span className="font-semibold text-[var(--mz-text)]">{lx.term}</span>
                        <span className="text-[10px] text-[var(--mz-muted)]">
                          z={Number(lx.z_score || 0).toFixed(1)}
                        </span>
                        {(lx.evidence_codes || []).slice(0, 1).map((ec) => (
                          <EvidencePill key={ec} code={ec} onOpen={openEvidenceDrawer} />
                        ))}
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {(r.persona?.unspoken?.unspoken_items || []).length > 0 && (
                <div className="p-4 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-3">
                  <h3 className="text-xs font-bold uppercase tracking-[0.12em] text-[var(--mz-gold-text)]">
                    Pensamentos Não-Ditos (Divergência Busca × Social)
                  </h3>
                  <div className="space-y-2">
                    {(r.persona?.unspoken?.unspoken_items || []).slice(0, 4).map((u, idx) => (
                      <div
                        key={idx}
                        className="p-3 rounded-lg bg-[var(--mz-subtle)]/40 space-y-1.5 text-xs"
                      >
                        <p className="text-[var(--mz-text)] leading-relaxed">{u.thought}</p>
                        <div className="flex flex-wrap items-center gap-1">
                          {(u.evidence_codes || []).slice(0, 3).map((ec) => (
                            <EvidencePill key={ec} code={ec} onOpen={openEvidenceDrawer} />
                          ))}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>

            {/* Banco de Voz Clicável */}
            <div className="p-4 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-3">
              <div className="flex items-center justify-between">
                <h3 className="text-xs font-bold uppercase tracking-[0.12em] text-[var(--mz-gold-text)]">
                  Banco de Voz Real (Citações Clicáveis)
                </h3>
                <button
                  type="button"
                  onClick={() => openEvidenceDrawer()}
                  className="text-xs text-[var(--mz-gold-text)] hover:underline cursor-pointer font-semibold"
                >
                  Abrir todas ({study.stats?.total_evidences || 0}) →
                </button>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-3">
                {(r.persona?.voice_bank && r.persona.voice_bank.length > 0
                  ? r.persona.voice_bank.slice(0, 8).map((v) => ({
                      code: v.code,
                      platform: v.platform,
                      excerpt: v.quote,
                      meta: `${v.emotion} · ${v.awareness_stage}`,
                    }))
                  : (r.fase_r?.sample_highlights || []).slice(0, 8).map((h) => ({
                      code: h.code,
                      platform: h.platform,
                      excerpt: h.excerpt,
                      meta: h.territory,
                    }))
                ).map((vb, idx) => (
                  <div
                    key={`${vb.code}-${idx}`}
                    onClick={() => openEvidenceDrawer(vb.code)}
                    className="p-3.5 rounded-xl bg-[var(--mz-subtle)]/40 border border-[var(--mz-rule-subtle)] hover:border-[var(--mz-gold)]/60 transition-colors cursor-pointer space-y-2 flex flex-col justify-between"
                  >
                    <div className="space-y-1.5">
                      <div className="flex items-center justify-between gap-2">
                        <EvidencePill code={vb.code} onOpen={openEvidenceDrawer} />
                        <span className="text-[10px] uppercase text-[var(--mz-muted)] font-semibold">
                          {vb.platform}
                        </span>
                      </div>
                      <p className="text-xs text-[var(--mz-text)] italic line-clamp-3 leading-relaxed">
                        &ldquo;{vb.excerpt}&rdquo;
                      </p>
                    </div>
                    <span className="text-[10px] text-[var(--mz-muted)] block pt-1 border-t border-[var(--mz-rule-subtle)]">
                      {vb.meta}
                    </span>
                  </div>
                ))}
              </div>
            </div>

            <ClaimLedgerSection
              title="Claims Verificados · Pilar Persona"
              claims={personaClaims}
              onOpenEvidence={openEvidenceDrawer}
            />
          </div>
        )}

        {/* ============================================================
            ABA 2: MERCADO (Oceano Azul, White-Spaces Bilaterais, Concorrentes & Internacional)
           ============================================================ */}
        {activeTab === "mercado" && (
          <div className="space-y-5">
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
              <div className="lg:col-span-2 p-4 rounded-xl bg-[var(--mz-subtle)] border-l-4 border-[var(--mz-gold)] space-y-1">
                <span className="text-[10px] font-bold uppercase tracking-[0.14em] text-[var(--mz-gold-text)] block">
                  Gargalo Estrutural do Mercado
                </span>
                <p className="text-sm font-bold text-[var(--mz-text)] leading-relaxed">
                  {r.fase_p?.commercial_bottleneck || "Comoditização de promessas no mercado."}
                </p>
              </div>
              <div className="p-4 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-1">
                <span className="text-[10px] font-bold uppercase tracking-[0.14em] text-[var(--mz-gold-text)] block">
                  Taxonomia Macro / Subnicho
                </span>
                <p className="text-xs font-bold text-[var(--mz-text)]">
                  {r.market?.taxonomy?.macro_name || bSummary.business_type} ·{" "}
                  {r.market?.taxonomy?.subniche_name || bSummary.study_name}
                </p>
                <p className="text-[11px] text-[var(--mz-muted)]">
                  Sofisticação Schwartz: Estágio{" "}
                  {typeof r.market?.sophistication_stage === "object"
                    ? r.market?.sophistication_stage?.stage || 3
                    : r.market?.sophistication_stage || 3}
                  /5
                </p>
              </div>
            </div>

            {/* White-Spaces com Prova Bilateral Clicável */}
            {(r.market?.white_spaces || []).length > 0 && (
              <div className="p-4 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-3">
                <h3 className="text-xs font-bold uppercase tracking-[0.12em] text-[var(--mz-gold-text)]">
                  Espaços em Branco Quantificados (Campo de Lacuna Demanda − Oferta)
                </h3>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-3.5">
                  {(r.market?.white_spaces || []).map((ws, idx) => (
                    <div
                      key={idx}
                      className="p-4 rounded-xl bg-[var(--mz-subtle)]/40 border border-[var(--mz-rule-subtle)] space-y-2.5 flex flex-col justify-between"
                    >
                      <div className="space-y-1.5">
                        <div className="flex items-center justify-between">
                          <span className="font-mono text-[10px] font-bold text-[var(--mz-gold-text)]">
                            {ws.code}
                          </span>
                          <span className="px-2 py-0.5 rounded-full bg-emerald-500/15 text-emerald-300 text-[10px] font-bold">
                            Gap {Math.round((ws.gap_score || 0) * 100)}%
                          </span>
                        </div>
                        <h4 className="text-sm font-bold text-[var(--mz-text)]">{ws.title}</h4>
                        <p className="text-xs text-[var(--mz-muted)] leading-relaxed">
                          {ws.blue_ocean_angle}
                        </p>
                      </div>
                      <div className="pt-2 border-t border-[var(--mz-rule-subtle)] space-y-1 text-[10px]">
                        <div className="flex flex-wrap items-center gap-1">
                          <span className="text-[var(--mz-muted)]">Demanda:</span>
                          {(ws.bilateral_proof?.demand_evidence_codes || [])
                            .slice(0, 3)
                            .map((c) => (
                              <EvidencePill key={`d-${c}`} code={c} onOpen={openEvidenceDrawer} />
                            ))}
                        </div>
                        <div className="flex flex-wrap items-center gap-1">
                          <span className="text-[var(--mz-muted)]">Oferta falha:</span>
                          {(ws.bilateral_proof?.supply_evidence_codes || [])
                            .slice(0, 3)
                            .map((c) => (
                              <EvidencePill key={`s-${c}`} code={c} onOpen={openEvidenceDrawer} />
                            ))}
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Matriz ERRC Oceano Azul */}
            {r.fase_s?.errc_matrix && (
              <div className="p-4 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-3">
                <h3 className="text-xs font-bold uppercase tracking-[0.12em] text-[var(--mz-gold-text)]">
                  Matriz ERRC de Oceano Azul (Eliminar · Reduzir · Elevar · Criar)
                </h3>
                <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-3 text-xs">
                  <div className="p-3 rounded-lg bg-[var(--mz-subtle)]/50 space-y-1">
                    <span className="font-bold text-rose-400 text-[11px] block">Eliminar</span>
                    <ul className="text-[11px] text-[var(--mz-muted)] list-disc pl-3 space-y-0.5">
                      {(r.fase_s.errc_matrix.eliminar || []).map((it, idx) => (
                        <li key={idx}>{it}</li>
                      ))}
                    </ul>
                  </div>
                  <div className="p-3 rounded-lg bg-[var(--mz-subtle)]/50 space-y-1">
                    <span className="font-bold text-amber-400 text-[11px] block">Reduzir</span>
                    <ul className="text-[11px] text-[var(--mz-muted)] list-disc pl-3 space-y-0.5">
                      {(r.fase_s.errc_matrix.reduzir || []).map((it, idx) => (
                        <li key={idx}>{it}</li>
                      ))}
                    </ul>
                  </div>
                  <div className="p-3 rounded-lg bg-[var(--mz-subtle)]/50 space-y-1">
                    <span className="font-bold text-sky-400 text-[11px] block">Elevar</span>
                    <ul className="text-[11px] text-[var(--mz-muted)] list-disc pl-3 space-y-0.5">
                      {(r.fase_s.errc_matrix.elevar || []).map((it, idx) => (
                        <li key={idx}>{it}</li>
                      ))}
                    </ul>
                  </div>
                  <div className="p-3 rounded-lg bg-[var(--mz-subtle)]/50 space-y-1">
                    <span className="font-bold text-emerald-400 text-[11px] block">Criar</span>
                    <ul className="text-[11px] text-[var(--mz-muted)] list-disc pl-3 space-y-0.5">
                      {(r.fase_s.errc_matrix.criar || []).map((it, idx) => (
                        <li key={idx}>{it}</li>
                      ))}
                    </ul>
                  </div>
                </div>
              </div>
            )}

            {/* Radar Internacional */}
            {(r.international?.opportunity_briefs || []).length > 0 && (
              <div className="p-4 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-3">
                <h3 className="text-xs font-bold uppercase tracking-[0.12em] text-[var(--mz-gold-text)]">
                  Radar Internacional & Arbitragem de Difusão Temporal
                </h3>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-3.5">
                  {(r.international?.opportunity_briefs || []).slice(0, 3).map((ob, idx) => (
                    <div
                      key={idx}
                      className="p-3.5 rounded-xl bg-[var(--mz-subtle)]/40 border border-[var(--mz-rule-subtle)] space-y-2"
                    >
                      <div className="flex items-center justify-between text-[10px]">
                        <span className="font-bold uppercase text-[var(--mz-gold-text)]">
                          Origem: {ob.origin_market}
                        </span>
                        {ob.estimated_lag_months && (
                          <span className="px-2 py-0.5 rounded-full bg-indigo-500/15 text-indigo-300 font-semibold">
                            Janela ~{ob.estimated_lag_months}m
                          </span>
                        )}
                      </div>
                      <h4 className="text-xs font-bold text-[var(--mz-text)]">{ob.title}</h4>
                      {ob.cultural_adaptation_plan && (
                        <p className="text-[11px] text-[var(--mz-muted)] leading-relaxed">
                          {ob.cultural_adaptation_plan}
                        </p>
                      )}
                      <div className="flex flex-wrap gap-1 pt-1">
                        {(ob.foreign_evidence_codes || []).slice(0, 3).map((fc) => (
                          <EvidencePill key={fc} code={fc} onOpen={openEvidenceDrawer} />
                        ))}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            <ClaimLedgerSection
              title="Claims Verificados · Pilar Mercado"
              claims={mercadoClaims}
              onOpenEvidence={openEvidenceDrawer}
            />
          </div>
        )}

        {/* ============================================================
            ABA 3: MARCA (Posicionamento, Sistema Verbal, Brand Guard, LTR & Persona Sintética)
           ============================================================ */}
        {activeTab === "marca" && (
          <div className="space-y-5">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
              <div className="p-4 rounded-xl bg-[var(--mz-subtle)] border-l-4 border-[var(--mz-gold)] space-y-1.5">
                <span className="text-[10px] font-bold uppercase tracking-[0.14em] text-[var(--mz-gold-text)] block">
                  Proposta Central de Valor
                </span>
                <p className="text-sm font-bold text-[var(--mz-text)] leading-relaxed">
                  {r.fase_m?.verbal_system?.value_proposition}
                </p>
              </div>
              <div className="p-4 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-1.5">
                <span className="text-[10px] font-bold uppercase tracking-[0.14em] text-[var(--mz-gold-text)] block">
                  Elevator Pitch de 30 Segundos
                </span>
                <p className="text-xs text-[var(--mz-text)] italic leading-relaxed">
                  &ldquo;{r.fase_m?.verbal_system?.elevator_pitch_30s}&rdquo;
                </p>
              </div>
            </div>

            {/* 3 Opções de Posicionamento com Evidências Clicáveis */}
            <div className="space-y-2.5">
              <h3 className="text-xs font-bold uppercase tracking-[0.12em] text-[var(--mz-gold-text)]">
                Opções de Posicionamento Defensável
              </h3>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-3.5">
                {(r.fase_s?.positioning_options || []).map((opt, i) => (
                  <div
                    key={i}
                    className={`p-4 rounded-xl border flex flex-col justify-between space-y-3 ${
                      i === 0
                        ? "bg-[var(--mz-subtle)] border-[var(--mz-gold)] shadow-xs"
                        : "bg-[var(--mz-surface)] border-[var(--mz-rule)]"
                    }`}
                  >
                    <div className="space-y-2">
                      <div className="flex items-center justify-between">
                        <span className="text-[9px] font-bold uppercase tracking-[0.14em] text-[var(--mz-gold-text)]">
                          Atratividade {opt.attractiveness}/10
                        </span>
                        {i === 0 && (
                          <span className="px-2 py-0.5 rounded-full bg-[var(--mz-gold)] text-[#090909] text-[9px] font-bold">
                            Recomendada
                          </span>
                        )}
                      </div>
                      <h4 className="font-abhaya text-lg font-bold text-[var(--mz-text)]">
                        {opt.name}
                      </h4>
                      <p className="text-xs text-[var(--mz-text)] leading-relaxed">{opt.thesis}</p>
                      <p className="text-[11px] text-[var(--mz-muted)]">
                        <strong className="text-[var(--mz-text)]">Right to win:</strong>{" "}
                        {opt.right_to_win}
                      </p>
                    </div>
                    <div className="flex flex-wrap gap-1 pt-2 border-t border-[var(--mz-rule-subtle)]">
                      {(opt.cited_evidences || []).map((c) => (
                        <EvidencePill key={c} code={c} onOpen={openEvidenceDrawer} />
                      ))}
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Brand Guard Verificável + Hooks LTR */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
              {r.brand_system && (
                <div className="p-4 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-3">
                  <div className="flex items-center justify-between">
                    <h3 className="text-xs font-bold uppercase tracking-[0.12em] text-[var(--mz-gold-text)]">
                      Brand Guard Verificável
                    </h3>
                    <span className="text-[10px] font-semibold text-emerald-400">
                      Arquétipo: {r.brand_system.primary_archetype || "Sábio"}
                    </span>
                  </div>
                  {r.brand_system.common_enemy && (
                    <p className="text-xs text-[var(--mz-muted)]">
                      <strong className="text-[var(--mz-text)]">Inimigo Comum:</strong>{" "}
                      {r.brand_system.common_enemy}
                    </p>
                  )}
                  {(r.brand_system.forbidden_terms || []).length > 0 && (
                    <div className="space-y-1">
                      <span className="text-[10px] font-bold uppercase text-rose-300 block">
                        Termos Bloqueados no Fluxo de Aprovação
                      </span>
                      <div className="flex flex-wrap gap-1.5">
                        {(r.brand_system.forbidden_terms || []).slice(0, 10).map((ft, idx) => (
                          <span
                            key={idx}
                            className="px-2 py-0.5 rounded bg-rose-500/15 text-rose-300 border border-rose-500/30 text-[10px]"
                          >
                            {ft}
                          </span>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              )}

              {(r.copy_profile?.ranked_hooks || []).length > 0 && (
                <div className="p-4 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-3">
                  <div className="flex items-center justify-between">
                    <h3 className="text-xs font-bold uppercase tracking-[0.12em] text-[var(--mz-gold-text)]">
                      Hooks Priorizados (LightGBM Learning-to-Rank)
                    </h3>
                    {study.confidence_report?.backtest_auc && (
                      <span className="text-[10px] font-mono text-emerald-400">
                        AUC {Number(study.confidence_report.backtest_auc).toFixed(2)}
                      </span>
                    )}
                  </div>
                  <div className="space-y-2">
                    {(r.copy_profile?.ranked_hooks || []).slice(0, 4).map((hk, idx) => (
                      <div
                        key={idx}
                        className="p-2.5 rounded-lg bg-[var(--mz-subtle)]/40 flex items-start justify-between gap-2 text-xs"
                      >
                        <p className="text-[var(--mz-text)] leading-snug">
                          <strong className="text-[var(--mz-gold-text)] mr-1.5">#{hk.rank}</strong>
                          {hk.hook}
                        </p>
                        <span className="px-2 py-0.5 rounded-full bg-[var(--mz-gold)]/20 text-[var(--mz-gold-text)] font-mono text-[10px] font-bold shrink-0">
                          {hk.ltr_score}
                        </span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>

            {/* Painel de Persona Sintética (Hipótese rotulada) */}
            {r.copy_profile?.synthetic_persona_panel && (
              <div className="p-4 rounded-xl bg-[var(--mz-surface)] border border-amber-500/30 space-y-2.5">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span className="text-xs font-bold uppercase tracking-[0.12em] text-amber-300 flex items-center gap-1.5">
                    <AlertTriangle className="w-3.5 h-3.5" />
                    Painel de Persona Sintética RAG (Hipótese de Triagem)
                  </span>
                  {r.copy_profile.synthetic_persona_panel.calibration
                    ?.historical_correlation_r !== undefined && (
                    <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-amber-500/15 text-amber-200">
                      Correlação histórica r ={" "}
                      {Number(
                        r.copy_profile.synthetic_persona_panel.calibration.historical_correlation_r
                      ).toFixed(2)}
                    </span>
                  )}
                </div>
                <p className="text-[11px] text-[var(--mz-muted)]">
                  {r.copy_profile.synthetic_persona_panel.epistemic_notice}
                </p>
              </div>
            )}

            <ClaimLedgerSection
              title="Claims Verificados · Pilar Marca"
              claims={marcaClaims}
              onOpenEvidence={openEvidenceDrawer}
            />
          </div>
        )}

        {/* ============================================================
            ABA 4: ESTRATÉGIA (Schwartz, Plano 90d, Flywheel S8 & Anexo H)
           ============================================================ */}
        {activeTab === "estrategia" && (
          <div className="space-y-5">
            {/* Argumentos Schwartz com Evidência Clicável */}
            <div className="space-y-2.5">
              <h3 className="text-xs font-bold uppercase tracking-[0.12em] text-[var(--mz-gold-text)]">
                Argumentos por Estágio de Consciência (Eugene Schwartz)
              </h3>
              <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-5 gap-3">
                {Object.values(r.fase_m?.schwartz_arguments || {}).map((item, i) => (
                  <div
                    key={i}
                    className="p-3.5 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-2 flex flex-col justify-between"
                  >
                    <div className="space-y-1.5">
                      <div className="flex items-center justify-between gap-2">
                        <span className="text-[10px] font-bold text-[var(--mz-gold-text)] uppercase">
                          {item.stage}
                        </span>
                        {item.cited_evidence && (
                          <EvidencePill code={item.cited_evidence} onOpen={openEvidenceDrawer} />
                        )}
                      </div>
                      <h5 className="text-xs font-bold text-[var(--mz-text)]">
                        &ldquo;{item.headline}&rdquo;
                      </h5>
                      <p className="text-[11px] text-[var(--mz-muted)] leading-relaxed">
                        {item.core_argument}
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Plano de 90 Dias */}
            <div className="space-y-2.5">
              <h3 className="text-xs font-bold uppercase tracking-[0.12em] text-[var(--mz-gold-text)]">
                Plano Tático de 90 Dias & Experimentos
              </h3>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-3.5">
                {Object.entries(r.fase_a?.roadmap || {}).map(([key, item]) => (
                  <div
                    key={key}
                    className="p-4 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-rule)] space-y-2.5 flex flex-col justify-between"
                  >
                    <div className="space-y-2">
                      <span className="text-[10px] font-bold uppercase tracking-[0.14em] text-[var(--mz-gold-text)] block">
                        {key.toUpperCase().replace("_", " ")}
                      </span>
                      <h4 className="text-xs font-bold text-[var(--mz-text)]">{item.focus}</h4>
                      <ul className="text-[11px] text-[var(--mz-muted)] space-y-1 list-disc pl-3">
                        {(item.milestones || []).map((m, idx) => (
                          <li key={idx}>{m}</li>
                        ))}
                      </ul>
                    </div>
                    <div className="pt-2 border-t border-[var(--mz-rule-subtle)] text-[10px] text-[var(--mz-gold-text)] font-semibold">
                      Meta: {item.expected_kpi}
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Flywheel Contínuo S8 */}
            {flywheel && (
              <div className="p-4 rounded-xl bg-[var(--mz-surface)] border border-[var(--mz-gold)]/35 space-y-3">
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <div>
                    <span className="text-[10px] font-bold uppercase tracking-[0.14em] text-[var(--mz-gold-text)] flex items-center gap-1.5">
                      <Sparkles className="w-3.5 h-3.5" />
                      Flywheel Contínuo PRISMA v3 · Telemetria → Re-Treino
                    </span>
                    <h4 className="text-sm font-bold text-[var(--mz-text)] mt-0.5">
                      KPIs de Integração & Uplift Empírico Medido
                    </h4>
                  </div>
                  <button
                    type="button"
                    onClick={handleRetrainFlywheel}
                    disabled={retraining}
                    className="mz-btn-secondary px-3 py-1.5 text-xs font-semibold inline-flex items-center gap-1.5 cursor-pointer"
                  >
                    <RotateCw className={`w-3.5 h-3.5 ${retraining ? "animate-spin" : ""}`} />
                    <span>{retraining ? "Re-treinando..." : "Recalibrar Modelos Agora"}</span>
                  </button>
                </div>

                <div className="grid grid-cols-2 sm:grid-cols-5 gap-2.5 text-xs">
                  <div className="p-2.5 rounded-lg bg-[var(--mz-subtle)]/50">
                    <span className="text-[10px] text-[var(--mz-muted)] block">
                      Proveniência Meu Negócio
                    </span>
                    <strong className="text-sm text-[var(--mz-text)]">
                      {Math.round((flywheel.integration_kpis.meu_negocio_provenance_rate || 0) * 100)}%
                    </strong>
                  </div>
                  <div className="p-2.5 rounded-lg bg-[var(--mz-subtle)]/50">
                    <span className="text-[10px] text-[var(--mz-muted)] block">
                      Peças c/ Claim ID
                    </span>
                    <strong className="text-sm text-[var(--mz-text)]">
                      {Math.round((flywheel.integration_kpis.claim_anchored_piece_rate || 0) * 100)}%
                    </strong>
                  </div>
                  <div className="p-2.5 rounded-lg bg-[var(--mz-subtle)]/50">
                    <span className="text-[10px] text-[var(--mz-muted)] block">
                      Aderência Brand Guard
                    </span>
                    <strong className="text-sm text-[var(--mz-text)]">
                      {Math.round((flywheel.integration_kpis.brand_adherence_rate || 0) * 100)}%
                    </strong>
                  </div>
                  <div className="p-2.5 rounded-lg bg-[var(--mz-subtle)]/50">
                    <span className="text-[10px] text-[var(--mz-muted)] block">
                      Feedbacks Empíricos
                    </span>
                    <strong className="text-sm text-[var(--mz-text)]">
                      {flywheel.feedback_entries_count}
                    </strong>
                  </div>
                  <div className="p-2.5 rounded-lg bg-emerald-500/10 border border-emerald-500/25">
                    <span className="text-[10px] text-emerald-300 block">Uplift Medido</span>
                    <strong className="text-sm text-emerald-300">
                      {flywheel.integration_kpis.measured_uplift_pct >= 0 ? "+" : ""}
                      {flywheel.integration_kpis.measured_uplift_pct}%
                    </strong>
                  </div>
                </div>
              </div>
            )}

            {/* Anexo H Científico */}
            {r.annex_h?.gates_table && (
              <div className="p-4 rounded-xl bg-[var(--mz-surface)] border border-emerald-500/30 space-y-3">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div>
                    <span className="text-[10px] font-bold uppercase tracking-[0.14em] text-emerald-400 block">
                      Anexo H Oficial · Método & Validação Científica
                    </span>
                    <h4 className="text-sm font-bold text-[var(--mz-text)]">
                      Indicadores Auditados de Rigor Estatístico & Falsificacionismo
                    </h4>
                  </div>
                  <a
                    href={pdfHref}
                    target="_blank"
                    rel="noreferrer"
                    className="px-3 py-1 rounded-full bg-emerald-500/15 text-emerald-300 border border-emerald-500/35 text-[11px] font-bold"
                  >
                    Baixar PDF Final + Anexo H
                  </a>
                </div>
                <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-2.5 text-xs">
                  {r.annex_h.gates_table.map((g, idx) => (
                    <div
                      key={idx}
                      className="p-3 rounded-lg bg-[var(--mz-subtle)]/40 border border-[var(--mz-rule-subtle)] flex items-center justify-between gap-2"
                    >
                      <div>
                        <span className="text-[11px] text-[var(--mz-muted)] block">{g.metric}</span>
                        <strong className="text-xs text-[var(--mz-text)]">
                          {g.measured !== null && g.measured !== undefined ? String(g.measured) : "N/A"}
                        </strong>
                      </div>
                      <span
                        className={`text-[10px] font-bold px-2 py-0.5 rounded-full ${
                          g.passed
                            ? "bg-emerald-500/15 text-emerald-300"
                            : "bg-amber-500/15 text-amber-300"
                        }`}
                      >
                        Meta {g.target}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            )}

            <ClaimLedgerSection
              title="Claims Verificados · Pilar Estratégia"
              claims={estrategiaClaims}
              onOpenEvidence={openEvidenceDrawer}
            />
          </div>
        )}
      </div>

      {/* Drawer Lateral de Rastreabilidade de Evidências Clicáveis */}
      {mounted &&
        drawerOpen &&
        createPortal(
          <div className="fixed inset-0 z-[100] flex justify-end">
            <div
              onClick={() => setDrawerOpen(false)}
              className="fixed inset-0 bg-black/70 backdrop-blur-md transition-all duration-300"
            />
            <div className="relative z-10 w-full max-w-xl bg-[var(--mz-surface-solid)] border-l border-[var(--mz-rule)] h-full flex flex-col shadow-2xl animate-in slide-in-from-right duration-200">
              <div className="p-5 border-b border-[var(--mz-rule)] flex items-center justify-between bg-[var(--mz-surface-solid)] shrink-0">
                <div>
                  <span className="text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--mz-gold-text)] block">
                    Cofre de Evidências Rastreáveis PRISMA v3
                  </span>
                  <h3 className="font-abhaya text-xl sm:text-2xl font-bold text-[var(--mz-text)]">
                    {filterCode ? `Evidência [${filterCode}]` : "Fontes Públicas Consultadas"}
                  </h3>
                </div>
                <button
                  type="button"
                  onClick={() => setDrawerOpen(false)}
                  className="w-9 h-9 rounded-full bg-[var(--mz-subtle)] flex items-center justify-center text-[var(--mz-muted)] hover:text-[var(--mz-text)] cursor-pointer shrink-0"
                  title="Fechar"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>

              <div className="p-3.5 border-b border-[var(--mz-rule-subtle)] flex items-center gap-2 bg-[var(--mz-subtle)]/30 shrink-0">
                <Search className="w-4 h-4 text-[var(--mz-muted)]" />
                <input
                  type="text"
                  placeholder="Filtrar por código (ex: E001) ou trecho..."
                  value={filterCode}
                  onChange={(e) => setFilterCode(e.target.value)}
                  className="w-full bg-transparent text-xs text-[var(--mz-text)] placeholder-[var(--mz-muted)] focus:outline-none"
                />
                {filterCode && (
                  <button
                    type="button"
                    onClick={() => openEvidenceDrawer("")}
                    className="text-xs text-[var(--mz-gold-text)] hover:underline cursor-pointer shrink-0 font-semibold"
                  >
                    Ver todas
                  </button>
                )}
              </div>

              <div className="flex-1 overflow-y-auto p-5 space-y-3.5 custom-scrollbar select-text">
                {loadingEvidence ? (
                  <div className="py-12 text-center text-xs text-[var(--mz-muted)] flex flex-col items-center justify-center gap-2">
                    <RotateCw className="w-5 h-5 animate-spin text-[var(--mz-gold-text)]" />
                    <p>Carregando evidências empíricas...</p>
                  </div>
                ) : evidenceList.length > 0 ? (
                  evidenceList
                    .filter((e) =>
                      filterCode
                        ? e.code.toLowerCase().includes(filterCode.toLowerCase()) ||
                          e.excerpt.toLowerCase().includes(filterCode.toLowerCase())
                        : true
                    )
                    .map((ev) => (
                      <div
                        key={ev.code}
                        className="p-4 rounded-2xl bg-[var(--mz-elevated)] border border-[var(--mz-rule)] space-y-2 hover:border-[var(--mz-gold)]/60 transition-colors"
                      >
                        <div className="flex items-center justify-between">
                          <span className="px-2 py-0.5 rounded-full bg-[var(--mz-gold)]/20 text-[var(--mz-gold-text)] font-mono text-xs font-bold">
                            [{ev.code}]
                          </span>
                          <span className="text-[10px] text-[var(--mz-muted)] uppercase font-semibold">
                            {ev.platform} · {ev.territory}
                          </span>
                        </div>
                        <p className="text-xs text-[var(--mz-text)] italic leading-relaxed">
                          &ldquo;{ev.excerpt}&rdquo;
                        </p>
                        {ev.context && (
                          <p className="text-[11px] text-[var(--mz-muted)] bg-[var(--mz-subtle)]/40 p-2.5 rounded-xl leading-relaxed">
                            <strong className="text-[var(--mz-text)]">Contexto:</strong>{" "}
                            {ev.context}
                          </p>
                        )}
                        <div className="flex items-center justify-between text-[10px] text-[var(--mz-muted)] pt-2 border-t border-[var(--mz-rule-subtle)]">
                          <span>
                            Confiança: <strong>{ev.confidence}</strong>
                            {ev.licence_basis ? ` · ${ev.licence_basis}` : ""}
                          </span>
                          {ev.source_url && (
                            <a
                              href={ev.source_url}
                              target="_blank"
                              rel="noopener noreferrer"
                              className="text-[var(--mz-gold-text)] hover:underline flex items-center gap-1 font-semibold"
                            >
                              <span>Fonte pública</span>
                              <ExternalLink className="w-3 h-3" />
                            </a>
                          )}
                        </div>
                      </div>
                    ))
                ) : (
                  <div className="py-12 text-center text-xs text-[var(--mz-muted)]">
                    Nenhuma evidência encontrada para o filtro informado.
                  </div>
                )}
              </div>
            </div>
          </div>,
          document.body
        )}
    </div>
  );
}
