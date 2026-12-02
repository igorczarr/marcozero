import os
import hmac
import hashlib
import secrets
import re
from uuid import UUID
from datetime import datetime, timezone, timedelta
from typing import Optional, List, Dict, Any

from fastapi import APIRouter, Depends, HTTPException, Header, Request, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc, func
from pydantic import BaseModel, EmailStr, Field

from database.connection import get_db
from database.models import User
from database.checkup_models import (
    CheckupQuestionnaire,
    CheckupDimension,
    CheckupQuestion,
    CheckupOption,
    CheckupBand,
    CheckupFinding,
    Contact,
    ConsentLog,
    CheckupSession,
    CheckupAnswer,
    CheckupResult,
    CheckupEvent,
)
from api.dependencies import get_current_user
from modules.checkup.scoring import calculate_checkup_score

router = APIRouter(prefix="/api/checkup", tags=["Check-up de Presença Digital"])

CHECKUP_HASH_SECRET = os.getenv("CHECKUP_HASH_SECRET", os.getenv("SECRET_KEY", "orion_checkup_secret_salt_2026"))

ALLOWED_EVENTS = {
    "checkup_viewed",
    "checkup_started",
    "checkup_question_answered",
    "checkup_completed",
    "checkup_result_viewed",
    "checkup_contact_submitted",
    "checkup_cta_clicked",
    "checkup_report_emailed",
    "checkup_error",
}

PII_KEYS = {"email", "whatsapp", "phone", "telefone", "name", "nome", "instagram", "ip"}


