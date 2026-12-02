"""
MARCO ZERO - Modo Partner (Agências & Estrategistas B2B2C) + Exportação White-Label (Fase 4).

Permite que agências e consultorias gerenciem múltiplos workspaces de clientes isolados
(respeitando a cota do plano) e exportem dossiês estratégicos 100% white-label
(Estudo de Persona VoC + Radar Vivo + Linha Editorial 60/40 + Plano Semanal + Provas LGPD).
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from sqlalchemy import desc
from sqlalchemy.orm import Session

from database.marco_zero_models import ContentAsset, PrismaEvidence, ScoutItemHistory
from database.models import Tenant, User
from modules.billing.plans import get_workspace_limit
from modules.conversion.attribution_loop import compute_swipe_leaderboard
from modules.conversion.proof_vault import ProofVaultStore
from modules.prisma_engine.dossier_store import count_tenant_studies
from modules.triangulation.engine import TriangulationEngine
from modules.triangulation.style_memory import StyleMemoryStore


def list_partner_workspaces(
    db: Session,
    user: User,
    tier: str = "partner",
) -> Dict[str, Any]:
    """Lista os workspaces gerenciados pelo usuário com telemetria operacional real."""
    tenants: List[Tenant] = (
        db.query(Tenant)
        .filter(Tenant.owner_id == user.id)
        .order_by(desc(Tenant.id))
        .limit(50)
        .all()
    )
    limit = get_workspace_limit(tier)
    pv = ProofVaultStore()
    sm = StyleMemoryStore()

    items: List[Dict[str, Any]] = []
    for t in tenants:
        pieces_count = db.query(ContentAsset).filter(ContentAsset.tenant_id == t.id).count()
        radar_count = db.query(ScoutItemHistory).filter(ScoutItemHistory.tenant_id == t.id).count()
        studies_count = count_tenant_studies(db, t.id, only_completed=False)
        completed_studies_count = count_tenant_studies(db, t.id, only_completed=True)
        proofs_pub = pv.coverage_summary(t.id)["publishable_proofs"]
        style_edits = sm.get_profile(t.id)["learned_edits_count"]

        items.append({
            "tenant_id": t.id,
            "name": t.name,
            "niche": t.niche or "Serviços Especializados",
            "social_handle": t.social_handle or "",
            "pieces_count": pieces_count,
            "radar_signals_count": radar_count,
            "persona_studies_count": studies_count,
            "completed_persona_studies_count": completed_studies_count,
            "publishable_proofs_count": proofs_pub,
            "style_memory_edits": style_edits,
            "created_at": t.created_at.isoformat() if t.created_at else None,
        })

    return {
        "tier": tier,
        "workspace_limit": limit,
        "workspaces_used": len(items),
        "can_create_more": len(items) < limit,
        "workspaces": items,
    }


def create_partner_client_workspace(
    db: Session,
    user: User,
    tier: str,
    client_name: str,
    niche: str,
    social_handle: str = "",
    main_pain: str = "",
    false_belief: str = "",
    desired_transformation: str = "",
) -> Tenant:
    """Cria novo workspace isolado de cliente respeitando a cota do tier do parceiro."""
    current_count = db.query(Tenant).filter(Tenant.owner_id == user.id).count()
    limit = get_workspace_limit(tier)
    if current_count >= limit:
        raise ValueError(
            f"Limite de {limit} workspace(s) do plano '{tier}' atingido. "
            "Faça upgrade para Studio (até 3) ou Partner (até 15 clientes)."
        )

    clean_handle = (social_handle or "").strip()
    if not clean_handle:
        slug = "".join(c for c in client_name.lower() if c.isalnum())[:16] or "cliente"
        clean_handle = f"@{slug}"
    elif not clean_handle.startswith("@"):
        clean_handle = f"@{clean_handle}"

    tenant = Tenant(
        owner_id=user.id,
        name=client_name.strip(),
        niche=niche.strip() or "Serviços Especializados",
        social_handle=clean_handle,
        maior_medo=main_pain.strip() or None,
        falsa_crenca=false_belief.strip() or None,
        transformacao_desejada=desired_transformation.strip() or None,
        lifecycle_stage="onboarding_started",
    )
    db.add(tenant)
    db.commit()
    db.refresh(tenant)
    return tenant


def export_white_label_dossier_markdown(
    db: Session,
    tenant: Tenant,
    agency_name: str = "Consultoria Estratégica",
    agency_tagline: str = "Arquitetura de Posicionamento e Conteúdo Autoral",
    hide_platform_branding: bool = True,
    proof_vault: Optional[ProofVaultStore] = None,
    style_memory: Optional[StyleMemoryStore] = None,
) -> Dict[str, Any]:
    """
    Gera Dossiê Estratégico White-Label completo em Markdown pronto para entrega ao cliente final.
    Quando `hide_platform_branding=True`, omite completamente qualquer menção à plataforma base.
    """
    pv = proof_vault or ProofVaultStore()
    sm = style_memory or StyleMemoryStore()
    engine = TriangulationEngine(style_memory=sm, proof_vault=pv)

    ctx = engine.gather_context(db=db, tenant=tenant, objective="construir_movimento")
    editorial = engine.generate(
        db=db,
        tenant=tenant,
        format_type="linha_editorial",
        objective="construir_movimento",
        use_llm=False,
    )
    weekly_plan = engine.generate(
        db=db,
        tenant=tenant,
        format_type="plano_conteudo",
        objective="gerar_conversas",
        use_llm=False,
    )
    proofs = pv.list_proofs(tenant.id, only_publishable=True)[:5]
    lb = compute_swipe_leaderboard(db, tenant.id)

    today_str = datetime.now(timezone.utc).strftime("%d/%m/%Y")
    p = ctx["persona"]
    r = ctx["radar"]

    quotes_md = "\n".join(
        f'- **[{q["platform"]}]** “{q["text"]}”' for q in p.get("quotes", [])
    ) or "- *Nenhuma citação literal coletada ainda; recomenda-se executar o Estudo de Persona VoC completo.*"

    radar_md = "\n".join(
        f'- **{sig["source"]}** ({sig["pillar"]}): {sig["title"]}'
        + (f" — {sig['url']}" if sig.get("url") else "")
        for sig in r.get("available_signals", [])[:5]
    ) or "- *Sincronize o Radar Vivo para anexar sinais públicos verificáveis da semana.*"

    proofs_md = "\n".join(
        f'- **{pr["title"]}** ({pr["objection_label"]}): “{pr["quote"]}” — *{pr["client_context"]}*'
        for pr in proofs
    ) or "- *Cadastre depoimentos autorizados (LGPD) no Cofre de Provas para fortalecer a conversão.*"

    brand_footer = (
        f"*Documento estratégico exclusivo preparado por **{agency_name}** em {today_str}.*"
        if hide_platform_branding
        else f"*Preparado por **{agency_name}** com tecnologia Marco Zero em {today_str}.*"
    )

    body_editorial = editorial["body"]
    body_weekly = weekly_plan["body"]
    if hide_platform_branding:
        for forbidden in ("MARCO ZERO", "Marco Zero", "marco zero", "Vrtice", "Orion"):
            body_editorial = body_editorial.replace(forbidden, agency_name)
            body_weekly = body_weekly.replace(forbidden, agency_name)

    markdown = f"""# {agency_name} — Dossiê Estratégico de Posicionamento & Movimento

