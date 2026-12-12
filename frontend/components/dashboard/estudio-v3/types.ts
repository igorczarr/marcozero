export type StudioMainTab = "plan" | "calendar" | "production" | "metrics" | "export" | "agency";
export type CalendarSubView = "timeline" | "month" | "week" | "grid" | "list";
export type HorizonCode = "12m" | "6m" | "3m" | "1m";
export type PieceFormat =
  | "Reels"
  | "Carrossel"
  | "Anúncio"
  | "Carta de Vendas"
  | "Post Estático"
  | "Stories";

export interface CepTarget {
  code: string;
  cep: string;
  trigger: string;
  mental_availability: string;
}

export interface StudioPlanGoalItem {
  id: number;
  metric_code: string;
  family: "brand" | "activation";
  label: string;
  target_value: number;
  current_value: number;
  unit: "count" | "percent" | "BRL" | string;
  deadline: string | null;
  primary_source: string;
  achievement_pct: number;
  pace_status: "ahead" | "on_track" | "at_risk" | "behind";
  recommended_action: string;
}

export interface CampaignPhaseSchedule {
  step: number;
  phase: string;
  label_pt: string;
  start_date: string;
  end_date: string;
  duration_days: number;
  brand_pct: number;
  activation_pct: number;
  dominant_awareness: string;
  dominant_tier: string;
  recommended_formats: string[];
  recommended_cialdini: string;
  primary_kpi: string;
  editorial_goal: string;
}

export interface StudioCampaignItem {
  id: number;
  name: string;
  campaign_type: string;
  sales_cycle_code: string;
  product_name?: string | null;
  start_date: string;
  end_date: string;
  anchor_date?: string | null;
  brand_mix_override_pct?: number | null;
  phases_schedule: CampaignPhaseSchedule[];
  status: string;
}

export interface StudioPlanItemRow {
  id: number;
  scheduled_date: string;
  slot_order: number;
  channel: string;
  format: string;
  role_family: "brand" | "activation";
  content_tier: "hero" | "hub" | "help";
  campaign_id?: number | null;
  campaign_phase?: string | null;
  awareness_stage: string;
  cialdini_lever: string;
  cep_trigger?: string | null;
  pillar_name: string;
  series_name?: string | null;
  title: string;
  strategic_rationale?: string | null;
  target_kpi: string;
  swipe_library_item_id?: number | null;
  swipe_study_label?: string | null;
  status: string;
}

export interface StudioQualityAudit {
  has_items: boolean;
  total_items: number;
  weeks_spanned?: number;
  max_items_in_any_week?: number;
  cadence_limit_per_week?: number;
  respects_capacity: boolean;
  unique_titles_count?: number;
  has_duplicate_titles: boolean;
  consecutive_same_swipe_count?: number;
  max_consecutive_same_format?: number;
  target_brand_pct?: number;
  realized_brand_pct?: number;
  realized_activation_pct?: number;
  target_ceps_count?: number;
  covered_ceps_count?: number;
  cep_coverage_pct: number;
  awareness_distribution?: Record<string, number>;
  tier_distribution_pct?: Record<string, number>;
  format_distribution?: Record<string, number>;
}

export interface StudioPlanDetail {
  id: number;
  tenant_id: number;
  parent_plan_id: number | null;
  horizon: HorizonCode;
  title: string;
  business_model: string;
  primary_objective: string;
  cadence_per_week: number;
  start_date: string;
  end_date: string;
  brand_mix_pct: number;
  activation_mix_pct: number;
  channel_scope: string[];
  cep_targets: CepTarget[];
  distinctive_assets_snapshot: {
    brand_name?: string;
    signature_mechanism?: string;
    positioning_thesis?: string;
    voice_tone?: string;
    cta_keyword?: string;
    palette?: string[];
  };
  strategic_summary?: string | null;
  status: string;
  version: number;
  goals: StudioPlanGoalItem[];
  campaigns: StudioCampaignItem[];
  quality_audit: StudioQualityAudit;
  child_plan_ids: number[];
  items?: StudioPlanItemRow[];
}

export interface CalendarEventOccurrence {
  event_id: number;
  slug: string;
  title: string;
  layer: string;
  is_custom: boolean;
  is_movable: boolean;
  event_date: string;
  event_end_date: string;
  year: number;
  month: number;
  prep_days_before: number;
  prep_window_start: string;
  window_status_at_start: string;
  commercial_weight: number;
  recommended_campaign_type: string;
  recommended_sales_cycle: string;
  editorial_angle_hint: string;
}

