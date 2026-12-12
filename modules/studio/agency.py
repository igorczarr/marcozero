"""
MARCO ZERO — Modo Agência (Fase 7) & Otimização de Portfólio (Fase 8):
- Portfólio multi-cliente consolidado (sem N+1 queries, suportando até 15 workspaces Partner);
- Criação controlada de novos workspaces respeitando `max_workspaces` do tier (ADR-005);
- Controle de Acesso Baseado em Papéis (RBAC: `owner`, `strategist`, `copywriter`, `designer`, `client_approver`);
- Fila unificada de aprovação interna entre clientes com decisão direta;
- Modelos de plano reutilizáveis (`StudioPlanTemplate`) aplicáveis entre clientes.
"""
from __future__ import annotations

import re
from datetime import date, datetime, timezone
from typing import Any, Dict, List, Optional
from urllib.parse import urlparse

from sqlalchemy import desc, func, or_
from sqlalchemy.orm import Session

from database.models import ProfileHistory, Tenant, TrackedProfile, User
from database.studio_v3_models import (
    StudioApprovalRequest,
    StudioPlan,
    StudioPlanGoal,
    StudioPlanItem,
    StudioPlanTemplate,
    WorkspaceMember,
)
from modules.billing.access import STAFF_ROLES, resolve_access
from modules.studio.batch_production import FORMAT_TO_DISPLAY, _find_latest_asset_for_item
from modules.studio.domain_vocabulary import (
    AgencyWorkspaceRole,
    BusinessModelArchetype,
    PlanHorizon,
    PlanItemStatus,
    evaluate_goal_pace,
    resolve_studio_capabilities,
)

ROLE_PERMISSIONS: Dict[str, frozenset] = {
    "owner": frozenset(
        {
            "view",
            "plan",
            "produce",
            "design",
            "approve_internal",
            "manage_team",
            "export",
            "client_decision",
        }
    ),
    "strategist": frozenset({"view", "plan", "produce", "approve_internal", "export"}),
    "copywriter": frozenset({"view", "produce"}),
    "designer": frozenset({"view", "design"}),
    "client_approver": frozenset({"view", "client_decision"}),
}

ROLE_LABELS_PT: Dict[str, str] = {
    "owner": "Titular / Dono da Conta",
    "strategist": "Estrategista",
    "copywriter": "Redator (Copywriter)",
    "designer": "Diretor de Arte / Designer",
    "client_approver": "Aprovador do Cliente",
}


class AgencyAccessError(PermissionError):
    pass


INTERNAL_SEED_EMAILS = frozenset({
    "admin@marcozero.com",
    "gestor@marcozero.com",
    "colaborador@marcozero.com",
    "admin@vrtice.com",
})

_IG_USERNAME_RE = re.compile(r"^[a-zA-Z0-9._]{1,30}$")


def normalize_and_validate_instagram_handle(raw: Optional[str]) -> str:
    """
    Normaliza e valida um @ do Instagram (aceita @handle, handle ou URL instagram.com/handle).
    Exige formato oficial do Instagram e rejeita vazios/inválidos.
    """
    text = (raw or "").strip()
    if not text:
        raise ValueError("Informe um @ do Instagram válido (ex: @suamarca) para vincular este cliente ao estúdio.")

    if "instagram.com" in text.lower():
        if not text.lower().startswith(("http://", "https://")):
            text = f"https://{text}"
        parsed = urlparse(text)
        parts = [p for p in (parsed.path or "").split("/") if p]
        text = parts[0] if parts else ""

    text = text.lstrip("@").split("?")[0].split("/")[0].strip().lower()
    if (
        not text
        or not _IG_USERNAME_RE.match(text)
        or ".." in text
        or text.startswith(".")
        or text.endswith(".")
        or text in {"p", "reel", "reels", "stories", "explore", "accounts", "direct"}
    ):
        raise ValueError("Informe um @ do Instagram válido (ex: @suamarca) para vincular este cliente ao estúdio.")
    return f"@{text}"


def require_agency_mode(db: Session, user: User):
    ctx = resolve_access(db, user)
    caps = resolve_studio_capabilities(ctx.tier, is_staff=ctx.is_staff)
    if not caps.agency_team_enabled:
        # Permite também que membros convidados ativos operem na fila/portfólio dos clientes onde foram alocados
        has_active_membership = (
            db.query(WorkspaceMember.id)
            .filter(WorkspaceMember.user_id == user.id, WorkspaceMember.is_active.is_(True))
            .first()
            is not None
        )
        if not has_active_membership:
            raise AgencyAccessError("O Modo Agência está disponível no plano Partner.")
    return caps


