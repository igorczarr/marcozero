"""
MARCO ZERO - Modelos de Dominio do Growth OS (Briefing v1.0).

Entidades centrais:
- LibraryItem: Cartas, swipe files, templates e estudos.
- LibraryAsset: Arquivos fisicos, previews, hashes SHA-256 e proveniencia.
- LibraryUsageRecord: Registro de uso/clonagem em tarefas, conteudos ou experimentos.
- Opportunity: Oportunidades do Radar de Mercado com scoring transparente (6 dimensoes).
- ContentAsset: Estudio de Conteudo com rascunhos estruturados e ligacao com fontes/estrategia.
- IntegrationStatus: Auditoria e estado de saude das conexoes externas.
"""
from datetime import datetime, timezone

from sqlalchemy import (
    Boolean, Column, Date, DateTime, ForeignKey, Integer, JSON, String, Text, Float, UniqueConstraint
)
from sqlalchemy.orm import relationship

from database.models import Base


def _utcnow():
    return datetime.now(timezone.utc)


class LibraryItem(Base):
    """Ativo de conhecimento reutilizavel: Cartas classicas, swipe file, templates e estudos (Briefing §6)."""
    __tablename__ = "library_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=True, index=True) # None = global
    item_type = Column(String(50), nullable=False, default="swipe", index=True) # letter, swipe, template, study, asset
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    body_text = Column(Text, nullable=False)
    category = Column(String(100), nullable=False, default="Geral", index=True)
    tags = Column(JSON, default=list, nullable=False)
    original_author = Column(String(200), nullable=True)
    source_url = Column(String(500), nullable=True)
    rights_status = Column(String(50), default="curated_internal", nullable=False)
    metadata_json = Column(JSON, default=dict, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False)

    assets = relationship("LibraryAsset", back_populates="library_item", cascade="all, delete-orphan")
    usage_records = relationship("LibraryUsageRecord", back_populates="library_item", cascade="all, delete-orphan")
    content_assets = relationship("ContentAsset", back_populates="linked_library_item")
    study = relationship("LibraryItemStudy", back_populates="library_item", uselist=False, cascade="all, delete-orphan")


class LibraryItemStudy(Base):
    """Estudo comentado e guia de implementacao pratica de cartas e ativos da biblioteca (Marco Zero)."""
    __tablename__ = "library_item_studies"

    id = Column(Integer, primary_key=True, autoincrement=True)
    library_item_id = Column(Integer, ForeignKey("library_items.id", ondelete="CASCADE"), nullable=False, unique=True, index=True)
    title = Column(String(255), nullable=True)
    study_text = Column(Text, nullable=False)  # Estudo comentado detalhado e guia de implementacao pratica
    practical_implementation = Column(Text, nullable=True)  # Resumo operacional ou passos de implementacao
    actionable_steps = Column(JSON, default=list, nullable=False)  # Lista de acoes recomendadas para aplicar
    key_takeaways = Column(JSON, default=list, nullable=False)  # Principais licoes e sacadas praticas
    framework_breakdown = Column(JSON, default=dict, nullable=False)  # Desconstrucao tecnica (gancho, corpo, oferta, etc.)
    target_niches = Column(JSON, default=list, nullable=False)  # Nichos mais indicados para esse modelo
    metadata_json = Column(JSON, default=dict, nullable=False)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False)

    library_item = relationship("LibraryItem", back_populates="study")


class LibraryAsset(Base):
    """Arquivo original, hash SHA-256 e proveniencia imutavel (Briefing §6.2, AC-06, AC-07)."""
    __tablename__ = "library_assets"

    id = Column(Integer, primary_key=True, autoincrement=True)
    library_item_id = Column(Integer, ForeignKey("library_items.id", ondelete="CASCADE"), nullable=False, index=True)
    original_filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    mime_type = Column(String(100), default="text/plain", nullable=False)
    byte_size = Column(Integer, default=0, nullable=False)
    sha256 = Column(String(64), nullable=False, index=True)
    extraction_status = Column(String(30), default="extracted", nullable=False)
    extracted_text = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)

    library_item = relationship("LibraryItem", back_populates="assets")