def get_client_ip(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "127.0.0.1"


def hash_ip(ip: str) -> str:
    return hmac.new(CHECKUP_HASH_SECRET.encode(), ip.encode(), hashlib.sha256).hexdigest()


def sanitize_params(params: Dict[str, Any]) -> Dict[str, Any]:
    """Remove qualquer chave que possa conter dados pessoais."""
    cleaned = {}
    for k, v in params.items():
        k_lower = k.lower()
        if any(pii in k_lower for pii in PII_KEYS):
            continue
        cleaned[k] = v
    return cleaned


def normalize_whatsapp(phone: Optional[str]) -> Optional[str]:
    if not phone:
        return None
    digits = re.sub(r"\D", "", phone)
    if not digits:
        return None
    if not digits.startswith("55") and len(digits) in (10, 11):
        digits = "55" + digits
    return f"+{digits}"


# =====================================================================
# SCHEMAS PYDANTIC
# =====================================================================

class CreateSessionRequest(BaseModel):
    utm_source: Optional[str] = None
    utm_medium: Optional[str] = None
    utm_campaign: Optional[str] = None
    utm_content: Optional[str] = None
    utm_term: Optional[str] = None
    referrer: Optional[str] = None
    landing_path: Optional[str] = None
    device_class: Optional[str] = None


class AnswerRequest(BaseModel):
    option_code: str
    time_spent_ms: Optional[int] = None


class ConsentItem(BaseModel):
    purpose: str
    granted: bool
    shown_text: str
    text_version: str = "1.0"
    policy_version: str = "1.0"


class ContactSubmissionRequest(BaseModel):
    email: EmailStr
    whatsapp: Optional[str] = None
    instagram_handle: Optional[str] = None
    name: Optional[str] = None
    consents: List[ConsentItem] = []
    honeypot: Optional[str] = None  # Campo-isca contra bots


class EventRequest(BaseModel):
    event_name: str
    params: Dict[str, Any] = {}


# =====================================================================
# 6. API ENDPOINTS
# =====================================================================

@router.get("/questionnaire")
def get_active_questionnaire(db: Session = Depends(get_db)):
    """
    Retorna o questionário ativo para o cliente.
    NÃO expõe valores de pontos, pesos ou marcadores internos (is_unknown).
    """
    q = db.query(CheckupQuestionnaire).filter(CheckupQuestionnaire.status == "active").first()
    if not q:
        raise HTTPException(status_code=503, detail="Nenhum questionário ativo no momento.")

    dimensions = [
        {"code": d.code, "name": d.name, "position": d.position}
        for d in sorted(q.dimensions, key=lambda x: x.position)
    ]

    questions = []
    for quest in sorted(q.questions, key=lambda x: x.position):
        options = [
            {"code": opt.code, "label": opt.label, "position": opt.position, "tag": opt.tag}
            for opt in sorted(quest.options, key=lambda x: x.position)
        ]
        questions.append({
            "code": quest.code,
            "kind": quest.kind,
            "prompt": quest.prompt,
            "help_text": quest.help_text,
            "position": quest.position,
            "required": quest.required,
            "dimension_code": quest.dimension.code if quest.dimension else None,
            "options": options,
        })

    return {
        "version": q.version,
        "title": q.title,
        "engine_version": q.engine_version,
        "dimensions": dimensions,
        "questions": questions,
    }


@router.post("/sessions")
def create_session(
    payload: CreateSessionRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    """
    Cria uma nova sessão anônima do check-up com rate limit (<= 10 sessões/hora por IP).
    """
    ip = get_client_ip(request)
    client_ip_hash = hash_ip(ip)

    # Rate limiting: max 10 sessões por hora
    one_hour_ago = datetime.now(timezone.utc) - timedelta(hours=1)
    recent_sessions_count = db.query(CheckupSession).filter(
        CheckupSession.ip_hash == client_ip_hash,
        CheckupSession.started_at >= one_hour_ago,
    ).count()

    if recent_sessions_count >= 10:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Limite de sessões por hora atingido. Tente novamente mais tarde.",
        )

    q = db.query(CheckupQuestionnaire).filter(CheckupQuestionnaire.status == "active").first()
    if not q:
        raise HTTPException(status_code=503, detail="Nenhum questionário ativo.")

    public_token = secrets.token_urlsafe(24)  # >= 22 chars

    # Obter classe de dispositivo simples
    ua = request.headers.get("user-agent", "")
    device = payload.device_class
    if not device:
        ua_lower = ua.lower()
        if "mobile" in ua_lower or "android" in ua_lower or "iphone" in ua_lower:
            device = "mobile"
        elif "tablet" in ua_lower or "ipad" in ua_lower:
            device = "tablet"
        else:
            device = "desktop"

    session = CheckupSession(
        public_token=public_token,
        questionnaire_id=q.id,
        status="started",
        utm_source=payload.utm_source,
        utm_medium=payload.utm_medium,
        utm_campaign=payload.utm_campaign,
        utm_content=payload.utm_content,
        utm_term=payload.utm_term,
        referrer=payload.referrer,
        landing_path=payload.landing_path,
        ip_hash=client_ip_hash,
        ua_family=ua[:150] if ua else None,
        device_class=device,
    )
    db.add(session)
    db.commit()
    db.refresh(session)

    return {
        "session_id": str(session.id),
        "public_token": session.public_token,
        "questionnaire_version": q.version,
    }


@router.put("/sessions/{session_id}/answers/{question_code}")
def save_answer(
    session_id: UUID,
    question_code: str,
    payload: AnswerRequest,
    x_checkup_token: str = Header(..., alias="X-Checkup-Token"),
    db: Session = Depends(get_db),
):
    """
    Upsert da resposta do usuário para uma pergunta.
    Valida token de sessão e códigos da pergunta e opção.
    """
    session = db.query(CheckupSession).filter(CheckupSession.id == session_id).first()
    if not session or session.public_token != x_checkup_token:
        raise HTTPException(status_code=401, detail="Sessão não autorizada ou token inválido.")

    if session.status == "completed":
        raise HTTPException(status_code=400, detail="Esta sessão já foi concluída.")

    question = db.query(CheckupQuestion).filter(
        CheckupQuestion.questionnaire_id == session.questionnaire_id,
        CheckupQuestion.code == question_code,
    ).first()
    if not question:
        raise HTTPException(status_code=404, detail=f"Pergunta '{question_code}' não encontrada.")

    option = db.query(CheckupOption).filter(
        CheckupOption.question_id == question.id,
        CheckupOption.code == payload.option_code,
    ).first()
    if not option:
        raise HTTPException(status_code=404, detail=f"Opção '{payload.option_code}' inválida para a pergunta.")

    # Upsert da resposta
    answer = db.query(CheckupAnswer).filter(
        CheckupAnswer.session_id == session.id,
        CheckupAnswer.question_id == question.id,
    ).first()

    now = datetime.now(timezone.utc)
    if answer:
        answer.option_id = option.id
        answer.answered_at = now
        answer.time_spent_ms = payload.time_spent_ms
    else:
        answer = CheckupAnswer(
            session_id=session.id,
            question_id=question.id,
            option_id=option.id,
            answered_at=now,
            time_spent_ms=payload.time_spent_ms,
        )
        db.add(answer)

    session.last_activity_at = now
    db.commit()

    return {"success": True, "question_code": question_code, "option_code": option.code}


@router.post("/sessions/{session_id}/complete")
def complete_checkup(
    session_id: UUID,
    x_checkup_token: str = Header(..., alias="X-Checkup-Token"),
    db: Session = Depends(get_db),
):
    """
    Conclui o check-up, valida perguntas obrigatórias e calcula a pontuação NO SERVIDOR.
    """
    session = db.query(CheckupSession).filter(CheckupSession.id == session_id).first()
    if not session or session.public_token != x_checkup_token:
        raise HTTPException(status_code=401, detail="Sessão não autorizada.")

    q = session.questionnaire

    # 1. Validar se todas as perguntas obrigatórias foram respondidas
    required_questions = db.query(CheckupQuestion).filter(
        CheckupQuestion.questionnaire_id == q.id,
        CheckupQuestion.required == True,
    ).all()
    required_ids = {rq.id for rq in required_questions}

    answers = db.query(CheckupAnswer).filter(CheckupAnswer.session_id == session.id).all()
    answered_ids = {a.question_id for a in answers}

    missing_ids = required_ids - answered_ids
    if missing_ids:
        missing_codes = [rq.code for rq in required_questions if rq.id in missing_ids]
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Perguntas obrigatórias não respondidas: {', '.join(missing_codes)}",
        )

    # 2. Carregar dimensões do questionário
    dimensions = [
        {"code": d.code, "name": d.name, "weight": d.weight, "position": d.position}
        for d in sorted(q.dimensions, key=lambda x: x.position)
    ]

    # 3. Separar respostas pontuadas e perfil
    scored_answers = []
    profile_data = {}

    for a in answers:
        quest = a.question
        opt = a.option
        if quest.kind == "scored" and quest.dimension:
            scored_answers.append({
                "dimension_code": quest.dimension.code,
                "value": opt.value if opt.value is not None else 0,
                "is_unknown": opt.is_unknown,
            })
        elif quest.kind == "profile":
            if quest.code == "P1":
                profile_data["segment"] = opt.tag
            elif quest.code == "P2":
                profile_data["primary_goal"] = opt.tag
            else:
                profile_data[quest.code] = opt.tag

    # 4. Motor de Pontuação Auditável (§4.4)
    res = calculate_checkup_score(dimensions, scored_answers)

    score_total = res["score_total"]
    score_display = res["score_display"]
    strength_code = res["strength"]
    top_gaps = res["top_gaps"]
    unknown_count = res["unknown_count"]

    # 5. Localizar Faixa (Band) sobre o inteiro exibido
    matching_band = db.query(CheckupBand).filter(
        CheckupBand.questionnaire_id == q.id,
        CheckupBand.min_score <= score_display,
        CheckupBand.max_score >= score_display,
    ).first()

    if not matching_band:
        matching_band = db.query(CheckupBand).filter(CheckupBand.questionnaire_id == q.id).first()

    # 6. Localizar Findings para Ponto Forte e Lacunas
    findings_by_dim_lvl = {
        (f.dimension.code, f.level): f
        for f in db.query(CheckupFinding).filter(CheckupFinding.questionnaire_id == q.id).all()
    }

    dim_map = {d.code: d for d in q.dimensions}

    # Ponto Forte
    strength_obj = None
    if strength_code and strength_code in dim_map:
        strength_dim = dim_map[strength_code]
        lvl = res["dimension_scores"][strength_code]["level"]
        f = findings_by_dim_lvl.get((strength_code, lvl))
        if f:
            strength_obj = {
                "dimension": strength_code,
                "name": strength_dim.name,
                "body": f.body,
                "first_step": f.first_step,
            }

    # Lacunas (Top 3)
    gaps_obj_list = []
    for g in top_gaps:
        g_code = g["dimension"]
        if g_code in dim_map:
            g_dim = dim_map[g_code]
            lvl = res["dimension_scores"][g_code]["level"]
            f = findings_by_dim_lvl.get((g_code, lvl))
            if f:
                gaps_obj_list.append({
                    "dimension": g_code,
                    "name": g_dim.name,
                    "level": lvl,
                    "body": f.body,
                    "first_step": f.first_step,
                })

    # Dimensões detalhadas
    dimensions_summary = [
        {
            "code": d.code,
            "name": d.name,
            "score": res["dimension_scores"][d.code]["score"],
            "level": res["dimension_scores"][d.code]["level"],
        }
        for d in sorted(q.dimensions, key=lambda x: x.position)
    ]

    # 7. Salvar ou atualizar CheckupResult
    now = datetime.now(timezone.utc)
    checkup_result = db.query(CheckupResult).filter(CheckupResult.session_id == session.id).first()
    if not checkup_result:
        checkup_result = CheckupResult(
            session_id=session.id,
            questionnaire_id=q.id,
            engine_version="1",
            score_total=score_total,
            band_id=matching_band.id,
            dimension_scores=res["dimension_scores"],
            strengths=[strength_code] if strength_code else [],
            top_gaps=top_gaps,
            unknown_count=unknown_count,
            profile=profile_data,
            computed_at=now,
        )
        db.add(checkup_result)
    else:
        checkup_result.score_total = score_total
        checkup_result.band_id = matching_band.id
        checkup_result.dimension_scores = res["dimension_scores"]
        checkup_result.strengths = [strength_code] if strength_code else []
        checkup_result.top_gaps = top_gaps
        checkup_result.unknown_count = unknown_count
        checkup_result.profile = profile_data
        checkup_result.computed_at = now

    session.status = "completed"
    session.completed_at = now
    db.commit()

    # 8. Comparação (Percentil Real, só se >= 300 resultados conforme §4.5)
    total_completed = db.query(CheckupResult).filter(CheckupResult.questionnaire_id == q.id).count()
    comparison_text = None
    if total_completed >= 300:
        below_count = db.query(CheckupResult).filter(
            CheckupResult.questionnaire_id == q.id,
            CheckupResult.score_total < score_total,
        ).count()
        percentile = round((100.0 * below_count) / total_completed)
        comparison_text = f"Você está acima de {percentile}% das pessoas que fizeram este check-up (n = {total_completed})"

    unknown_notice = None
    if unknown_count >= 3:
        unknown_notice = f"Você marcou 'não sei' em {unknown_count} perguntas. A nota reflete falta de informação, não necessariamente falta de estrutura — esse é o primeiro passo."

    return {
        "score": score_display,
        "score_raw": float(score_total),
        "band": {
            "code": matching_band.code,
            "label": matching_band.label,
            "summary": matching_band.summary,
        },
        "strength": strength_obj,
        "gaps": gaps_obj_list,
        "dimensions": dimensions_summary,
        "unknown_count": unknown_count,
        "unknown_notice": unknown_notice,
        "comparison": comparison_text,
        "profile": profile_data,
        "cta": {
            "label": "Conhecer o Orion",
            "text": matching_band.cta_text,
            "href": "/orion",
        },
        "methodology_url": "/checkup/como-calculamos",
        "result_url_token": session.public_token,
    }


