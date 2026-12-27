from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Boolean, Float, UniqueConstraint, JSON
from sqlalchemy.orm import declarative_base, relationship
from datetime import datetime, timezone
from sqlalchemy.sql import func


Base = declarative_base()

# =====================================================================
# MÓDULO 1: AUTENTICAÇÃO CORPORATIVA (A Equipa)
# =====================================================================

class User(Base):
    """Tabela de Utilizadores (RBAC - Growth OS)"""
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(String, default="client") # 'admin', 'analyst', 'client'
    name = Column(String, nullable=True)
    avatar_url = Column(Text, nullable=True)
    
    xp_total = Column(Integer, default=0)
    streak_days = Column(Integer, default=0)
    
    # 2FA Settings (Email & TOTP / Google Authenticator)
    is_2fa_enabled = Column(Boolean, default=False)
    two_factor_code = Column(String, nullable=True)
    two_factor_expires_at = Column(DateTime(timezone=True), nullable=True)
    
    totp_secret = Column(String, nullable=True)
    is_totp_enabled = Column(Boolean, default=False)
    
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.now)
    
    # Relações
    tenants = relationship("Tenant", back_populates="owner")
    subscriptions = relationship("Subscription", back_populates="user", cascade="all, delete-orphan")
    activation_tokens = relationship("AccountActivationToken", back_populates="user", cascade="all, delete-orphan")

# =====================================================================
# MÓDULO 2: O NÚCLEO MULTI-TENANT (O Cofre de Clientes)
# =====================================================================

class Tenant(Base):
    """O Cliente/Marca. O coração do sistema."""
    __tablename__ = 'tenants'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    owner_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    name = Column(String, index=True, nullable=False)
    social_handle = Column(String, nullable=False) 
    niche = Column(String)
    macro_niche_slug = Column(String(120), nullable=True, index=True)
    subniche_slug = Column(String(120), nullable=True, index=True)
    custom_niche_label = Column(String(220), nullable=True)
    created_at = Column(DateTime, default=datetime.now)
    
    # 🎯 ENRIQUECIMENTO INTERNO ORION
    keywords = Column(String, nullable=True) 
    competitors = Column(JSON, nullable=True)
    personas = Column(JSON, nullable=True)
    falsa_crenca = Column(String, nullable=True)
    maior_medo = Column(String, nullable=True)
    transformacao_desejada = Column(String, nullable=True)
    strategic_tags = Column(JSON, default=list) # Omni-Tagging: Intencao macro do cliente
    
    encrypted_ig_session = Column(Text, nullable=True) # Cofre de Credenciais
    
    # Relações Descendentes
    owner = relationship("User", back_populates="tenants")
    personas_rel = relationship("Persona", back_populates="tenant", cascade="all, delete-orphan")
    tracked_profiles = relationship("TrackedProfile", back_populates="tenant", cascade="all, delete-orphan")
    social_insights = relationship("SocialInsight", back_populates="tenant", cascade="all, delete-orphan")
    persona_dossiers = relationship("PersonaDossier", back_populates="tenant", cascade="all, delete-orphan")
    
    # Relações de Brand Equity
    brand_equity = relationship("BrandEquity", back_populates="tenant", uselist=False, cascade="all, delete-orphan")
    brand_dossier = relationship("BrandDossier", back_populates="tenant", uselist=False, cascade="all, delete-orphan")
    
    alpha_signals = relationship("AlphaSignal", back_populates="tenant", cascade="all, delete-orphan")
    syndicate_episodes = relationship("MediaSyndicate", back_populates="tenant", cascade="all, delete-orphan")
    tessera_columns = relationship("TesseraColumn", back_populates="tenant", cascade="all, delete-orphan")
    
    # 🚀 CORREÇÃO CIRÚRGICA: Mapeamento bidirecional reinjetado
    authority_proofs = relationship("AuthorityProof", back_populates="tenant", cascade="all, delete-orphan")
    trend_insights = relationship("TrendInsight", back_populates="tenant", cascade="all, delete-orphan")
    
    # 🚀 NOVAS RELAÇÕES DE INTELIGÊNCIA (Data Lake de Consultoria)
    linkpage_completed = Column(Boolean, default=False)
    linkpage_data = Column(JSON, nullable=True)
    onboarding_completed_at = Column(DateTime(timezone=True), nullable=True) # Marco Zero para Liberação das 5 Abas (Drip Feed)
    lifecycle_stage = Column(String(50), default="paid", nullable=False) # 'paid', 'onboarding_started', 'brief_in_progress', 'brief_complete', 'research_processing', 'map_ready', 'page_draft', 'activated', 'in_progress', 'optimization_cycle'
    activated_at = Column(DateTime(timezone=True), nullable=True) # Ativação real: página publicada + 1 missão essencial com evidência
    
    client_briefing = relationship("ClientBriefing", back_populates="tenant", uselist=False, cascade="all, delete-orphan")
    web_traffic_intel = relationship("WebTrafficIntel", back_populates="tenant", cascade="all, delete-orphan")
    swipe_files = relationship("SwipeFile", back_populates="tenant", cascade="all, delete-orphan")
    ai_reports = relationship("AIExecutionLog", back_populates="tenant", cascade="all, delete-orphan")
    copy_generation_logs = relationship("CopyGenerationLog", back_populates="tenant", cascade="all, delete-orphan")
    async_tasks = relationship("AsyncTask", back_populates="tenant", cascade="all, delete-orphan")
    direct_messages = relationship("DirectMessage", back_populates="tenant", cascade="all, delete-orphan")
    subscriptions = relationship("Subscription", back_populates="tenant", cascade="all, delete-orphan")
    brand_assets = relationship("BrandAsset", back_populates="tenant", cascade="all, delete-orphan")
    assets = relationship("Asset", back_populates="tenant", cascade="all, delete-orphan")
    support_requests = relationship("SupportRequest", back_populates="tenant", cascade="all, delete-orphan")
    
    # 🌐 FASE 4: PÁGINA AUTORAL E CICLO DE PUBLICAÇÃO
    page_status = Column(String(30), default="draft", nullable=False) # 'draft', 'in_review', 'published', 'revision_requested'
    published_page_slug = Column(String(100), nullable=True)
    page_versions = relationship("PageVersion", back_populates="tenant", cascade="all, delete-orphan")
    page_revisions = relationship("PageRevision", back_populates="tenant", cascade="all, delete-orphan")

    # 🧭 FASE 5: MAPA ESTRATÉGICO E INTELIGÊNCIA DE MERCADO (SPEC §5.2, §8, AC-09, D4)
    map_status = Column(String(30), default="ready", nullable=False) # 'ready', 'generating', 'updating'
    strategic_map = relationship("StrategicMap", back_populates="tenant", uselist=False, cascade="all, delete-orphan")

    # 📊 FASE 6: TELEMETRIA, HIPÓTESES E MÉTRICAS AUTO-REPORTADAS (SPEC §11, AC-09, AC-10)
    linkpage_events = relationship("LinkpageEvent", back_populates="tenant", cascade="all, delete-orphan")
    hypotheses = relationship("Hypothesis", back_populates="tenant", cascade="all, delete-orphan")
    self_reported_metrics = relationship("SelfReportedMetric", back_populates="tenant", cascade="all, delete-orphan")

    # 🚀 MÓDULO 12: CONTENT FORGE (Redes Sociais)
    content_scripts = relationship("ContentScript", back_populates="tenant", cascade="all, delete-orphan")
    audience_intel = relationship("AudienceIntel", back_populates="tenant", cascade="all, delete-orphan")
    content_plans = relationship("ContentPlan", back_populates="tenant", cascade="all, delete-orphan")
    content_pieces = relationship("ContentPiece", back_populates="tenant", cascade="all, delete-orphan")

    # 🧠 MÓDULO 13: PERSONA RESEARCH ENGINE
    persona_studies = relationship("PersonaStudy", back_populates="tenant", cascade="all, delete-orphan")
    persona_archetypes = relationship("PersonaArchetype", back_populates="tenant", cascade="all, delete-orphan")