export interface CalendarWindowResponse {
  niche_input: string;
  inferred_niche_tags: string[];
  start_date: string;
  end_date: string;
  total_events: number;
  immediate_prep_alerts: CalendarEventOccurrence[];
  events: CalendarEventOccurrence[];
  events_by_month: Record<string, CalendarEventOccurrence[]>;
}

export interface PlanningWizardContext {
  prisma_ready: boolean;
  inferred_business_model: string;
  recommended_mix: {
    business_model: string;
    brand_pct: number;
    activation_pct: number;
    rationale: string;
  };
  tier_capabilities: {
    tier: string;
    operating_mode: "autonomous" | "agency";
    max_workspaces: number;
    swipe_full_access: boolean;
    swipe_max_letters: number | null;
    horizons_enabled: HorizonCode[];
    plan_pdf_enabled: boolean;
    evaluation_pdf_enabled: boolean;
    white_label_pdf_enabled: boolean;
  };
  ceps: CepTarget[];
}

export const BUSINESS_MODEL_LABELS: Record<string, { label: string; desc: string; mix: string }> = {
  consultative_b2b: {
    label: "Serviço Consultivo & B2B",
    desc: "Consultorias, agências, tecnologia corporativa e contratos sob diagnóstico.",
    mix: "50% Marca / 50% Ativação",
  },
  high_ticket_authority: {
    label: "Autoridade & Alto Ticket",
    desc: "Medicina particular, advocacia especializada, patrimônio e mentorias premium.",
    mix: "70% Marca / 30% Ativação",
  },
  perpetual_infoproduct: {
    label: "Infoproduto Perpétuo (Evergreen)",
    desc: "Cursos, treinamentos e produtos digitais vendidos todos os dias.",
    mix: "60% Marca / 40% Ativação",
  },
  launch_infoproduct: {
    label: "Lançamentos & Turmas Fechadas",
    desc: "Picos de abertura de carrinho (PLF / Semente) combinados com construção de audiência.",
    mix: "60% Marca / 40% Ativação (30/70 no carrinho)",
  },
  recurring_saas_club: {
    label: "Recorrência, Assinatura & Comunidade",
    desc: "Clubes, plataformas SaaS e assinaturas mensais/anuais com foco em retenção.",
    mix: "60% Marca / 40% Ativação",
  },
  seasonal_retail: {
    label: "Varejo Sazonal & E-commerce",
    desc: "Lojas físicas/online, moda, presentes e gastronomia guiados por datas comerciais.",
    mix: "60% Marca / 40% Ativação (30/70 em datas de pico)",
  },
  local_service: {
    label: "Negócio & Serviço Local",
    desc: "Clínicas presenciais, arquitetura, estética e atendimento regional no WhatsApp.",
    mix: "55% Marca / 45% Ativação",
  },
};

export const HORIZON_LABELS: Record<HorizonCode, { short: string; full: string; sub: string }> = {
  "12m": {
    short: "12 Meses",
    full: "Longo Prazo · 12 Meses",
    sub: "Posicionamento anual, metas macro e campanhas-âncora",
  },
  "6m": {
    short: "6 Meses",
    full: "Médio Prazo · 6 Meses",
    sub: "Ciclos semestrais de venda, lançamentos e sazonalidade",
  },
  "3m": {
    short: "3 Meses",
    full: "Curto Prazo · 3 Meses",
    sub: "Séries Hub, apostas Hero, mix 60/40 e cobertura de CEPs",
  },
  "1m": {
    short: "1 Mês",
    full: "Imediato · 1 Mês",
    sub: "Calendário diário peça a peça pronto para produção",
  },
};

export const AWARENESS_LABELS: Record<string, string> = {
  unaware: "1 · Inconsciente",
  problem_aware: "2 · Problema",
  solution_aware: "3 · Solução",
  product_aware: "4 · Produto",
  most_aware: "5 · Pronto p/ Compra",
};

export const PHASE_LABELS: Record<string, string> = {
  warmup: "Aquecimento",
  educate: "Educação & Quebra de Crença",
  prove: "Prova & Demonstração",
  open_cart: "Abertura de Oferta",
  close_cart: "Fechamento & Urgência Real",
  retain: "Retenção & Comunidade",
};