class LibraryUsageRecord(Base):
    """Rastreabilidade de reuso da biblioteca em pecas, tarefas e experimentos (Briefing §6.2)."""
    __tablename__ = "library_usage_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    library_item_id = Column(Integer, ForeignKey("library_items.id", ondelete="CASCADE"), nullable=False, index=True)
    used_in_type = Column(String(50), nullable=False) # task, content, experiment
    used_in_id = Column(Integer, nullable=True)
    claim_ids = Column(JSON, default=list, nullable=True)
    cep_code = Column(String(30), nullable=True)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)

    library_item = relationship("LibraryItem", back_populates="usage_records")


class Opportunity(Base):
    """Oportunidade do Radar de Mercado com score de 6 criterios transparentes (Briefing §7.3, §7.4)."""
    __tablename__ = "opportunities"

    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    summary = Column(Text, nullable=False)
    opportunity_type = Column(String(50), default="trend", nullable=False) # trend, competitor_gap, customer_pain, seasonal_hook, offer_adjustment
    evidence_sources = Column(JSON, default=list, nullable=False) # [{source, captured_at, url, snippet}]
    confidence_level = Column(String(20), default="medium", nullable=False) # high, medium, low, hypothesis
    relevance_score = Column(Float, default=50.0, nullable=False) # 0 a 100
    scoring_version = Column(String(20), default="radar-v1", nullable=False)
    recommended_action = Column(JSON, default=dict, nullable=False) # {type, format, estimated_minutes, success_criteria}
    suggested_formats = Column(JSON, default=list, nullable=False) # ["short_video", "carousel", ...]
    estimated_effort_minutes = Column(Integer, default=30, nullable=False)
    hypothesis = Column(Text, nullable=True)
    primary_metric = Column(String(50), default="cta_click_rate", nullable=False)
    status = Column(String(30), default="new", nullable=False, index=True) # new, accepted, saved, dismissed
    prisma_claim_id = Column(String(30), nullable=True, index=True)
    gap_score = Column(Float, default=0.0, nullable=True)
    origin_market = Column(String(40), nullable=True, index=True)  # Ex.: 'BR', 'US', 'EU', 'ASIA', 'LATAM'
    diffusion_lag_months = Column(Integer, nullable=True)
    feedback_reason = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False)

    missions = relationship("ClientMission", backref="opportunity_ref")
    content_assets = relationship("ContentAsset", back_populates="linked_opportunity")


class ContentAsset(Base):
    """Peca produzida no Estudio de Conteudo com estrutura tipada (Briefing §8.3, AC-11)."""
    __tablename__ = "content_assets"

    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    channel = Column(String(50), default="instagram", nullable=False) # instagram, whatsapp, linkedin, email
    format = Column(String(50), default="carrossel", nullable=False) # carrossel, video_curto, post_estatico, email, mensagem
    status = Column(String(30), default="draft", nullable=False, index=True) # idea, draft, review, approved, published
    concept = Column(Text, nullable=True)
    angle = Column(Text, nullable=True)
    hook = Column(Text, nullable=True)
    body = Column(Text, nullable=True)
    cta = Column(Text, nullable=True)
    visual_direction = Column(Text, nullable=True)
    hypothesis = Column(Text, nullable=True)
    sources_cited = Column(JSON, default=list, nullable=False)
    linked_library_item_id = Column(Integer, ForeignKey("library_items.id", ondelete="SET NULL"), nullable=True)
    linked_opportunity_id = Column(Integer, ForeignKey("opportunities.id", ondelete="SET NULL"), nullable=True)
    plan_item_id = Column(Integer, ForeignKey("studio_plan_items.id", ondelete="SET NULL"), nullable=True, index=True)
    claim_ids = Column(JSON, default=list, nullable=True)
    cep_code = Column(String(30), nullable=True, index=True)
    swipe_item_id = Column(String(60), nullable=True)
    hook_features = Column(JSON, default=dict, nullable=True)
    hypothesis_id = Column(Integer, nullable=True)
    scheduled_at = Column(DateTime(timezone=True), nullable=True)
    published_at = Column(DateTime(timezone=True), nullable=True)
    published_url = Column(String(500), nullable=True)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False)

    linked_library_item = relationship("LibraryItem", back_populates="content_assets")
    linked_opportunity = relationship("Opportunity", back_populates="content_assets")
    plan_item = relationship("StudioPlanItem", back_populates="content_assets")


