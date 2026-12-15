"""Brand Health explicável em 2 camadas (Categoria A Saúde vs Categoria B Desempenho — CA-05 / CA-06)."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List

from sqlalchemy.orm import Session

from database.marco_zero_2_models import BrandDecision, BrandHealthSnapshot, BrandMemoryEntry
from database.marco_zero_models import ContentAsset, IntegrationStatus, Opportunity
from database.models import LinkpageEvent, Tenant, TrackedProfile


def _dim(
    *,
    key: str,
    label: str,
    category: str,
    evaluated: bool,
    reading: str,
    data_origin: str,
    sample_size: int,
    limitations: str,
    missing_to_unlock: str = "",
) -> Dict[str, Any]:
    return {
        "key": key,
        "label": label,
        "category": category,
        "status": "evaluated" if evaluated else "insufficient_data",
        "reading": reading if evaluated else "Dados insuficientes",
        "data_origin": data_origin if evaluated else "insufficient",
        "sample_size": sample_size,
        "limitations": limitations,
        "missing_to_unlock": "" if evaluated else missing_to_unlock,
    }


def compute_brand_health(
    db: Session,
    tenant: Tenant,
    *,
    window_days: int = 30,
    persist: bool = False,
) -> Dict[str, Any]:
    since = datetime.now(timezone.utc) - timedelta(days=max(1, window_days))
    approved = (
        db.query(BrandMemoryEntry)
        .filter(BrandMemoryEntry.tenant_id == tenant.id, BrandMemoryEntry.validation_status == "approved")
        .all()
    )
    by_block: Dict[str, List[BrandMemoryEntry]] = {}
    for entry in approved:
        by_block.setdefault(entry.block, []).append(entry)

    decisions = db.query(BrandDecision).filter(BrandDecision.tenant_id == tenant.id).all()
    active_decisions = [d for d in decisions if d.status in ("active", "in_review")]
    completed_decisions = [d for d in decisions if d.status == "completed"]
    assets = db.query(ContentAsset).filter(ContentAsset.tenant_id == tenant.id).all()
    published_assets = [a for a in assets if a.status == "published"]

    competitors = (
        db.query(TrackedProfile)
        .filter(TrackedProfile.tenant_id == tenant.id, TrackedProfile.is_client_account.is_(False))
        .count()
    )
    client_ig = (
        db.query(TrackedProfile)
        .filter(TrackedProfile.tenant_id == tenant.id, TrackedProfile.is_client_account.is_(True), TrackedProfile.is_active.is_(True))
        .count()
    )
    connected_ints = (
        db.query(IntegrationStatus)
        .filter(IntegrationStatus.tenant_id == tenant.id, IntegrationStatus.is_connected.is_(True))
        .count()
    )
    opps_count = db.query(Opportunity).filter(Opportunity.tenant_id == tenant.id).count()

    lp_events = (
        db.query(LinkpageEvent)
        .filter(
            LinkpageEvent.tenant_id == tenant.id,
            LinkpageEvent.is_bot.is_(False),
            LinkpageEvent.is_test.is_(False),
            LinkpageEvent.created_at >= since,
        )
        .all()
    )
    page_views = sum(1 for ev in lp_events if ev.event_type == "page_view")
    activation_clicks = sum(
        1 for ev in lp_events if ev.event_type in ("cta_click", "whatsapp_click", "external_destination_click", "form_submit")
    )

    pos_items = by_block.get("positioning", [])
    id_items = by_block.get("identity", [])
    aud_items = by_block.get("audience", [])
    proof_items = by_block.get("proofs_lgpd", [])

    category_a = [
        _dim(
            key="positioning",
            label="Posicionamento",
            category="health_consistency",
            evaluated=len(pos_items) >= 1 and len(by_block.get("essence", [])) >= 1,
            reading=f"{len(pos_items)} definição(ões) aprovada(s) e {len(active_decisions)} decisão(ões) ativa(s)",
            data_origin="manual",
            sample_size=len(pos_items) + len(by_block.get("essence", [])),
            limitations="Baseado em atributos declarados/aprovados na Brand Memory.",
            missing_to_unlock="Aprovar Essência e Posicionamento em 02. Minha Marca.",
        ),
        _dim(
            key="identity",
            label="Identidade",
            category="health_consistency",
            evaluated=len(id_items) >= 1,
            reading=f"{len(id_items)} diretriz(es) de voz e identidade aprovada(s)",
            data_origin="manual",
            sample_size=len(id_items),
            limitations="Reflete regras editoriais vigentes para novas peças.",
            missing_to_unlock="Registrar tom de voz ou identidade verbal em 02. Minha Marca.",
        ),
        _dim(
            key="differentiation",
            label="Diferenciação",
            category="health_consistency",
            evaluated=competitors >= 2 or (len(pos_items) >= 1 and opps_count >= 1),
            reading=f"{competitors} concorrente(s) monitorado(s) e {opps_count} oportunidade(s) mapeada(s)",
            data_origin="integrated" if competitors >= 2 else "estimated",
            sample_size=competitors + opps_count,
            limitations="Restrito a canais públicos observados no Radar/Benchmark.",
            missing_to_unlock="Mapear ao menos 2 concorrentes ou oportunidades em 03. Mercado.",
        ),
        _dim(
            key="coherence",
            label="Coerência (Verbal e Editorial)",
            category="health_consistency",
            evaluated=len(assets) >= 3 and len(id_items) >= 1,
            reading=f"{len(assets)} peça(s) produzida(s) alinhada(s) à diretriz de identidade",
            data_origin="manual",
            sample_size=len(assets),
            limitations="Avalia presença de diretriz aprovada em novas peças produzidas.",
            missing_to_unlock="Produzir ao menos 3 peças em 05. Execução com identidade aprovada.",
        ),
        _dim(
            key="audience_fit",
            label="Aderência ao Público",
            category="health_consistency",
            evaluated=len(aud_items) >= 1 and (len(active_decisions) >= 1 or opps_count >= 1),
            reading=f"{len(aud_items)} bloco(s) de público aprovado(s) conectado(s) a evidências",
            data_origin="manual",
            sample_size=len(aud_items) + len(active_decisions),
            limitations="Mede vínculo documental entre dores mapeadas e decisões ativas.",
            missing_to_unlock="Aprovar Público & Linguagem e registrar 1 decisão em 04. Estratégia.",
        ),
    ]

    has_channel = connected_ints > 0 or client_ig > 0
    category_b = [
        _dim(
            key="awareness",
            label="Reconhecimento",
            category="performance",
            evaluated=has_channel or page_views > 0,
            reading=f"{page_views} visualização(ões) reais de Linkpage e {connected_ints + client_ig} canal(is) conectado(s)",
            data_origin="integrated",
            sample_size=page_views + connected_ints + client_ig,
            limitations=f"Janela móvel de {window_days} dias filtrando bots e testes.",
            missing_to_unlock="Conectar Instagram em Conta ou publicar tráfego na Linkpage.",
        ),
        _dim(
            key="relationship",
            label="Relacionamento",
            category="performance",
            evaluated=has_channel and len(published_assets) >= 3,
            reading=f"{len(published_assets)} peça(s) publicada(s) com canal ativo monitorado",
            data_origin="integrated",
            sample_size=len(published_assets),
            limitations="Exige ao menos 3 peças publicadas com canal conectado.",
            missing_to_unlock="Conectar canal e registrar ao menos 3 publicações em 05. Execução.",
        ),
        _dim(
            key="commercial_activation",
            label="Ativação Comercial",
            category="performance",
            evaluated=activation_clicks > 0,
            reading=f"{activation_clicks} clique(s) de intenção comercial na Linkpage ({window_days}d)",
            data_origin="integrated",
            sample_size=activation_clicks,
            limitations="Contabiliza cliques reais (CTA/WhatsApp/formulário) não marcados como bot/teste.",
            missing_to_unlock="Compartilhar Linkpage ou registrar interações comerciais reais.",
        ),
        _dim(
            key="results",
            label="Resultados",
            category="performance",
            evaluated=len(completed_decisions) >= 1 or len(proof_items) >= 1,
            reading=f"{len(completed_decisions)} decisão(ões) concluída(s) e {len(proof_items)} prova(s) LGPD aprovada(s)",
            data_origin="manual",
            sample_size=len(completed_decisions) + len(proof_items),
            limitations="Derivado de entregas concluídas e provas reais validadas manualmente.",
            missing_to_unlock="Registrar provas LGPD aprovadas ou concluir 1 decisão estratégica.",
        ),
    ]

    insufficient_reasons = {
        d["key"]: d["missing_to_unlock"]
        for d in (category_a + category_b)
        if d["status"] == "insufficient_data"
    }
    source_tags = {d["key"]: d["data_origin"] for d in (category_a + category_b)}

    snapshot_id = None
    if persist:
        snap = BrandHealthSnapshot(
            tenant_id=tenant.id,
            window_days=window_days,
            health_dimensions_json=category_a,
            performance_dimensions_json=category_b,
            insufficient_reasons_json=insufficient_reasons,
            source_tags_json=source_tags,
        )
        db.add(snap)
        db.commit()
        db.refresh(snap)
        snapshot_id = snap.id

    return {
        "tenant_id": tenant.id,
        "window_days": window_days,
        "has_connected_channel": has_channel,
        "snapshot_id": snapshot_id,
        "category_a_health": category_a,
        "category_b_performance": category_b,
        "insufficient_reasons": insufficient_reasons,
        "source_tags": source_tags,
    }
