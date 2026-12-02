# api/schemas.py
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, Dict, Any, List
from datetime import datetime

class TenantCreate(BaseModel):
    name: str
    social_handle: str
    niche: str
    personas: str  
    competitors: str  
    keywords: str
    falsa_crenca: str
    maior_medo: str
    transformacao_desejada: str

class TenantUpdate(BaseModel):
    name: Optional[str] = None
    social_handle: Optional[str] = None
    niche: Optional[str] = None
    personas: Optional[str] = None
    competitors: Optional[str] = None
    keywords: Optional[str] = None
    falsa_crenca: Optional[str] = None
    maior_medo: Optional[str] = None
    transformacao_desejada: Optional[str] = None

class TenantResponse(BaseModel):
    id: int
    name: str
    initials: str  # 🚀 Adicionado para alimentar o Avatar do Frontend
    social_handle: Optional[str] = ""
    niche: Optional[str] = ""

    model_config = ConfigDict(from_attributes=True)

class BriefingRequest(BaseModel):
    trend_topic: str
    competitor: str

class AdjustmentRequest(BaseModel):
    format_priority: str
    intensity: float

class VortexActionRequest(BaseModel):
    target_id: int
    action: str

class VortexAuthRequest(BaseModel):
    session_cookie: str

class CopyGenerationRequest(BaseModel):
    request_type: str
    brief: str
    parameters: Optional[Dict[str, Any]] = {}

class CopyTrackingRequest(BaseModel):
    external_url: str

class TacticalGenerateRequest(BaseModel):
    source_type: str 
    content: str

class ExternalBriefingSubmit(BaseModel):
    Nome: str
    WhatsApp: str
    Email: str
    Profissao: str
    Instagram: str
    Q01: str = Field(alias="01_Servico_Principal")
    Q02: str = Field(alias="02_Origem_Clientes")
    Q03: str = Field(alias="03_Estrutura_Atual")
    Q04: str = Field(alias="04_Gargalo")
    Q05: str = Field(alias="05_Tempo_Gasto")
    Q06: str = Field(alias="06_Operacao_Atual")
    Q07: str = Field(alias="07_Cenario_Ideal")
    Q08: str = Field(alias="08_Tomada_Decisao")
    Q09: str = Field(alias="09_Faturamento")
    Q10: str = Field(alias="10_Disponibilidade_Investimento")

    model_config = ConfigDict(populate_by_name=True)

# ==========================================
# CONTENT FORGE SCHEMAS
# ==========================================

class ContentScriptResponse(BaseModel):
    id: int
    format_type: str
    hook: str
    script_body: str
    cta: Optional[str]
    retention_framework: Optional[str]
    status: str

    model_config = ConfigDict(from_attributes=True)

class AudienceIntelResponse(BaseModel):
    id: int
    intel_type: str
    topic: str
    description: Optional[str]
    source: Optional[str]
    relevance_score: int

    model_config = ConfigDict(from_attributes=True)

class ContentPlanCreateRequest(BaseModel):
    period_type: str
    period_label: str

class ContentPlanResponse(BaseModel):
    id: int
    period_type: str
    period_label: str
    version: int
    status: str
    strategic_goals: dict
    format_distribution: dict

    model_config = ConfigDict(from_attributes=True)

class ContentPieceResponse(BaseModel):
    id: int
    format_type: str
    title: str
    hook: str
    caption: Optional[str]
    publish_status: str
    tracking_first_line: Optional[str]

    model_config = ConfigDict(from_attributes=True)

# ==========================================
# CAMPAIGN ARCHITECT SCHEMAS (Passo 1)
# ==========================================