def role_for(db: Session, user: User, tenant: Tenant) -> Optional[str]:
    if (user.role or "").lower() in STAFF_ROLES or tenant.owner_id == user.id:
        return AgencyWorkspaceRole.OWNER.value
    m = (
        db.query(WorkspaceMember)
        .filter(
            WorkspaceMember.tenant_id == tenant.id,
            WorkspaceMember.user_id == user.id,
            WorkspaceMember.is_active.is_(True),
        )
        .first()
    )
    return m.role if m else None


def permissions_for(db: Session, user: User, tenant: Tenant) -> List[str]:
    r = role_for(db, user, tenant)
    if not r:
        return []
    return sorted(ROLE_PERMISSIONS.get(r, frozenset()))


def can(db: Session, user: User, tenant: Tenant, permission: str) -> bool:
    r = role_for(db, user, tenant)
    return bool(r and permission in ROLE_PERMISSIONS.get(r, frozenset()))


def ensure_permission(db: Session, user: User, tenant: Tenant, permission: str, action_label: str = "realizar esta ação") -> str:
    r = role_for(db, user, tenant)
    if not r or permission not in ROLE_PERMISSIONS.get(r, frozenset()):
        role_pt = ROLE_LABELS_PT.get(r or "", r or "sem vínculo")
        raise AgencyAccessError(
            f"Permissão insuficiente ({role_pt}) para {action_label} neste cliente."
        )
    return r


def accessible_tenants(db: Session, user: User) -> List[Tenant]:
    member_ids = {
        m.tenant_id
        for m in db.query(WorkspaceMember)
        .filter(WorkspaceMember.user_id == user.id, WorkspaceMember.is_active.is_(True))
        .all()
    }
    if (user.role or "").lower() in STAFF_ROLES:
        seed_owner_ids = {
            u.id
            for u in db.query(User.id, User.email)
            .filter(func.lower(User.email).in_(INTERNAL_SEED_EMAILS))
            .all()
        }
        all_rows = db.query(Tenant).order_by(Tenant.id.asc()).all()
        filtered: List[Tenant] = []
        for t in all_rows:
            t_name = (t.name or "").strip()
            if t_name.upper().startswith("[LEAD]"):
                continue
            if t.owner_id != user.id and t.id not in member_ids and t.owner_id in seed_owner_ids:
                continue
            filtered.append(t)
        filtered.sort(key=lambda t: (0 if t.owner_id == user.id else 1, t.id))
        return filtered

    q = db.query(Tenant).filter(or_(Tenant.owner_id == user.id, Tenant.id.in_(list(member_ids) or [-1])))
    return q.order_by(Tenant.id.asc()).all()


def accessible_workspaces_summary(db: Session, user: User) -> Dict[str, Any]:
    """Retorna todos os workspaces acessíveis (próprios + convidados) e limites do plano."""
    ctx = resolve_access(db, user)
    caps = resolve_studio_capabilities(ctx.tier, is_staff=ctx.is_staff)
    tenants = accessible_tenants(db, user)
    owned_count = sum(1 for t in tenants if t.owner_id == user.id)
    has_invited = any(t.owner_id != user.id for t in tenants)

    workspaces = []
    for t in tenants:
        r = role_for(db, user, t) or "owner"
        workspaces.append(
            {
                "tenant_id": t.id,
                "name": t.name,
                "niche": t.niche or "Posicionamento Estratégico",
                "social_handle": t.social_handle or "",
                "is_owner": t.owner_id == user.id,
                "my_role": r,
                "my_role_label": ROLE_LABELS_PT.get(r, r),
                "permissions": sorted(ROLE_PERMISSIONS.get(r, frozenset())),
            }
        )

    return {
        "tier": caps.tier,
        "operating_mode": "agency" if (caps.agency_team_enabled or has_invited) else caps.operating_mode.value,
        "agency_mode_enabled": bool(caps.agency_team_enabled or has_invited),
        "owned_workspaces_count": owned_count,
        "max_workspaces": caps.max_workspaces,
        "can_create_workspace": owned_count < caps.max_workspaces,
        "workspaces": workspaces,
    }


