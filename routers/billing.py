"""
Router de Gestão Financeira, Acesso & Trial de 7 Dias.
"""
from datetime import datetime, timedelta, timezone
import logging
import os
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, EmailStr
from sqlalchemy import func
from sqlalchemy.orm import Session

from api.dependencies import create_access_token, get_current_user, get_db
from api.utils import get_password_hash
from database.billing_models import AccountEntitlement, BillingEvent
from database.models import Tenant, User
from modules.billing import asaas_client, config
from modules.billing.access import invalidate, resolve_access
from modules.billing.plans import (
    DUNNING_POLICY,
    PLANS_CATALOG,
    get_external_reference,
    get_plans_catalog_with_checkout,
    resolve_plan_checkout_url,
)

logger = logging.getLogger("routers.billing")
router = APIRouter(prefix="/api/billing", tags=["Financeiro & Acesso Marco Zero"])


def _compute_live_sales_count(db: Session) -> int:
    """Base fixa (501) + vendas reais confirmadas via Asaas (incremento automático a cada venda)."""
    try:
        base_sales = int(os.getenv("MARCO_ZERO_SALES_BASE_COUNT", "501"))
    except ValueError:
        base_sales = 501

    try:
        rows = (
            db.query(BillingEvent.asaas_payment_id)
            .filter(
                BillingEvent.event_type.in_(["PAYMENT_CONFIRMED", "PAYMENT_RECEIVED"]),
                BillingEvent.error.is_(None),
                BillingEvent.asaas_payment_id.isnot(None),
            )
            .distinct()
            .all()
        )
        real_paid = sum(
            1
            for (pid,) in rows
            if pid and not str(pid).lower().startswith(("pay_test", "pay_step", "test_"))
        )
    except Exception:
        real_paid = 0

    return base_sales + real_paid


@router.get("/plans")
def list_commercial_plans(db: Session = Depends(get_db)):
    """Retorna o catálogo canônico de planos Marco Zero (Pro, Studio e Partner) com links Asaas e contador vivo de negócios transformados."""
    transformed_count = _compute_live_sales_count(db)
    plans = get_plans_catalog_with_checkout()
    for plan in plans:
        if plan.get("id") == "pro":
            plan["badge"] = f"{transformed_count} negócios transformados"
    return {
        "currency": "BRL",
        "trial_days": config.trial_days(),
        "sales_count": transformed_count,
        "transformed_count": transformed_count,
        "asaas_api_configured": bool(config.asaas_api_key()),
        "asaas_webhook_configured": bool(config.asaas_webhook_token()),
        "plans": plans,
        "dunning_policy": DUNNING_POLICY,
    }


@router.get("/checkout/{plan_id}")
def get_plan_checkout(
    plan_id: str,
    cycle: str = Query("annual", description="Ciclo de cobrança: annual ou monthly"),
):
    """Retorna a URL de checkout hospedado do Asaas (ou fallback /trial) para o plano e ciclo escolhidos."""
    try:
        return resolve_plan_checkout_url(plan_id, cycle)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


def _now() -> datetime:
    return datetime.now(timezone.utc)


class StartTrialRequest(BaseModel):
    name: str
    email: EmailStr
    password: str
    business_name: Optional[str] = None
    niche: Optional[str] = None


class ManualOverrideRequest(BaseModel):
    user_id: int
    override: str  # 'allow', 'block', or 'none'
    reason: Optional[str] = None


class ClaimPurchaseRequest(BaseModel):
    purchase_email: EmailStr


