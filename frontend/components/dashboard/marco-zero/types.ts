export type Verdict = "priorizar" | "avaliar" | "ignorar";
export type Confidence = "high" | "medium" | "low" | "hypothesis";

export interface Angle {
  format: string;
  objective: string;
  hook: string;
}

export interface SignalCard {
  happened: string;
  evidence: {
    source: string;
    url: string;
    captured_at: string | null;
    published_at: string | null;
    detail: string;
    detail_url?: string | null;
  };
  why_it_matters: string;
  opportunity: string;
  content_angles: Angle[];
  next_action: { steps: string[]; estimated_minutes: number; cta: string | null };
  experiment: { hypothesis: string; metric: string; window_days: number };
  validity: { identified_at: string | null; valid_until: string | null; note?: string };
  caveat: string;
}

export interface Signal {
  id: string;
  kind: "trend" | "seo" | "news";
  title: string;
  relevance: number;
  fit: number;
  verdict: Verdict;
  confidence: Confidence;
  tag: string;
  matched_terms: string[];
  breakdown: { label: string; weight: number; value: number }[];
  traffic_raw?: string;
  intent?: string;
  source_name?: string;
  published_at?: string | null;
  url?: string;
  card: SignalCard;
}

export interface CreatorPiece {
  id: string;
  signal: { id: string; kind: "trend" | "seo" | "news"; title: string; relevance: number };
  objective: string;
  format: string;
  hooks: string[];
  structure: string[];
  visual_direction: string;
  caption_seed: string;
  hypothesis: string;
  metric: string;
  estimated_minutes: number;
  validity: { identified_at: string | null; valid_until: string | null; note?: string };
  confidence: Confidence;
}

export interface SourceMeta {
  id: string;
  name: string;
  url: string;
  kind: string;
  status: "ok" | "empty" | "error";
  count: number;
  fetched_at: string | null;
  error: string | null;
  notice: string;
}

export interface FeedsResponse {
  generated_at: string;
  scoring_version: string;
  profile: { niche: string; seeds: string[]; keywords: string[]; has_specific_niche: boolean };
  sources: SourceMeta[];
  tabs: { trends: Signal[]; seo: Signal[]; news: Signal[]; creator: CreatorPiece[] };
  totals: { trends: number; seo: number; news: number };
  notices: string[];
}

export interface Opportunity {
  id: number;
  title: string;
  summary: string;
  opportunity_type: string;
  evidence_sources: { source: string; url: string; captured_at: string; snippet: string }[];
  confidence_level: string;
  relevance_score: number;
  scoring_version: string;
  suggested_formats: string[];
  estimated_effort_minutes: number;
  hypothesis: string | null;
  primary_metric: string;
  status: "new" | "accepted" | "saved" | "dismissed";
}

export interface OpportunitiesResponse {
  total: number;
  opportunities: Opportunity[];
}

export interface Mission {
  id: number;
  code: string;
  area: string;
  week: number;
  status: string;
  title: string | null;
  summary: string | null;
  estimated_minutes: number | null;
  available_from: string | null;
  checklist_state: boolean[];
  is_essential: boolean;
  context?: string | null;
  instructions?: string[];
  resource?: { title?: string; body?: string };
  completion?: string | null;
  expected_result?: string | null;
  next_code?: string | null;
  result_window_days?: number;
  evidence_type?: string;
}

export interface TodayResponse {
  greeting: { period: string; nome: string; marca: string };
  interface_state: string;
  current: Mission | null;
  week: { number: number; done: number; total: number; missions: Mission[] };
  progress: { done: number; total: number; percent: number };
  attention: Mission[];
  snoozed: Mission[];
  milestones: { key: string; label: string; state: "done" | "current" | "upcoming"; done: number; total: number }[];
  cycle: { number: number; day: number; total_days: number };
  first_win_done: boolean;
  plan_complete: boolean;
}

export interface MetricsResponse {
  period_days: number;
  page_slug: string;
  page_status: string;
  has_sufficient_volume: boolean;
  summary: {
    page_views: number;
    cta_clicks: number;
    whatsapp_clicks: number;
    other_clicks: number;
    total_clicks: number;
    ctr_percent: number;
    self_reported_leads: number;
    self_reported_sales: number;
    self_reported_revenue: number;
  };
  active_hypothesis: {
    id: number;
    title: string;
    applied_change: string;
    observation_window_days: number;
    started_at: string | null;
    status: string;
  } | null;
  honest_notice: string;
}