def _upsert_client_tracked_profile(db: Session, *, tenant: Tenant, clean_username: str) -> None:
    tp = (
        db.query(TrackedProfile)
        .filter(TrackedProfile.tenant_id == tenant.id, TrackedProfile.is_client_account.is_(True))
        .first()
    )
    if tp:
        tp.username = clean_username
        tp.niche = tenant.niche or tp.niche or "Consultoria & Serviços"
        tp.is_active = True
        return
    existing_same = (
        db.query(TrackedProfile)
        .filter(TrackedProfile.tenant_id == tenant.id, TrackedProfile.username == clean_username)
        .first()
    )
    if existing_same:
        existing_same.is_client_account = True
        existing_same.is_active = True
        return
    db.add(
        TrackedProfile(
            tenant_id=tenant.id,
            username=clean_username,
            niche=tenant.niche or "Consultoria & Serviços",
            is_client_account=True,
            is_active=True,
        )
    )


def create_client_workspace(
    db: Session,
    *,
    owner: User,
    name: str,
    niche: str,
    social_handle: Optional[str] = None,
) -> Tenant:
    """Cria um novo workspace de cliente respeitando `max_workspaces` e exigindo `@instagram` válido."""
    ctx = resolve_access(db, owner)
    caps = resolve_studio_capabilities(ctx.tier, is_staff=ctx.is_staff)
    owned_count = db.query(func.count(Tenant.id)).filter(Tenant.owner_id == owner.id).scalar() or 0
    if not ctx.is_staff and owned_count >= caps.max_workspaces:
        raise AgencyAccessError(
            f"Limite de workspaces atingido no seu plano atual ({owned_count}/{caps.max_workspaces}). "
            f"Faça upgrade para ampliar sua carteira de clientes."
        )
    clean_name = (name or "").strip()[:180]
    if len(clean_name) < 2:
        raise ValueError("Informe um nome válido para o cliente/marca.")
    clean_niche = (niche or "Consultoria & Serviços").strip()[:160]
    final_handle = normalize_and_validate_instagram_handle(social_handle)

    tenant = Tenant(
        owner_id=owner.id,
        name=clean_name,
        niche=clean_niche,
        social_handle=final_handle,
    )
    db.add(tenant)
    db.flush()
    _upsert_client_tracked_profile(db, tenant=tenant, clean_username=final_handle.lstrip("@").lower())
    db.commit()
    db.refresh(tenant)
    return tenant


def update_client_instagram_handle(
    db: Session,
    *,
    user: User,
    tenant_id: int,
    social_handle: str,
) -> Tenant:
    """Atualiza e valida o @instagram obrigatório de um cliente acessível."""
    tenants = {t.id: t for t in accessible_tenants(db, user)}
    tenant = tenants.get(tenant_id)
    if not tenant:
        raise LookupError("Cliente não encontrado ou sem permissão de acesso.")
    if not (can(db, user, tenant, "manage_team") or can(db, user, tenant, "plan") or (user.role or "").lower() in STAFF_ROLES):
        raise AgencyAccessError("Permissão insuficiente para alterar o @ do Instagram deste cliente.")

    final_handle = normalize_and_validate_instagram_handle(social_handle)
    tenant.social_handle = final_handle
    _upsert_client_tracked_profile(db, tenant=tenant, clean_username=final_handle.lstrip("@").lower())
    db.commit()
    db.refresh(tenant)
    return tenant


def invite_member(db: Session, *, tenant: Tenant, inviter: User, email: str, role: str) -> Dict[str, Any]:
    if role not in {r.value for r in AgencyWorkspaceRole}:
        raise ValueError(f"Papel inválido: {role}")
    if role == AgencyWorkspaceRole.OWNER.value:
        raise ValueError("O papel 'owner' pertence ao dono da conta.")
    if not can(db, inviter, tenant, "manage_team"):
        raise AgencyAccessError("Somente o titular do workspace gerencia a equipe.")
    target = db.query(User).filter(User.email == email.strip().lower()).first()
    if not target:
        raise LookupError("Usuário não encontrado. Peça para o profissional criar a conta antes do convite.")
    if target.id == tenant.owner_id:
        raise ValueError("Este usuário já é o titular deste workspace.")
    m = (
        db.query(WorkspaceMember)
        .filter(WorkspaceMember.tenant_id == tenant.id, WorkspaceMember.user_id == target.id)
        .first()
    )
    if m:
        m.role, m.is_active = role, True
    else:
        m = WorkspaceMember(tenant_id=tenant.id, user_id=target.id, role=role, invited_by=inviter.id)
        db.add(m)
    db.commit()
    return {
        "tenant_id": tenant.id,
        "user_id": target.id,
        "email": target.email,
        "name": target.name,
        "role": role,
        "role_label": ROLE_LABELS_PT.get(role, role),
    }