@router.get("/results/{public_token}")
def get_public_result(
    public_token: str,
    db: Session = Depends(get_db),
):
    """
    Retorna o resultado de um check-up pelo token público para compartilhamento.
    NÃO retorna e-mail, telefone nem qualquer dado pessoal.
    """
    session = db.query(CheckupSession).filter(CheckupSession.public_token == public_token).first()
    if not session or session.status != "completed":
        raise HTTPException(status_code=404, detail="Resultado não encontrado.")

    result = db.query(CheckupResult).filter(CheckupResult.session_id == session.id).first()
    if not result:
        raise HTTPException(status_code=404, detail="Cálculo do resultado não encontrado.")

    q = session.questionnaire
    band = result.band

    findings_by_dim_lvl = {
        (f.dimension.code, f.level): f
        for f in db.query(CheckupFinding).filter(CheckupFinding.questionnaire_id == q.id).all()
    }
    dim_map = {d.code: d for d in q.dimensions}

    strength_code = result.strengths[0] if result.strengths else None
    strength_obj = None
    if strength_code and strength_code in dim_map:
        lvl = result.dimension_scores[strength_code]["level"]
        f = findings_by_dim_lvl.get((strength_code, lvl))
        if f:
            strength_obj = {
                "dimension": strength_code,
                "name": dim_map[strength_code].name,
                "body": f.body,
                "first_step": f.first_step,
            }

    gaps_obj_list = []
    for g in result.top_gaps:
        g_code = g["dimension"]
        if g_code in dim_map:
            lvl = result.dimension_scores[g_code]["level"]
            f = findings_by_dim_lvl.get((g_code, lvl))
            if f:
                gaps_obj_list.append({
                    "dimension": g_code,
                    "name": dim_map[g_code].name,
                    "level": lvl,
                    "body": f.body,
                    "first_step": f.first_step,
                })

    dimensions_summary = [
        {
            "code": d.code,
            "name": d.name,
            "score": result.dimension_scores.get(d.code, {}).get("score", 0),
            "level": result.dimension_scores.get(d.code, {}).get("level", "low"),
        }
        for d in sorted(q.dimensions, key=lambda x: x.position)
    ]

    total_completed = db.query(CheckupResult).filter(CheckupResult.questionnaire_id == q.id).count()
    comparison_text = None
    if total_completed >= 300:
        below_count = db.query(CheckupResult).filter(
            CheckupResult.questionnaire_id == q.id,
            CheckupResult.score_total < result.score_total,
        ).count()
        percentile = round((100.0 * below_count) / total_completed)
        comparison_text = f"Você está acima de {percentile}% das pessoas que fizeram este check-up (n = {total_completed})"

    unknown_notice = None
    if result.unknown_count >= 3:
        unknown_notice = f"Você marcou 'não sei' em {result.unknown_count} perguntas. A nota reflete falta de informação, não necessariamente falta de estrutura — esse é o primeiro passo."

    from modules.checkup.scoring import round_half_up
    score_display = round_half_up(result.score_total)

    return {
        "score": score_display,
        "score_raw": float(result.score_total),
        "band": {
            "code": band.code,
            "label": band.label,
            "summary": band.summary,
        },
        "strength": strength_obj,
        "gaps": gaps_obj_list,
        "dimensions": dimensions_summary,
        "unknown_count": result.unknown_count,
        "unknown_notice": unknown_notice,
        "comparison": comparison_text,
        "profile": result.profile,
        "cta": {
            "label": "Conhecer o Orion",
            "text": band.cta_text,
            "href": "/orion",
        },
        "methodology_url": "/checkup/como-calculamos",
        "result_url_token": session.public_token,
    }