class IntegrationStatus(Base):
    """Auditoria, status de saude e segredos cifrados de integracoes (Briefing §13, §14, AC-13)."""
    __tablename__ = "integrations_status"
    __table_args__ = (
        UniqueConstraint("tenant_id", "provider", name="uq_tenant_provider_integration"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    provider = Column(String(50), nullable=False, index=True) # meta_instagram, google_analytics, asaas, whatsapp, first_party_tracker
    is_connected = Column(Boolean, default=False, nullable=False)
    status = Column(String(30), default="disconnected", nullable=False) # active, disconnected, error, degraded
    scopes = Column(JSON, default=list, nullable=False)
    account_identifier = Column(String(255), nullable=True)
    encrypted_credentials = Column(Text, nullable=True)
    last_sync_at = Column(DateTime(timezone=True), nullable=True)
    last_error = Column(Text, nullable=True)
    metadata_json = Column(JSON, default=dict, nullable=False)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False)


class ScoutItemHistory(Base):
    """
    Historico permanente de itens capturados pelo Scout do Radar de Mercado.
    Salvo para sempre para possibilitar buscas retrospectivas pelo cliente.
    """
    __tablename__ = "scout_item_history"
    __table_args__ = (
        UniqueConstraint("tenant_id", "external_id", name="uq_tenant_scout_external_id"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    external_id = Column(String(255), nullable=False, index=True)
    pillar = Column(String(50), nullable=False, index=True)  # seguidores, engajamento, autoridade, narrativa, viral, modelagem
    title = Column(String(500), nullable=False)
    summary = Column(Text, nullable=True)
    source = Column(String(100), nullable=False)
    source_url = Column(String(1000), nullable=True)
    evidence_level = Column(String(50), default="verificada", nullable=False)
    format = Column(String(100), nullable=False)
    hook = Column(Text, nullable=True)
    why_it_works = Column(Text, nullable=True)
    script_template = Column(JSON, default=dict, nullable=False)
    analytics = Column(JSON, default=dict, nullable=False)
    captured_date = Column(Date, nullable=False, index=True)
    captured_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
    cycle_number = Column(Integer, default=1, nullable=False, index=True)
    cycle_day = Column(Integer, default=1, nullable=False)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False)


class ScoutRunLog(Base):
    """
    Registro diario de execucoes do Scout por tenant.
    Garante apenas 1 pesquisa diaria e rastreia o ciclo cumulativo de 3 dias.
    """
    __tablename__ = "scout_run_logs"
    __table_args__ = (
        UniqueConstraint("tenant_id", "run_date", name="uq_tenant_scout_run_date"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    run_date = Column(Date, nullable=False, index=True)
    cycle_number = Column(Integer, default=1, nullable=False)
    cycle_day = Column(Integer, default=1, nullable=False)  # 1, 2, ou 3
    items_count = Column(Integer, default=0, nullable=False)
    sources_summary = Column(JSON, default=list, nullable=False)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)



# =====================================================================
# COMUNIDADE MARCO ZERO (FEED EXCLUSIVO & MARKET / NETWORKING)
# =====================================================================

class CommunityPost(Base):
    """Conteudo exclusivo publicado apenas por administradores, gestores ou colaboradores credenciados."""
    __tablename__ = "community_posts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    author_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    author_name = Column(String(200), nullable=False)
    author_role_badge = Column(String(120), default="Direção Vrtice", nullable=False)
    category = Column(String(80), default="Tese & Estratégia", nullable=False, index=True)
    title = Column(String(300), nullable=False)
    body = Column(Text, nullable=False)
    media_url = Column(String(1000), nullable=True)
    is_pinned = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False)

    reactions = relationship("CommunityReaction", back_populates="post", cascade="all, delete-orphan")
    comments = relationship("CommunityComment", back_populates="post", cascade="all, delete-orphan")


class CommunityReaction(Base):
    """Reacoes da audiencia (like / save) nos conteudos exclusivos da comunidade."""
    __tablename__ = "community_reactions"
    __table_args__ = (
        UniqueConstraint("post_id", "user_id", "reaction_type", name="uq_community_post_user_reaction"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    post_id = Column(Integer, ForeignKey("community_posts.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    reaction_type = Column(String(20), nullable=False, index=True)  # 'like' | 'save'
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)

    post = relationship("CommunityPost", back_populates="reactions")


class CommunityComment(Base):
    """Comentarios da audiencia nos conteudos exclusivos da comunidade."""
    __tablename__ = "community_comments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    post_id = Column(Integer, ForeignKey("community_posts.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    author_name = Column(String(200), nullable=False)
    author_brand = Column(String(200), nullable=True)
    author_role = Column(String(60), default="Membro Marco Zero", nullable=False)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)

    post = relationship("CommunityPost", back_populates="comments")


class CommunityMarketListing(Base):
    """Market & Networking: servicos oferecidos, demandas de contratacao e parcerias entre membros."""
    __tablename__ = "community_market_listings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="SET NULL"), nullable=True, index=True)
    author_name = Column(String(200), nullable=False)
    brand_name = Column(String(200), nullable=False)
    author_niche = Column(String(150), nullable=True)
    instagram_handle = Column(String(150), nullable=True)
    listing_type = Column(String(40), default="offering", nullable=False, index=True)  # 'offering' | 'hiring' | 'partnership'
    category = Column(String(100), default="Consultoria & Gestão", nullable=False, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    deliverables = Column(Text, nullable=True)
    price_label = Column(String(120), default="Sob consulta", nullable=False)
    whatsapp_contact = Column(String(100), nullable=True)
    portfolio_url = Column(String(500), nullable=True)
    status = Column(String(30), default="active", nullable=False, index=True)  # 'active' | 'closed'
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)

    inquiries = relationship("CommunityMarketInquiry", back_populates="listing", cascade="all, delete-orphan")


class CommunityMarketInquiry(Base):
    """Propostas de contratacao e conexoes enviadas atraves do Market da Comunidade."""
    __tablename__ = "community_market_inquiries"

    id = Column(Integer, primary_key=True, autoincrement=True)
    listing_id = Column(Integer, ForeignKey("community_market_listings.id", ondelete="CASCADE"), nullable=False, index=True)
    sender_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    sender_name = Column(String(200), nullable=False)
    sender_brand = Column(String(200), nullable=True)
    sender_contact = Column(String(200), nullable=True)
    message = Column(Text, nullable=False)
    status = Column(String(40), default="pending", nullable=False)  # 'pending' | 'accepted' | 'archived'
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)

    listing = relationship("CommunityMarketListing", back_populates="inquiries")



class PrismaEvidence(Base):
    """
    Base de evidencias do metodo PRISMA. Cada conclusao do estudo precisa ser rastreavel ate aqui.

    O texto e armazenado anonimizado (sem autor, e-mail, telefone, @ ou URL pessoal);
    a unidade de pesquisa e o sinal contextualizado, nao o comentario isolado.
    """
    __tablename__ = "prisma_evidence"

    id = Column(Integer, primary_key=True, autoincrement=True)
    study_id = Column(Integer, ForeignKey("persona_studies.id", ondelete="CASCADE"), nullable=False, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    code = Column(String(12), nullable=False)  # E001, E002... identificador usado nas citacoes do dossie

    territory = Column(String(40), nullable=False, index=True)  # voz_consumidor | demanda | concorrencia | anuncios | experiencias | analogos
    platform = Column(String(40), nullable=False)  # youtube | google_busca | google_autocomplete | site_concorrente | reclame_aqui | google_business | serper_ads
    source_url = Column(Text, nullable=True)
    source_title = Column(Text, nullable=True)
    query = Column(String(300), nullable=True)  # termo que originou o sinal
    published_at = Column(String(40), nullable=True)
    collected_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)

    evidence_type = Column(String(40), nullable=True, index=True)  # dor | desejo | medo | tentativa | alternativa | objecao | criterio | confianca | linguagem | transformacao | gatilho | anuncio | oferta
    context = Column(Text, nullable=True)  # situacao em que o sinal surgiu
    excerpt = Column(Text, nullable=False)  # trecho anonimizado
    classification = Column(JSON, default=dict, nullable=False)  # dimensoes JTBD (contexto, gatilho, progresso, alternativas, friccao, criterio, risco, evidencia_valor)
    interpretation = Column(Text, nullable=True)
    contradiction = Column(Text, nullable=True)
    confidence = Column(String(12), default="baixa", nullable=False)  # alta | moderada | baixa
    strategic_use = Column(Text, nullable=True)
    content_hash = Column(String(40), nullable=False)
    weight = Column(Integer, default=0, nullable=False)  # curtidas/votos como sinal de ressonancia (nao de prevalencia)
    lang = Column(String(12), default="pt", nullable=True)
    licence_basis = Column(String(60), default="public_osint_lgpd_anonymized", nullable=True)
    lake_ref = Column(String(500), nullable=True)
    emotion_json = Column(JSON, default=dict, nullable=True)
    claim_ids = Column(JSON, default=list, nullable=True)

    __table_args__ = (
        UniqueConstraint("study_id", "content_hash", name="uq_prisma_evidence_hash"),
    )


class PrismaCollectorRun(Base):
    """
    Telemetria e saúde operacional por fonte de coleta do Motor PRISMA (S0).
    Registra status, cobertura, volume coletado, latência e falhas de cada coletor por estudo.
    """
    __tablename__ = "prisma_collector_runs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    study_id = Column(Integer, ForeignKey("persona_studies.id", ondelete="CASCADE"), nullable=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=True, index=True)
    source = Column(String(60), nullable=False, index=True)  # google_autocomplete | reclame_aqui | youtube | reddit | x | ...
    status = Column(String(30), nullable=False, default="ok", index=True)  # ok | partial | skipped | error
    items_collected = Column(Integer, nullable=False, default=0)
    queries_attempted = Column(Integer, nullable=False, default=0)
    queries_succeeded = Column(Integer, nullable=False, default=0)
    coverage = Column(Float, nullable=False, default=0.0)
    latency_ms = Column(Integer, nullable=False, default=0)
    error = Column(Text, nullable=True)
    meta_json = Column(JSON, default=dict, nullable=False)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)


class PrismaClaim(Base):
    """
    Ledger formal de afirmações do Dossiê PRISMA v3 (S1).
    Regra: `accepted` exige >= 3 evidências de >= 2 fontes independentes; caso contrário `hypothesis`.
    """
    __tablename__ = "prisma_claims"

    id = Column(Integer, primary_key=True, autoincrement=True)
    study_id = Column(Integer, ForeignKey("persona_studies.id", ondelete="CASCADE"), nullable=False, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    code = Column(String(16), nullable=False, index=True)  # C-01, C-02, H-01...
    kind = Column(String(40), nullable=False, index=True)  # dor | desejo | objecao | crenca_limitante | gargalo_mercado | inimigo_comum | posicionamento | mecanismo_unico | client_hypothesis
    pillar = Column(String(30), nullable=False, default="persona", index=True)  # persona | mercado | branding | estrategia
    text = Column(Text, nullable=False)
    client_belief_text = Column(Text, nullable=True)
    verdict = Column(String(30), nullable=True)  # confirmed | partial | refuted | unverified

    prior_confidence = Column(Float, nullable=False, default=0.5)
    confidence = Column(Float, nullable=False, default=0.5)
    status = Column(String(20), nullable=False, default="hypothesis", index=True)  # accepted | hypothesis | rejected
    n_evidences = Column(Integer, nullable=False, default=0)
    n_sources = Column(Integer, nullable=False, default=0)
    recency_score = Column(Float, nullable=False, default=1.0)
    red_team_status = Column(String(30), nullable=False, default="pending")  # pending | survived | challenged | hypothesis_untested
    red_team_notes = Column(Text, nullable=True)
    human_verdict = Column(String(30), nullable=True)  # approved | edited | downgraded | rejected
    metadata_json = Column(JSON, default=dict, nullable=False)

    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False)

    evidence_links = relationship("PrismaClaimEvidence", back_populates="claim", cascade="all, delete-orphan")
    feedback_entries = relationship("PrismaClaimFeedback", back_populates="claim", cascade="all, delete-orphan")


class PrismaClaimEvidence(Base):
    """Vínculo rastreável Claim <-> PrismaEvidence (suporte ou contra-evidência)."""
    __tablename__ = "prisma_claim_evidence"
    __table_args__ = (
        UniqueConstraint("claim_id", "evidence_id", "role", name="uq_prisma_claim_evidence_role"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    claim_id = Column(Integer, ForeignKey("prisma_claims.id", ondelete="CASCADE"), nullable=False, index=True)
    evidence_id = Column(Integer, ForeignKey("prisma_evidence.id", ondelete="CASCADE"), nullable=False, index=True)
    role = Column(String(20), nullable=False, default="support")  # support | counter
    weight = Column(Float, nullable=False, default=1.0)

    claim = relationship("PrismaClaim", back_populates="evidence_links")
    evidence = relationship("PrismaEvidence")


class PrismaClaimFeedback(Base):
    """Loop fechado de telemetria pós-publicação: impacto real do conteúdo na confiança do Claim."""
    __tablename__ = "prisma_claim_feedback"

    id = Column(Integer, primary_key=True, autoincrement=True)
    claim_id = Column(Integer, ForeignKey("prisma_claims.id", ondelete="CASCADE"), nullable=False, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    content_asset_id = Column(Integer, ForeignKey("content_assets.id", ondelete="SET NULL"), nullable=True, index=True)
    plan_item_id = Column(Integer, ForeignKey("studio_plan_items.id", ondelete="SET NULL"), nullable=True, index=True)
    source = Column(String(40), nullable=False, default="studio_telemetry")
    metric = Column(String(50), nullable=False)  # engagement_lift | interactions | saves | cta_clicks
    value = Column(Float, nullable=False, default=0.0)
    baseline_value = Column(Float, nullable=False, default=0.0)
    confidence_delta = Column(Float, nullable=False, default=0.0)
    observation_window = Column(String(30), nullable=True)
    dedupe_key = Column(String(140), nullable=True, index=True)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)

    claim = relationship("PrismaClaim", back_populates="feedback_entries")


class PrismaSuggestion(Base):
    """
    Propostas estruturadas do PRISMA para `Meu Negócio`.
    Regra de ouro: o PRISMA nunca sobrescreve campos declarados; propõe e o cliente aceita/edita/recusa.
    """
    __tablename__ = "prisma_suggestions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    study_id = Column(Integer, ForeignKey("persona_studies.id", ondelete="CASCADE"), nullable=False, index=True)
    field = Column(String(60), nullable=False, index=True)
    field_label = Column(String(120), nullable=False)
    current_value = Column(Text, nullable=True)
    proposed_value = Column(Text, nullable=False)
    final_value = Column(Text, nullable=True)
    rationale = Column(Text, nullable=True)
    claim_ids = Column(JSON, default=list, nullable=False)
    evidence_codes = Column(JSON, default=list, nullable=False)
    confidence = Column(Float, nullable=False, default=0.5)
    red_team_status = Column(String(30), nullable=True, default="pending")
    status = Column(String(20), nullable=False, default="pending", index=True)  # pending | accepted | edited | rejected
    decided_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)


class PrismaModelRegistry(Base):
    """Registro versionado de modelos ML especialistas do PRISMA v3."""
    __tablename__ = "prisma_model_registry"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(80), nullable=False, index=True)
    version = Column(String(40), nullable=False)
    niche = Column(String(120), nullable=True, index=True)
    metrics_json = Column(JSON, default=dict, nullable=False)
    artifact_path = Column(String(500), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    trained_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)


class SwipeProfile(Base):
    """
    Perfil estrutural e persuasivo de cada item do Swipe File (S3).
    Alimenta o `select_swipe` condicionado a consciência × sofisticação × emoção × mecanismo.
    """
    __tablename__ = "swipe_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    library_item_id = Column(Integer, ForeignKey("library_items.id", ondelete="CASCADE"), nullable=True, index=True)
    source_key = Column(String(255), unique=True, nullable=False, index=True)
    title = Column(String(300), nullable=False)
    category = Column(String(120), nullable=True)
    awareness_target = Column(String(40), nullable=False, default="problem_aware", index=True)
    sophistication_stage = Column(Integer, nullable=False, default=3)  # 1..5 (Eugene Schwartz)
    emotion_primary = Column(String(50), nullable=False, default="esperanca", index=True)
    mechanism = Column(String(60), nullable=False, default="contraste", index=True)
    hook_type = Column(String(80), nullable=False, default="historia_contraste")
    length_bucket = Column(String(30), nullable=False, default="long_form")
    proof_type = Column(String(60), nullable=False, default="demonstracao_logica")
    cta_type = Column(String(60), nullable=False, default="oferta_ancorada")
    niche_affinity = Column(JSON, default=list, nullable=False)
    embedding_ref = Column(String(255), nullable=True)
    review_status = Column(String(30), nullable=False, default="auto_profiled", index=True)
    reviewed_by = Column(String(120), nullable=True)
    metadata_json = Column(JSON, default=dict, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False)


class PrismaAnnotation(Base):
    """
    Fila e dataset de anotação supervisionada (LLM/ML -> Revisão Humana -> Dataset do Classificador — S3).
    """
    __tablename__ = "prisma_annotations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    study_id = Column(Integer, ForeignKey("persona_studies.id", ondelete="CASCADE"), nullable=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=True, index=True)
    evidence_id = Column(Integer, ForeignKey("prisma_evidence.id", ondelete="SET NULL"), nullable=True, index=True)
    text_excerpt = Column(Text, nullable=False)
    platform = Column(String(50), nullable=True)
    llm_labels = Column(JSON, default=dict, nullable=False)
    human_labels = Column(JSON, default=dict, nullable=True)
    status = Column(String(30), nullable=False, default="pending", index=True)  # pending | approved | corrected | rejected
    reviewer_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    review_notes = Column(Text, nullable=True)
    reviewed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)


class PrismaTaxonomyNode(Base):
    """
    Árvore Canônica e Auto-Evolutiva de Macro-Nichos e Subnichos do Marco Zero (S4).
    Suporta os 16 Macro-Nichos + 148 Subnichos oficiais (`status='canonical'`) e novos
    subnichos aprendidos do campo 'Outro' (`status='learned_custom'`, promovidos a `canonical` com >= 2 clientes).
    """
    __tablename__ = "prisma_taxonomy_nodes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    slug = Column(String(120), unique=True, nullable=False, index=True)
    level = Column(String(20), nullable=False, index=True)  # 'macro' | 'subniche'
    parent_slug = Column(String(120), nullable=True, index=True)
    name = Column(String(220), nullable=False)
    aliases = Column(JSON, default=list, nullable=False)
    regulatory_body = Column(String(80), nullable=True)
    default_sales_cycle = Column(String(50), nullable=False, default="consultivo")
    calendar_tag = Column(String(60), nullable=True)
    status = Column(String(30), nullable=False, default="canonical", index=True)  # canonical | learned_custom
    studies_count = Column(Integer, nullable=False, default=0)
    metadata_json = Column(JSON, default=dict, nullable=False)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False)