def remove_member(db: Session, *, tenant: Tenant, actor: User, member_user_id: int) -> Dict[str, Any]:
    if not can(db, actor, tenant, "manage_team"):
        raise AgencyAccessError("Somente o titular do workspace gerencia a equipe.")
    if member_user_id == tenant.owner_id:
        raise ValueError("Não é possível remover o titular do workspace.")
    m = (
        db.query(WorkspaceMember)
        .filter(WorkspaceMember.tenant_id == tenant.id, WorkspaceMember.user_id == member_user_id)
        .first()
    )
    if not m or not m.is_active:
        raise LookupError("Membro não encontrado na equipe deste cliente.")
    m.is_active = False
    db.commit()
    return {"success": True, "tenant_id": tenant.id, "removed_user_id": member_user_id}


def list_team(db: Session, tenant: Tenant) -> List[Dict[str, Any]]:
    owner_user = db.query(User).filter(User.id == tenant.owner_id).first()
    out: List[Dict[str, Any]] = [
        {
            "user_id": tenant.owner_id,
            "role": "owner",
            "role_label": ROLE_LABELS_PT["owner"],
            "email": owner_user.email if owner_user else None,
            "name": owner_user.name if owner_user else "Titular",
        }
    ]
    members = (
        db.query(WorkspaceMember)
        .filter(WorkspaceMember.tenant_id == tenant.id, WorkspaceMember.is_active.is_(True))
        .order_by(WorkspaceMember.id.asc())
        .all()
    )
    if members:
        users_by_id = {
            u.id: u
            for u in db.query(User).filter(User.id.in_([m.user_id for m in members])).all()
        }
        for m in members:
            u = users_by_id.get(m.user_id)
            out.append(
                {
                    "user_id": m.user_id,
                    "role": m.role,
                    "role_label": ROLE_LABELS_PT.get(m.role, m.role),
                    "email": u.email if u else None,
                    "name": u.name if u else None,
                }
            )
    return out