class Persona(Base):
    """Segmentação Macro"""
    __tablename__ = 'personas'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey('tenants.id'), nullable=False)
    name = Column(String, nullable=False)
    age_range = Column(String)
    
    tenant = relationship("Tenant", back_populates="personas_rel")

# =====================================================================
# NOVA FASE 4: BRAND EQUITY E NEURO-SEMÂNTICA (Pilares 1 e 2)
# =====================================================================

class BrandEquity(Base):
    """O COFRE DO MONOPÓLIO"""
    __tablename__ = 'brand_equity'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey('tenants.id'), unique=True, nullable=False)
    
    shadow_fear = Column(Text) 
    mimetic_mediator = Column(String) 
    mimetic_rival = Column(String) 
    
    lexicon_tribal = Column(JSON, default=list) 
    lexicon_taboo = Column(JSON, default=list) 
    
    category_pov = Column(Text) 
    archetype = Column(String) 
    tone_of_voice = Column(String) 
    brand_rituals = Column(JSON, default=list) 
    
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    
    tenant = relationship("Tenant", back_populates="brand_equity")

class BrandIdentity(Base):
    """Córtex Semiótico (JSON Dinâmico)"""
    __tablename__ = 'brand_identities'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey('tenants.id', ondelete="CASCADE"), unique=True, nullable=False)
    dna_payload = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    
    tenant = relationship("Tenant", backref="brand_identity_rel")

class PersonaDossier(Base):
    """A Síntese Comportamental"""
    __tablename__ = 'persona_dossiers'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey('tenants.id'), nullable=False)
    
    macro_sentiment = Column(String) 
    core_desire = Column(Text)       
    hidden_objection = Column(Text)  
    awareness_level = Column(String) 
    golden_quotes = Column(JSON, default=dict)     
    
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    
    tenant = relationship("Tenant", back_populates="persona_dossiers")

# =====================================================================
# MÓDULO 3: ESPIONAGEM COMPETITIVA (Pilar 3 e Arena)
# =====================================================================

class TrackedProfile(Base):
    """Os Alvos do Radar"""
    __tablename__ = 'tracked_profiles'
    __table_args__ = (UniqueConstraint('tenant_id', 'username', name='uix_tenant_username'),)
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey('tenants.id', ondelete="CASCADE"), nullable=False)
    username = Column(String, index=True, nullable=False)
    niche = Column(String) 
    is_client_account = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    
    added_at = Column(DateTime, default=datetime.now)
    last_scraped_at = Column(DateTime, nullable=True)
    
    tenant = relationship("Tenant", back_populates="tracked_profiles")
    ads = relationship("CompetitorAd", back_populates="tracked_profile", cascade="all, delete-orphan")
    war_room_entries = relationship("CompetitorWarRoom", back_populates="tracked_profile", cascade="all, delete-orphan")

class CompetitorAd(Base):
    """O Scanner de Tráfego Pago"""
    __tablename__ = 'competitor_ads'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    tracked_profile_id = Column(Integer, ForeignKey('tracked_profiles.id', ondelete="CASCADE"), nullable=False)
    format = Column(String) 
    hook_text = Column(Text)
    days_active = Column(Integer, default=1)
    status = Column(String) 
    last_seen_at = Column(DateTime, default=datetime.now)
    
    tracked_profile = relationship("TrackedProfile", back_populates="ads")

class CompetitorWarRoom(Base):
    """O Auditor de Vulnerabilidade Corporativa"""
    __tablename__ = 'competitor_war_room'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    tracked_profile_id = Column(Integer, ForeignKey('tracked_profiles.id', ondelete="CASCADE"), nullable=False)
    
    campaign_url = Column(String, nullable=False)
    detected_hook = Column(Text)
    cialdini_trigger = Column(String)
    
    market_gap = Column(Text) 
    counter_strategy = Column(Text) 
    offer_stack = Column(Text)
    market_sophistication = Column(String)
    detected_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    
    tracked_profile = relationship("TrackedProfile", back_populates="war_room_entries")

# =====================================================================
# MÓDULO 4: ORÁCULO PREDITIVO E DATA LAKE (Pilar 4)
# =====================================================================

class SocialInsight(Base):
    """OUVIDORIA SOCIAL"""
    __tablename__ = 'social_insights'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey('tenants.id', ondelete="CASCADE"), nullable=False)
    platform = Column(String, nullable=False)
    quote = Column(Text, nullable=False)
    category = Column(String, nullable=False)
    intensity = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.now)
    
    tenant = relationship("Tenant", back_populates="social_insights")

class AlphaSignal(Base):
    """O Oráculo Preditivo"""
    __tablename__ = "alpha_signals"
    
    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False)
    term = Column(String, nullable=False) 
    source = Column(String) 
    stage = Column(String) 
    momentum = Column(String) 
    recommendation = Column(String) 
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    
    tenant = relationship("Tenant", back_populates="alpha_signals")

class AuthorityProof(Base):
    """Acervo de Provas Científicas"""
    __tablename__ = "authority_proofs"
    
    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"))
    title = Column(String)
    source_url = Column(String)
    source_name = Column(String)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    
    tenant = relationship("Tenant", back_populates="authority_proofs")

class TrendInsight(Base):
    """Armazena as tendências efêmeras"""
    __tablename__ = 'trend_insights'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey('tenants.id', ondelete="CASCADE"), nullable=False)
    topic = Column(String, nullable=False)
    category = Column(String)
    heat = Column(String)
    source_url = Column(String)
    created_at = Column(DateTime, default=datetime.now)
    
    tenant = relationship("Tenant", back_populates="trend_insights")

# =====================================================================
# MÓDULO 5: O SINDICATO DE MÍDIA (Pilar 5 - Showrunner)
# =====================================================================

class MediaSyndicate(Base):
    """Kanban de Retenção Narrativa"""
    __tablename__ = 'media_syndicate'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey('tenants.id', ondelete="CASCADE"), nullable=False)
    
    season = Column(Integer, default=1)
    episode = Column(Integer, default=1)
    title = Column(String, nullable=False)
    neuro_type = Column(String, nullable=False) 
    
    script_core = Column(Text) 
    open_loop = Column(Text) 
    status = Column(String, default="Rascunho") 
    
    scheduled_date = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    
    tenant = relationship("Tenant", back_populates="syndicate_episodes")

# =====================================================================
# MÓDULO 6: HISTÓRICO DE CRESCIMENTO E VÓRTEX
# =====================================================================

class ProfileHistory(Base):
    """Gráfico Linear do Histórico da Conta."""
    __tablename__ = 'profile_history'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String, index=True, nullable=False)
    date = Column(DateTime, index=True, nullable=False)
    followers = Column(Integer, default=0)
    following = Column(Integer, default=0)
    posts_count = Column(Integer, default=0)

class Post(Base):
    """O Arquivo Central do Post Orgânico."""
    __tablename__ = 'posts'
    
    shortcode = Column(String, primary_key=True)
    username = Column(String, index=True, nullable=False)
    published_at = Column(DateTime)
    media_type = Column(String)
    caption = Column(Text)
    url = Column(String)
    hook_strategy = Column(String, nullable=True) 

class PostSnapshot(Base):
    """Radar Constante de Métricas do Post."""
    __tablename__ = 'post_snapshots'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    post_shortcode = Column(String, ForeignKey('posts.shortcode', ondelete="CASCADE"), nullable=False)
    date = Column(DateTime, index=True, nullable=False)
    likes = Column(Integer, default=0)
    comments = Column(Integer, default=0)
    views = Column(Integer, default=0)
    saves = Column(Integer, default=0)
    engagement_rate = Column(Float, default=0.0)

class TesseraColumn(Base):
    """As colunas do Kanban."""
    __tablename__ = 'tessera_columns'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey('tenants.id', ondelete="CASCADE"), nullable=False)
    name = Column(String, nullable=False)
    order_index = Column(Integer, default=0)
    
    tenant = relationship("Tenant", back_populates="tessera_columns")
    tasks = relationship("TesseraTask", back_populates="column", cascade="all, delete-orphan")

