"""
MARCO ZERO — Modelos Relacionais da Fase P1 (Aquisição, Viralidade, Atribuição WhatsApp & Parceiros).

Tabelas:
- market_xray_sessions: Diagnósticos gratuitos "Raio-X de Mercado" (aquisição PLG).
- public_shared_reports: Relatórios públicos navegáveis (`/r/[token]`) com rastreio de visualizações e CTA viral.
- tracked_whatsapp_links: Links curtos rastreáveis (`/w/[code]`) conectando Oportunidade -> Ação -> WhatsApp.
- commercial_attributions: Eventos do funil comercial no PostgreSQL (clique, conversa, proposta, venda).
- partner_referrals: Programa de Parceiros & Indicações rastreáveis (inclusive para contas White-Label).
"""
from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, JSON, String, Text

from database.models import Base


def _utcnow():
    return datetime.now(timezone.utc)


class MarketXRaySession(Base):
    """Diagnóstico gratuito 'Raio-X de Mercado' gerado por visitantes ou leads."""
    __tablename__ = "market_xray_sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    share_token = Column(String(48), unique=True, nullable=False, index=True)
    segment_input = Column(String(180), nullable=False)
    resolved_macro_slug = Column(String(100), nullable=True)
    resolved_subniche_slug = Column(String(120), nullable=True, index=True)
    business_name = Column(String(180), nullable=False)
    city_or_scope = Column(String(120), nullable=True)
    handle_or_url = Column(String(255), nullable=True)
    contact_email = Column(String(180), nullable=True, index=True)
    contact_whatsapp = Column(String(50), nullable=True)
    referral_code = Column(String(40), nullable=True, index=True)
    diagnostic_payload = Column(JSON, default=dict, nullable=False)
    converted_user_id = Column(Integer, nullable=True)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False, index=True)


class PublicSharedReport(Base):
    """Objeto compartilhável público (`/r/[token]`) gerado a partir de PRISMA, Radar ou Raio-X."""
    __tablename__ = "public_shared_reports"

    id = Column(Integer, primary_key=True, autoincrement=True)
    share_token = Column(String(48), unique=True, nullable=False, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="SET NULL"), nullable=True, index=True)
    created_by_user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    report_type = Column(String(50), nullable=False, default="opportunity_map")  # opportunity_map, competitive_radar, weekly_trends, market_xray
    title = Column(String(255), nullable=False)
    subtitle = Column(String(300), nullable=True)
    payload_json = Column(JSON, default=dict, nullable=False)
    partner_ref_code = Column(String(40), nullable=True, index=True)
    hide_platform_branding = Column(Boolean, default=False, nullable=False)
    agency_brand_name = Column(String(160), nullable=True)
    view_count = Column(Integer, default=0, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)


class TrackedWhatsAppLink(Base):
    """Link curto rastreável (`/w/[code]`) ligando Oportunidade/Peça diretamente ao WhatsApp comercial."""
    __tablename__ = "tracked_whatsapp_links"

    id = Column(Integer, primary_key=True, autoincrement=True)
    short_code = Column(String(24), unique=True, nullable=False, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    opportunity_id = Column(Integer, nullable=True, index=True)
    content_asset_id = Column(Integer, nullable=True, index=True)
    claim_code = Column(String(40), nullable=True)
    campaign_label = Column(String(160), nullable=False)
    whatsapp_phone = Column(String(30), nullable=False)
    prefilled_message = Column(Text, nullable=False)
    click_count = Column(Integer, default=0, nullable=False)
    unique_click_count = Column(Integer, default=0, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)


class CommercialAttribution(Base):
    """Funil comercial persistido no PostgreSQL (Clique -> Conversa -> Proposta -> Venda)."""
    __tablename__ = "commercial_attributions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    whatsapp_link_id = Column(Integer, ForeignKey("tracked_whatsapp_links.id", ondelete="SET NULL"), nullable=True, index=True)
    opportunity_id = Column(Integer, nullable=True, index=True)
    content_asset_id = Column(Integer, nullable=True, index=True)
    stage = Column(String(40), nullable=False, index=True)  # whatsapp_click, conversation_started, proposal_sent, sale_closed
    channel = Column(String(40), nullable=False, default="whatsapp")
    revenue_brl = Column(Float, default=0.0, nullable=False)
    visitor_ip_hash = Column(String(64), nullable=True, index=True)
    notes = Column(Text, nullable=True)
    metadata_json = Column(JSON, default=dict, nullable=False)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False, index=True)


class PartnerReferral(Base):
    """Programa de Parceiros & Indicações rastreáveis (ativo mesmo para contas White-Label)."""
    __tablename__ = "partner_referrals"

    id = Column(Integer, primary_key=True, autoincrement=True)
    partner_user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    referral_code = Column(String(40), unique=True, nullable=False, index=True)
    clicks_count = Column(Integer, default=0, nullable=False)
    xray_leads_count = Column(Integer, default=0, nullable=False)
    signups_count = Column(Integer, default=0, nullable=False)
    active_paying_count = Column(Integer, default=0, nullable=False)
    commission_rate_pct = Column(Float, default=20.0, nullable=False)
    accrued_commission_brl = Column(Float, default=0.0, nullable=False)
    workspace_credits_earned = Column(Integer, default=0, nullable=False)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False)