def portfolio_overview(db: Session, user: User) -> Dict[str, Any]:
    """
    Visão consolidada do portfólio multi-cliente otimizada em consultas em lote (sem N+1),
    devolvendo saúde das metas, pautas atrasadas, aprovações pendentes e papel do usuário por cliente.
    """
    today = date.today()
    tenants = accessible_tenants(db, user)
    if not tenants:
        return {
            "total_clients": 0,
            "clients_needing_attention": 0,
            "total_overdue_items": 0,
            "total_pending_client_approvals": 0,
            "clients": [],
        }

    tenant_ids = [t.id for t in tenants]

    # 1. Busca todos os planos ativos da carteira em uma única query
    all_plans = (
        db.query(StudioPlan)
        .filter(StudioPlan.tenant_id.in_(tenant_ids))
        .order_by(StudioPlan.id.desc())
        .all()
    )
    latest_1m_by_tenant: Dict[int, StudioPlan] = {}
    latest_root_by_tenant: Dict[int, StudioPlan] = {}
    for p in all_plans:
        if p.horizon == "1m" and p.tenant_id not in latest_1m_by_tenant:
            latest_1m_by_tenant[p.tenant_id] = p
        if p.parent_plan_id is None and p.tenant_id not in latest_root_by_tenant:
            latest_root_by_tenant[p.tenant_id] = p

    # 2. Busca todos os itens dos planos 1m em lote
    plan_1m_ids = [p.id for p in latest_1m_by_tenant.values()]
    items_by_plan: Dict[int, List[StudioPlanItem]] = {pid: [] for pid in plan_1m_ids}
    if plan_1m_ids:
        for it in db.query(StudioPlanItem).filter(StudioPlanItem.plan_id.in_(plan_1m_ids)).all():
            items_by_plan.setdefault(it.plan_id, []).append(it)

    # 3. Busca todas as metas dos planos raiz em lote
    root_ids = [p.id for p in latest_root_by_tenant.values()]
    goals_by_plan: Dict[int, List[StudioPlanGoal]] = {pid: [] for pid in root_ids}
    if root_ids:
        for g in db.query(StudioPlanGoal).filter(StudioPlanGoal.plan_id.in_(root_ids)).all():
            goals_by_plan.setdefault(g.plan_id, []).append(g)

    # 4. Busca contagem de aprovações públicas pendentes por tenant em uma única query agregada
    pending_by_tenant: Dict[int, int] = dict(
        db.query(StudioApprovalRequest.tenant_id, func.count(StudioApprovalRequest.id))
        .filter(
            StudioApprovalRequest.tenant_id.in_(tenant_ids),
            StudioApprovalRequest.status == "pending",
        )
        .group_by(StudioApprovalRequest.tenant_id)
        .all()
    )

    # 5. Papéis do usuário e snapshots recentes de Instagram em lote
    member_role_by_tenant: Dict[int, str] = {
        m.tenant_id: m.role
        for m in db.query(WorkspaceMember)
        .filter(
            WorkspaceMember.user_id == user.id,
            WorkspaceMember.tenant_id.in_(tenant_ids),
            WorkspaceMember.is_active.is_(True),
        )
        .all()
    }
    clean_handles = [
        (t.social_handle or "").strip().lstrip("@").lower()
        for t in tenants
        if (t.social_handle or "").strip()
    ]
    latest_ph_by_user: Dict[str, ProfileHistory] = {}
    if clean_handles:
        for ph in (
            db.query(ProfileHistory)
            .filter(ProfileHistory.username.in_(clean_handles))
            .order_by(desc(ProfileHistory.date))
            .all()
        ):
            if ph.username not in latest_ph_by_user:
                latest_ph_by_user[ph.username] = ph

    is_staff = (user.role or "").lower() in STAFF_ROLES

    clients: List[Dict[str, Any]] = []
    rank = {"behind": 0, "at_risk": 1, "on_track": 2, "ahead": 3}

    for t in tenants:
        my_role = "owner" if (is_staff or t.owner_id == user.id) else member_role_by_tenant.get(t.id, "strategist")
        plan_1m = latest_1m_by_tenant.get(t.id)
        plan_root = latest_root_by_tenant.get(t.id) or plan_1m
        lp = t.linkpage_data if isinstance(t.linkpage_data, dict) else {}
        ig_real = lp.get("instagram_real") if isinstance(lp.get("instagram_real"), dict) else {}
        clean_handle = (t.social_handle or "").strip().lstrip("@").lower()
        ph = latest_ph_by_user.get(clean_handle)
        followers = ig_real.get("followers") if ig_real.get("followers") is not None else (ph.followers if ph else None)
        engagement_rate = ig_real.get("engagement_rate")
        last_synced_at = ig_real.get("last_synced_at") or (ph.date.isoformat() if ph and ph.date else None)
        ig_synced = bool(clean_handle and (ig_real.get("followers") or (ph and ph.followers) or ig_real.get("last_synced_at")))
        ig_handle_display = f"@{clean_handle}" if clean_handle else ""

        counts: Dict[str, int] = {}
        overdue = 0
        p_items = items_by_plan.get(plan_1m.id, []) if plan_1m else []
        for it in p_items:
            counts[it.status] = counts.get(it.status, 0) + 1
            if it.scheduled_date < today and it.status in {
                "planned",
                "briefing",
                "drafting",
                "changes_requested",
            }:
                overdue += 1

        worst = None
        if plan_root:
            total_days = max(1, (plan_root.end_date - plan_root.start_date).days + 1)
            el = max(0.0, min(1.0, (today - plan_root.start_date).days / total_days))
            for g in goals_by_plan.get(plan_root.id, []):
                pace = evaluate_goal_pace(
                    g.metric_code,
                    max(0.01, float(g.target_value)),
                    float(g.current_value or 0),
                    el,
                )
                if worst is None or rank[pace.pace_status.value] < rank[worst["pace_status"]]:
                    worst = {
                        "label": g.label,
                        "pace_status": pace.pace_status.value,
                        "achievement_pct": pace.achievement_pct,
                    }

        pending = int(pending_by_tenant.get(t.id, 0))
        clients.append(
            {
                "tenant_id": t.id,
                "name": t.name,
                "niche": t.niche or "Posicionamento Autoral",
                "social_handle": ig_handle_display,
                "instagram_handle": ig_handle_display,
                "instagram_synced": ig_synced,
                "followers": int(followers) if isinstance(followers, (int, float)) else None,
                "engagement_rate": float(engagement_rate) if isinstance(engagement_rate, (int, float)) else None,
                "avatar_url": f"/api/instagram/avatar/{t.id}" if ig_synced else "",
                "last_synced_at": last_synced_at,
                "my_role": my_role,
                "my_role_label": ROLE_LABELS_PT.get(my_role, my_role),
                "has_plan": plan_root is not None,
                "plan_1m_id": plan_1m.id if plan_1m else None,
                "root_plan_id": plan_root.id if plan_root else None,
                "brand_mix_pct": plan_root.brand_mix_pct if plan_root else 60,
                "total_items_1m": len(p_items),
                "published_items_1m": counts.get("published", 0),
                "approved_items_1m": counts.get("approved", 0)
                + counts.get("scheduled", 0)
                + counts.get("ready_monitoring", 0)
                + counts.get("published", 0),
                "items_by_status": counts,
                "overdue_items": overdue,
                "pending_client_approvals": pending,
                "worst_goal": worst,
            }
        )

    attention = [
        c
        for c in clients
        if c["overdue_items"] > 0
        or (c["worst_goal"] and c["worst_goal"]["pace_status"] in {"behind", "at_risk"})
    ]
    return {
        "total_clients": len(clients),
        "clients_needing_attention": len(attention),
        "total_overdue_items": sum(c["overdue_items"] for c in clients),
        "total_pending_client_approvals": sum(c["pending_client_approvals"] for c in clients),
        "clients": clients,
    }