export interface Pillar {
  slug: string;
  volume: number;
  title: string;
  subtitle: string;
  summary: string;
  is_unlocked: boolean;
  unlock_date: string | null;
  days_remaining: number;
  is_reviewed: boolean;
  executive_points: string[];
  evidence?: {
    sources?: string[];
    sample_quotes?: string[];
    search_signals?: string[];
  } | null;
  details?: Record<string, any> | null;
  recommended_missions?: {
    code: string;
    title: string;
    step_action: string;
  }[];
}

export interface StrategicMapResponse {
  tenant_id?: number;
  project_name?: string;
  summary?: string;
  map_status: string;
  is_study_submitted?: boolean;
  submitted_at?: string | null;
  version: number | string;
  total_pillars: number;
  unlocked_count: number;
  reviewed_count: number;
  pillars: Pillar[];
  sources_meta?: {
    niche?: string;
    comments_analyzed_count?: number;
    search_signals_count?: number;
    competitors_evaluated_count?: number;
    confidence_score?: number;
    last_sync?: string;
  };
  pdf_download_url?: string | null;
}

export interface Integration {
  provider: string;
  name: string;
  type: string;
  is_connected: boolean;
  status: string;
  account_identifier: string | null;
  last_sync_at: string | null;
}

export interface IntegrationsResponse {
  integrations: Integration[];
}

export interface PortalStatus {
  client_name?: string;
  project_name?: string;
  linkpage_completed?: boolean;
  onboarding_completed?: boolean;
  lifecycle_stage?: string;
}

export interface UploadedBrandAsset {
  id: number;
  asset_type: string;
  filename: string;
  size_bytes: number;
  mime_type?: string;
  url: string;
  created_at: string | null;
}

export interface BusinessMemoryResponse {
  tenant_id: number;
  name: string;
  niche: string;
  social_handle: string;
  created_at: string | null;
  study?: {
    is_submitted: boolean;
    submitted_at: string | null;
    status: string;
  };
  offer: {
    promise: string;
    differentiation: string;
    ticket_price: string;
    delivery_format: string;
  };
  persona: {
    target_buyer: string;
    core_pains: string;
    false_beliefs: string;
    desired_transformation: string;
    common_question?: string;
  };
  market?: {
    competitor_1: string;
    attention_thief: string;
  };
  brand_voice: {
    tone: string;
    adjectives_want: string;
    adjectives_avoid: string;
  };
  goals: {
    goal_short_30d: string;
    primary_metric: string;
    cycle_number: number;
  };
  linkpage?: {
    is_briefing_submitted: boolean;
    page_status: string;
    published_slug: string;
    submitted_at: string | null;
    estimated_delivery_at: string | null;
    sla_business_days: number;
    briefing: {
      typography?: string;
      colors?: string;
      whatsapp?: string;
      whatsapp_message?: string;
      headline?: string;
      bio?: string;
      links?: string[];
      logo_url?: string;
      photos_url?: string;
      notes?: string;
      submitted_at?: string;
      estimated_delivery_at?: string;
    };
    assets: UploadedBrandAsset[];
  };
  diagnostic?: {
    score: number;
    band_code: string;
    band_title: string;
    strong_dimension: string;
    weak_dimensions: string[];
  } | null;
  strategic_map_summary?: string | null;
}

export interface InstagramPostItem {
  shortcode: string;
  url: string;
  published_at: string | null;
  format: string;
  media_type: string;
  caption: string;
  likes: number;
  comments: number;
  views: number;
  engagement_rate: number;
}

export interface UnifiedAnalyticsResponse {
  period_days: number;
  instagram: {
    handle: string;
    clean_handle: string;
    has_real_data: boolean;
    followers: number;
    delta_followers: number;
    following: number;
    profile_posts_total: number;
    audited_posts_count: number;
    avg_engagement_rate: number;
    total_likes: number;
    total_comments: number;
    total_views: number;
    last_synced_at: string | null;
    formats: {
      format: string;
      count: number;
      share_percent: number;
      avg_interactions: number;
      total_views: number;
    }[];
    posts: InstagramPostItem[];
    audited_handles_available: {
      username: string;
      followers: number;
      posts_count: number;
    }[];
    apify_configured: boolean;
  };
  page: {
    slug: string;
    status: string;
    linkpage_completed: boolean;
    page_views: number;
    cta_clicks: number;
    whatsapp_clicks: number;
    other_clicks: number;
    total_clicks: number;
    ctr_percent: number;
  };
  commercial: {
    leads_count: number;
    sales_count: number;
    sales_revenue: number;
    recent_entries: {
      id: number;
      metric_type: string;
      quantity: number;
      revenue: number;
      channel: string;
      notes: string | null;
      reported_at: string | null;
    }[];
  };
  active_hypothesis: {
    id: number;
    title: string;
    applied_change: string;
    observation_window_days: number;
    started_at: string | null;
    status: string;
  } | null;
}