> **{agency_tagline}**
> **Cliente:** {tenant.name} ({tenant.social_handle or 'Instagram'}) · **Nicho:** {p['niche']} · **Data:** {today_str}

---

## 1. Diagnóstico da Persona (Evidências Reais de Mercado)

- **Dor Central Mapeada:** {p['pain_point']}
- **Falsa Crença / Inimigo Comum:** {p['false_belief']}
- **Mecanismo Proprietário:** {p['unique_mechanism']}
- **Transformação Prometida:** {p['desired_transformation']}

### Linguagem Literal do Público (Voice of Customer)
{quotes_md}

---

## 2. Sinais Verificados do Radar de Mercado

{radar_md}

---

## 3. Linha Editorial (Equilíbrio 60% Marca × 40% Ativação)

{body_editorial}

---

## 4. Plano Semanal de Execução Autoral (Método 50/50)

{body_weekly}

---

## 5. Cofre de Provas Sociais Autorizadas (LGPD)

{proofs_md}

---

## 6. Telemetria do Mix Editorial (Últimos 30 dias)

- **Peças registradas:** {lb['editorial_mix_30d']['total_pieces']}
- **Proporção Marca / Ativação:** {lb['editorial_mix_30d']['brand_pct']}% / {lb['editorial_mix_30d']['activation_pct']}%
- **Diretriz:** {lb['editorial_mix_30d']['recommendation']}

---

{brand_footer}
"""

    safe_name = "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in tenant.name.lower().replace(" ", "_"))
    return {
        "tenant_id": tenant.id,
        "client_name": tenant.name,
        "agency_name": agency_name,
        "white_label_clean": hide_platform_branding,
        "filename": f"dossie_estrategico_{safe_name or 'cliente'}.md",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "markdown": markdown,
    }