class TesseraTask(Base):
    """As tarefas do Kanban."""
    __tablename__ = 'tessera_tasks'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    column_id = Column(Integer, ForeignKey('tessera_columns.id', ondelete="CASCADE"), nullable=False)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    assigned_to = Column(String, nullable=True)
    due_date = Column(DateTime, nullable=True)
    priority = Column(String, default="normal") # 'low', 'normal', 'high', 'urgent'
    order_index = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.now)
    
    column = relationship("TesseraColumn", back_populates="tasks")

# =====================================================================
# MÓDULO 7: GESTÃO ESTRATÉGICA E INTELIGÊNCIA APLICADA
# =====================================================================

class ClientBriefing(Base):
    """A GÊNESIS DO PROJETO."""
    __tablename__ = 'client_briefings'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey('tenants.id', ondelete="CASCADE"), unique=True, nullable=False)
    niche = Column(String, nullable=True)
    project_name = Column(String, nullable=True)
    
    business_goal = Column(Text)            
    target_audience_raw = Column(Text)      
    current_challenges = Column(Text)       
    product_ecosystem = Column(JSON, default=dict)        
    unique_value_proposition_raw = Column(Text)
    
    # 🎯 DADOS DE 8-DÍGITOS (DEEP BRIEFING)
    funnel_metrics = Column(JSON, default=dict) # Opt-in, VSL CVR, CAC, LTV
    scaling_bottlenecks = Column(Text) # Gargalos atuais (Onde sangra?)
    competitor_moats = Column(Text) # Fossos dos Concorrentes

    # 🎨 ASSETS DE MARCA (Novo Modelo SaaS Orion)
    brand_colors = Column(JSON, default=list)      # Ex: ["#FF0000", "#000000"]
    brand_typography = Column(JSON, default=dict)  # Ex: {"primary": "Inter", "secondary": "Playfair"}
    brand_logos = Column(JSON, default=list)       # URLs para logos (S3/Cloudinary)
    brand_references = Column(JSON, default=list)  # Concorrentes visuais/Referências
    brand_links = Column(JSON, default=list)       # Links institucionais/Redes Sociais

    # ⚙️ QUEUE & GERAÇÃO (Processamento V8)
    generation_status = Column(String(50), default="PENDING") # PENDING, QUEUED, PROCESSING, COMPLETED, ERROR
    generation_started_at = Column(DateTime(timezone=True), nullable=True)
    generation_completed_at = Column(DateTime(timezone=True), nullable=True)
    generated_pdfs = Column(JSON, default=dict) # Guarda os links pros PDFs gerados

    # 📝 PROGRESSIVE ONBOARDING & AUTOSAVE (Fase 2)
    status = Column(String(50), default="draft", nullable=False) # 'draft', 'submitted', 'processing', 'completed'
    version = Column(Integer, default=1, nullable=False)
    completeness = Column(Float, default=0.0, nullable=False)
    current_step = Column(Integer, default=1, nullable=False)
    answers = Column(JSON, default=dict, nullable=False)
    missing_fields = Column(JSON, default=list, nullable=False)

    raw_data = Column(JSON, nullable=True)
    raw_form_data = Column(JSON, default=dict)            
    
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    
    tenant = relationship("Tenant", back_populates="client_briefing")

class WebTrafficIntel(Base):
    """O RASTREADOR DE TRÁFEGO E VSLs."""
    __tablename__ = 'web_traffic_intel'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey('tenants.id', ondelete="CASCADE"), nullable=False)
    
    competitor_url = Column(String, nullable=False, index=True)
    monthly_visits_estimate = Column(Integer, default=0)
    top_keywords = Column(JSON, default=list)              
    
    vsl_transcript = Column(Text)            
    sales_page_copy = Column(Text)          
    
    captured_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    
    tenant = relationship("Tenant", back_populates="web_traffic_intel")

class SwipeFile(Base):
    """A BIBLIOTECA DE OURO (O Cérebro de Referências)."""
    __tablename__ = 'swipe_files'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey('tenants.id', ondelete="CASCADE"), nullable=False)
    
    category = Column(String, nullable=False, index=True) 
    content = Column(Text, nullable=False)                
    source_url = Column(String)                            
    
    performance_score = Column(Integer, default=0)        
    ai_breakdown = Column(JSON, default=dict)                           
    
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    
    tenant = relationship("Tenant", back_populates="swipe_files")

class AIExecutionLog(Base):
    """O DIÁRIO DE BORDO DA IA (Trackrecord)."""
    __tablename__ = 'ai_execution_logs'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey('tenants.id', ondelete="CASCADE"), nullable=False)
    
    report_type = Column(String, nullable=False, index=True) 
    content_md = Column(Text, nullable=False)                
    parameters_used = Column(JSON, default=dict)                             
    
    generated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    
    tenant = relationship("Tenant", back_populates="ai_reports")

# =====================================================================
# MÓDULO 8: O GRAFO DE CONHECIMENTO (SWIPE FILE MULTIDIMENSIONAL)
# =====================================================================

class SwipeSource(Base):
    """A FONTE DA INTELIGÊNCIA."""
    __tablename__ = 'swipe_sources'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, unique=True, nullable=False)
    category = Column(String, nullable=False) 
    market = Column(String) 
    authority_score = Column(Integer, default=50) 
    
    assets = relationship("SwipeAsset", back_populates="source", cascade="all, delete-orphan")
    tactics = relationship("TacticalIntel", back_populates="source", cascade="all, delete-orphan")

class SwipeAsset(Base):
    """A MATÉRIA-PRIMA."""
    __tablename__ = 'swipe_assets'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    source_id = Column(Integer, ForeignKey('swipe_sources.id', ondelete="CASCADE"), nullable=False)
    tenant_id = Column(Integer, ForeignKey('tenants.id', ondelete="CASCADE"), nullable=True) 
    
    asset_type = Column(String, index=True) 
    title_or_hook = Column(Text, nullable=False)
    clean_content = Column(Text, nullable=False) 
    original_url = Column(String)
    intent_tags = Column(JSON, default=list) # Omni-Tagging: Intencoes da carta original
    
    extracted_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    
    source = relationship("SwipeSource", back_populates="assets")
    autopsy = relationship("CognitiveAutopsy", back_populates="asset", uselist=False, cascade="all, delete-orphan")
    cro_heuristics = relationship("CROHeuristic", back_populates="asset", cascade="all, delete-orphan")

class CognitiveAutopsy(Base):
    """A ENGENHARIA REVERSA (O Porquê funciona)."""
    __tablename__ = 'cognitive_autopsies'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    asset_id = Column(Integer, ForeignKey('swipe_assets.id', ondelete="CASCADE"), unique=True, nullable=False)
    
    awareness_level = Column(String) 
    core_emotion = Column(String) 
    big_idea = Column(Text) 
    structural_framework = Column(String) 
    psychological_triggers = Column(JSON, default=list) 
    
    asset = relationship("SwipeAsset", back_populates="autopsy")

class CROHeuristic(Base):
    """A CIÊNCIA DA CONVERSÃO (O Cótex Científico)."""
    __tablename__ = 'cro_heuristics'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    asset_id = Column(Integer, ForeignKey('swipe_assets.id', ondelete="CASCADE"), nullable=True) 
    
    rule_name = Column(String, nullable=False) 
    friction_type = Column(String) 
    actionable_insight = Column(Text) 
    
    asset = relationship("SwipeAsset", back_populates="cro_heuristics")

class TacticalIntel(Base):
    """HACKS E TENDÊNCIAS EFÊMERAS (As Trincheiras)."""
    __tablename__ = 'tactical_intel'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    source_id = Column(Integer, ForeignKey('swipe_sources.id', ondelete="CASCADE"), nullable=False)
    
    trend_name = Column(String, nullable=False) 
    market_pulse = Column(String) 
    actionable_hack = Column(Text) 
    discovered_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    
    source = relationship("SwipeSource", back_populates="tactics")

# =====================================================================
# MÓDULO 9: O COFRE DE IDENTIDADE (BRAND LOCK & ESTRATÉGIA)
# =====================================================================

