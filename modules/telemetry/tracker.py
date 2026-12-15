"""
Módulo de Telemetria e Rastreamento Seguro do Orion (Spec §11, AC-09, AC-10)

Princípios:
1. Menos ruído, mais integridade: Filtragem de bots (user-agent), deduplicação de visitas por sessão.
2. Privacidade por padrão (LGPD / CDC): IP nunca é armazenado em texto puro. Gera hash HMAC-SHA256 com sal.
3. Respeito a DNT (Do Not Track) e GPC (Global Privacy Control).
4. Sem confusão de conceitos: Clique != Lead != Venda.
5. Modo Debug para QA e suporte (AC-09): Eventos de teste não poluem a medição de produção.
"""

import hashlib
import hmac
import os
import re
from datetime import datetime, timedelta, timezone
from typing import Optional, Tuple
from sqlalchemy.orm import Session

from database.models import LinkpageEvent, Tenant, PageVersion

# Chave secreta de sal para hashing de IP
TELEMETRY_SALT = os.getenv("TELEMETRY_SALT", "orion_telemetry_salt_secret_2026_v1").encode("utf-8")

# Expressões regulares para detecção de bots, crawlers e ferramentas automatizadas
BOT_PATTERNS = re.compile(
    r"(bot|crawl|spider|slurp|mediapartners|curl|wget|python-requests|aiohttp|httpx|"
    r"headless|phantomjs|selenium|playwright|puppeteer|googlebot|bingbot|yandex|"
    r"duckduckbot|baiduspider|facebookexternalhit|whatsapp|telegrambot|twitterbot|"
    r"linkedinbot|applebot|semrush|ahrefs|uptime|pingdom|lighthouse|feedfetcher)",
    re.IGNORECASE
)

# Tipos de eventos públicos permitidos
VALID_PUBLIC_EVENT_TYPES = {
    "page_view",
    "cta_click",
    "whatsapp_click",
    "external_destination_click",
    "form_submit"
}

# Tipos legados para compatibilidade reversa
LEGACY_EVENT_MAP = {
    "pageview": "page_view",
    "click_whatsapp": "whatsapp_click",
    "click_website": "external_destination_click",
    "click_instagram": "external_destination_click"
}


def hash_ip(ip_address: Optional[str]) -> Optional[str]:
    """Anonimiza o IP do visitante através de HMAC-SHA256 truncado para 32 caracteres."""
    if not ip_address:
        return None
    cleaned = ip_address.split(",")[0].strip()
    return hmac.new(TELEMETRY_SALT, cleaned.encode("utf-8"), hashlib.sha256).hexdigest()[:32]


def is_bot_user_agent(user_agent: Optional[str]) -> bool:
    """Detecta se o User-Agent pertence a um crawler, bot ou script de scraping."""
    if not user_agent:
        return False
    return bool(BOT_PATTERNS.search(user_agent))


def record_public_event(
    db: Session,
    slug: str,
    event_type: str,
    ip_address: Optional[str] = None,
    user_agent: Optional[str] = None,
    session_id: Optional[str] = None,
    is_test: bool = False,
    metadata: Optional[dict] = None,
    dnt_header: Optional[str] = None
) -> Tuple[bool, str, Optional[int]]:
    """
    Registra um evento público na Linkpage aplicando filtros anti-bot,
    anonimização de IP, conformidade com DNT e deduplicação de pageviews.
    
    Retorna (sucesso, mensagem, event_id).
    """
    clean_slug = (slug or "").strip().lower()
    clean_event = LEGACY_EVENT_MAP.get(event_type, event_type)

    if clean_event not in VALID_PUBLIC_EVENT_TYPES:
        return False, f"Tipo de evento inválido: {event_type}", None

    # Localizar tenant pelo slug
    tenant_id = None
    pv = db.query(PageVersion).filter(
        PageVersion.slug == clean_slug,
        PageVersion.status == "published"
    ).first()
    if pv:
        tenant_id = pv.tenant_id
    else:
        tenant = db.query(Tenant).filter(Tenant.published_page_slug == clean_slug).first()
        if tenant:
            tenant_id = tenant.id
        else:
            # Fallback em linkpage_data
            from sqlalchemy import text
            query = text("SELECT id FROM tenants WHERE linkpage_data->'data'->>'slug' = :slug LIMIT 1")
            row = db.execute(query, {"slug": clean_slug}).fetchone()
            if row:
                tenant_id = row[0]

    if not tenant_id:
        return False, "Página não encontrada para o slug informado.", None

    # Respeito a DNT (Do Not Track)
    dnt_active = dnt_header in ("1", "yes")
    ip_h = None if dnt_active else hash_ip(ip_address)

    # Detecção de bots
    bot_detected = is_bot_user_agent(user_agent)

    # Deduplicação de page_view para a mesma sessão/IP nos últimos 15 minutos
    now = datetime.now(timezone.utc)
    if clean_event == "page_view" and not is_test and not bot_detected:
        recent_threshold = now - timedelta(minutes=15)
        query = db.query(LinkpageEvent).filter(
            LinkpageEvent.tenant_id == tenant_id,
            LinkpageEvent.event_type == "page_view",
            LinkpageEvent.is_bot.is_(False),
            LinkpageEvent.is_test.is_(False),
            LinkpageEvent.created_at >= recent_threshold
        )
        if session_id:
            query = query.filter(LinkpageEvent.session_id == session_id)
        elif ip_h:
            query = query.filter(LinkpageEvent.ip_hash == ip_h)

        if query.first():
            # Visita repetida recente da mesma sessão deduplicada
            return True, "Pageview já contabilizado nesta sessão (deduplicado).", None

    # Gravar evento
    event = LinkpageEvent(
        tenant_id=tenant_id,
        event_type=clean_event,
        user_agent=user_agent[:500] if user_agent else None,
        ip_hash=ip_h,
        session_id=session_id[:64] if session_id else None,
        is_bot=bot_detected,
        is_test=is_test,
        metadata_json=metadata or {}
    )
    db.add(event)
    db.commit()
    db.refresh(event)

    return True, "Evento registrado com sucesso.", event.id