def internal_approval_queue(db: Session, user: User) -> List[Dict[str, Any]]:
    """Fila unificada de peças em revisão (`in_review` / `changes_requested`) entre todos os clientes."""
    tenants = [
        t
        for t in accessible_tenants(db, user)
        if can(db, user, t, "approve_internal") or can(db, user, t, "client_decision")
    ]
    if not tenants:
        return []

    tenant_by_id = {t.id: t for t in tenants}
    plans = (
        db.query(StudioPlan)
        .filter(StudioPlan.tenant_id.in_(list(tenant_by_id.keys())), StudioPlan.horizon == "1m")
        .order_by(StudioPlan.id.desc())
        .all()
    )
    latest_plan_by_tenant: Dict[int, StudioPlan] = {}
    for p in plans:
        if p.tenant_id not in latest_plan_by_tenant:
            latest_plan_by_tenant[p.tenant_id] = p

    plan_ids = [p.id for p in latest_plan_by_tenant.values()]
    if not plan_ids:
        return []

    items = (
        db.query(StudioPlanItem)
        .filter(
            StudioPlanItem.plan_id.in_(plan_ids),
            StudioPlanItem.status.in_(["in_review", "changes_requested", "drafting"]),
        )
        .order_by(StudioPlanItem.scheduled_date.asc(), StudioPlanItem.slot_order.asc())
        .all()
    )

    queue: List[Dict[str, Any]] = []
    for it in items:
        if it.status not in {"in_review", "changes_requested"}:
            continue
        t = tenant_by_id.get(it.tenant_id)
        if not t:
            continue
        queue.append(
            {
                "tenant_id": t.id,
                "client": t.name,
                "item_id": it.id,
                "title": it.title,
                "format": FORMAT_TO_DISPLAY.get((it.format or "reels").lower(), "Reels"),
                "role_family": it.role_family,
                "status": it.status,
                "scheduled_date": it.scheduled_date.isoformat(),
                "plan_id": it.plan_id,
            }
        )
    return queue