export const CIALDINI_LABELS: Record<string, string> = {
  authority: "Autoridade",
  social_proof: "Prova Social",
  reciprocity: "Reciprocidade",
  scarcity: "Escassez",
  commitment: "Compromisso",
  liking: "Afinidade",
  unity: "Unidade",
};

export const STATUS_LABELS: Record<string, { label: string; badgeClass: string }> = {
  planned: {
    label: "Planejado",
    badgeClass: "bg-[var(--mz-subtle)] text-[var(--mz-muted)] border border-[var(--mz-rule)]",
  },
  briefing: {
    label: "Briefing",
    badgeClass: "bg-amber-500/10 text-amber-800 border border-amber-500/30",
  },
  drafting: {
    label: "Em Produção",
    badgeClass: "bg-blue-500/10 text-blue-800 border border-blue-500/30",
  },
  in_review: {
    label: "Em Revisão",
    badgeClass: "bg-purple-500/10 text-purple-800 border border-purple-500/30",
  },
  changes_requested: {
    label: "Ajuste Pedido",
    badgeClass: "bg-rose-500/10 text-rose-800 border border-rose-500/30",
  },
  approved: {
    label: "Aprovado",
    badgeClass: "bg-emerald-500/10 text-emerald-800 border border-emerald-500/30",
  },
  scheduled: {
    label: "Agendado",
    badgeClass: "bg-emerald-500/15 text-emerald-800 border border-emerald-500/35",
  },
  ready_monitoring: {
    label: "À Espreita (Radar)",
    badgeClass: "bg-[var(--mz-gold)]/20 text-[var(--mz-gold-text)] border border-[var(--mz-gold)]/45",
  },
  published: {
    label: "Publicado",
    badgeClass: "bg-emerald-600 text-white border border-emerald-700",
  },
};

export interface ProductionDraftBlock {
  id: string;
  tag: string;
  role: "swipe_50" | "identity_50" | string;
  template_pattern?: string;
  content: string;
  markers?: Array<{ label: string; pillar: string; suggestion: string }>;
}

export interface ProductionWeekSummary {
  week_monday: string;
  week_sunday: string;
  label: string;
  total_items: number;
  drafted_count: number;
  approved_or_ready_count: number;
}

export interface ProductionQueueItem {
  item_id: number;
  plan_id: number;
  week_monday: string;
  scheduled_date: string;
  slot_order: number;
  title: string;
  format: string;
  display_format: PieceFormat;
  role_family: "brand" | "activation";
  content_tier: "hero" | "hub" | "help";
  campaign_phase?: string | null;
  awareness_stage: string;
  cialdini_lever: string;
  cep_trigger?: string | null;
  pillar_name: string;
  series_name?: string | null;
  strategic_rationale?: string | null;
  target_kpi: string;
  swipe_library_item_id?: number | null;
  swipe_study_label?: string | null;
  status: string;
  asset_id: number | null;
  tracking_code: string | null;
  stage_progress: {
    script_ready: boolean;
    caption_ready: boolean;
    art_ready: boolean;
    review_approved: boolean;
  };
  draft: {
    blocks: ProductionDraftBlock[];
    assembled_script: string;
    caption_template_id: string;
    caption_template_name: string;
    caption_hook: string;
    caption_body: string;
    caption_cta: string;
    visual_direction: string;
    art_brief: {
      summary: string;
      palette: string[];
      primary_font?: string;
      checklist: string[];
    };
    review_notes: string;
    olavo_formula_snapshot?: {
      formula_version?: string;
      generated_at?: string;
      context_hash?: string;
      debriefing_skeleton?: {
        title?: string;
        format?: string;
        pillar_name?: string;
        cep_code?: string;
        cep_trigger?: string;
        target_kpi?: string;
        swipe_letter?: string;
      };
      prisma_thesis?: string;
      cited_evidences?: string[];
      original_hook?: string;
      original_blocks?: ProductionDraftBlock[];
      original_caption_body?: string;
      original_cta?: string;
    } | null;
    formula_override_acknowledged?: boolean;
    formula_divergence_warnings?: string[];
  };
}

