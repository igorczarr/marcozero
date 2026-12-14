"""
MARCO ZERO - Rotas de Consultoria Estratégica, Deck de Slides & Dossiês em PDF.

Central de entrega do Pacote Anual de Consultoria:
- Reunião Estratégica agendada (Google Meet, data/hora e consultor responsável)
- Apresentação Interativa em Formato de Slides para acompanhar ao vivo
- Dossiês em PDF individuais dos 4 eixos: Persona, Branding, Linha Editorial e Copywriting
- Console do Estrategista (Staff/Admin) para operar carteira de clientes de Consultoria
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import secrets
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from api.dependencies import get_current_user, get_db
from api.utils import get_password_hash
from database.billing_models import AccountEntitlement
from database.models import Tenant, User
from modules.billing.access import invalidate as invalidate_access_cache, require_active_access, resolve_access
from modules.consultoria.cohort_store import CohortStore
from modules.consultoria.dossier_engine import ConsultingDossierEngine
from modules.consultoria.meeting_store import MeetingStore
from modules.scale.pmf_survey import PMFSurveyStore

router = APIRouter(
    prefix="/api/consultoria",
    tags=["Consultoria Estratégica & Dossiês"],
    dependencies=[Depends(require_active_access)],
)

meeting_store = MeetingStore()
cohort_store = CohortStore()


class UpdateMeetingRequest(BaseModel):
    tenant_id: Optional[int] = Field(None, description="ID do workspace (uso exclusivo de staff/estrategista)")
    scheduled_at: Optional[str] = Field(None, description="Data e hora formatada da reunião")
    meet_url: Optional[str] = Field(None, description="Link do Google Meet ou Zoom")
    strategist_name: Optional[str] = Field(None, description="Nome do estrategista/consultor responsável")
    status: Optional[str] = Field(None, description="agendada, em_preparacao, concluida, aguardando_agendamento")
    notes: Optional[str] = Field(None, description="Notas internas sobre a reunião")


class GrantConsultingRequest(BaseModel):
    tier: str = Field("consultoria_anual", description="consultoria_anual, studio ou partner")
    duration_days: int = Field(370, ge=30, le=730, description="Duração da vigência anual em dias")
    notes: Optional[str] = Field(None, description="Observação comercial (ex.: Contrato Piloto / Pix Direto)")


class EnrollPilotRequest(BaseModel):
    client_name: str = Field(..., min_length=2, max_length=140)
    business_name: str = Field(..., min_length=2, max_length=160)
    email: str = Field(..., min_length=5, max_length=180)
    niche: str = Field("Marketing & Gestão", min_length=2, max_length=140)
    social_handle: str = Field("", max_length=80)
    plan_tier: str = Field("consultoria_anual", description="consultoria_anual, partner ou pro")
    scheduled_at: Optional[str] = Field(None, description="Data e hora da reunião de entrega")
    meet_url: Optional[str] = Field(None, description="Link do Google Meet ou Zoom")
    strategist_name: Optional[str] = Field("Igor César · Estrategista Chefe")
    temporary_password: Optional[str] = Field(None, description="Senha inicial opcional (gera automática se vazia)")
    notes: Optional[str] = Field(None)


class UpdateCohortMilestonesRequest(BaseModel):
    d0_meeting_delivered: Optional[bool] = None
    d1_first_piece_published: Optional[bool] = None
    d4_style_memory_active: Optional[bool] = None
    d7_weekly_report_done: Optional[bool] = None
    d14_pmf_answered: Optional[bool] = None
    notes: Optional[str] = None


def _resolve_target_tenant(
    db: Session,
    current_user: User,
    access: Any,
    tenant_id: Optional[int] = None,
) -> Tenant:
    """
    Resolve o workspace alvo com isolamento multi-tenant estrito:
    - Clientes só acessam workspaces próprios.
    - Staff/Estrategistas podem selecionar qualquer tenant_id da carteira.
    """
    if tenant_id is not None:
        tenant = db.query(Tenant).filter(Tenant.id == tenant_id).first()
        if not tenant:
            raise HTTPException(status_code=404, detail="Workspace não encontrado.")
        if not access.is_staff and tenant.owner_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Sem permissão para acessar o workspace de outro cliente.",
            )
        return tenant

    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    if not tenant and access.is_staff:
        tenant = db.query(Tenant).order_by(Tenant.id.asc()).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Workspace não encontrado.")
    return tenant


def _is_tenant_consulting(db: Session, tenant: Tenant, viewer_access: Any) -> bool:
    """Determina se o workspace alvo possui pacote de Consultoria ativo (ou se é visualizado por Staff)."""
    if tenant.owner_id == viewer_access.user_id:
        return bool(viewer_access.is_consulting)

    owner = db.query(User).filter(User.id == tenant.owner_id).first()
    if not owner:
        return bool(viewer_access.is_staff)
    owner_access = resolve_access(db, owner)
    return bool(owner_access.is_consulting)


@router.get("/overview")
def get_consultoria_overview(
    tenant_id: Optional[int] = Query(None, description="ID do workspace (para estrategistas)"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Retorna o status completo da Consultoria do cliente:
    - Se é cliente de Consultoria Anual ou Assinatura comum de software
    - Dados da Reunião de Alinhamento com Estrategista
    - Resumo dos 4 Dossiês (Persona, Branding, Linha Editorial, Copywriting)
    """
    access = resolve_access(db, current_user)
    tenant = _resolve_target_tenant(db, current_user, access, tenant_id=tenant_id)
    is_consulting = _is_tenant_consulting(db, tenant, access) or access.is_staff

    owner = db.query(User).filter(User.id == tenant.owner_id).first()
    founder_name = (owner.name if owner and owner.name else current_user.name) or ""

    meeting = meeting_store.get_meeting(
        tenant_id=tenant.id,
        tenant_name=tenant.name,
        founder_name=founder_name,
    )

    engine = ConsultingDossierEngine(db)
    all_data = engine.build_all_dossiers(tenant)

    eixos_summary = [
        {
            "id": e["id"],
            "number": e["number"],
            "title": e["title"],
            "subtitle": e["subtitle"],
            "summary": e["summary"],
            "available": True,
        }
        for e in all_data["eixos"]
    ]

    return {
        "is_consulting_client": is_consulting,
        "is_staff": access.is_staff,
        "product_type": "consulting" if is_consulting else "subscription",
        "tier": access.tier,
        "tenant": {
            "id": tenant.id,
            "name": tenant.name,
            "niche": tenant.niche,
            "social_handle": tenant.social_handle,
            "owner_name": founder_name,
            "owner_email": owner.email if owner else current_user.email,
        },
        "meeting": meeting,
        "eixos": eixos_summary,
        "total_slides": len(all_data["slides"]),
        "features": {
            "can_access_slides": is_consulting or access.is_staff,
            "can_download_pdfs": is_consulting or access.is_staff,
            "can_reschedule": is_consulting or access.is_staff,
            "can_manage_clients": access.is_staff,
        },
    }