@router.post("/sessions/{session_id}/contact")
def save_contact_and_consents(
    session_id: UUID,
    payload: ContactSubmissionRequest,
    request: Request,
    x_checkup_token: str = Header(..., alias="X-Checkup-Token"),
    db: Session = Depends(get_db),
):
    """
    Salva dados de contato e registra logs de consentimento com finalidade e versão (§8).
    """
    # 1. Campo-isca (Honeypot) contra bots
    if payload.honeypot:
        return {"success": True}

    session = db.query(CheckupSession).filter(CheckupSession.id == session_id).first()
    if not session or session.public_token != x_checkup_token:
        raise HTTPException(status_code=401, detail="Sessão não autorizada.")

    ip = get_client_ip(request)
    client_ip_hash = hash_ip(ip)

    # Rate limiting: max 10 submissões de contato por IP por hora (exceto testes locais)
    if ip not in ["testclient", "127.0.0.1", "localhost"]:
        one_hour_ago = datetime.now(timezone.utc) - timedelta(hours=1)
        recent_contacts_count = db.query(ConsentLog.session_id).filter(
            ConsentLog.ip_hash == client_ip_hash,
            ConsentLog.created_at >= one_hour_ago,
        ).distinct().count()
        if recent_contacts_count >= 10:
            raise HTTPException(status_code=429, detail="Limite de envios atingido. Tente novamente mais tarde.")

    email_clean = payload.email.lower().strip()
    whatsapp_clean = normalize_whatsapp(payload.whatsapp)
    insta_clean = payload.instagram_handle.strip().lstrip("@") if payload.instagram_handle else None
    name_clean = payload.name.strip() if payload.name else None

    # Upsert de Contact
    contact = db.query(Contact).filter(func.lower(Contact.email) == email_clean).first()
    now = datetime.now(timezone.utc)

    if not contact:
        contact = Contact(
            email=email_clean,
            whatsapp_e164=whatsapp_clean,
            instagram_handle=insta_clean,
            name=name_clean,
            status="active",
            first_source=session.utm_source or "checkup",
            created_at=now,
            updated_at=now,
        )
        db.add(contact)
        db.flush()
    else:
        if whatsapp_clean and not contact.whatsapp_e164:
            contact.whatsapp_e164 = whatsapp_clean
        if insta_clean and not contact.instagram_handle:
            contact.instagram_handle = insta_clean
        if name_clean and not contact.name:
            contact.name = name_clean
        contact.updated_at = now

    session.contact_id = contact.id

    # Gravar ConsentLogs (append-only)
    ua = request.headers.get("user-agent", "")[:250]
    for c in payload.consents:
        if c.purpose not in ('report_delivery', 'marketing_email', 'marketing_whatsapp', 'product_contact'):
            continue
        log = ConsentLog(
            contact_id=contact.id,
            session_id=session.id,
            purpose=c.purpose,
            granted=c.granted,
            shown_text=c.shown_text,
            text_version=c.text_version,
            policy_version=c.policy_version,
            ip_hash=client_ip_hash,
            user_agent=ua,
            created_at=now,
        )
        db.add(log)

    db.commit()
    return {"success": True, "contact_id": contact.id}