export interface LiveGoalSemaphoreItem {
  id: number;
  metric_code: string;
  family: "brand" | "activation";
  label: string;
  target_value: number;
  current_value: number;
  unit: string;
  achievement_pct: number;
  expected_by_now: number;
  pace_ratio: number;
  pace_status: "ahead" | "on_track" | "at_risk" | "behind";
  trend: "up" | "steady" | "down";
  primary_source: string;
  recommended_action: string;
}

export interface RecalibrationSuggestion {
  id: string;
  category: string;
  severity: "high" | "medium" | "opportunity" | string;
  title: string;
  evidence: string;
  proposed_change: string;
  apply_action: {
    action_type: string;
    new_brand_pct?: number;
    target_format?: string;
    ceps?: string[];
    max_slots?: number;
  };
}

export interface LiveMetricsDashboardResponse {
  plan_id: number;
  plan_title: string;
  horizon: HorizonCode;
  version: number;
  elapsed_ratio_pct: number;
  data_sources_status: {
    apify_radar_active: boolean;
    meta_graph_oauth_connected: boolean;
    first_party_linkpage_events: number;
    manual_self_reported_entries: number;
    newly_reconciled_plan_items: number;
  };
  current_followers: number;
  cep_execution: {
    executed_coverage_pct: number;
    covered_count: number;
    uncovered_count: number;
    uncovered_ceps: string[];
  };
  goals_semaphore: LiveGoalSemaphoreItem[];
  persona_learnings: {
    measured_items_count: number;
    best_format: string | null;
    best_swipe_letter: string | null;
    format_rankings: Array<{
      format: string;
      pieces_measured: number;
      avg_reach: number;
      avg_interactions: number;
      total_saves: number;
    }>;
    swipe_rankings: Array<{
      swipe_study_label: string;
      pieces_measured: number;
      avg_interactions: number;
      total_reach: number;
    }>;
    top_performing_pieces: Array<{
      item_id: number;
      title: string;
      format: string;
      swipe_study_label: string;
      cep_trigger?: string | null;
      reach: number;
      interactions: number;
      saves: number;
    }>;
  };
  recalibration_suggestions: RecalibrationSuggestion[];
  recalibration_history: Array<{
    version: number;
    suggestion_id: string;
    action_type: string;
    summary: string;
    applied_at: string;
  }>;
}

export function slugToPieceFormat(formatSlug: string): PieceFormat {
  const s = (formatSlug || "").toLowerCase();
  if (s.includes("carrossel") || s.includes("carousel")) return "Carrossel";
  if (s.includes("anuncio") || s.includes("anúncio")) return "Anúncio";
  if (s.includes("carta")) return "Carta de Vendas";
  if (s.includes("estatico") || s.includes("estático") || s.includes("post")) return "Post Estático";
  if (s.includes("stor")) return "Stories";
  return "Reels";
}

export function formatLabelShort(formatSlug: string): string {
  return slugToPieceFormat(formatSlug);
}

export function formatNumberBr(val: number, unit: string): string {
  if (unit === "BRL") {
    return val.toLocaleString("pt-BR", { style: "currency", currency: "BRL", maximumFractionDigits: 0 });
  }
  if (unit === "percent") {
    return `${val.toLocaleString("pt-BR", { maximumFractionDigits: 1 })}%`;
  }
  return val.toLocaleString("pt-BR");
}

// =====================================================================
// FASE 6 — EXPORTAÇÃO EM PDF, RELATÓRIO MENSAL & APROVAÇÃO EXTERNA
// =====================================================================

export interface ExportAndApprovalCapabilities {
  tier: string;
  operating_mode: "autonomous" | "agency";
  plan_pdf_enabled: boolean;
  evaluation_pdf_enabled: boolean;
  white_label_pdf_enabled: boolean;
  external_approval_link_enabled: boolean;
  default_white_label_name?: string | null;
}

export interface ApprovalRequestRecord {
  id: number;
  item_id: number;
  item_title: string;
  scheduled_date?: string | null;
  format: string;
  status: "pending" | "approved" | "changes_requested" | string;
  expired: boolean;
  comment?: string | null;
  reviewer_name?: string | null;
  reviewer_email?: string | null;
  expires_at?: string | null;
  decided_at?: string | null;
  created_at?: string | null;
}