class PrismaSubnicheDossier(Base):
    """
    Memória Viva Pré-Estudada por Subnicho (`Macro -> Micro -> Delta Cliente` — S4).
    Armazena apenas inteligência pública agregada e anonimizada (LGPD) do mercado/subnicho,
    economizando ~75% dos tokens GPT e destravando contexto imediato para cada novo cliente.
    """
    __tablename__ = "prisma_subniche_dossiers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    subniche_slug = Column(String(120), unique=True, nullable=False, index=True)
    macro_slug = Column(String(120), nullable=False, index=True)
    subniche_name = Column(String(220), nullable=False)
    status = Column(String(30), nullable=False, default="seeded_prior", index=True)  # seeded_prior | enriched_live | learned_custom
    macro_context = Column(JSON, default=dict, nullable=False)
    red_ocean_promises = Column(JSON, default=list, nullable=False)
    typical_price_bands = Column(JSON, default=list, nullable=False)
    common_bonuses_guarantees = Column(JSON, default=dict, nullable=False)
    baseline_swot = Column(JSON, default=dict, nullable=False)
    baseline_errc = Column(JSON, default=dict, nullable=False)
    schwartz_sophistication_stage = Column(Integer, nullable=False, default=3)
    canonical_ceps = Column(JSON, default=list, nullable=False)
    absa_pain_matrix = Column(JSON, default=dict, nullable=False)
    reference_competitors = Column(JSON, default=list, nullable=False)
    international_benchmarks = Column(JSON, default=list, nullable=False)
    seasonality_curve = Column(JSON, default=dict, nullable=False)
    studies_contributed_count = Column(Integer, nullable=False, default=0)
    lake_gold_path = Column(String(500), nullable=True)
    updated_at = Column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False)