@router.post("/sessions/{session_id}/events")
def track_checkup_event(
    session_id: UUID,
    payload: EventRequest,
    x_checkup_token: str = Header(..., alias="X-Checkup-Token"),
    db: Session = Depends(get_db),
):
    """
    Registra evento analítico do funil em checkup_events (sem dados pessoais).
    """
    session = db.query(CheckupSession).filter(CheckupSession.id == session_id).first()
    if not session or session.public_token != x_checkup_token:
        raise HTTPException(status_code=401, detail="Sessão não autorizada.")

    if payload.event_name not in ALLOWED_EVENTS:
        raise HTTPException(status_code=400, detail=f"Evento '{payload.event_name}' não permitido.")

    clean_params = sanitize_params(payload.params)

    event = CheckupEvent(
        session_id=session.id,
        event_name=payload.event_name,
        params=clean_params,
        created_at=datetime.now(timezone.utc),
    )
    db.add(event)
    db.commit()
    return {"success": True}


# =====================================================================
# ADMIN ENDPOINTS (Restritos a perfil admin)
# =====================================================================

@router.get("/admin/leads")
def get_admin_leads(
    page: int = Query(1, ge=1),
    limit: int = Query(25, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Lista leads do Check-up para a equipe de vendas / análise."""
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Acesso exclusivo a administradores.")

    offset = (page - 1) * limit
    total = db.query(Contact).count()

    leads = (
        db.query(Contact)
        .order_by(desc(Contact.created_at))
        .offset(offset)
        .limit(limit)
        .all()
    )

    items = []
    for c in leads:
        last_session = (
            db.query(CheckupSession)
            .filter(CheckupSession.contact_id == c.id)
            .order_by(desc(CheckupSession.started_at))
            .first()
        )
        score = None
        band_label = None
        if last_session and last_session.result:
            score = float(last_session.result.score_total)
            band_label = last_session.result.band.label if last_session.result.band else None

        items.append({
            "id": c.id,
            "email": c.email,
            "name": c.name,
            "whatsapp": c.whatsapp_e164,
            "instagram": c.instagram_handle,
            "status": c.status,
            "score": score,
            "band": band_label,
            "first_source": c.first_source,
            "created_at": c.created_at.isoformat() if c.created_at else None,
        })

    return {
        "total": total,
        "page": page,
        "limit": limit,
        "items": items,
    }


@router.get("/admin/stats")
def get_admin_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Retorna estatísticas operacionais do funil (drop-off, tempos, faixas)."""
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Acesso exclusivo a administradores.")

    q = db.query(CheckupQuestionnaire).filter(CheckupQuestionnaire.status == "active").first()
    if not q:
        return {"status": "no_active_questionnaire"}

    total_sessions = db.query(CheckupSession).filter(CheckupSession.questionnaire_id == q.id).count()
    completed_sessions = db.query(CheckupSession).filter(
        CheckupSession.questionnaire_id == q.id,
        CheckupSession.status == "completed",
    ).count()

    # Drop-off por pergunta
    drop_off = []
    for quest in sorted(q.questions, key=lambda x: x.position):
        count_answered = db.query(CheckupAnswer).filter(CheckupAnswer.question_id == quest.id).count()
        drop_off.append({
            "code": quest.code,
            "position": quest.position,
            "answered_count": count_answered,
        })

    # Distribuição de faixas
    band_dist = {}
    for band in q.bands:
        count_band = db.query(CheckupResult).filter(CheckupResult.band_id == band.id).count()
        band_dist[band.code] = {
            "label": band.label,
            "count": count_band,
        }

    return {
        "total_sessions": total_sessions,
        "completed_sessions": completed_sessions,
        "completion_rate": round(completed_sessions / total_sessions, 3) if total_sessions else 0,
        "drop_off": drop_off,
        "band_distribution": band_dist,
    }