export interface MonthlyExecutiveReport {
  client_name: string;
  plan_id: number;
  plan_title: string;
  reference_month: string;
  generated_at: string;
  using_full_scope_fallback: boolean;
  execution_summary: {
    planned_count: number;
    produced_count: number;
    approved_count: number;
    published_count: number;
    changes_requested_count: number;
    brand_count: number;
    activation_count: number;
    production_coverage_pct: number;
    execution_rate_pct: number;
  };
  approvals_summary: {
    total_requests: number;
    approved_requests: number;
    changes_requested: number;
    pending_requests: number;
    approval_rate_pct: number;
  };
  goals_semaphore: LiveGoalSemaphoreItem[];
  persona_learnings: {
    best_format?: string | null;
    best_swipe_letter?: string | null;
    measured_items_count: number;
    top_performing_pieces: Array<{
      item_id: number;
      title: string;
      format: string;
      swipe_study_label: string;
      reach: number;
      interactions: number;
    }>;
  };
  next_month_priorities: string[];
}

export interface PublicApprovalItem {
  item_id: number;
  scheduled_date: string;
  title: string;
  format: string;
  role_family?: string;
  content_tier?: string;
  swipe_study_label?: string;
  cep_trigger?: string | null;
  strategic_rationale?: string | null;
  script_blocks?: Array<{
    id: string;
    tag: string;
    role: string;
    content: string;
  }>;
  script: string;
  caption_hook?: string;
  caption: string;
  art_direction: string;
  decision: "pending" | "approved" | "changes_requested" | string;
  comment?: string | null;
  reviewer_name?: string | null;
  decided_at?: string | null;
}

export interface PublicApprovalBatchData {
  brand_name: string;
  plan_title: string;
  reviewer_default_name?: string;
  white_label_agency?: string | null;
  expired: boolean;
  expires_at: string;
  summary: {
    total: number;
    decided: number;
    approved: number;
    pending: number;
  };
  items: PublicApprovalItem[];
}

// =====================================================================
// FASE 7 — MODO AGÊNCIA: MULTI-CLIENTE, PAPÉIS, FILA & MODELOS
// =====================================================================

export interface AccessibleWorkspaceItem {
  tenant_id: number;
  name: string;
  niche: string;
  social_handle: string;
  is_owner: boolean;
  my_role: string;
  my_role_label: string;
  permissions: string[];
}

export interface AccessibleWorkspacesSummary {
  tier: string;
  operating_mode: "autonomous" | "agency" | string;
  agency_mode_enabled: boolean;
  owned_workspaces_count: number;
  max_workspaces: number;
  can_create_workspace: boolean;
  workspaces: AccessibleWorkspaceItem[];
}

export interface AgencyClientPortfolioCard {
  tenant_id: number;
  name: string;
  niche: string;
  social_handle: string;
  instagram_handle?: string;
  instagram_synced?: boolean;
  followers?: number | null;
  engagement_rate?: number | null;
  avatar_url?: string;
  last_synced_at?: string | null;
  my_role: string;
  my_role_label: string;
  has_plan: boolean;
  plan_1m_id: number | null;
  root_plan_id: number | null;
  brand_mix_pct: number;
  total_items_1m: number;
  published_items_1m: number;
  approved_items_1m: number;
  items_by_status: Record<string, number>;
  overdue_items: number;
  pending_client_approvals: number;
  worst_goal: {
    label: string;
    pace_status: "ahead" | "on_track" | "at_risk" | "behind" | string;
    achievement_pct: number;
  } | null;
}

export interface AgencyPortfolioResponse {
  total_clients: number;
  clients_needing_attention: number;
  total_overdue_items: number;
  total_pending_client_approvals: number;
  clients: AgencyClientPortfolioCard[];
}

export interface AgencyApprovalQueueItem {
  tenant_id: number;
  client: string;
  item_id: number;
  title: string;
  format: string;
  role_family: string;
  status: string;
  scheduled_date: string;
  plan_id: number;
}

export interface AgencyTeamMember {
  user_id: number;
  role: string;
  role_label: string;
  email?: string | null;
  name?: string | null;
}

export interface AgencyPlanTemplate {
  id: number;
  name: string;
  config: {
    root_horizon?: string;
    business_model?: string;
    primary_objective?: string;
    cadence_per_week?: number;
    brand_mix_pct?: number;
    target_followers_12m?: number;
    target_leads_12m?: number;
    target_revenue_brl_12m?: number;
  };
  created_at: string;
}
