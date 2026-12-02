"""
CENTRAL ORION - Modelos do motor de missoes, ativos e suporte contextual.

Cada empreendedor recebe um plano (ClientPlan) composto por missoes
(ClientMission) escolhidas a partir de um catalogo versionado (MissionTemplate).
Tudo o que o cliente faz gera um MissionEvent, que alimenta metricas e
atendimento.
Conclusoes com entregas geram registros em Asset (ativos duraveis do negocio).
Pedidos de ajuda persistentes geram registros em SupportRequest (tickets com contexto).

Este modulo e importado no final de database/models.py para que as tabelas
sejam registradas no mesmo metadata do SQLAlchemy.
"""
from datetime import datetime, timezone

from sqlalchemy import (
    Boolean, Column, DateTime, ForeignKey, Integer, JSON, String, Text, func
)
from sqlalchemy.orm import relationship

from database.models import Base


def _utcnow():
    return datetime.now(timezone.utc)


class MissionTemplate(Base):
    """Catalogo: o molde de uma missao. Versionado para nunca alterar o historico."""
    __tablename__ = "mission_templates"

    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(80), unique=True, index=True, nullable=False)  # ex: oferta.proposta_valor
    version = Column(Integer, default=1, nullable=False)
    area = Column(String(30), nullable=False)       # fundacao|persona|branding|mercado|copy|editorial|medicao
    week = Column(Integer, default=1, nullable=False)  # semana sugerida (1..4)
    priority = Column(Integer, default=50, nullable=False)  # menor = mais cedo dentro da semana

    title = Column(String(200), nullable=False)
    summary = Column(Text, nullable=False)
    estimated_minutes = Column(Integer, default=10)

    context_template = Column(Text, nullable=False)      # "por que isso importa para a sua marca"
    instructions = Column(JSON, default=list)            # lista ordenada de passos
    resource = Column(JSON, default=dict)                # modelo/exemplo/checklist
    completion_criteria = Column(Text, nullable=False)   # como saber que terminou
    expected_result = Column(Text, nullable=True)
    indicator = Column(JSON, nullable=True)              # metrica pertinente, quando existir
    help = Column(JSON, default=dict)                    # exemplo e dicas (ajuda contextual)
    next_code = Column(String(80), nullable=True)

    # Campos novos Fase 3 (Spec §7):
    prerequisites = Column(JSON, default=list, nullable=False)          # [codes anteriores necessarios]
    evidence_type = Column(String(40), default="text", nullable=False)   # text|link|file|checklist
    result_window_days = Column(Integer, default=7, nullable=False)      # janela de observacao em dias
    recommendation_ref = Column(String(100), nullable=True)             # ligacao com recomendacao do Mapa

    trigger = Column(JSON, default=dict)                 # regra de ativacao (ver signals.py)
    volume_ref = Column(String(20), nullable=True)       # vol1..vol5 (biblioteca contextual)
    active = Column(Boolean, default=True)

    updated_at = Column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow)


class ClientPlan(Base):
    """O plano de 30 dias de um cliente."""
    __tablename__ = "client_plans"

    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), unique=True, nullable=False)
    signals = Column(JSON, default=dict)        # diagnostico que originou o plano
    cycle = Column(Integer, default=1)          # ciclo atual (1 = primeiros 30 dias)
    cycle_started_at = Column(DateTime(timezone=True), default=_utcnow)
    generated_at = Column(DateTime(timezone=True), default=_utcnow)
    catalog_version = Column(String(20), default="1")

    missions = relationship("ClientMission", back_populates="plan", cascade="all, delete-orphan")