@router.post("/start-trial")
def start_seven_day_trial(req: StartTrialRequest, db: Session = Depends(get_db)):
    """Cria uma conta com período de teste gratuito de 7 dias e restrições firmes."""
    email_clean = req.email.lower().strip()
    existing_user = db.query(User).filter(User.email == email_clean).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Este e-mail já possui uma conta cadastrada. Faça login para continuar."
        )

    now = _now()
    trial_duration = config.trial_days()
    trial_ends = now + timedelta(days=trial_duration)

    # 1. Cria Usuário
    user = User(
        name=req.name.strip(),
        email=email_clean,
        hashed_password=get_password_hash(req.password),
        role="client",
        is_active=True,
    )
    db.add(user)
    db.flush()

    # 2. Cria Tenant
    first_name = req.name.split()[0] if req.name else "Cliente"
    tenant_name = req.business_name.strip() if req.business_name else f"Projeto {first_name}"
    tenant = Tenant(
        owner_id=user.id,
        name=tenant_name,
        social_handle=f"@{first_name.lower()}_negocio",
        niche=req.niche.strip() if req.niche else "Geral",
        lifecycle_stage="onboarding_started",
    )
    db.add(tenant)
    db.flush()

    # 3. Cria Direito de Acesso (Entitlement de Trial)
    ent = AccountEntitlement(
        user_id=user.id,
        tenant_id=tenant.id,
        tier="trial",
        billing_status="trial",
        trial_started_at=now,
        trial_ends_at=trial_ends,
        source="trial",
        last_synced_at=now,
    )
    db.add(ent)
    db.commit()
    db.refresh(user)

    invalidate(user.id)
    access = resolve_access(db, user, use_cache=False)

    # 4. Gera JWT de login automático
    token = create_access_token({"sub": user.email, "role": user.role})
    logger.info("[TRIAL] Conta de teste iniciada para %s (expira em %s)", user.email, trial_ends)

    return {
        "status": "success",
        "message": f"Bem-vindo ao Marco Zero! Seu período de teste de {trial_duration} dias está ativo.",
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role,
        },
        "access": access.to_dict(),
    }