class CampaignBriefingCreate(BaseModel):
    # Bloco 1: A Oferta (Nuclear)
    offer_name: str
    offer_type: str = "mentoria"
    price_point: float = 0.0
    price_anchor: Optional[float] = None
    payment_options: Optional[Dict[str, Any]] = {}
    unique_mechanism: str
    origin_story: Optional[str] = None
    transformation_promise: str
    guarantee: Optional[str] = None

    # Bloco 2: A Persona da Campanha
    persona_name: Optional[str] = None
    demographic_snapshot: Optional[Dict[str, Any]] = {}
    current_situation: Optional[str] = None
    dream_outcome: Optional[str] = None
    failed_attempts: Optional[str] = None
    false_beliefs: Optional[List[str]] = []
    lethal_objections: Optional[List[str]] = []
    internal_dialogue: Optional[str] = None
    sophistication_level: str = "problem_aware"

    # Bloco 3: Arquitetura do Funil
    funnel_model: str = "perpetuo_vsl"
    funnel_stages: Optional[List[Dict[str, Any]]] = []
    traffic_sources: Optional[List[str]] = []
    retargeting_layers: Optional[List[str]] = []
    estimated_cpl: Optional[float] = None
    estimated_cac: Optional[float] = None
    target_roas: Optional[float] = None
    total_budget: float = 0.0

    # Bloco 4: A Stack de Valor
    core_deliverable: Optional[str] = None
    bonus_stack: Optional[List[Dict[str, Any]]] = []
    total_perceived_value: Optional[float] = None
    scarcity_element: Optional[str] = None
    urgency_element: Optional[str] = None
    risk_reversal: Optional[str] = None
    social_proof_assets: Optional[List[Dict[str, Any]]] = []

    # Bloco 5: O Especialista
    specialist_name: Optional[str] = None
    specialist_authority: Optional[str] = None
    specialist_story: Optional[str] = None
    specialist_philosophy: Optional[str] = None
    specialist_archetype: str = "o_arquiteto"
    communication_style: Optional[str] = None

    # Bloco 6: Cronograma e Metas
    campaign_name: Optional[str] = None
    warmup_start: Optional[datetime] = None
    traffic_start: Optional[datetime] = None
    launch_event_date: Optional[datetime] = None
    cart_open: Optional[datetime] = None
    cart_close: Optional[datetime] = None
    content_frequency: Optional[Dict[str, Any]] = {}
    revenue_goal: float = 0.0
    leads_goal: int = 0
    conversion_rate_target: float = 0.0

    # Bloco 7: Inteligência Competitiva e Contexto de Mercado
    market_temperature: str = "aquecido"
    top_competitors: Optional[List[Dict[str, Any]]] = []
    market_narrative: Optional[str] = None
    counter_narrative: Optional[str] = None
    seasonal_context: Optional[str] = None
    intent_tags: Optional[List[str]] = []

    raw_data: Optional[Dict[str, Any]] = {}

class CampaignBriefingResponse(CampaignBriefingCreate):
    id: int
    campaign_id: int
    tenant_id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

class CampaignBlueprintResponse(BaseModel):
    id: int
    campaign_id: int
    tenant_id: int
    big_idea: Dict[str, Any]
    funnel_blueprint: Dict[str, Any]
    asset_manifest: List[Dict[str, Any]]
    ai_model_used: str
    generation_status: str
    ai_reasoning: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

class CampaignAssetCreate(BaseModel):
    asset_type: str
    asset_name: str
    funnel_stage: str
    awareness_level: str
    intent_tags: Optional[List[str]] = []
    priority: str = "high"
    content: Optional[Dict[str, Any]] = {}
    copy_brief: Optional[str] = None
    reference_script_ids: Optional[List[int]] = []
    status: str = "draft"
    ai_model_used: Optional[str] = None

class CampaignAssetUpdate(BaseModel):
    asset_name: Optional[str] = None
    content: Optional[Dict[str, Any]] = None
    copy_brief: Optional[str] = None
    status: Optional[str] = None
    priority: Optional[str] = None
    intent_tags: Optional[List[str]] = None

class CampaignAssetResponse(BaseModel):
    id: int
    campaign_id: int
    tenant_id: int
    asset_type: str
    asset_name: str
    funnel_stage: str
    awareness_level: str
    intent_tags: List[str] = []
    priority: str
    content: Dict[str, Any] = {}
    copy_brief: Optional[str] = None
    reference_script_ids: List[int] = []
    status: str
    ai_model_used: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# =====================================================================
# PERSONA RESEARCH ENGINE — Schemas
# =====================================================================

class PlatformTargetConfig(BaseModel):
    """Configuração de extração para uma plataforma específica."""
    enabled: bool = True
    limit: int = 4000
    keywords: List[str] = []
    targets: List[str] = []       # subreddits, channels, profiles, hashtags