class SwipePerformance(Base):
    """
    Telemetria e Lift Empírico de Modelos do Swipe File (`swipe_performance` — Sprint S6).
    Alimenta o ranqueador `select_swipe` e a memória de subnichos com o desempenho real observado
    por `(library_item_id, niche, awareness, persona_cluster)`.
    """
    __tablename__ = "swipe_performance"
    __table_args__ = (
        UniqueConstraint("library_item_id", "niche", "awareness", name="uq_swipe_perf_item_niche_aw"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    library_item_id = Column(Integer, ForeignKey("library_items.id", ondelete="CASCADE"), nullable=False, index=True)
    niche = Column(String(120), nullable=False, default="geral", index=True)
    awareness = Column(String(40), nullable=False, default="problem_aware", index=True)
    persona_cluster = Column(String(120), nullable=True)
    uses_count = Column(Integer, nullable=False, default=1)
    avg_engagement_rate = Column(Float, nullable=False, default=0.0)
    lift_score = Column(Float, nullable=False, default=0.0)  # Lift normalizado [-1.0 .. +1.0] frente à mediana do nicho
    updated_at = Column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False)


class PrismaEvidenceNode(Base):
    """Nó canônico do Evidence Graph PRISMA 2.0 (Source -> Evidence -> Construct/Insight -> Decision -> Experiment)."""
    __tablename__ = "prisma_evidence_nodes"
    __table_args__ = (
        UniqueConstraint("study_id", "node_code", name="uq_prisma_ev_node_study_code"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    study_id = Column(Integer, ForeignKey("persona_studies.id", ondelete="CASCADE"), nullable=False, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    node_code = Column(String(40), nullable=False, index=True)
    node_type = Column(String(30), nullable=False, index=True)  # source | evidence | construct | insight | decision | experiment
    evidence_class = Column(String(20), nullable=False, default="D_digital")  # A_primary | B_internal | C_secondary | D_digital | derived
    epistemic_level = Column(String(20), nullable=False, default="E1_observed")  # E1_observed..E5_unknown
    dimension_code = Column(String(12), nullable=False, default="D04", index=True)  # D01..D15
    label = Column(String(300), nullable=False)
    payload_json = Column(JSON, default=dict, nullable=False)
    status = Column(String(24), nullable=False, default="active", index=True)  # active | invalidated | needs_review
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)


class PrismaEvidenceEdge(Base):
    """Aresta direcionada do Evidence Graph conectando origem, evidência, insight, decisão e experimento."""
    __tablename__ = "prisma_evidence_edges"
    __table_args__ = (
        UniqueConstraint("source_node_id", "target_node_id", "relation_type", name="uq_prisma_ev_edge_src_tgt_rel"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    study_id = Column(Integer, ForeignKey("persona_studies.id", ondelete="CASCADE"), nullable=False, index=True)
    source_node_id = Column(Integer, ForeignKey("prisma_evidence_nodes.id", ondelete="CASCADE"), nullable=False, index=True)
    target_node_id = Column(Integer, ForeignKey("prisma_evidence_nodes.id", ondelete="CASCADE"), nullable=False, index=True)
    relation_type = Column(String(30), nullable=False, index=True)  # extracted_from | supports | contradicts | informs | validates | refutes
    weight = Column(Float, nullable=False, default=1.0)
    rationale = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