@router.get("/status")
def get_billing_status(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Retorna a situação financeira atual, tier, recursos liberados e links de fatura."""
    access = resolve_access(db, current_user, use_cache=False)
    ent = db.query(AccountEntitlement).filter(AccountEntitlement.user_id == current_user.id).first()
    access_dict = access.to_dict()

    can_access = True if access.is_staff else (not access.enforced_block)
    effective_billing_status = "active" if access.is_staff else access.status

    return {
        "user_id": current_user.id,
        "tenant_id": ent.tenant_id if ent else None,
        "role": current_user.role or "client",
        "is_staff": access.is_staff,
        "is_consulting": access.is_consulting,
        "tier": access.tier,
        "billing_status": effective_billing_status,
        "is_active": effective_billing_status in {"active", "trial", "grace"},
        "can_access": can_access,
        "enforced_block": False if access.is_staff else access.enforced_block,
        "paid_until": access_dict.get("paid_until"),
        "overdue_since": access_dict.get("overdue_since"),
        "trial_days_left": access_dict.get("trial_days_left"),
        "days_left": access_dict.get("trial_days_left") or 0,
        "last_invoice_url": access_dict.get("invoice_url"),
        "features": access_dict.get("features", []),
        "access": access_dict,
        "entitlement": {
            "tier": ent.tier if ent else "legacy",
            "billing_status": ent.billing_status if ent else "active",
            "paid_until": ent.paid_until.isoformat() if ent and ent.paid_until else None,
            "overdue_since": ent.overdue_since.isoformat() if ent and ent.overdue_since else None,
            "trial_ends_at": ent.trial_ends_at.isoformat() if ent and ent.trial_ends_at else None,
            "manual_override": ent.manual_override if ent else None,
            "override_reason": ent.override_reason if ent else None,
            "last_synced_at": ent.last_synced_at.isoformat() if ent and ent.last_synced_at else None,
        } if ent else None
    }


@router.post("/sync")
def sync_current_user_billing(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Sincroniza os dados de faturamento do usuário diretamente com o Asaas."""
    ent = db.query(AccountEntitlement).filter(AccountEntitlement.user_id == current_user.id).first()
    if not ent or not ent.asaas_customer_id:
        return {"status": "skipped", "message": "Usuário não possui conta vinculada ao Asaas."}

    try:
        cust = asaas_client.get_customer(ent.asaas_customer_id)
        payments_data = asaas_client.list_payments(customer=ent.asaas_customer_id, limit=5)
        ent.last_synced_at = _now()
        db.commit()
        invalidate(current_user.id)
        access = resolve_access(db, current_user, use_cache=False)
        return {
            "status": "success",
            "message": "Faturamento sincronizado com o Asaas.",
            "access": access.to_dict()
        }
    except Exception as exc:
        logger.error("[BILLING] Erro ao sincronizar com Asaas: %s", exc)
        raise HTTPException(status_code=500, detail=f"Erro ao consultar Asaas: {exc}")


@router.post("/claim-purchase")
def claim_purchase_by_email(
    req: ClaimPurchaseRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Aderência Pagamento Asaas <-> Login Clerk:
    Se o cliente logou via Clerk com um e-mail diferente do que usou na compra Asaas
    (e caiu no trial de 7 dias), permite localizar o pagamento confirmado daquele e-mail
    e transferir o plano ativo para a conta logada atual.
    """
    purchase_email = req.purchase_email.strip().lower()
    if purchase_email == (current_user.email or "").strip().lower():
        invalidate(current_user.id)
        access = resolve_access(db, current_user, use_cache=False)
        return {
            "status": "already_same_email",
            "message": "Você já está logado com esse mesmo e-mail.",
            "access": access.to_dict(),
        }

    source_user = db.query(User).filter(User.email == purchase_email).first()
    if not source_user:
        raise HTTPException(
            status_code=404,
            detail="Não encontramos nenhuma compra confirmada no Asaas para este e-mail. Verifique se digitou o mesmo e-mail do pagamento.",
        )

    if (source_user.role or "").lower() in {"admin", "analyst", "manager", "gestor"}:
        raise HTTPException(status_code=403, detail="Esta conta não pode ser vinculada por este fluxo.")

    source_ent = db.query(AccountEntitlement).filter(AccountEntitlement.user_id == source_user.id).first()
    paid_tiers = {"pro", "studio", "consultoria_anual", "consultoria", "partner", "annual", "recurring"}
    if (
        not source_ent
        or (source_ent.tier or "").lower() not in paid_tiers
        or (source_ent.billing_status or "").lower() not in {"active", "grace"}
    ):
        raise HTTPException(
            status_code=404,
            detail="Nenhum plano pago ativo foi encontrado para este e-mail no Asaas.",
        )

    # Verifica se há evento financeiro real ou liberação administrativa na origem
    has_confirmed_payment = (
        source_ent.source in {"webhook", "admin", "backfill"}
        or db.query(BillingEvent)
        .filter(
            BillingEvent.user_id == source_user.id,
            BillingEvent.event_type.in_(["PAYMENT_CONFIRMED", "PAYMENT_RECEIVED"]),
        )
        .first()
        is not None
    )
    if not has_confirmed_payment:
        raise HTTPException(
            status_code=404,
            detail="Aguardando confirmação do pagamento no Asaas para este e-mail.",
        )

    # Transfere o entitlement pago para o usuário Clerk atual (impedindo duplicidade)
    target_ent = db.query(AccountEntitlement).filter(AccountEntitlement.user_id == current_user.id).first()
    target_tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    if not target_ent:
        target_ent = AccountEntitlement(
            user_id=current_user.id,
            tenant_id=target_tenant.id if target_tenant else None,
            tier=source_ent.tier,
            billing_status=source_ent.billing_status,
            paid_until=source_ent.paid_until,
            asaas_customer_id=source_ent.asaas_customer_id,
            asaas_subscription_id=source_ent.asaas_subscription_id,
            source="clerk_claim",
            override_reason=f"Compra Asaas vinculada de {purchase_email}",
        )
        db.add(target_ent)
    else:
        target_ent.tier = source_ent.tier
        target_ent.billing_status = source_ent.billing_status
        target_ent.paid_until = source_ent.paid_until
        target_ent.overdue_since = source_ent.overdue_since
        target_ent.asaas_customer_id = source_ent.asaas_customer_id
        target_ent.asaas_subscription_id = source_ent.asaas_subscription_id
        target_ent.source = "clerk_claim"
        target_ent.override_reason = f"Compra Asaas vinculada de {purchase_email}"

    # Evita uso duplicado: rebaixa o cadastro provisório não utilizado da compra
    source_ent.tier = "trial"
    source_ent.billing_status = "canceled"
    source_ent.asaas_customer_id = None
    source_ent.asaas_subscription_id = None
    source_ent.override_reason = f"Plano transferido para conta Clerk {current_user.email}"

    db.commit()
    invalidate(source_user.id)
    invalidate(current_user.id)

    access = resolve_access(db, current_user, use_cache=False)
    logger.info(
        "[BILLING] Compra Asaas de %s vinculada à conta Clerk %s (tier=%s)",
        purchase_email,
        current_user.email,
        target_ent.tier,
    )
    return {
        "status": "success",
        "tier": target_ent.tier,
        "message": f"Compra vinculada com sucesso! Seu plano '{target_ent.tier}' foi liberado imediatamente.",
        "access": access.to_dict(),
    }


# ---------------------------------------------------------------------- ADMIN ENDPOINTS
@router.get("/admin/clients")
def list_billing_clients(
    status_filter: Optional[str] = Query(None, description="Filtro por status: active, trial, grace, suspended"),
    tier_filter: Optional[str] = Query(None, description="Filtro por tier: recurring, annual, legacy, trial"),
    limit: int = Query(100, ge=1, le=500),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """(Admin) Lista todos os clientes com sua situação financeira, tier e histórico."""
    if (current_user.role or "").lower() not in {"admin", "analyst", "manager", "gestor"}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Acesso restrito à administração.")

    query = db.query(AccountEntitlement, User, Tenant).join(
        User, AccountEntitlement.user_id == User.id
    ).outerjoin(
        Tenant, AccountEntitlement.tenant_id == Tenant.id
    )

    if status_filter:
        query = query.filter(AccountEntitlement.billing_status == status_filter)
    if tier_filter:
        query = query.filter(AccountEntitlement.tier == tier_filter)

    total = query.count()
    rows = query.order_by(AccountEntitlement.updated_at.desc()).offset(offset).limit(limit).all()

    items = []
    for ent, user, tenant in rows:
        access = resolve_access(db, user, use_cache=True)
        items.append({
            "user_id": user.id,
            "name": user.name,
            "email": user.email,
            "tenant_name": tenant.name if tenant else None,
            "tier": ent.tier,
            "billing_status": ent.billing_status,
            "effective_status": access.status,
            "blocked": access.blocked,
            "paid_until": ent.paid_until.isoformat() if ent.paid_until else None,
            "overdue_since": ent.overdue_since.isoformat() if ent.overdue_since else None,
            "trial_ends_at": ent.trial_ends_at.isoformat() if ent.trial_ends_at else None,
            "trial_days_left": access.trial_days_left(),
            "manual_override": ent.manual_override,
            "override_reason": ent.override_reason,
            "asaas_customer_id": ent.asaas_customer_id,
            "last_synced_at": ent.last_synced_at.isoformat() if ent.last_synced_at else None,
        })

    return {
        "total": total,
        "items": items,
        "limit": limit,
        "offset": offset,
        "enforce_active": config.enforce(),
        "grace_days": config.grace_days(),
    }


@router.post("/admin/override")
def set_client_override(
    req: ManualOverrideRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """(Admin) Aplica ou revoga override manual para um cliente específico."""
    if (current_user.role or "").lower() not in {"admin", "analyst", "manager", "gestor"}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Acesso restrito à administração.")

    ent = db.query(AccountEntitlement).filter(AccountEntitlement.user_id == req.user_id).first()
    if not ent:
        raise HTTPException(status_code=404, detail="Entitlement não encontrado para este usuário.")

    mode = req.override.lower().strip()
    if mode not in {"allow", "block", "none"}:
        raise HTTPException(status_code=400, detail="Valor de override inválido. Use 'allow', 'block' ou 'none'.")

    ent.manual_override = None if mode == "none" else mode
    ent.override_reason = req.reason.strip() if req.reason else None
    ent.updated_at = _now()
    db.commit()

    invalidate(req.user_id)
    target_user = db.query(User).filter(User.id == req.user_id).first()
    access = resolve_access(db, target_user, use_cache=False) if target_user else None

    logger.info(
        "[ADMIN] Override manual definido por %s para usuário %s: override=%s (motivo: %s)",
        current_user.email, req.user_id, ent.manual_override, ent.override_reason
    )

    return {
        "status": "success",
        "user_id": req.user_id,
        "manual_override": ent.manual_override,
        "override_reason": ent.override_reason,
        "new_access": access.to_dict() if access else None
    }


@router.post("/admin/provision-checkout-links")
def provision_asaas_checkout_links(
    current_user: User = Depends(get_current_user),
):
    """
    (Admin) Provisiona automaticamente no Asaas os 6 Payment Links oficiais
    (Pro, Studio e Partner × Mensal e Anual) com Pix Recorrente/Cartão/Boleto
    e externalReference canônico (mz_<plano>_<ciclo>). Idempotente por externalReference.
    """
    if (current_user.role or "").lower() not in {"admin", "analyst", "manager", "gestor"}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Acesso restrito à administração.")

    if not config.asaas_api_key():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="ASAAS_API_KEY não está configurada no ambiente. Adicione sua chave Asaas antes de provisionar links.",
        )

    existing_by_ref: Dict[str, Dict[str, Any]] = {}
    try:
        existing_resp = asaas_client.list_payment_links(limit=100)
        for item in existing_resp.get("data") or []:
            ref = (item.get("externalReference") or "").strip().lower()
            if ref and not item.get("deleted"):
                existing_by_ref[ref] = item
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Erro ao listar Payment Links no Asaas: {exc}")

    created: List[Dict[str, Any]] = []
    updated: List[Dict[str, Any]] = []
    reused: List[Dict[str, Any]] = []
    env_lines: List[str] = []

    for plan in PLANS_CATALOG:
        pid = plan["id"]
        cycles = (
            (("annual", "YEARLY", plan["annual_total_brl"]),)
            if plan.get("annual_only")
            else (
                ("monthly", "MONTHLY", plan["monthly_brl"]),
                ("annual", "YEARLY", plan["annual_total_brl"]),
            )
        )
        for cycle, asaas_cycle, value in cycles:
            ext_ref = get_external_reference(pid, cycle)
            env_key = f"ASAAS_CHECKOUT_{pid.upper()}_{cycle.upper()}"
            cycle_label = "Anual" if cycle == "annual" else "Mensal"
            desired_name = f"Marco Zero · {plan['name']} ({cycle_label})"
            desired_desc = f"{plan['tagline']} Ciclo {cycle_label}. Referencia: {ext_ref}."
            if ext_ref in existing_by_ref:
                link_obj = existing_by_ref[ext_ref]
                url = link_obj.get("url") or ""
                existing_val = round(float(link_obj.get("value") or 0.0), 2)
                if existing_val != round(float(value), 2) or (link_obj.get("name") or "") != desired_name[:100]:
                    try:
                        link_obj = asaas_client.update_payment_link(
                            link_obj["id"],
                            name=desired_name,
                            description=desired_desc,
                            value=value,
                            subscription_cycle=asaas_cycle,
                            billing_type="UNDEFINED",
                            due_date_limit_days=config.grace_days(),
                        )
                        url = link_obj.get("url") or url
                        updated.append({
                            "plan_id": pid,
                            "cycle": cycle,
                            "external_reference": ext_ref,
                            "old_value": existing_val,
                            "new_value": value,
                            "url": url,
                        })
                    except Exception as exc:
                        raise HTTPException(status_code=502, detail=f"Erro ao atualizar link {ext_ref} no Asaas: {exc}")
                else:
                    reused.append({"plan_id": pid, "cycle": cycle, "external_reference": ext_ref, "url": url})
            else:
                try:
                    link_obj = asaas_client.create_payment_link(
                        name=desired_name,
                        description=desired_desc,
                        value=value,
                        subscription_cycle=asaas_cycle,
                        billing_type="UNDEFINED",
                        external_reference=ext_ref,
                        due_date_limit_days=config.grace_days(),
                    )
                except Exception as exc:
                    raise HTTPException(status_code=502, detail=f"Erro ao criar link {ext_ref} no Asaas: {exc}")
                url = link_obj.get("url") or ""
                created.append({"plan_id": pid, "cycle": cycle, "external_reference": ext_ref, "url": url})
            env_lines.append(f"{env_key}={url}")

    return {
        "status": "success",
        "created_count": len(created),
        "updated_count": len(updated),
        "reused_count": len(reused),
        "created": created,
        "updated": updated,
        "reused": reused,
        "env_snippet": "\n".join(env_lines),
    }
