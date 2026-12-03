"""
Motor de acesso: tiers, matriz de recursos e dependencias FastAPI.

Hierarquia: staff (admin/analyst/manager) > annual = legacy > recurring > trial.
A situacao financeira e lida do banco a cada requisicao (cache curto), nunca do JWT,
para que a suspensao valha imediatamente.
"""
import logging
import math
import time
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Dict, FrozenSet, Optional, Tuple

from fastapi import Depends, HTTPException, Request
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from sqlalchemy.orm import Session

from api.dependencies import ALGORITHM, SECRET_KEY, get_current_user, get_db
from database.billing_models import AccountEntitlement
from database.models import Tenant, User
from modules.billing import config

logger = logging.getLogger("billing.access")

STAFF_ROLES = {"admin", "analyst", "manager", "gestor"}

# Recursos que dependem de tier. Tudo que nao esta aqui e liberado a qualquer cliente com acesso valido.
ALL_FEATURES: FrozenSet[str] = frozenset({
    "linkpage",               # Sua pagina
    "persona_study",          # Motor de Persona (VoC)
    "prisma_study",           # Motor PRISMA
    "library_full",           # Ler/usar/clonar o acervo completo (Consultoria Anual / Staff)
    "library_limited",        # Acervo com amostras essenciais (Assinatura comum)
    "content_generate",       # Geracao de conteudo por Triangulacao
    "instagram_sync",         # Sincronizacao do perfil
    "radar_scout",            # Scout/Radar com consulta externa
    "community_write",        # Publicar na comunidade
    "journey_full",           # Trilha alem do Mes 1
    "partner_multi_workspace",# Gestao multi-clientes (Studio/Partner)
    "white_label_export",     # Exportacao white-label de dossie (Partner)
    "agency_mode",            # Modo Agencia: equipe com papeis e fila multi-cliente (Partner)
    "external_approval_links",# Link publico externo para cliente aprovar pecas sem login (Partner)
    "niche_benchmarks",       # Benchmarks anonimizados por nicho (Partner/Studio)
    "consultoria_dossiers",   # Apresentação e Dossiês dos 4 Eixos da Consultoria Estratégica
    "consultoria_meeting",    # Reunião individual agendada com Estrategista
})

_PARTNER_AGENCY_ONLY = {"white_label_export", "agency_mode", "external_approval_links"}
_CORE_PAID = ALL_FEATURES - ({"partner_multi_workspace", "consultoria_dossiers", "consultoria_meeting"} | _PARTNER_AGENCY_ONLY) | {"library_limited"}
_GROWTH_PAID = (_CORE_PAID | {"library_full", "niche_benchmarks"})

TIER_FEATURES: Dict[str, FrozenSet[str]] = {
    "staff": ALL_FEATURES,
    "partner": ALL_FEATURES,
    "legacy": ALL_FEATURES - _PARTNER_AGENCY_ONLY | {"white_label_export"},
    "annual": ALL_FEATURES - _PARTNER_AGENCY_ONLY,
    "consultoria": ALL_FEATURES - _PARTNER_AGENCY_ONLY,
    "consultoria_anual": ALL_FEATURES - _PARTNER_AGENCY_ONLY,
    "consultoria_avulsa": ALL_FEATURES - _PARTNER_AGENCY_ONLY,
    "studio": ALL_FEATURES - _PARTNER_AGENCY_ONLY,
    "growth": _GROWTH_PAID,
    "pro": _CORE_PAID - {"library_full"},
    "recurring": _CORE_PAID - {"library_full", "linkpage"},
    "trial": frozenset(),
}

FEATURE_LABELS = {
    "linkpage": "Sua página (Linkpage)",
    "persona_study": "Estudo de Público",
    "prisma_study": "Inteligência de Mercado e Posicionamento",
    "library_full": "Acervo completo (230+ estruturas verificadas)",
    "library_limited": "Acervo essencial (20 estruturas selecionadas)",
    "content_generate": "Execução guiada de comunicação",
    "instagram_sync": "Sincronização do Instagram",
    "radar_scout": "Radar de Mercado",
    "community_write": "Publicar na comunidade",
    "journey_full": "Trilha completa de 12 meses",
    "partner_multi_workspace": "Gestão multi-workspaces de clientes",
    "white_label_export": "Exportação white-label de dossiê estratégico",
    "agency_mode": "Modo Agência (equipe por papel e painel multi-cliente)",
    "external_approval_links": "Link externo de aprovação de peças sem login",
    "niche_benchmarks": "Benchmarks anonimizados por nicho",
    "consultoria_dossiers": "4 Dossiês e Apresentação da Consultoria Estratégica",
    "consultoria_meeting": "Reunião Estratégica individual com Consultor",
}