class BrandDossier(Base):
    """O Dossiê Inquebrável da Marca."""
    __tablename__ = 'brand_dossiers'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey('tenants.id', ondelete="CASCADE"), unique=True, nullable=False)
    
    persona_profile = Column(JSON, nullable=False, default=dict) 
    cult_branding = Column(JSON, nullable=False, default=dict) 
    errc_matrix = Column(JSON, nullable=False, default=dict) 
    funnel_strategy = Column(JSON, nullable=True, default=dict) 
    
    generated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), onupdate=lambda: datetime.now(timezone.utc))

    tenant = relationship("Tenant", back_populates="brand_dossier")

class MarketingPlanVersion(Base):
    """Ciclo de Vida do Dossiê Estratégico de Marketing."""
    __tablename__ = 'marketing_plan_versions'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey('tenants.id', ondelete="CASCADE"), nullable=False)
    
    version = Column(Integer, default=1)
    status = Column(String) # 'draft', 'reviewed', 'recalibrated', 'manager_reviewed', 'final'
    
    content = Column(JSON, nullable=False) 
    ai_reviewer_feedback = Column(JSON, nullable=True) 
    manager_feedback = Column(Text, nullable=True) 
    
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), onupdate=lambda: datetime.now(timezone.utc))
    
    tenant = relationship("Tenant", backref="marketing_plan_versions")

# =====================================================================
# MÓDULO 10: MEMÓRIA DE LONGO PRAZO E TELEMETRIA AUTÓNOMA
# =====================================================================

class CopyGenerationLog(Base):
    """O Diário de Bordo Autónomo do Copy Chief."""
    __tablename__ = 'copy_generation_logs'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey('tenants.id', ondelete="CASCADE"), nullable=False)
    
    asset_type = Column(String, index=True, nullable=False) 
    briefing = Column(Text)
    generated_copy = Column(Text, nullable=False)
    ai_reasoning = Column(Text)
    
    client_score = Column(Integer, nullable=True) 
    client_feedback = Column(Text, nullable=True)
    
    external_tracking_url = Column(String, nullable=True, unique=True) 
    apify_days_active = Column(Integer, default=0) 
    apify_engagement = Column(Integer, default=0) 
    autonomous_score = Column(Integer, nullable=True) 
    
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    last_telemetry_sync = Column(DateTime(timezone=True), nullable=True) 

    tenant = relationship("Tenant", back_populates="copy_generation_logs")

# ==============================================================================
# GAMIFICAÇÃO E GESTÃO DE MISSÕES (Módulo de Produtividade)
# ==============================================================================

class Quest(Base):
    """Missões diárias/semanais atribuídas aos membros da equipa."""
    __tablename__ = "quests"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey('tenants.id', ondelete="CASCADE"), nullable=False)
    assigned_to_user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    
    task_description = Column(String(500), nullable=False)
    quest_type = Column(String)
    xp_reward = Column(Integer, default=10)
    is_completed = Column(Boolean, default=False)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)

    user = relationship("User", backref="quests")

# ==============================================================================
# MONITORAMENTO E METAS INSTITUCIONAIS DE CAMPANHAS DE 7 DÍGITOS
# ==============================================================================

class Campaign(Base):
    """Campanhas de Marketing Institucional do Cliente."""
    __tablename__ = "campaigns"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey('tenants.id', ondelete="CASCADE"), nullable=False)
    name = Column(String(255), nullable=False)
    objective = Column(Text, nullable=True) # Ex: Lançamento de 7 dígitos, Branding, Captação
    status = Column(String(50), default="planejamento") # planejamento, ativa, concluida, pausada
    campaign_type = Column(String(50), default="perpetuo_vsl") # lancamento_semente, perpetuo_vsl, etc.
    budget = Column(Float, default=0.0)
    start_date = Column(DateTime(timezone=True), nullable=True)
    end_date = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    tenant = relationship("Tenant", backref="campaigns")
    goals = relationship("CampaignGoal", back_populates="campaign", cascade="all, delete-orphan")
    briefing = relationship("CampaignBriefing", back_populates="campaign", uselist=False, cascade="all, delete-orphan")
    blueprint = relationship("CampaignBlueprint", back_populates="campaign", uselist=False, cascade="all, delete-orphan")
    assets = relationship("CampaignAsset", back_populates="campaign", cascade="all, delete-orphan")

class CampaignGoal(Base):
    """Metas Quantitativas e Qualitativas da Campanha."""
    __tablename__ = "campaign_goals"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, autoincrement=True)
    campaign_id = Column(Integer, ForeignKey('campaigns.id', ondelete="CASCADE"), nullable=False)
    metric_name = Column(String(100), nullable=False) # Ex: Faturamento, Leads, CPL, ROAS
    target_value = Column(Float, nullable=False)
    current_value = Column(Float, default=0.0)
    unit = Column(String(20), default="BRL") # BRL, QTD, PCT
    deadline = Column(DateTime(timezone=True), nullable=True)

    campaign = relationship("Campaign", back_populates="goals")

class CampaignBriefing(Base):
    """O FORMULÁRIO DE BRIEFING DE 8-DÍGITOS (Campaign Architect - Passo 1)."""
    __tablename__ = "campaign_briefings"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, autoincrement=True)
    campaign_id = Column(Integer, ForeignKey('campaigns.id', ondelete="CASCADE"), unique=True, nullable=False)
    tenant_id = Column(Integer, ForeignKey('tenants.id', ondelete="CASCADE"), nullable=False)

    # Bloco 1: A Oferta (Nuclear)
    offer_name = Column(String(255), nullable=False)
    offer_type = Column(String(50), default="mentoria") # mentoria, curso, servico, saas, evento_presencial, evento_online, comunidade, produto_fisico
    price_point = Column(Float, default=0.0)
    price_anchor = Column(Float, nullable=True)
    payment_options = Column(JSON, default=dict) # {"a_vista": 4997, "parcelado": "12x 497"}
    unique_mechanism = Column(Text, nullable=False) # O Mecanismo Único / Método Proprietário
    origin_story = Column(Text, nullable=True) # Como o método foi descoberto
    transformation_promise = Column(Text, nullable=False) # Promessa específica e mensurável
    guarantee = Column(Text, nullable=True) # Garantia incondicional / condicional

    # Bloco 2: A Persona da Campanha
    persona_name = Column(String(255), nullable=True)
    demographic_snapshot = Column(JSON, default=dict) # {"idade": "30-45", "genero": "M", ...}
    current_situation = Column(Text, nullable=True) # Onde ele está agora / Dia a dia real
    dream_outcome = Column(Text, nullable=True) # Onde ela quer chegar
    failed_attempts = Column(Text, nullable=True) # O que já tentou e falhou
    false_beliefs = Column(JSON, default=list) # Falsas crenças
    lethal_objections = Column(JSON, default=list) # Objeções letais
    internal_dialogue = Column(Text, nullable=True) # Monólogo interior / medos secretos
    sophistication_level = Column(String(50), default="problem_aware") # unaware, problem_aware, solution_aware, product_aware, most_aware

    # Bloco 3: Arquitetura do Funil
    funnel_model = Column(String(50), default="perpetuo_vsl") # lancamento_semente, perpetuo_vsl, etc.
    funnel_stages = Column(JSON, default=list) # [{"stage": "Ad", "asset": "..."}, ...]
    traffic_sources = Column(JSON, default=list) # ["meta_ads", "google_ads", ...]
    retargeting_layers = Column(JSON, default=list) # Camadas de remarketing
    estimated_cpl = Column(Float, nullable=True)
    estimated_cac = Column(Float, nullable=True)
    target_roas = Column(Float, nullable=True)
    total_budget = Column(Float, default=0.0)

    # Bloco 4: A Stack de Valor
    core_deliverable = Column(Text, nullable=True) # Entregável principal
    bonus_stack = Column(JSON, default=list) # [{"name": "...", "perceived_value": 2997}]
    total_perceived_value = Column(Float, nullable=True)
    scarcity_element = Column(Text, nullable=True) # Escassez
    urgency_element = Column(Text, nullable=True) # Urgência
    risk_reversal = Column(Text, nullable=True) # Reversão de risco
    social_proof_assets = Column(JSON, default=list) # Provas sociais disponíveis

    # Bloco 5: O Especialista
    specialist_name = Column(String(255), nullable=True)
    specialist_authority = Column(Text, nullable=True) # Currículo / Números / Resultados
    specialist_story = Column(Text, nullable=True) # Jornada do herói compacta
    specialist_philosophy = Column(Text, nullable=True) # Visão de mundo / Tese contrarian
    specialist_archetype = Column(String(50), default="o_arquiteto")
    communication_style = Column(Text, nullable=True)

    # Bloco 6: Cronograma e Metas
    campaign_name = Column(String(255), nullable=True)
    warmup_start = Column(DateTime(timezone=True), nullable=True)
    traffic_start = Column(DateTime(timezone=True), nullable=True)
    launch_event_date = Column(DateTime(timezone=True), nullable=True)
    cart_open = Column(DateTime(timezone=True), nullable=True)
    cart_close = Column(DateTime(timezone=True), nullable=True)
    content_frequency = Column(JSON, default=dict) # {"warmup": "2x/dia", ...}
    revenue_goal = Column(Float, default=0.0)
    leads_goal = Column(Integer, default=0)
    conversion_rate_target = Column(Float, default=0.0)

    # Bloco 7: Inteligência Competitiva e Contexto de Mercado
    market_temperature = Column(String(50), default="aquecido") # virgem, aquecido, saturado, queimado
    top_competitors = Column(JSON, default=list) # [{"name": "...", "weakness": "..."}]
    market_narrative = Column(Text, nullable=True) # O clichê da categoria
    counter_narrative = Column(Text, nullable=True) # A contra-narrativa
    seasonal_context = Column(Text, nullable=True)
    intent_tags = Column(JSON, default=list) # 3-5 Omni-Tags

    raw_data = Column(JSON, default=dict)
    campaign = relationship("Campaign", back_populates="briefing")
    tenant = relationship("Tenant")

