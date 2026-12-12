export interface FormatPreset {
  id: string;
  label: string;
  hint: string;
}

export const FORMAT_PRESETS: FormatPreset[] = [
  { id: "reels", label: "Reels", hint: "Roteiro curto 30-60s com gancho de atenção" },
  { id: "carrossel", label: "Carrossel", hint: "Sequência de slides didáticos + prova 50/50" },
  { id: "stories", label: "Stories", hint: "Sequência de bastidores, enquete e conversa no Direct" },
  { id: "anuncio", label: "Anúncio", hint: "Criativo de resposta direta sem promessas proibidas" },
  { id: "email", label: "E-mail", hint: "Carta de relacionamento e diagnóstico comercial" },
  { id: "pagina_vendas", label: "Página de Vendas", hint: "Blocos de tese, mecanismo único e oferta" },
];

export interface CopywriterContextSummary {
  tenant_id: number;
  tenant_name: string;
  context_hash: string;
  instagram: {
    handle: string;
    biography: string;
    followers: number | null;
    engagement_rate_pct: number | null;
    sync_status: string;
    top_format: string;
    top_hooks: string[];
    audited_posts_count: number;
  };
  prisma: {
    has_study: boolean;
    study_id: number | null;
    macro_niche_slug: string;
    subniche_slug: string;
    subniche_name: string;
    big_idea: string;
    unique_mechanism: string;
    evidences_count: number;
    ceps_count: number;
  };
  briefing: {
    has_briefing: boolean;
    business_goal: string;
    unique_value_proposition: string;
    current_challenges: string;
  };
  brand_voice: {
    tone_of_voice: string;
    category_pov: string;
    shadow_fear: string;
    archetype: string;
    lexicon_tribal: string[];
    lexicon_taboo: string[];
  };
  style_memory: {
    learned_edits_count: number;
    preferred_terms: string[];
    avoided_terms: string[];
    voice_notes: string;
  };
  regulatory: {
    is_regulated: boolean;
    badge: string;
  };
  warnings: string[];
  valid_evidence_codes: string[];
}

export interface CopywriterThreadItem {
  id: number;
  tenant_id: number;
  title: string;
  format_focus: string;
  campaign_goal: string;
  context_snapshot_hash: string;
  message_count: number;
  preview: string;
  created_at: string | null;
  updated_at: string | null;
}

export interface Block5050 {
  label: string;
  type: "estrutura" | "autoral" | string;
  text: string;
}

export interface StructuredPiece {
  title?: string;
  format?: string;
  hook?: string;
  blocks_50_50?: Block5050[];
  caption?: string;
  cta?: string;
  strategic_rationale?: string;
  cited_evidences?: string[];
  swipe_reference_used?: string;
}

export interface GuardrailReport {
  passed?: boolean;
  needs_retry?: boolean;
  retry_executed?: boolean;
  is_regulated?: boolean;
  regulatory_violations?: string[];
  cliche_violations?: string[];
  authorial_violations?: string[];
  valid_citations?: string[];
  dropped_citations?: string[];
  injected_50_50_slot?: boolean;
}

export interface CopywriterMessageItem {
  id: number;
  thread_id: number;
  role: "user" | "assistant" | string;
  content: string;
  format_requested: string;
  structured_piece: StructuredPiece;
  cited_evidence_ids: string[];
  swipe_refs: Array<{
    id?: string;
    title?: string;
    framework?: string;
    cialdini_lever?: string;
  }>;
  guardrail_report: GuardrailReport;
  saved_content_asset_id: number | null;
  saved_plan_item_id: number | null;
  feedback_verdict: "approved" | "edited" | "rejected" | null;
  created_at: string | null;
}