@router.get("/presentation")
def get_presentation_slides(
    tenant_id: Optional[int] = Query(None, description="ID do workspace (para estrategistas)"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Retorna a lista completa de Slides para a Apresentação Interativa da Consultoria.
    Usada pelo cliente e pelo consultor para acompanhar na reunião ao vivo.
    """
    access = resolve_access(db, current_user)
    tenant = _resolve_target_tenant(db, current_user, access, tenant_id=tenant_id)
    is_consulting = _is_tenant_consulting(db, tenant, access) or access.is_staff

    if not is_consulting:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="A Apresentação Interativa em Slides é exclusiva do Pacote Anual de Consultoria Marco Zero.",
        )

    engine = ConsultingDossierEngine(db)
    all_data = engine.build_all_dossiers(tenant)
    meeting = meeting_store.get_meeting(tenant_id=tenant.id, tenant_name=tenant.name)

    return {
        "is_consulting_client": True,
        "tenant_id": tenant.id,
        "brand_name": all_data["brand_name"],
        "niche": all_data["niche"],
        "meeting": meeting,
        "slides": all_data["slides"],
        "total_slides": len(all_data["slides"]),
    }


@router.get("/eixo/{eixo_id}")
def get_eixo_dossier(
    eixo_id: str,
    tenant_id: Optional[int] = Query(None, description="ID do workspace (para estrategistas)"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Retorna o conteúdo aprofundado de um dos 4 eixos de estudo:
    - persona: Estudo de Persona VoC
    - branding: Branding & Posicionamento Estratégico
    - linha_editorial: Linha Editorial & Mix 60/40
    - copywriting: Copywriting Completo (Big Idea, Ganchos, Carta de Vendas)

    Pronto para exibição detalhada e impressão/exportação limpa em PDF.
    """
    access = resolve_access(db, current_user)
    tenant = _resolve_target_tenant(db, current_user, access, tenant_id=tenant_id)
    is_consulting = _is_tenant_consulting(db, tenant, access) or access.is_staff

    if not is_consulting:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Os 4 Dossiês Estratégicos em PDF são exclusivos do Pacote Anual de Consultoria Marco Zero.",
        )

    engine = ConsultingDossierEngine(db)
    all_data = engine.build_all_dossiers(tenant)

    matched = next((e for e in all_data["eixos"] if e["id"] == eixo_id.lower().strip()), None)
    if not matched:
        valid_ids = [e["id"] for e in all_data["eixos"]]
        raise HTTPException(
            status_code=404,
            detail=f"Eixo '{eixo_id}' não encontrado. Eixos válidos: {', '.join(valid_ids)}",
        )

    return {
        "is_consulting_client": True,
        "tenant_id": tenant.id,
        "brand_name": all_data["brand_name"],
        "niche": all_data["niche"],
        "social_handle": all_data["social_handle"],
        "eixo": matched,
        "generated_at": all_data["generated_at"],
    }


@router.post("/meeting")
def update_consultoria_meeting(
    payload: UpdateMeetingRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Atualiza dados da Reunião de Consultoria (data, hora, link do Meet, status).
    Acesso liberado para o próprio cliente de Consultoria (reagendamento) e estrategistas/staff.
    """
    access = resolve_access(db, current_user)
    tenant = _resolve_target_tenant(db, current_user, access, tenant_id=payload.tenant_id)
    is_consulting = _is_tenant_consulting(db, tenant, access) or access.is_staff

    if not is_consulting:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="O agendamento de Reunião com Estrategista é exclusivo do Pacote Anual de Consultoria.",
        )

    updated = meeting_store.update_meeting(
        tenant_id=tenant.id,
        scheduled_at=payload.scheduled_at,
        meet_url=payload.meet_url,
        strategist_name=payload.strategist_name,
        status=payload.status,
        notes=payload.notes,
    )

    return {
        "status": "success",
        "message": "Dados da Reunião de Consultoria atualizados com sucesso.",
        "tenant_id": tenant.id,
        "meeting": updated,
    }


@router.post("/sync")
def sync_consultoria_dossiers(
    tenant_id: Optional[int] = Query(None, description="ID do workspace (para estrategistas)"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Recalcula e sincroniza os 4 Dossiês com base em novos briefings ou evidências do tenant."""
    access = resolve_access(db, current_user)
    tenant = _resolve_target_tenant(db, current_user, access, tenant_id=tenant_id)
    is_consulting = _is_tenant_consulting(db, tenant, access) or access.is_staff
    if not is_consulting:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="A sincronização dos Estudos de Consultoria é exclusiva do Pacote de Consultoria Marco Zero.",
        )

    engine = ConsultingDossierEngine(db)
    data = engine.build_all_dossiers(tenant)

    return {
        "status": "success",
        "message": "Dossiês de Consultoria sincronizados com sucesso.",
        "tenant_id": tenant.id,
        "eixos_count": len(data["eixos"]),
        "slides_count": len(data["slides"]),
    }


# ---------------------------------------------------------------------------
# CONSOLE DO ESTRATEGISTA (ADMIN / STAFF) — OPERAÇÃO DA CARTEIRA DE CONSULTORIA
# ---------------------------------------------------------------------------
@router.get("/admin/clients")
def list_consulting_clients_admin(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Lista todos os workspaces da carteira para o Estrategista/Admin:
    - Permite selecionar qualquer cliente para apresentar os Slides ao vivo na reunião
    - Exibe status da reunião (agendada/pendente), tier e liberação de consultoria
    """
    access = resolve_access(db, current_user)
    if not access.is_staff:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acesso restrito a administradores e estrategistas do Marco Zero.",
        )

    tenants = db.query(Tenant).order_by(Tenant.id.desc()).all()
    clients: List[Dict[str, Any]] = []

    for tenant in tenants:
        owner = db.query(User).filter(User.id == tenant.owner_id).first()
        owner_access = resolve_access(db, owner) if owner else None
        meeting = meeting_store.get_meeting(
            tenant_id=tenant.id,
            tenant_name=tenant.name,
            founder_name=(owner.name if owner and owner.name else ""),
        )
        clients.append({
            "tenant_id": tenant.id,
            "name": tenant.name,
            "niche": tenant.niche or "Não informado",
            "social_handle": tenant.social_handle or "",
            "owner_name": (owner.name if owner and owner.name else "Sem responsável"),
            "owner_email": owner.email if owner else "",
            "tier": owner_access.tier if owner_access else "trial",
            "billing_status": owner_access.status if owner_access else "trial",
            "is_consulting": bool(owner_access.is_consulting) if owner_access else False,
            "meeting_status": meeting.get("status", "aguardando_agendamento"),
            "scheduled_at": meeting.get("scheduled_at", ""),
            "meet_url": meeting.get("meet_url", ""),
            "strategist_name": meeting.get("strategist_name", ""),
        })

    consulting_count = sum(1 for c in clients if c["is_consulting"])
    scheduled_count = sum(1 for c in clients if c["meeting_status"] == "agendada")

    return {
        "total_clients": len(clients),
        "consulting_clients": consulting_count,
        "scheduled_meetings": scheduled_count,
        "clients": clients,
    }


@router.post("/admin/clients/{tenant_id}/grant-consulting")
def grant_consulting_package_admin(
    tenant_id: int,
    payload: GrantConsultingRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Ativa manualmente o Pacote Anual de Consultoria para um cliente (ex.: Pix direto,
    contrato corporativo ou coorte piloto), liberando os 4 Dossiês, Slides e Swipe File integral.
    """
    access = resolve_access(db, current_user)
    if not access.is_staff:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acesso restrito a administradores e estrategistas do Marco Zero.",
        )

    tenant = db.query(Tenant).filter(Tenant.id == tenant_id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Workspace não encontrado.")

    owner = db.query(User).filter(User.id == tenant.owner_id).first()
    if not owner:
        raise HTTPException(status_code=404, detail="Usuário proprietário não encontrado.")

    target_tier = payload.tier.strip().lower()
    if target_tier not in {"consultoria_anual", "studio", "partner"}:
        raise HTTPException(
            status_code=400,
            detail="Tier inválido. Use 'consultoria_anual', 'studio' ou 'partner'.",
        )

    now = datetime.now(timezone.utc)
    paid_until = now + timedelta(days=payload.duration_days)

    ent = db.query(AccountEntitlement).filter(AccountEntitlement.user_id == owner.id).first()
    if not ent:
        ent = AccountEntitlement(
            user_id=owner.id,
            tenant_id=tenant.id,
            tier=target_tier,
            billing_status="active",
            paid_until=paid_until,
        )
        db.add(ent)
    else:
        ent.tenant_id = tenant.id
        ent.tier = target_tier
        ent.billing_status = "active"
        ent.paid_until = paid_until
        ent.overdue_since = None
        ent.grace_ends_at = None

    db.commit()
    invalidate_access_cache(owner.id)

    if payload.notes:
        meeting_store.update_meeting(tenant_id=tenant.id, notes=payload.notes)

    return {
        "status": "success",
        "message": f"Pacote '{target_tier}' ativado para {tenant.name} até {paid_until.strftime('%d/%m/%Y')}.",
        "tenant_id": tenant.id,
        "owner_email": owner.email,
        "tier": target_tier,
        "paid_until": paid_until.isoformat(),
    }


# ---------------------------------------------------------------------------
# FRENTE 3 — OPERAÇÃO DA COORTE PILOTO (10 PRIMEIROS CLIENTES + GATE PMF)
# ---------------------------------------------------------------------------
@router.get("/admin/cohort")
def get_pilot_cohort_status(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Retorna o painel completo da Coorte Piloto (Frente 3) com marcos D+0..D+14 e Termômetro PMF."""
    access = resolve_access(db, current_user)
    if not access.is_staff:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acesso restrito a administradores e estrategistas do Marco Zero.",
        )

    pmf_summary = PMFSurveyStore().summary()
    summary = cohort_store.compute_summary(pmf_summary=pmf_summary)

    # Enriquece cada piloto com dados vivos da reunião
    enriched_members = []
    for member in summary["members"]:
        tid = member["tenant_id"]
        meeting = meeting_store.get_meeting(
            tenant_id=tid,
            tenant_name=member.get("business_name", ""),
            founder_name=member.get("client_name", ""),
        )
        enriched_members.append({
            **member,
            "meeting_status": meeting.get("status", "aguardando_agendamento"),
            "scheduled_at": meeting.get("scheduled_at", ""),
            "meet_url": meeting.get("meet_url", ""),
        })

    summary["members"] = enriched_members
    return summary


@router.post("/admin/cohort/enroll")
def enroll_pilot_client_admin(
    payload: EnrollPilotRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Cadastra e ativa em 1 clique um cliente real da Coorte Piloto (Frente 3):
    - Cria/reutiliza conta + workspace isolado
    - Ativa Pacote Anual de Consultoria (ou Partner / Pro)
    - Agenda reunião de entrega + compila os 4 Dossiês e 10 Slides
    - Devolve kit de boas-vindas pronto para enviar no WhatsApp
    """
    access = resolve_access(db, current_user)
    if not access.is_staff:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acesso restrito a administradores e estrategistas do Marco Zero.",
        )

    email = payload.email.strip().lower()
    target_tier = payload.plan_tier.strip().lower()
    if target_tier not in {"consultoria_anual", "studio", "partner", "pro"}:
        raise HTTPException(status_code=400, detail="Plano inválido. Use consultoria_anual, partner ou pro.")

    temp_password = (payload.temporary_password or "").strip() or f"Mz{secrets.token_hex(3).capitalize()}!26"
    created_new_user = False

    user = db.query(User).filter(User.email == email).first()
    if not user:
        user = User(
            email=email,
            name=payload.client_name.strip(),
            hashed_password=get_password_hash(temp_password),
            role="client",
        )
        db.add(user)
        db.flush()
        created_new_user = True
    else:
        if payload.client_name.strip():
            user.name = payload.client_name.strip()

    tenant = db.query(Tenant).filter(Tenant.owner_id == user.id).first()
    if not tenant:
        tenant = Tenant(
            owner_id=user.id,
            name=payload.business_name.strip(),
            niche=payload.niche.strip(),
            social_handle=payload.social_handle.strip(),
        )
        db.add(tenant)
        db.flush()
    else:
        tenant.name = payload.business_name.strip()
        tenant.niche = payload.niche.strip()
        if payload.social_handle.strip():
            tenant.social_handle = payload.social_handle.strip()

    now = datetime.now(timezone.utc)
    paid_until = now + timedelta(days=370)
    ent = db.query(AccountEntitlement).filter(AccountEntitlement.user_id == user.id).first()
    if not ent:
        ent = AccountEntitlement(
            user_id=user.id,
            tenant_id=tenant.id,
            tier=target_tier,
            billing_status="active",
            paid_until=paid_until,
        )
        db.add(ent)
    else:
        ent.tenant_id = tenant.id
        ent.tier = target_tier
        ent.billing_status = "active"
        ent.paid_until = paid_until
        ent.overdue_since = None
        ent.grace_ends_at = None

    db.commit()
    invalidate_access_cache(user.id)

    # Atualiza/agenda reunião de entrega
    meeting = meeting_store.get_meeting(
        tenant_id=tenant.id,
        tenant_name=tenant.name,
        founder_name=user.name or "",
    )
    if payload.scheduled_at or payload.meet_url or payload.strategist_name or payload.notes:
        meeting = meeting_store.update_meeting(
            tenant_id=tenant.id,
            scheduled_at=payload.scheduled_at,
            meet_url=payload.meet_url,
            strategist_name=payload.strategist_name,
            status="agendada" if payload.scheduled_at else meeting.get("status", "em_preparacao"),
            notes=payload.notes,
        )

    # Compila os 4 Dossiês + 10 Slides
    engine = ConsultingDossierEngine(db)
    dossiers = engine.build_all_dossiers(tenant)

    # Registra na Coorte Piloto (Frente 3)
    member = cohort_store.enroll_member(
        tenant_id=tenant.id,
        user_id=user.id,
        client_name=payload.client_name.strip(),
        business_name=tenant.name,
        email=email,
        niche=tenant.niche or "Marketing & Gestão",
        plan_tier=target_tier,
        social_handle=tenant.social_handle or "",
        notes=payload.notes or "",
    )

    plan_label = (
        "Consultoria Estratégica Marco Zero (Pacote Anual · R$ 597/ano)"
        if target_tier in {"consultoria_anual", "studio"}
        else ("Consultoria & Partner (Pacote Anual · R$ 1.497/ano)" if target_tier == "partner" else "Assinatura do Software Pro (R$ 247/ano)")
    )
    whatsapp_invite = (
        f"Olá, {payload.client_name.strip()}! Seu ambiente no *Marco Zero* ({plan_label}) já está liberado.\n\n"
        f"🔐 *Acesso:* /login\n"
        f"📧 *E-mail:* {email}\n"
        + (f"🔑 *Senha inicial:* {temp_password}\n" if created_new_user else "🔑 *Senha:* (sua senha já cadastrada)\n")
        + f"📊 *Aba da Consultoria (Slides + 4 PDFs):* /dashboard/consultoria\n"
        + (f"📅 *Reunião agendada:* {meeting.get('scheduled_date_formatted')}\n" if meeting.get("scheduled_at") else "")
        + (f"🎥 *Sala Google Meet:* {meeting.get('meet_url')}\n" if meeting.get("meet_url") else "")
        + "\nNos vemos na reunião para percorrer seus 4 Dossiês (Persona, Branding, Linha Editorial e Copywriting)!"
    )

    return {
        "status": "success",
        "tenant_id": tenant.id,
        "user_id": user.id,
        "created_new_user": created_new_user,
        "temporary_password": temp_password if created_new_user else None,
        "member": member,
        "meeting": meeting,
        "eixos_count": len(dossiers["eixos"]),
        "slides_count": len(dossiers["slides"]),
        "whatsapp_invite_text": whatsapp_invite,
    }


@router.patch("/admin/cohort/{tenant_id}/milestones")
def update_pilot_milestones_admin(
    tenant_id: int,
    payload: UpdateCohortMilestonesRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Atualiza os marcos D+0, D+1, D+4, D+7 e D+14 de um piloto da Frente 3."""
    access = resolve_access(db, current_user)
    if not access.is_staff:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acesso restrito a administradores e estrategistas do Marco Zero.",
        )

    patch = {
        "d0_meeting_delivered": payload.d0_meeting_delivered,
        "d1_first_piece_published": payload.d1_first_piece_published,
        "d4_style_memory_active": payload.d4_style_memory_active,
        "d7_weekly_report_done": payload.d7_weekly_report_done,
        "d14_pmf_answered": payload.d14_pmf_answered,
    }
    updated = cohort_store.update_milestones(tenant_id=tenant_id, milestones_patch=patch, notes=payload.notes)
    if not updated:
        raise HTTPException(status_code=404, detail="Piloto não encontrado na Coorte.")

    return {
        "status": "success",
        "member": updated,
        "summary": cohort_store.compute_summary(pmf_summary=PMFSurveyStore().summary()),
    }