class CampaignBlueprint(Base):
    """O CÉREBRO ESTRATÉGICO DE CAMPANHA (Campaign Architect - Passo 2)."""
    __tablename__ = "campaign_blueprints"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, autoincrement=True)
    campaign_id = Column(Integer, ForeignKey('campaigns.id', ondelete="CASCADE"), unique=True, nullable=False)
    tenant_id = Column(Integer, ForeignKey('tenants.id', ondelete="CASCADE"), nullable=False)

    # Output 1: Big Idea (A Tese Central)
    big_idea = Column(JSON, default=dict) # {statement, rationale, enemy_narrative, hero_mechanism, emotional_arc}

    # Output 2: Funnel Blueprint (Plano de Funil Etapa por Etapa)
    funnel_blueprint = Column(JSON, default=dict) # {stages: [{stage_number, stage_name, objective, awareness_level, assets_required, psychological_triggers, kpis, copy_brief}]}

    # Output 3: Asset Manifest (Inventário Completo de Peças a Produzir)
    asset_manifest = Column(JSON, default=list) # [{asset_type, asset_name, funnel_stage, awareness_level, intent_tags, copy_brief, reference_scripts, priority}]

    # Metadados de IA e Auditoria
    ai_model_used = Column(String(50), default="gpt-4o-mini")
    generation_status = Column(String(50), default="pending") # pending, generating, completed, failed
    ai_reasoning = Column(Text, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    campaign = relationship("Campaign", back_populates="blueprint")
    tenant = relationship("Tenant")

class CampaignAsset(Base):
    """RECEPTÁCULO POLIMÓRFICO DE ATIVOS DE CAMPANHA (Passo 3)."""
    __tablename__ = "campaign_assets"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, autoincrement=True)
    campaign_id = Column(Integer, ForeignKey('campaigns.id', ondelete="CASCADE"), nullable=False)
    tenant_id = Column(Integer, ForeignKey('tenants.id', ondelete="CASCADE"), nullable=False)

    # Classificação e Funil
    asset_type = Column(String(50), nullable=False) # email, ad_video, ad_image, ad_carousel, landing_page, vsl_script, sales_page, whatsapp_script, organic_reel, organic_carousel
    asset_name = Column(String(255), nullable=False)
    funnel_stage = Column(String(100), nullable=False)
    awareness_level = Column(String(50), nullable=False)
    intent_tags = Column(JSON, default=list)
    priority = Column(String(20), default="high") # critical, high, medium, low

    # Conteúdo Polimórfico (O coração flexível)
    content = Column(JSON, default=dict)

    # Briefing e Referências
    copy_brief = Column(Text, nullable=True)
    reference_script_ids = Column(JSON, default=list)

    # Ciclo de Vida e Auditoria
    status = Column(String(50), default="draft") # draft, generating, review, approved, published
    ai_model_used = Column(String(50), nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    campaign = relationship("Campaign", back_populates="assets")
    tenant = relationship("Tenant")

# ==============================================================================
# MÓDULO 11: TAREFAS ASSÍNCRONAS E PROCESSAMENTO EM SEGUNDO PLANO
# ==============================================================================

class AsyncTask(Base):
    """Tarefas Assíncronas do Sistema (ex: Ingestão de RAG, Scraping)."""
    __tablename__ = "async_tasks"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, autoincrement=True)
    task_id = Column(String(100), unique=True, nullable=False, index=True)
    task_type = Column(String(50), nullable=False) # 'rag_ingestion', 'apify_scrape', 'generation'
    status = Column(String(50), default="pending") # 'pending', 'running', 'completed', 'failed'
    progress = Column(Integer, default=0) # 0 a 100
    result_data = Column(JSON, nullable=True)
    error_message = Column(Text, nullable=True)
    
    tenant_id = Column(Integer, ForeignKey('tenants.id', ondelete="CASCADE"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    tenant = relationship("Tenant", back_populates="async_tasks")

# =====================================================================
# MÓDULO 12: CONTENT FORGE — PRODUÇÃO DE CONTEÚDO SOCIAL
# =====================================================================

class ContentScript(Base):
    """Scripts prontos derivados das Cartas de Sucesso."""
    __tablename__ = 'content_scripts'
    __table_args__ = {'extend_existing': True}
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey('tenants.id', ondelete="CASCADE"), nullable=False)
    autopsy_id = Column(Integer, ForeignKey('cognitive_autopsies.id', ondelete="SET NULL"), nullable=True)
    
    format_type = Column(String, nullable=False)      # 'reel', 'carousel', 'static'
    hook = Column(Text, nullable=False)                # Gancho dos primeiros 3s
    script_body = Column(Text, nullable=False)          # Corpo do script
    cta = Column(Text)                                  # Call to Action
    argumentative_line = Column(Text)                   # Linha argumentativa única
    retention_framework = Column(String)                # Ex: "Pattern Interrupt + Curiosity Gap"
    intent_tags = Column(JSON, default=list)            # Omni-Tagging: Intenções do script
    
    engagement_priority = Column(JSON, default=dict)    # {"retention": 1, "save": 2, "comment": 3, ...}
    estimated_duration = Column(Integer, nullable=True)  # Segundos (para Reels)
    slide_count = Column(Integer, nullable=True)         # Slides (para Carrossel)
    
    status = Column(String, default="vault")            # 'vault', 'planned', 'published', 'archived'
    source_tag = Column(String, nullable=True)           # Tag de rastreamento da carta original
    
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    
    tenant = relationship("Tenant", back_populates="content_scripts")

class AudienceIntel(Base):
    """Inteligência de Audiência consolidada (Persona + Trending + Cultural)."""
    __tablename__ = 'audience_intel'
    __table_args__ = {'extend_existing': True}
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey('tenants.id', ondelete="CASCADE"), nullable=False)
    
    intel_type = Column(String, nullable=False, index=True)  # 'belief', 'fear', 'dream', 'trending', 'cultural_ref', 'despise', 'admire'
    topic = Column(String, nullable=False)
    description = Column(Text)
    source = Column(String)                                   # 'scraping', 'persona_study', 'manual'
    relevance_score = Column(Integer, default=50)              # 0-100
    
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    expires_at = Column(DateTime(timezone=True), nullable=True)  # Para trending topics efêmeros
    
    tenant = relationship("Tenant", back_populates="audience_intel")