def decide_internal_approval(
    db: Session,
    *,
    user: User,
    item_id: int,
    decision: str,
    notes: Optional[str] = None,
) -> Dict[str, Any]:
    """Aprova internamente ou devolve com observações uma peça direto da fila multi-cliente."""
    if decision not in {"approved", "changes_requested"}:
        raise ValueError("Decisão inválida. Use 'approved' ou 'changes_requested'.")
    if decision == "changes_requested" and not (notes or "").strip():
        raise ValueError("Informe a orientação de ajuste ao devolver a peça.")

    item = db.query(StudioPlanItem).filter(StudioPlanItem.id == item_id).first()
    if not item:
        raise LookupError("Peça não encontrada.")
    tenant = db.query(Tenant).filter(Tenant.id == item.tenant_id).first()
    if not tenant:
        raise LookupError("Cliente não encontrado.")

    if not (can(db, user, tenant, "approve_internal") or can(db, user, tenant, "client_decision")):
        raise AgencyAccessError("Seu papel não permite aprovar ou reprovar peças neste cliente.")

    asset = _find_latest_asset_for_item(db, item.id, tenant.id)
    if decision == "approved":
        item.status = PlanItemStatus.APPROVED.value
        if asset:
            asset.status = "approved"
    else:
        item.status = PlanItemStatus.CHANGES_REQUESTED.value
        if asset:
            asset.status = "draft"
            meta = (
                dict(asset.sources_cited[0])
                if isinstance(asset.sources_cited, list)
                and asset.sources_cited
                and isinstance(asset.sources_cited[0], dict)
                else {}
            )
            meta["review_notes"] = (notes or "").strip()
            meta["reviewed_by"] = user.name or user.email
            meta["reviewed_at"] = datetime.now(timezone.utc).isoformat()
            asset.sources_cited = [meta]

    db.commit()
    return {
        "success": True,
        "tenant_id": tenant.id,
        "item_id": item.id,
        "decision": decision,
        "item_status": item.status,
    }


def save_plan_as_template(db: Session, *, user: User, plan: StudioPlan, name: str) -> StudioPlanTemplate:
    scale = {"12m": 1.0, "6m": 0.5, "3m": 0.25, "1m": 1 / 12}.get(plan.horizon, 1.0)
    goals = {g.metric_code: float(g.target_value) / scale for g in plan.goals or []}
    cfg = {
        "root_horizon": plan.horizon,
        "business_model": plan.business_model,
        "primary_objective": plan.primary_objective,
        "cadence_per_week": plan.cadence_per_week,
        "brand_mix_pct": plan.brand_mix_pct,
        "muted_calendar_slugs": plan.muted_calendar_slugs or [],
        "target_followers_12m": max(50, int(round(goals.get("net_new_followers", 6000)))),
        "target_leads_12m": max(5, int(round(goals.get("qualified_leads", 360)))),
        "target_revenue_brl_12m": max(500.0, float(goals.get("closed_sales_brl", 240000.0))),
    }
    tpl = StudioPlanTemplate(owner_user_id=user.id, name=name.strip()[:200], config=cfg)
    db.add(tpl)
    db.commit()
    db.refresh(tpl)
    return tpl


def list_templates(db: Session, user: User) -> List[Dict[str, Any]]:
    rows = (
        db.query(StudioPlanTemplate)
        .filter(StudioPlanTemplate.owner_user_id == user.id)
        .order_by(StudioPlanTemplate.id.desc())
        .all()
    )
    return [
        {"id": r.id, "name": r.name, "config": r.config, "created_at": r.created_at.isoformat()}
        for r in rows
    ]


def delete_template(db: Session, *, user: User, template_id: int) -> Dict[str, Any]:
    tpl = (
        db.query(StudioPlanTemplate)
        .filter(StudioPlanTemplate.id == template_id, StudioPlanTemplate.owner_user_id == user.id)
        .first()
    )
    if not tpl:
        raise LookupError("Modelo de plano não encontrado.")
    db.delete(tpl)
    db.commit()
    return {"success": True, "deleted_id": template_id}


def template_generate_kwargs(tpl: StudioPlanTemplate, start_date: Optional[date]) -> Dict[str, Any]:
    c = tpl.config or {}
    return {
        "primary_objective": c.get("primary_objective") or "Plano estratégico a partir de modelo da agência",
        "start_date": start_date,
        "root_horizon": PlanHorizon(c.get("root_horizon", "12m")),
        "business_model": BusinessModelArchetype(c["business_model"]) if c.get("business_model") else None,
        "cadence_per_week": int(c.get("cadence_per_week", 5)),
        "custom_brand_pct": int(c["brand_mix_pct"]) if c.get("brand_mix_pct") else None,
        "target_followers_12m": int(c.get("target_followers_12m", 6000)),
        "target_leads_12m": int(c.get("target_leads_12m", 360)),
        "target_revenue_brl_12m": float(c.get("target_revenue_brl_12m", 240000.0)),
        "muted_calendar_slugs": list(c.get("muted_calendar_slugs") or []),
    }
