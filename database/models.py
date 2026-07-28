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
    created_at = Column(DateTime, default=datetime.now)
    
    # 🎯 ENRIQUECIMENTO INTERNO ORION
    keywords = Column(String, nullable=True) 
    competitors = Column(JSON, nullable=True)
    personas = Column(JSON, nullable=True)
    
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
    client_briefing = relationship("ClientBriefing", back_populates="tenant", uselist=False, cascade="all, delete-orphan")
    web_traffic_intel = relationship("WebTrafficIntel", back_populates="tenant", cascade="all, delete-orphan")
    swipe_files = relationship("SwipeFile", back_populates="tenant", cascade="all, delete-orphan")
    ai_reports = relationship("AIExecutionLog", back_populates="tenant", cascade="all, delete-orphan")
    copy_generation_logs = relationship("CopyGenerationLog", back_populates="tenant", cascade="all, delete-orphan")
    async_tasks = relationship("AsyncTask", back_populates="tenant", cascade="all, delete-orphan")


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
    
    business_goal = Column(Text)            
    target_audience_raw = Column(Text)      
    current_challenges = Column(Text)       
    product_ecosystem = Column(JSON, default=dict)        
    unique_value_proposition_raw = Column(Text)
    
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
    
    generated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), onupdate=lambda: datetime.now(timezone.utc))

    tenant = relationship("Tenant", back_populates="brand_dossier")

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
    budget = Column(Float, default=0.0)
    start_date = Column(DateTime(timezone=True), nullable=True)
    end_date = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    tenant = relationship("Tenant", backref="campaigns")
    goals = relationship("CampaignGoal", back_populates="campaign", cascade="all, delete-orphan")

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