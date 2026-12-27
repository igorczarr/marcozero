export type CockpitMaturityStage = "first_access" | "preliminary" | "operating";

export interface CockpitNextBestAction {
  code: string;
  title: string;
  why_it_matters: string;
  evidence_ref: string;
  confidence_level: string;
  target_area: string;
  cta_label: string;
  impact: string;
  urgency: string;
  effort: string;
}

export interface CockpitAlert {
  code: string;
  severity: string;
  message: string;
  target_area: string;
}

export interface OverviewCockpitPayload {
  tenant_id: number;
  maturity_stage: CockpitMaturityStage | string;
  next_best_action: CockpitNextBestAction;
  alerts: CockpitAlert[];
  active_work: {
    active_decisions: number;
    active_assets: number;
    pending_approvals: number;
    pending_memory_reviews: number;
  };
  data_freshness: {
    has_connected_channel: boolean;
    preliminary_ready: boolean;
    prisma_complete_ready: boolean;
    performance_ready: boolean;
  };
}

export interface BrandHealthDimension {
  key: string;
  label: string;
  category: string;
  status: "evaluated" | "insufficient_data" | string;
  reading: string;
  data_origin: string;
  sample_size: number;
  limitations: string;
  missing_to_unlock: string;
}

export interface BrandHealthSummaryPayload {
  tenant_id: number;
  window_days: number;
  has_connected_channel: boolean;
  snapshot_id: number | null;
  category_a_health: BrandHealthDimension[];
  category_b_performance: BrandHealthDimension[];
  insufficient_reasons: Record<string, string>;
}

export interface BrandDecisionItem {
  id: number;
  tenant_id: number;
  title: string;
  objective: string;
  rationale: string;
  evidence_ids: string[];
  horizon_mix?: {
    brand_building_pct?: number;
    commercial_activation_pct?: number;
    rationale?: string;
  };
  success_criteria: string;
  review_date?: string | null;
  status: string;
  created_at?: string | null;
  updated_at?: string | null;
}

export interface ExecutiveMoveViewModel {
  code: string;
  eyebrow: string;
  headline: string;
  rationale: string;
  evidenceChip: string | null;
  ctaLabel: string;
  href: string;
  opensQuickDecision: boolean;
}

export interface ExecutiveAlertViewModel {
  code: string;
  severity: "warning" | "info";
  message: string;
  href: string;
  actionLabel: string;
}

export interface BrandHealthHeadlineSummary {
  evaluatedCount: number;
  totalCount: number;
  headline: string;
  sublabel: string;
  tone: "gold" | "muted";
}