BLOCKED_STATUSES = {"suspended", "canceled", "trial_expired"}


def _aware(dt: Optional[datetime]) -> Optional[datetime]:
    if dt is None:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def _now() -> datetime:
    return datetime.now(timezone.utc)


@dataclass
class AccessContext:
    user_id: int
    is_staff: bool
    tier: str
    status: str
    reason: Optional[str] = None
    features: FrozenSet[str] = field(default_factory=frozenset)
    invoice_url: Optional[str] = None
    trial_ends_at: Optional[datetime] = None
    paid_until: Optional[datetime] = None
    overdue_since: Optional[datetime] = None
    grace_ends_at: Optional[datetime] = None
    enforced_block: bool = False  # bloqueia de fato (considera modo sombra)

    @property
    def blocked(self) -> bool:
        return self.status in BLOCKED_STATUSES

    @property
    def block_code(self) -> str:
        return "TRIAL_EXPIRED" if self.status == "trial_expired" else "BILLING_SUSPENDED"

    @property
    def is_consulting(self) -> bool:
        """Indica se o cliente contratou o pacote com Consultoria Estratégica (vs Assinatura comum de software)."""
        return "consultoria_dossiers" in self.features or self.tier in {
            "consultoria",
            "consultoria_anual",
            "studio",
            "annual",
            "partner",
            "staff",
            "legacy",
        }

    def has(self, feature: str) -> bool:
        return feature in self.features

    def trial_days_left(self) -> Optional[int]:
        if self.tier != "trial" or not self.trial_ends_at:
            return None
        return max(0, math.ceil((_aware(self.trial_ends_at) - _now()).total_seconds() / 86400))

    def to_dict(self) -> dict:
        iso = lambda d: _aware(d).isoformat() if d else None
        return {
            "tier": self.tier,
            "status": self.status,
            "reason": self.reason,
            "is_staff": self.is_staff,
            "is_consulting": self.is_consulting,
            "blocked": self.blocked,
            "enforced_block": self.enforced_block,
            "features": sorted(self.features),
            "locked_features": sorted(ALL_FEATURES - self.features),
            "invoice_url": self.invoice_url,
            "trial_ends_at": iso(self.trial_ends_at),
            "trial_days_left": self.trial_days_left(),
            "paid_until": iso(self.paid_until),
            "overdue_since": iso(self.overdue_since),
            "grace_ends_at": iso(self.grace_ends_at),
        }


def effective_state(ent: AccountEntitlement, now: Optional[datetime] = None) -> Tuple[str, Optional[str]]:
    """Situacao efetiva (considera tempo, carencia e override manual)."""
    now = now or _now()
    grace = timedelta(days=config.grace_days())

    if ent.manual_override == "allow":
        return "active", None
    if ent.manual_override == "block":
        return "suspended", "manual_block"
    if ent.tier == "legacy":
        return "active", None

    if ent.tier == "trial":
        ends = _aware(ent.trial_ends_at)
        if ends and now > ends:
            return "trial_expired", "trial_expired"
        return "trial", None

    paid_until = _aware(ent.paid_until)
    status = ent.billing_status or "active"
    if status == "canceled":
        if paid_until and now <= paid_until:
            return "active", None
        return "canceled", "canceled"
    if status == "suspended":
        return "suspended", ent.suspension_reason or "overdue"
    if status == "grace":
        since = _aware(ent.overdue_since)
        if since and now > since + grace:
            return "suspended", "overdue"
        return "grace", None
    # active: rede de seguranca caso um webhook tenha se perdido
    if paid_until and now > paid_until + grace:
        return "suspended", "expired_no_payment"
    return "active", None


def build_context(ent: AccountEntitlement) -> AccessContext:
    status, reason = effective_state(ent)
    blocked = status in BLOCKED_STATUSES
    features = frozenset() if blocked else TIER_FEATURES.get(ent.tier, frozenset())
    since = _aware(ent.overdue_since)
    # Trial sempre bloqueia de fato; suspensao financeira respeita BILLING_ENFORCE.
    enforced = blocked and (ent.tier == "trial" or config.enforce() or ent.manual_override == "block")
    return AccessContext(
        user_id=ent.user_id, is_staff=False, tier=ent.tier, status=status, reason=reason,
        features=features, invoice_url=ent.last_invoice_url, trial_ends_at=ent.trial_ends_at,
        paid_until=ent.paid_until, overdue_since=ent.overdue_since,
        grace_ends_at=(since + timedelta(days=config.grace_days())) if since and status == "grace" else None,
        enforced_block=enforced,
    )