class ClientMission(Base):
    """Uma missao atribuida a um cliente, com o conteudo ja personalizado e congelado."""
    __tablename__ = "client_missions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    plan_id = Column(Integer, ForeignKey("client_plans.id", ondelete="CASCADE"), nullable=False)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), index=True, nullable=False)

    template_code = Column(String(80), index=True, nullable=False)
    template_version = Column(Integer, default=1)
    area = Column(String(30), nullable=False)
    week = Column(Integer, default=1)
    sequence = Column(Integer, default=0)

    # PLANNED | CURRENT | IN_PROGRESS | DONE | SNOOZED | BLOCKED | NOT_APPLICABLE | BACKLOG
    status = Column(String(20), default="PLANNED", index=True)

    content = Column(JSON, default=dict)        # titulo, contexto, passos, recurso... ja personalizados
    reason = Column(JSON, default=dict)         # quais sinais ativaram esta missao

    available_from = Column(DateTime(timezone=True), nullable=True)  # usado ao adiar
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    completion_note = Column(Text, nullable=True)
    evidence_url = Column(String(500), nullable=True)
    evidence_type = Column(String(40), nullable=True)
    evidence_data = Column(JSON, default=dict, nullable=False)       # dados estruturados de evidencia
    checklist_state = Column(JSON, default=list, nullable=False)     # passos marcados interativamente [0, 1...]
    blocker_code = Column(String(40), nullable=True)
    blocker_note = Column(Text, nullable=True)

    priority = Column(String(20), default="normal", nullable=False)
    why_it_matters = Column(Text, nullable=True)
    opportunity_id = Column(Integer, ForeignKey("opportunities.id", ondelete="SET NULL"), nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    plan = relationship("ClientPlan", back_populates="missions")
    events = relationship("MissionEvent", back_populates="mission", cascade="all, delete-orphan")
    assets = relationship("Asset", back_populates="mission")
    support_requests = relationship("SupportRequest", back_populates="mission")


class MissionEvent(Base):
    """Linha do tempo de tudo que acontece em uma missao."""
    __tablename__ = "mission_events"

    id = Column(Integer, primary_key=True, autoincrement=True)
    mission_id = Column(Integer, ForeignKey("client_missions.id", ondelete="CASCADE"), index=True, nullable=False)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), index=True, nullable=False)
    # started | completed | help_opened | blocked | not_applicable | snoozed | reopened | presented | support_requested | checklist_updated
    event_type = Column(String(30), nullable=False)
    payload = Column(JSON, default=dict)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    mission = relationship("ClientMission", back_populates="events")


class Asset(Base):
    """Ativo concreto que permanece apos a execucao de uma missao (Spec §7, §12.1)."""
    __tablename__ = "assets"

    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), index=True, nullable=False)
    mission_id = Column(Integer, ForeignKey("client_missions.id", ondelete="SET NULL"), index=True, nullable=True)

    asset_type = Column(String(50), index=True, nullable=False)  # cta|headline|bio|offer|objection_response|checklist|custom
    title = Column(String(255), nullable=False)
    content = Column(Text, nullable=False)
    metadata_json = Column(JSON, default=dict, nullable=False)
    version = Column(Integer, default=1, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)

    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False)

    tenant = relationship("Tenant", back_populates="assets")
    mission = relationship("ClientMission", back_populates="assets")


class SupportRequest(Base):
    """Ticket de suporte e ajuda contextual nascido de uma missao ou bloqueio (Spec §6.2, §12.1)."""
    __tablename__ = "support_requests"

    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), index=True, nullable=True)
    mission_id = Column(Integer, ForeignKey("client_missions.id", ondelete="SET NULL"), index=True, nullable=True)

    category = Column(String(50), default="mission_help", nullable=False)  # mission_help|blocker|page_review|technical
    status = Column(String(30), default="open", index=True, nullable=False)  # open|in_progress|resolved
    message = Column(Text, nullable=False)
    context_snapshot = Column(JSON, default=dict, nullable=False)
    resolution_note = Column(Text, nullable=True)

    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
    resolved_at = Column(DateTime(timezone=True), nullable=True)

    tenant = relationship("Tenant", back_populates="support_requests")
    mission = relationship("ClientMission", back_populates="support_requests")
