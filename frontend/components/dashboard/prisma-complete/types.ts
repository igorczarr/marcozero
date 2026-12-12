export interface PrismaEvidenceIndexItem {
  code: string;
  platform: string;
  territory: string;
  excerpt: string;
  source_url?: string;
  source_title?: string;
  confidence: string;
}

export interface PrismaVoiceQuote {
  code: string;
  platform: string;
  quote: string;
  source_url?: string;
}

export interface PrismaCompleteModulesPayload {
  schema: string;
  study_id: number;
  tenant_id: number;
  client_name: string;
  social_handle: string;
  niche: string;
  status: string;
  generated_at: string | null;
  taxonomy: {
    macro_niche_slug: string;
    subniche_slug: string;
    subniche_name: string;
  };
  regulatory_audit: {
    regulated: boolean;
    passed: boolean;
    violations: string[];
  };
  stats: {
    total_evidences: number;
    voice_quotes_count: number;
    ceps_count: number;
    territories_count: number;
  };
  modules: {
    m1_voice_and_persona: {
      title: string;
      commercial_bottleneck: string;
      segments: Array<Record<string, any> | string>;
      jtbd_summary: string;
      objections: Array<Record<string, any> | string>;
      lexicon: Array<Record<string, any> | string>;
      schwartz_levels: Array<Record<string, any> | string>;
      voice_quotes: PrismaVoiceQuote[];
    };
    m2_competition_and_ads: {
      title: string;
      client_instagram: Record<string, any>;
      meta_ads: Record<string, any>;
      seo_dossier: Record<string, any>;
      competitors: Array<Record<string, any> | string>;
      white_spaces: Array<Record<string, any> | string>;
      errc_matrix: Record<string, any>;
    };
    m3_positioning_and_offer: {
      title: string;
      positioning_options: Array<Record<string, any>>;
      big_idea: string;
      unique_mechanism: string;
      offer_architecture: Record<string, any>;
      verbal_identity: Record<string, any>;
    };
    m4_funnel_and_ceps: {
      title: string;
      category_entry_points: Array<Record<string, any> | string>;
      distinctive_assets: Array<Record<string, any> | string>;
      funnel_stages: Array<Record<string, any> | string>;
    };
    m5_editorial_and_topics: {
      title: string;
      editorial_ratio: { brand_building_pct: number; commercial_activation_pct: number };
      editorial_territories: Array<Record<string, any> | string>;
      hooks: Array<Record<string, any> | string>;
      topic_bank: Array<Record<string, any> | string>;
      studio_50_50_rule: string;
    };
    m6_action_and_goals: {
      title: string;
      horizon_priorities: Array<Record<string, any> | string>;
      quick_wins_7d: Array<Record<string, any> | string>;
      dual_horizon_goals_framework: {
        long_term_brand: string[];
        short_term_activation: string[];
      };
      quality_gate: Record<string, any>;
    };
  };
  evidence_index: PrismaEvidenceIndexItem[];
  cited_evidence_codes: string[];
}