class ContentPlan(Base):
    """Plano de conteúdo por período (semestre/trimestre/mês)."""
    __tablename__ = 'content_plans'
    __table_args__ = {'extend_existing': True}
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey('tenants.id', ondelete="CASCADE"), nullable=False)
    
    period_type = Column(String, nullable=False)              # 'semester', 'quarter', 'month'
    period_label = Column(String, nullable=False)             # Ex: "2026-S2", "2026-Q3", "2026-08"
    version = Column(Integer, default=1)
    status = Column(String, default="draft")                  # 'draft', 'approved', 'active', 'completed'
    
    strategic_goals = Column(JSON, nullable=False)             # Metas do período
    content_pillars = Column(JSON, nullable=False)             # Pilares temáticos
    format_distribution = Column(JSON, nullable=False)         # {"reel": 60, "carousel": 30, "static": 10}
    editorial_calendar = Column(JSON, nullable=True)           # Apenas para mês: calendário detalhado
    focus_tags = Column(JSON, default=list)                    # Omni-Tagging: Foco estratégico do período
    
    performance_review = Column(JSON, nullable=True)           # Retroanálise do período anterior
    ai_reasoning = Column(Text, nullable=True)                 # Justificativa estratégica da IA
    
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), onupdate=lambda: datetime.now(timezone.utc))
    
    tenant = relationship("Tenant", back_populates="content_plans")

class ContentPiece(Base):
    """Peça de conteúdo individual pronta para publicação."""
    __tablename__ = 'content_pieces'
    __table_args__ = {'extend_existing': True}
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    plan_id = Column(Integer, ForeignKey('content_plans.id', ondelete="CASCADE"), nullable=False)
    tenant_id = Column(Integer, ForeignKey('tenants.id', ondelete="CASCADE"), nullable=False)
    script_id = Column(Integer, ForeignKey('content_scripts.id', ondelete="SET NULL"), nullable=True)
    
    format_type = Column(String, nullable=False)              # 'reel', 'carousel', 'static'
    title = Column(String, nullable=False)
    hook = Column(Text, nullable=False)
    full_script = Column(Text, nullable=False)                # Script completo
    caption = Column(Text)                                     # Legenda para publicação
    hashtags = Column(JSON, default=list)
    cta = Column(Text)
    tracking_first_line = Column(String, nullable=True, index=True) # Marcador para o Scraper ligar ao Post real
    
    content_pillar = Column(String)                            # Pilar temático
    awareness_level = Column(String)                           # Schwartz
    engagement_target = Column(String)                         # 'retention', 'save', 'comment', etc.
    
    scheduled_date = Column(DateTime(timezone=True), nullable=True)
    publish_status = Column(String, default="draft")           # 'draft', 'approved', 'published'
    intent_tags = Column(JSON, default=list)                   # Omni-Tagging: Intenção final da peça
    
    # Métricas pós-publicação (para o feedback loop)
    actual_views = Column(Integer, nullable=True)
    actual_likes = Column(Integer, nullable=True)
    actual_saves = Column(Integer, nullable=True)
    actual_comments = Column(Integer, nullable=True)
    actual_shares = Column(Integer, nullable=True)
    performance_grade = Column(String, nullable=True)          # 'S', 'A', 'B', 'C', 'F'
    
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    
    plan = relationship("ContentPlan", backref="pieces")
    tenant = relationship("Tenant", back_populates="content_pieces")


# =====================================================================
# MÓDULO 13: PERSONA RESEARCH ENGINE (Extração Massiva & Psicografia)
# =====================================================================

class PersonaStudy(Base):
    """
    Registro de um estudo de persona.
    Cada execução do engine cria um estudo que rastreia extração,
    análise e síntese de arquétipos a partir de comentários reais.
    """
    __tablename__ = 'persona_studies'

    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey('tenants.id', ondelete="CASCADE"), nullable=False, index=True)
    project_id = Column(Integer, nullable=True, index=True)
    __table_args__ = (
        UniqueConstraint("id", "tenant_id", "project_id", name="uq_persona_studies_id_tenant_project"),
    )

    # Configuração do estudo
    study_name = Column(String(255))                               # Nome descritivo (ex: "Estudo Q4 2026 - Marketing Digital")
    target_volume = Column(Integer, default=20000)                 # Meta total de comentários
    platforms_config = Column(JSON, nullable=False)                # Config por plataforma (keywords, targets, limites)
    
    # Formulário de Persona Expandido (input do cliente)
    owner_name = Column(String(255))
    owner_instagram = Column(String(255))
    business_type = Column(String(50))
    business_description = Column(Text)
    price_range = Column(String(100))
    unique_mechanism = Column(Text)
    goals_short_term = Column(Text)
    goals_mid_term = Column(Text)
    goals_long_term = Column(Text)
    current_audience_size = Column(Integer)
    desired_audience_profile = Column(Text)
    main_objection_from_clients = Column(Text)
    google_business_name = Column(String(255))

    audience_description = Column(Text)                            # Descrição livre do público-alvo
    audience_keywords = Column(JSON)                               # Keywords para busca cross-platform
    audience_language = Column(String(10), default="pt")           # Idioma principal da audiência
    audience_geo = Column(String(100))                             # Foco geográfico (ex: "Brasil")

    # Progresso
    status = Column(String(30), default="pending", index=True)    # pending|extracting|cleaning|analyzing|synthesizing|complete|error
    phase = Column(String(100))                                    # Fase atual detalhada
    comments_collected = Column(Integer, default=0)
    comments_cleaned = Column(Integer, default=0)
    comments_analyzed = Column(Integer, default=0)

    # Contadores por plataforma
    reddit_count = Column(Integer, default=0)
    youtube_count = Column(Integer, default=0)
    instagram_count = Column(Integer, default=0)
    tiktok_count = Column(Integer, default=0)
    x_count = Column(Integer, default=0)

    # Resultado e custos
    schema_version = Column(Integer, default=1, nullable=True)
    depth_tier = Column(String(30), nullable=True)
    confidence_report = Column(JSON, nullable=True)
    lake_path = Column(String(500), nullable=True)
    macro_niche_slug = Column(String(120), nullable=True, index=True)
    subniche_slug = Column(String(120), nullable=True, index=True)
    custom_niche_label = Column(String(220), nullable=True)
    parent_study_id = Column(Integer, nullable=True, index=True)
    human_review_status = Column(String(30), default="automated", nullable=True)
    curated_by = Column(String(140), nullable=True)
    curated_at = Column(DateTime(timezone=True), nullable=True)
    synthesis_result = Column(JSON)                                # Output consolidado final
    ai_model_used = Column(String(50))
    total_tokens_used = Column(Integer)
    estimated_cost_usd = Column(Float)
    error_log = Column(Text)

    # Timestamps
    started_at = Column(DateTime(timezone=True))
    completed_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    # Relações
    tenant = relationship("Tenant", back_populates="persona_studies")
    comments = relationship("RawComment", back_populates="study", cascade="all, delete-orphan", lazy="dynamic")
    archetypes = relationship("PersonaArchetype", back_populates="study", cascade="all, delete-orphan")


class RawComment(Base):
    """
    Repositório de comentários brutos extraídos de 5 plataformas.
    Cada comentário é vinculado a um estudo e tenant.
    Permite re-análise futura e auditoria da qualidade dos dados.
    """
    __tablename__ = 'raw_comments'

    id = Column(Integer, primary_key=True, autoincrement=True)
    study_id = Column(Integer, ForeignKey('persona_studies.id', ondelete="CASCADE"), nullable=False, index=True)
    tenant_id = Column(Integer, ForeignKey('tenants.id', ondelete="CASCADE"), nullable=False, index=True)

    # Identificação da plataforma
    platform = Column(String(20), nullable=False, index=True)      # reddit|youtube|instagram|tiktok|x
    external_id = Column(String(255))                               # ID nativo do comentário na plataforma

    # Conteúdo
    author = Column(String(255))
    text = Column(Text, nullable=False)                             # Texto original do comentário
    text_clean = Column(Text)                                       # Texto pós-limpeza (sem emojis, URLs, spam)

    # Contexto de origem
    source_url = Column(Text)                                       # URL do post/vídeo/thread original
    source_title = Column(Text)                                     # Título do vídeo/post/thread
    parent_topic = Column(String(255))                              # Keyword/subreddit/hashtag que originou a busca

    # Métricas sociais
    likes = Column(Integer, default=0)
    reply_count = Column(Integer, default=0)

    # Análise (preenchido na Camada 3 pelo Batch Analyzer)
    analysis_batch_id = Column(String(50))                          # ID do lote de análise GPT
    extracted_insights = Column(JSON)                               # Saída estruturada do GPT por comentário

    # Timestamps
    collected_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    original_created_at = Column(DateTime(timezone=True))           # Data original do comentário na plataforma

    # Relações
    study = relationship("PersonaStudy", back_populates="comments")

    __table_args__ = (
        UniqueConstraint("study_id", "platform", "external_id", name="uq_raw_comment_identity"),
    )