class PersonaStudyCreate(BaseModel):
    """Formulário de criação de estudo de persona (input do cliente)."""
    study_name: str = Field(..., description="Nome descritivo do estudo")
    
    # Formulário de Persona Expandido
    owner_name: Optional[str] = Field(None, description="Nome do dono do perfil / especialista")
    owner_instagram: Optional[str] = Field(None, description="Handle do Instagram do especialista")
    business_type: Optional[str] = Field(None, description="produto, servico, hibrido, em_definicao")
    business_description: Optional[str] = Field(None, description="Descrição do produto/serviço oferecido")
    price_range: Optional[str] = Field(None, description="Faixa de preço/ticket")
    unique_mechanism: Optional[str] = Field(None, description="O que diferencia este especialista")
    goals_short_term: Optional[str] = Field(None, description="Objetivos de curto prazo (0-3 meses)")
    goals_mid_term: Optional[str] = Field(None, description="Objetivos de médio prazo (3-12 meses)")
    goals_long_term: Optional[str] = Field(None, description="Objetivos de longo prazo (1-3 anos)")
    current_audience_size: Optional[int] = Field(None, description="Seguidores atuais (aproximado)")
    desired_audience_profile: Optional[str] = Field(None, description="Perfil desejado de seguidor/cliente")
    main_objection_from_clients: Optional[str] = Field(None, description="Principal objeção que ouve de clientes")
    google_business_name: Optional[str] = Field(None, description="Nome do negócio no Google Meu Negócio")

    audience_description: str = Field(..., description="Descrição detalhada do público-alvo")
    audience_keywords: List[str] = Field(..., description="Keywords para busca cross-platform")
    audience_language: str = Field(default="pt", description="Idioma principal da audiência")
    audience_geo: str = Field(default="Brasil", description="Foco geográfico")
    
    # Configuração de plataformas
    target_volume: int = Field(default=20000, description="Meta total de comentários")
    youtube: PlatformTargetConfig = Field(
        default_factory=lambda: PlatformTargetConfig(limit=10000),
        description="Config YouTube (10k default — comentários mais ricos)"
    )
    reddit: PlatformTargetConfig = Field(
        default_factory=lambda: PlatformTargetConfig(limit=4000),
        description="Config Reddit (4k default)"
    )
    instagram: PlatformTargetConfig = Field(
        default_factory=lambda: PlatformTargetConfig(limit=3000),
        description="Config Instagram (3k default)"
    )
    tiktok: PlatformTargetConfig = Field(
        default_factory=lambda: PlatformTargetConfig(limit=2000),
        description="Config TikTok (2k default)"
    )
    x: PlatformTargetConfig = Field(
        default_factory=lambda: PlatformTargetConfig(limit=1000),
        description="Config X/Twitter (1k default)"
    )

class StudyProgressResponse(BaseModel):
    """Resposta de progresso do estudo em andamento."""
    id: int
    study_name: Optional[str]
    status: str
    phase: Optional[str]
    comments_collected: int
    comments_cleaned: int
    comments_analyzed: int
    reddit_count: int
    youtube_count: int
    instagram_count: int
    tiktok_count: int
    x_count: int
    target_volume: int
    started_at: Optional[datetime]
    estimated_cost_usd: Optional[float]
    
    model_config = ConfigDict(from_attributes=True)

class PersonaStudyResponse(BaseModel):
    """Resposta completa de um estudo de persona finalizado."""
    id: int
    tenant_id: int
    study_name: Optional[str]
    status: str
    target_volume: int
    comments_collected: int
    comments_analyzed: int
    
    # Formulário de persona
    audience_description: Optional[str]
    audience_keywords: Optional[List[str]]
    audience_language: Optional[str]
    audience_geo: Optional[str]
    
    # Contadores
    reddit_count: int
    youtube_count: int
    instagram_count: int
    tiktok_count: int
    x_count: int
    
    # Resultados
    synthesis_result: Optional[Dict[str, Any]]
    ai_model_used: Optional[str]
    total_tokens_used: Optional[int]
    estimated_cost_usd: Optional[float]
    error_log: Optional[str]
    
    # Timestamps
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

class PersonaArchetypeResponse(BaseModel):
    """Resposta de um arquétipo de persona descoberto."""
    id: int
    study_id: int
    tenant_id: int
    archetype_name: str
    archetype_summary: str
    percentage_weight: Optional[float]
    
    pain_points: List[Dict[str, Any]]
    desires: List[Dict[str, Any]]
    objections: List[Dict[str, Any]]
    false_beliefs: Optional[List[Dict[str, Any]]]
    
    vocabulary_dna: Dict[str, Any]
    golden_quotes: List[str]
    
    awareness_level: Optional[str]
    buying_triggers: Optional[List[str]]
    content_preferences: Optional[Dict[str, Any]]
    
    source_comment_count: Optional[int]
    platforms_represented: Optional[Dict[str, Any]]
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

class RawCommentResponse(BaseModel):
    """Resposta de um comentário bruto (para inspeção/auditoria)."""
    id: int
    platform: str
    author: Optional[str]
    text: str
    text_clean: Optional[str]
    source_url: Optional[str]
    source_title: Optional[str]
    parent_topic: Optional[str]
    likes: int
    reply_count: int
    extracted_insights: Optional[Dict[str, Any]]
    collected_at: datetime
    original_created_at: Optional[datetime]
    
    model_config = ConfigDict(from_attributes=True)