# --------------------------------------------------------------------------- cache
_CACHE: Dict[int, Tuple[float, AccessContext]] = {}
_CACHE_TTL = 20.0


def invalidate(user_id: Optional[int] = None) -> None:
    if user_id is None:
        _CACHE.clear()
    else:
        _CACHE.pop(user_id, None)


def provision_legacy(db: Session, user: User, source: str = "auto_provisioned") -> AccountEntitlement:
    tenant = db.query(Tenant).filter(Tenant.owner_id == user.id).first()
    ent = AccountEntitlement(
        user_id=user.id, tenant_id=tenant.id if tenant else None,
        tier="legacy", billing_status="active", source=source,
    )
    db.add(ent)
    db.commit()
    db.refresh(ent)
    logger.warning("[BILLING] Usuario %s sem entitlement: provisionado como legacy (%s).", user.email, source)
    return ent


def resolve_access(db: Session, user: User, use_cache: bool = True) -> AccessContext:
    if (user.role or "").lower() in STAFF_ROLES:
        return AccessContext(user_id=user.id, is_staff=True, tier="staff", status="active", features=ALL_FEATURES)

    now = time.monotonic()
    hit = _CACHE.get(user.id)
    if use_cache and hit and now - hit[0] < _CACHE_TTL:
        return hit[1]

    ent = db.query(AccountEntitlement).filter(AccountEntitlement.user_id == user.id).first()
    if ent is None:
        ent = provision_legacy(db, user)
    ctx = build_context(ent)
    _CACHE[user.id] = (now, ctx)
    return ctx


# --------------------------------------------------------------------------- dependencias
_optional_oauth = OAuth2PasswordBearer(tokenUrl="/api/auth/login", auto_error=False)


def _optional_user(token: Optional[str], db: Session) -> Optional[User]:
    if not token:
        return None
    try:
        email = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM]).get("sub")
    except JWTError:
        return None
    return db.query(User).filter(User.email == email).first() if email else None


def _raise_blocked(ctx: AccessContext) -> None:
    raise HTTPException(status_code=402, detail={
        "code": ctx.block_code,
        "message": (
            "Seu período de teste gratuito terminou. Assine para continuar usando o Marco Zero."
            if ctx.status == "trial_expired"
            else "Seu acesso está suspenso. Regularize o pagamento para voltar a usar o Marco Zero."
        ),
        "tier": ctx.tier,
        "invoice_url": ctx.invoice_url,
    })


def _check_block(ctx: AccessContext, user: User) -> None:
    if not ctx.blocked:
        return
    if ctx.enforced_block:
        _raise_blocked(ctx)
    logger.warning("[BILLING][SHADOW] Bloquearia %s (tier=%s status=%s reason=%s)",
                   user.email, ctx.tier, ctx.status, ctx.reason)


def require_active_access(request: Request, token: Optional[str] = Depends(_optional_oauth),
                          db: Session = Depends(get_db)) -> None:
    """Dependencia global dos routers do cliente. Rotas publicas (sem token) passam direto."""
    user = _optional_user(token, db)
    if not user:
        return
    ctx = resolve_access(db, user)
    request.state.access = ctx
    _check_block(ctx, user)


def require_feature(feature: str):
    """Dependencia por recurso: 402 se suspenso, 403 FEATURE_LOCKED se o tier nao inclui o recurso."""
    if feature not in ALL_FEATURES:
        raise ValueError(f"Recurso desconhecido: {feature}")

    def _dep(request: Request, user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> AccessContext:
        ctx = resolve_access(db, user)
        request.state.access = ctx
        _check_block(ctx, user)
        if not ctx.has(feature) and not (ctx.blocked and not ctx.enforced_block and feature in TIER_FEATURES.get(ctx.tier, frozenset())):
            raise HTTPException(status_code=403, detail=feature_locked_detail(feature, ctx))
        return ctx

    return _dep


def feature_locked_detail(feature: str, ctx: AccessContext) -> dict:
    return {
        "code": "FEATURE_LOCKED",
        "feature": feature,
        "feature_label": FEATURE_LABELS.get(feature, feature),
        "tier": ctx.tier,
        "message": (
            f"{FEATURE_LABELS.get(feature, feature)} não está disponível no período de teste. Assine para liberar."
            if ctx.tier == "trial"
            else f"{FEATURE_LABELS.get(feature, feature)} não faz parte do seu plano."
        ),
    }