class PersonaArchetype(Base):
    """
    Arquétipo de persona descoberto a partir de dados reais.
    Cada estudo gera 3-6 arquétipos com psicografia estruturada.
    Substitui a persona genérica por segmentos empiricamente validados.
    """
    __tablename__ = 'persona_archetypes'

    id = Column(Integer, primary_key=True, autoincrement=True)
    study_id = Column(Integer, ForeignKey('persona_studies.id', ondelete="CASCADE"), nullable=False, index=True)
    tenant_id = Column(Integer, ForeignKey('tenants.id', ondelete="CASCADE"), nullable=False, index=True)

    # Identidade do arquétipo
    archetype_name = Column(String(255), nullable=False)            # "O Fundador Sobrecarregado"
    archetype_summary = Column(Text, nullable=False)                # Parágrafo descritivo de 3-5 linhas
    percentage_weight = Column(Float)                                # % estimado da audiência que este arquétipo representa

    # Psicografia estruturada (JSON arrays com quotes verbatim)
    pain_points = Column(JSON, nullable=False)                      # [{pain, severity(1-5), frequency_rank, verbatim_quotes: [...]}]
    desires = Column(JSON, nullable=False)                          # [{desire, type(functional|emotional|social), intensity(1-5), verbatim_quotes: [...]}]
    objections = Column(JSON, nullable=False)                       # [{objection, category(price|trust|need|timing|complexity), verbatim_quotes: [...]}]
    false_beliefs = Column(JSON)                                    # [{belief, why_false, how_to_break, verbatim_quotes: [...]}]

    # Vocabulário tribal
    vocabulary_dna = Column(JSON, nullable=False)                   # {jargon: [...], slang: [...], metaphors: [...], forbidden_words: [...]}
    golden_quotes = Column(JSON, nullable=False)                    # Top 20 citações verbatim mais poderosas para uso em copy

    # Comportamento e posicionamento
    awareness_level = Column(String(50))                             # Nível de consciência de Schwartz dominante
    buying_triggers = Column(JSON)                                   # Gatilhos que levam à ação de compra
    content_preferences = Column(JSON)                               # {preferred_formats, tones, topics}

    # Metadados de rastreabilidade
    source_comment_count = Column(Integer)                           # Quantos comentários alimentaram este arquétipo
    platforms_represented = Column(JSON)                              # {"reddit": 35, "youtube": 28, ...} (%)

    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    # Relações
    study = relationship("PersonaStudy", back_populates="archetypes")
    tenant = relationship("Tenant", back_populates="persona_archetypes")


# =====================================================================
# MÓDULO 14: FUNIL DE VENDAS ORION & AUDITORIA DE PRESENÇA DIGITAL
# =====================================================================

class DiagnosticLead(Base):
    """
    Captura de leads, respostas analíticas e notas tendenciosas do Funil Orion.
    Registra com precisão cirúrgica cada etapa, resposta e comportamento do lead.
    """
    __tablename__ = 'diagnostic_leads_legacy'

    id = Column(Integer, primary_key=True, autoincrement=True)
    lead_uuid = Column(String(64), unique=True, index=True, nullable=False)
    email = Column(String(255), index=True, nullable=False)
    whatsapp = Column(String(50), nullable=True)
    
    # Respostas individuais das 5 perguntas cirúrgicas
    q1_answer = Column(String(10), nullable=True)
    q2_answer = Column(String(10), nullable=True)
    q3_answer = Column(String(10), nullable=True)
    q4_answer = Column(String(10), nullable=True)
    q5_answer = Column(String(10), nullable=True)
    
    # Payload completo com perguntas, opções e textos para auditoria pericial
    answers_payload = Column(JSON, nullable=False)
    
    # Métricas de Pontuação
    raw_score = Column(Integer, nullable=False)
    final_score = Column(Integer, nullable=False)
    benchmark_avg = Column(Integer, default=84)
    risk_level = Column(String(50), default="CRÍTICO")
    estimated_leakage_pct = Column(Integer, default=68)
    
    # Rastreabilidade de Tráfego e Máquina
    utm_source = Column(String(100), nullable=True)
    utm_medium = Column(String(100), nullable=True)
    utm_campaign = Column(String(100), nullable=True)
    utm_content = Column(String(100), nullable=True)
    utm_term = Column(String(100), nullable=True)
    referrer = Column(Text, nullable=True)
    ip_address = Column(String(50), nullable=True)
    user_agent = Column(Text, nullable=True)
    
    # Estado no Funil
    status = Column(String(50), default="completed_diagnostic")
    vsl_clicked_at = Column(DateTime(timezone=True), nullable=True)
    
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

# =====================================================================
# MÓDULO: LINKPAGE ANALYTICS & TELEMETRIA HONESTA (SPEC §11, AC-09, AC-10)
# =====================================================================

class LinkpageEvent(Base):
    """Rastreio de eventos públicos da Linkpage com telemetria honesta (Spec §11, AC-09, AC-10)."""
    __tablename__ = 'linkpage_events'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey('tenants.id', ondelete="CASCADE"), nullable=False, index=True)
    
    event_type = Column(String(50), nullable=False, index=True) # 'page_view', 'cta_click', 'whatsapp_click', 'external_destination_click', 'form_submit'
    user_agent = Column(String(500), nullable=True)
    ip_hash = Column(String(64), nullable=True) # HMAC-SHA256 anonimizado
    session_id = Column(String(64), nullable=True)
    is_bot = Column(Boolean, default=False, nullable=False)
    is_test = Column(Boolean, default=False, nullable=False) # Modo Debug / QA (AC-09)
    metadata_json = Column(JSON, default=dict, nullable=False)
    
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    
    tenant = relationship("Tenant", back_populates="linkpage_events")

# =====================================================================
# MÓDULO 14: COMUNICAÇÃO DIRETA E SUPORTE CONTEXTUAL (SPEC §11, AC-11, D6)
# =====================================================================

class DirectMessage(Base):
    """Canal de Suporte e Alinhamento Direto com o Cliente (Spec §11, AC-11, D6)"""
    __tablename__ = 'direct_messages'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey('tenants.id', ondelete="CASCADE"), nullable=False, index=True)
    sender_id = Column(Integer, ForeignKey('users.id', ondelete="CASCADE"), nullable=False)
    sender_type = Column(String(20), default='client', nullable=False) # 'client' | 'team'
    
    content = Column(Text, nullable=False)
    is_read = Column(Boolean, default=False)
    context_meta = Column(JSON, default=dict, nullable=False) # {'mission_id': 12, 'page_slug': '...'}
    
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    
    tenant = relationship("Tenant", back_populates="direct_messages")
    sender = relationship("User")

# =====================================================================
# MÓDULO 15: ASSINATURAS, ATIVAÇÃO E COMUNICAÇÃO TRANSACIONAL (FASE 1)
# =====================================================================

