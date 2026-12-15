"""Cockpit da Visão Geral 2.0 (Next Best Action única, <= 3 alertas e estado de dados — RF-01)."""
from __future__ import annotations

from typing import Any, Dict, List

from sqlalchemy.orm import Session

from database.marco_zero_2_models import BrandDecision, BrandMemoryEntry
from database.marco_zero_models import ContentAsset, IntegrationStatus, Opportunity
from database.models import Tenant, TrackedProfile
from database.studio_v3_models import StudioApprovalRequest
from modules.brand_memory.sufficiency import compute_sufficiency


def _nba(
    *,
    code: str,
    title: str,
    why_it_matters: str,
    evidence_ref: str,
    confidence_level: str,
    target_area: str,
    cta_label: str,
    impact: str,
    urgency: str,
    effort: str,
) -> Dict[str, Any]:
    return {
        "code": code,
        "title": title,
        "why_it_matters": why_it_matters,
        "evidence_ref": evidence_ref,
        "confidence_level": confidence_level,
        "target_area": target_area,
        "cta_label": cta_label,
        "impact": impact,
        "urgency": urgency,
        "effort": effort,
    }


def build_overview_cockpit(db: Session, tenant: Tenant) -> Dict[str, Any]:
    sufficiency = compute_sufficiency(db, tenant)
    gates = sufficiency["gates"]
    prelim_ready = gates["preliminary"]["ready"]
    prisma_ready = gates["prisma_complete"]["ready"]
    perf_ready = gates["channel_performance"]["ready"]

    pending_memory = (
        db.query(BrandMemoryEntry)
        .filter(BrandMemoryEntry.tenant_id == tenant.id, BrandMemoryEntry.validation_status == "pending")
        .order_by(BrandMemoryEntry.created_at.desc())
        .all()
    )
    pending_approvals = (
        db.query(StudioApprovalRequest)
        .filter(StudioApprovalRequest.tenant_id == tenant.id, StudioApprovalRequest.status == "pending")
        .count()
    )
    new_opps = (
        db.query(Opportunity)
        .filter(Opportunity.tenant_id == tenant.id, Opportunity.status == "new")
        .order_by(Opportunity.relevance_score.desc(), Opportunity.id.desc())
        .all()
    )
    active_decisions = (
        db.query(BrandDecision)
        .filter(BrandDecision.tenant_id == tenant.id, BrandDecision.status == "active")
        .count()
    )
    active_assets = (
        db.query(ContentAsset)
        .filter(ContentAsset.tenant_id == tenant.id, ContentAsset.status.in_(("idea", "draft", "review", "approved")))
        .count()
    )
    has_channel = (
        db.query(IntegrationStatus)
        .filter(IntegrationStatus.tenant_id == tenant.id, IntegrationStatus.is_connected.is_(True))
        .count()
        > 0
        or db.query(TrackedProfile)
        .filter(TrackedProfile.tenant_id == tenant.id, TrackedProfile.is_client_account.is_(True), TrackedProfile.is_active.is_(True))
        .count()
        > 0
    )

    if not prelim_ready:
        maturity_stage = "first_access"
    elif active_decisions == 0 or not prisma_ready:
        maturity_stage = "preliminary"
    else:
        maturity_stage = "operating"

    if not prelim_ready:
        missing = ", ".join(m["label"] for m in gates["preliminary"]["missing_fields"])
        nba = _nba(
            code="COMPLETE_FIRST_ACCESS",
            title="Completar os 3 campos essenciais da marca",
            why_it_matters="Sem objetivo de 90 dias, nicho e nome definidos, qualquer recomendação seria genérica.",
            evidence_ref=f"Faltam: {missing}",
            confidence_level="preliminary",
            target_area="marca",
            cta_label="Definir em Minha Marca",
            impact="high",
            urgency="high",
            effort="low",
        )
    elif pending_memory:
        first_pending = pending_memory[0]
        ev = ", ".join(first_pending.evidence_ids_json or []) or "Descoberta inferida"
        nba = _nba(
            code="REVIEW_INFERRED_MEMORY",
            title=f"Revisar {len(pending_memory)} descoberta(s) pendente(s) na Brand Memory",
            why_it_matters="Descobertas da IA não viram verdade da marca sem sua validação humana explícita.",
            evidence_ref=f"{first_pending.block}.{first_pending.field_key} ({ev})",
            confidence_level=first_pending.confidence_level,
            target_area="marca",
            cta_label="Revisar em Minha Marca",
            impact="high",
            urgency="high",
            effort="low",
        )
    elif pending_approvals > 0:
        nba = _nba(
            code="RESOLVE_PENDING_APPROVALS",
            title=f"Acompanhar {pending_approvals} pedido(s) de aprovação pendente(s)",
            why_it_matters="Destrava peças já produzidas para publicação e medição de resultados reais.",
            evidence_ref=f"{pending_approvals} aprovação(ões) aguardando decisão",
            confidence_level="high",
            target_area="execucao",
            cta_label="Abrir Execução",
            impact="high",
            urgency="high",
            effort="low",
        )
    elif new_opps:
        top_opp = new_opps[0]
        nba = _nba(
            code="CONVERT_TOP_OPPORTUNITY",
            title=f"Avaliar oportunidade: {top_opp.title[:80]}",
            why_it_matters="Transformar sinais de mercado em decisões estratégicas evita produzir conteúdo desconectado.",
            evidence_ref=top_opp.prisma_claim_id or f"Radar #{top_opp.id} (score {round(top_opp.relevance_score)})",
            confidence_level=top_opp.confidence_level or "medium",
            target_area="mercado",
            cta_label="Transformar em Decisão",
            impact="high",
            urgency="medium",
            effort="medium",
        )
    elif active_decisions == 0:
        nba = _nba(
            code="REGISTER_FIRST_DECISION",
            title="Registrar a 1ª decisão estratégica da marca",
            why_it_matters="Conectar objetivo, justificativa e critério de sucesso orienta toda a produção em Execução.",
            evidence_ref="0 decisões ativas registradas",
            confidence_level="medium",
            target_area="estrategia",
            cta_label="Registrar em Estratégia",
            impact="high",
            urgency="medium",
            effort="medium",
        )
    elif active_assets == 0:
        nba = _nba(
            code="CREATE_LINKED_PIECE",
            title="Criar a próxima peça vinculada à decisão ativa",
            why_it_matters="Decisões só geram aprendizado quando viram peças publicadas e medidas.",
            evidence_ref=f"{active_decisions} decisão(ões) ativa(s) sem peça aberta",
            confidence_level="high",
            target_area="execucao",
            cta_label="Produzir em Execução",
            impact="medium",
            urgency="medium",
            effort="medium",
        )
    else:
        nba = _nba(
            code="REVIEW_BRAND_RESULTS",
            title="Revisar evolução de saúde e resultados do ciclo",
            why_it_matters="Fecha o ciclo de aprendizagem comparando coerência interna e retorno real.",
            evidence_ref=f"{active_assets} peça(s) em andamento · {active_decisions} decisão(ões)",
            confidence_level="high" if perf_ready else "preliminary",
            target_area="resultados",
            cta_label="Abrir Resultados",
            impact="medium",
            urgency="low",
            effort="low",
        )

    alerts: List[Dict[str, str]] = []
    if pending_memory:
        alerts.append({"code": "PENDING_MEMORY", "severity": "info", "message": f"{len(pending_memory)} atributo(s) inferido(s) aguardando aprovação em Minha Marca.", "target_area": "marca"})
    if pending_approvals > 0:
        alerts.append({"code": "PENDING_APPROVAL", "severity": "warning", "message": f"{pending_approvals} peça(s) aguardando aprovação em Execução.", "target_area": "execucao"})
    if not has_channel:
        alerts.append({"code": "NO_CHANNEL_CONNECTED", "severity": "info", "message": "Instagram não conectado: métricas de canal exibem Dados insuficientes sem penalizar a marca.", "target_area": "conta"})
    if not prisma_ready:
        alerts.append({"code": "PRISMA_INCOMPLETE", "severity": "info", "message": "Faltam campos de briefing para liberar estudo completo de mercado.", "target_area": "marca"})

    return {
        "tenant_id": tenant.id,
        "maturity_stage": maturity_stage,
        "next_best_action": nba,
        "alerts": alerts[:3],
        "active_work": {
            "active_decisions": active_decisions,
            "active_assets": active_assets,
            "pending_approvals": pending_approvals,
            "pending_memory_reviews": len(pending_memory),
        },
        "data_freshness": {
            "has_connected_channel": has_channel,
            "preliminary_ready": prelim_ready,
            "prisma_complete_ready": prisma_ready,
            "performance_ready": perf_ready,
        },
    }