class Subscription(Base):
    """Assinatura do Cliente com Idempotência Asaas"""
    __tablename__ = 'subscriptions'

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    tenant_id = Column(Integer, ForeignKey('tenants.id', ondelete='CASCADE'), nullable=True, index=True)
    plan = Column(String(100), nullable=False, default="orion_essential")
    status = Column(String(50), nullable=False, default="active")
    amount = Column(Float, nullable=True)
    start_date = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    renewal_date = Column(DateTime(timezone=True), nullable=True)
    asaas_customer_id = Column(String(100), nullable=True, index=True)
    asaas_payment_id = Column(String(100), nullable=False, unique=True, index=True)
    lead_uuid = Column(String(100), nullable=True, index=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    user = relationship("User", back_populates="subscriptions")
    tenant = relationship("Tenant", back_populates="subscriptions")


class AccountActivationToken(Base):
    """Token de uso único para ativação de conta e definição de senha inicial"""
    __tablename__ = 'account_activation_tokens'

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    token_hash = Column(String(64), nullable=False, unique=True, index=True)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    used_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    user = relationship("User", back_populates="activation_tokens")


class OutboundEmail(Base):
    """Outbox de e-mails transacionais com auditoria e reenvio"""
    __tablename__ = 'outbound_emails'

    id = Column(Integer, primary_key=True, autoincrement=True)
    recipient = Column(String(255), nullable=False, index=True)
    subject = Column(String(255), nullable=False)
    template_name = Column(String(100), nullable=False)
    provider = Column(String(50), nullable=False, default="resend")
    provider_message_id = Column(String(255), nullable=True)
    status = Column(String(50), nullable=False, default="pending", index=True)  # pending, sent, failed
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    sent_at = Column(DateTime(timezone=True), nullable=True)

class BrandAsset(Base):
    """Ativos de Marca e Imagens do Negócio com Autorização de Direitos"""
    __tablename__ = 'brand_assets'

    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey('tenants.id', ondelete='CASCADE'), nullable=False, index=True)
    asset_type = Column(String(50), nullable=False, index=True)  # 'logo', 'brand_photo', 'product_image', 'document'
    original_filename = Column(String(255), nullable=False)
    storage_path = Column(String(500), nullable=False)
    mime_type = Column(String(100), nullable=False)
    file_size_bytes = Column(Integer, nullable=False)
    rights_authorized = Column(Boolean, default=True, nullable=False)
    version = Column(Integer, default=1, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    tenant = relationship("Tenant", back_populates="brand_assets")

class PageVersion(Base):
    """Versão da Sua Página (Draft vs Published) com histórico e QA (Spec §10)"""
    __tablename__ = 'page_versions'

    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey('tenants.id', ondelete='CASCADE'), nullable=False, index=True)
    version_number = Column(Integer, default=1, nullable=False)
    status = Column(String(30), default='draft', nullable=False, index=True)  # draft, in_review, published, revision_requested, archived
    title = Column(String(255), nullable=False)
    slug = Column(String(100), nullable=False, index=True)
    model_template = Column(String(50), default='classic', nullable=False)  # classic, modern, minimalist, authority
    data = Column(JSON, default=dict, nullable=False)
    qa_results = Column(JSON, default=dict, nullable=False)
    revision_count = Column(Integer, default=0, nullable=False)
    published_at = Column(DateTime(timezone=True), nullable=True)
    published_by = Column(Integer, ForeignKey('users.id', ondelete='SET NULL'), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)

    tenant = relationship('Tenant', back_populates='page_versions')
    publisher = relationship('User')
    revisions = relationship('PageRevision', back_populates='page_version', cascade='all, delete-orphan')


class PageRevision(Base):
    """Revisões da Sua Página com limite de 2 inclusas pelo plano (Decisão D5, Spec §10)"""
    __tablename__ = 'page_revisions'

    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey('tenants.id', ondelete='CASCADE'), nullable=False, index=True)
    page_version_id = Column(Integer, ForeignKey('page_versions.id', ondelete='CASCADE'), nullable=False, index=True)
    revision_number = Column(Integer, default=1, nullable=False)
    reason = Column(String(255), nullable=False)
    changes_requested = Column(Text, nullable=False)
    resolution_note = Column(Text, nullable=True)
    status = Column(String(30), default='pending', nullable=False, index=True)  # pending, approved, applied, rejected
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    resolved_at = Column(DateTime(timezone=True), nullable=True)

    tenant = relationship('Tenant', back_populates='page_revisions')
    page_version = relationship('PageVersion', back_populates='revisions')


class StrategicMap(Base):
    """O Mapa Estratégico do Negócio em 5 Pilares Fundamentais (Spec §5.2, §8, AC-09, D4)"""
    __tablename__ = 'strategic_maps'

    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey('tenants.id', ondelete='CASCADE'), nullable=False, index=True)
    version = Column(Integer, default=1, nullable=False)
    status = Column(String(30), default='ready', nullable=False, index=True)  # ready, draft, updating
    summary = Column(Text, nullable=True)
    pillars_data = Column(JSON, default=dict, nullable=False)
    sources_meta = Column(JSON, default=dict, nullable=True)
    reviewed_pillars = Column(JSON, default=list, nullable=False)
    pdf_path = Column(String(500), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)

    tenant = relationship('Tenant', back_populates='strategic_map')


class Hypothesis(Base):
    """Ciclo de melhoria contínua e validação de hipóteses (Spec §11, AC-09, AC-10)"""
    __tablename__ = 'hypotheses'

    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey('tenants.id', ondelete='CASCADE'), nullable=False, index=True)
    mission_id = Column(Integer, ForeignKey('client_missions.id', ondelete='SET NULL'), nullable=True)
    title = Column(String(255), nullable=False)
    status = Column(String(30), default='observing', nullable=False, index=True)  # draft, observing, analyzed, archived
    baseline_metrics = Column(JSON, default=dict, nullable=False)
    applied_change = Column(Text, nullable=False)
    observation_window_days = Column(Integer, default=7, nullable=False)
    started_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    ends_at = Column(DateTime(timezone=True), nullable=True)
    client_reading = Column(Text, nullable=True)
    decision = Column(String(50), nullable=True)  # keep, revert, iterate
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)

    tenant = relationship('Tenant', back_populates='hypotheses')
    mission = relationship('ClientMission')


class SelfReportedMetric(Base):
    """Registro honesto de contatos e vendas reais informados pelo cliente (Spec §11, AC-09)"""
    __tablename__ = 'self_reported_metrics'

    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey('tenants.id', ondelete='CASCADE'), nullable=False, index=True)
    metric_type = Column(String(50), default='lead', nullable=False)  # lead, sale, conversation
    quantity = Column(Integer, default=1, nullable=False)
    revenue = Column(Float, default=0.0, nullable=False)
    notes = Column(Text, nullable=True)
    channel = Column(String(50), default='whatsapp', nullable=False)  # whatsapp, instagram, direct
    reported_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    tenant = relationship('Tenant', back_populates='self_reported_metrics')


class PracticalResource(Base):
    """Biblioteca de Recursos Práticos: Swipe Files, Templates, Scripts e Guias (Spec §5.5, §9)"""
    __tablename__ = 'practical_resources'

    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(100), unique=True, index=True, nullable=False)
    title = Column(String(255), nullable=False)
    pillar = Column(String(50), index=True, nullable=False)  # fundacao, oferta, persona, copy, editorial, ativacao
    resource_type = Column(String(50), nullable=False)  # swipe_file, template, script, checklist, guide
    summary = Column(Text, nullable=False)
    content = Column(Text, nullable=False)
    recommended_mission_code = Column(String(80), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)


# Central Orion: registra as tabelas de missao no mesmo metadata.
import database.mission_models  # noqa: E402,F401
import database.checkup_models  # noqa: E402,F401
import database.marco_zero_models  # noqa: E402,F401
from database.marco_zero_models import (  # noqa: E402,F401
    LibraryItem,
    LibraryAsset,
    LibraryUsageRecord,
    Opportunity,
    ContentAsset,
    IntegrationStatus,
    PrismaEvidence,
    PrismaCollectorRun,
    PrismaClaim,
    PrismaClaimEvidence,
    PrismaClaimFeedback,
    PrismaSuggestion,
    PrismaModelRegistry,
    SwipeProfile,
    PrismaAnnotation,
    PrismaTaxonomyNode,
    PrismaSubnicheDossier,
    LibraryItemStudy,
)
import database.billing_models  # noqa: E402,F401
import database.studio_v3_models  # noqa: E402,F401
