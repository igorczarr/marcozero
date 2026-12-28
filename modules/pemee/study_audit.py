"""PEMEE — Avaliacao automatica do Gate Estudo e renderizacao dos Entregaveis 01–03."""
from __future__ import annotations

from collections import Counter
from typing import Any, Dict, List

from sqlalchemy.orm import Session

from modules.pemee.constitution import (
    EPISTEMIC_DISCLAIMER, DeliverableId, KnowledgeState, StudyGateInput, evaluate_study_gate,
)
from modules.pemee.repository import save_gate_evaluation
from modules.pemee.study_coder import analyze_claim_origin_independence, is_voc_spam_or_noise
from modules.pemee.study_repository import load_study_bundle

_SOCIAL_VOC_SOURCE_IDS = frozenset({
    "youtube_public_voc", "x_social_licensed", "instagram_social_licensed", "public_reviews_voc", "consumidor_gov_br",
})
_NO_PRIMARY_WARNING = (
    "Ausencia de pesquisa primaria humana (0 participantes/entrevistas JTBD ou Win/Loss): "
    "dores de compra, objecoes e disposicao a pagar permanecem NAO CORROBORADAS por compradores reais."
)
_VOC_ONLY_WARNING = (
    "Netnografia/VoC publica coletada (sem entrevistas primarias): dores e objecoes publicas possuem "
    "lastro observacional pseudonimizado, mas disposicao a pagar (WTP) e criterios reais de fechamento "
    "permanecem NAO CORROBORADAS sem win/loss real."
)
_FIRST_PARTY_WARNING = (
    "Dados de primeira parte (client_first_party_crm) refletem autodeclaracao interna "
    "e nao substituem entrevistas independentes de clientes/nao-clientes."
)


def _has_primary_research(bundle: Dict[str, Any]) -> bool:
    snap_sources = {sn.source_id for sn in bundle["snapshots"]}
    return bool(bundle["participants"]) and any(
        s.catalog_source_id == "primary_human_research" and s.id in snap_sources for s in bundle["sources"]
    )


def _social_voc_rows(bundle: Dict[str, Any]) -> List[tuple[Any, Any]]:
    src_map = {s.id: s for s in bundle["sources"] if s.catalog_source_id in _SOCIAL_VOC_SOURCE_IDS}
    return [(o, src_map[o.source_id]) for o in bundle["observations"] if o.source_id in src_map]


def evaluate_project_study_gate(
    db: Session, *, tenant_id: int, project_id: str, persist: bool = True
) -> Dict[str, Any]:
    bundle = load_study_bundle(db, tenant_id, project_id)
    charter = bundle["project"].charter_json or {}
    claims, counterclaims = bundle["claims"], bundle["counterclaims"]
    segments, coded = bundle["segments"], bundle["coded_observations"]
    obs_by_id = {o.id: o for o in bundle["observations"]}
    sources_by_id = {s.id: s for s in bundle["sources"]}
    claim_ids = {c.id for c in claims}

    support_ok = bool(claims) and bool(coded) and all(
        c.knowledge_state not in {KnowledgeState.OBSERVED.value, KnowledgeState.CORROBORATED.value}
        or (len(c.supporting_observation_ids or []) >= 1 and all(oid in obs_by_id for oid in (c.supporting_observation_ids or [])))
        for c in claims
    )
    context_ok = bool(
        str(charter.get("target_audience_scope") or "").strip()
        and str(charter.get("geography") or "").strip()
        and segments and all((s.limitations or "").strip() for s in segments)
        and claims and all((c.limitations or "").strip() for c in claims)
    )
    corroborated_claims = [c for c in claims if c.knowledge_state == KnowledgeState.CORROBORATED.value]
    indep_ok = len(corroborated_claims) >= 1
    first_party_misclassified = False
    for c in claims:
        obs_list = [obs_by_id[oid] for oid in (c.supporting_observation_ids or []) if oid in obs_by_id]
        indep = analyze_claim_origin_independence(obs_list, sources_by_id)
        if c.knowledge_state == KnowledgeState.CORROBORATED.value:
            indep_ok = indep_ok and bool(indep["can_corroborate"])
            first_party_misclassified = first_party_misclassified or bool(indep["is_only_first_party"])

    contradictions_ok = bool(counterclaims) and all(
        cc.claim_id in claim_ids and cc.observation_id in obs_by_id and (cc.resolution_notes or "").strip()
        for cc in counterclaims
    )
    critical_claims = [c for c in claims if c.is_critical]
    critical_reviewed_ok = bool(critical_claims) and all(c.human_reviewed and (c.reviewed_by or "").strip() for c in critical_claims)

    checklist = StudyGateInput(
        pertinent_evidences=support_ok, context_and_population_bounded=context_ok,
        fact_vs_inference_separated=support_ok and not first_party_misclassified,
        contradictions_analyzed=contradictions_ok, independence_verified_for_corroboration=indep_ok,
        critical_claims_human_reviewed=critical_reviewed_ok,
    )
    has_primary = _has_primary_research(bundle)
    voc_rows = _social_voc_rows(bundle)
    has_voc = bool(voc_rows)
    warnings: List[str] = []
    if not has_primary:
        warnings.append(_VOC_ONLY_WARNING if has_voc else _NO_PRIMARY_WARNING)
    if any(s.catalog_source_id == "client_first_party_crm" for s in bundle["sources"]) and not has_primary:
        warnings.append(_FIRST_PARTY_WARNING)
    evaluation = evaluate_study_gate(checklist).model_copy(update={"warnings": warnings})

    summary = {
        "participants": len(bundle["participants"]), "coded_observations": len(coded),
        "social_voc_observations": len(voc_rows), "claims": len(claims),
        "corroborated_claims": len(corroborated_claims), "critical_claims": len(critical_claims),
        "critical_claims_reviewed": sum(1 for c in critical_claims if c.human_reviewed),
        "counterclaims": len(counterclaims), "segments": len(segments),
        "jtbds": len(bundle["jtbds"]), "has_primary_human_research": has_primary,
        "has_social_voc_research": has_voc,
    }
    if persist:
        save_gate_evaluation(db, tenant_id=tenant_id, project_id=project_id,
                             evaluation=evaluation, checklist=checklist.model_dump(), inventory_summary=summary)
        db.commit()
    return {"evaluation": evaluation, "checklist": checklist.model_dump(), "inventory": summary}


def _header(title: str, bundle: Dict[str, Any], gate_status: str, gate: Any) -> List[str]:
    proj = bundle["project"]
    banner = (
        f"> [!CAUTION]\n> **RASCUNHO — GATE ESTUDO REPROVADO ({gate_status}).** Proibido avancar para Modelagem ou publicar recomendacoes finais."
        if gate_status != "PASS"
        else "> [!NOTE]\n> **Gate Estudo: PASS.** Verifique eventuais alertas metodologicos antes de avancar."
    )
    lines = [
        f"# {title} — {proj.name} (`{proj.id}`)", "", f"> {EPISTEMIC_DISCLAIMER}", "", banner, "",
        f"- **Tenant:** `{proj.tenant_id}` | **Categoria:** {proj.category} | **Gate Estudo:** **{gate_status}**",
    ]
    if gate and gate.blocking_failures:
        lines += ["", "### Pendencias Bloqueantes"] + [f"- {f}" for f in gate.blocking_failures]
    if gate and gate.warnings:
        lines += ["", "### Alertas Metodologicos"] + [f"- {w}" for w in gate.warnings]
    return lines + [""]


def _render_claims_section(claims: List[Any], cc_by_claim: Dict[str, List[Any]]) -> List[str]:
    lines = ["## Claims & Evidencias Auditadas"]
    if not claims:
        return lines + ["- Nenhuma claim registrada para este entregavel.", ""]
    for c in claims:
        crit = "CRITICA" if c.is_critical else "padrao"
        rev = f"revisada por `{c.reviewed_by}`" if c.human_reviewed else "pendente revisao humana"
        lines.append(
            f"- **`{c.id}`** [{c.knowledge_state} | {crit} | {rev}]: {c.statement}\n"
            f"  - Origens: `{', '.join(c.independent_source_ids or []) or 'n/d'}` | Obs: `{', '.join(c.supporting_observation_ids or []) or 'n/d'}`\n"
            f"  - Limitacoes: {c.limitations or 'n/d'}"
        )
        for cc in cc_by_claim.get(c.id) or []:
            lines.append(f"  - *Counterclaim* `{cc.id}` ({cc.contradiction_type}, severidade `{cc.severity}`, obs `{cc.observation_id}`): {cc.resolution_notes}")
    return lines + [""]


def render_study_deliverables_markdown(db: Session, *, tenant_id: int, project_id: str) -> Dict[str, str]:
    """Renderiza deterministicamente os Entregaveis 01, 02 e 03 como Markdown auditavel."""
    bundle = load_study_bundle(db, tenant_id, project_id)
    gate = bundle["latest_study_gate"]
    gate_status = ("PASS" if gate.passed else "FAIL") if gate else "NAO_AVALIADO"
    charter = bundle["project"].charter_json or {}
    claims_by_deliv: Dict[str, List[Any]] = {}
    for c in bundle["claims"]:
        claims_by_deliv.setdefault(c.deliverable_id, []).append(c)
    cc_by_claim: Dict[str, List[Any]] = {}
    for cc in bundle["counterclaims"]:
        cc_by_claim.setdefault(cc.claim_id, []).append(cc)
    snaps_by_src: Dict[str, List[Any]] = {}
    for sn in bundle["snapshots"]:
        snaps_by_src.setdefault(sn.source_id, []).append(sn)
    voc_rows = _social_voc_rows(bundle)
    has_primary = _has_primary_research(bundle)

    d1 = _header("Entregavel 01 — Consumer Intelligence", bundle, gate_status, gate)
    if not has_primary:
        warn_msg = (
            "**WTP E DECISAO DE COMPRA NAO CORROBORADAS:** ha netnografia/VoC publica pseudonimizada para dores e vocabulario, mas sem entrevistas primarias/win-loss real a disposicao a pagar (R$ 10.000) permanece hipotese."
            if voc_rows
            else "**NAO CORROBORADO POR COMPRADORES REAIS:** este projeto ainda nao possui entrevistas primarias humanas (JTBD/Win-Loss) registradas. Dores, objecoes e disposicao a pagar devem ser tratadas como hipoteses/autodeclaracao."
        )
        d1 += ["> [!WARNING]", f"> {warn_msg}", ""]
    d1 += ["## Participantes (LGPD / Pseudonimizados)"]
    d1 += [
        f"- `{p.pseudonym}` | segmento: {p.segment_hint or 'n/d'} | canal: {p.recruitment_channel or 'n/d'} | consentimento: `{p.lgpd_consent_ref}`"
        for p in bundle["participants"]
    ] or ["- Nenhum participante entrevistado ate o momento."]
    d1 += ["", "## Voz do Mercado & Netnografia (VoC Publico / Pseudonimizado)"]
    if voc_rows:
        plat_counts = Counter(src.catalog_source_id for _, src in voc_rows)
        d1.append("- Contagem por plataforma: " + ", ".join(f"`{k}`: **{v}**" for k, v in sorted(plat_counts.items())))
        rel_codes = Counter(co.observation_id for co in bundle["coded_observations"] if co.code_label not in {"social_voc_signal", "contextual_evidence"})
        by_plat: Dict[str, List[tuple[Any, Any]]] = {}
        for item in voc_rows:
            if not is_voc_spam_or_noise(item[0].excerpt):
                by_plat.setdefault(item[1].catalog_source_id, []).append(item)
        for items in by_plat.values():
            items.sort(key=lambda pair: (-rel_codes.get(pair[0].id, 0), -len(pair[0].excerpt), pair[0].id))
        selected: List[tuple[Any, Any]] = []
        plats = sorted(by_plat.keys())
        idx = 0
        while len(selected) < 10 and plats:
            added = False
            for plat in plats:
                if idx < len(by_plat[plat]):
                    selected.append(by_plat[plat][idx])
                    added = True
                    if len(selected) >= 10:
                        break
            if not added:
                break
            idx += 1
        for obs, src in selected:
            d1.append(f"- `{src.catalog_source_id}` [{obs.source_id} / `{obs.pseudonymized_author or 'anon'}`]: {obs.excerpt[:260]}")
    else:
        d1.append("- Nenhuma coleta VoC/netnografia registrada ate o momento.")
    d1 += ["", "## Segmentos Delimitados"]
    for s in bundle["segments"]:
        d1.append(
            f"- **{s.name}** (`{s.evidence_basis}`)\n  - Necessidades: {'; '.join(s.defining_needs or []) or 'n/d'}\n"
            f"  - Circunstancias: {'; '.join(s.buying_circumstances or []) or 'n/d'}\n  - Alternativas: {'; '.join(s.alternatives_used or []) or 'n/d'}\n"
            f"  - WTP / notas: {s.willingness_to_pay_notes or 'n/d'}\n  - Limitacoes: {s.limitations or 'n/d'}"
        )
    seg_names = {s.id: s.name for s in bundle["segments"]}
    d1 += ["", "## Jobs To Be Done (4 Forcas)"]
    for j in bundle["jtbds"]:
        d1.append(
            f"- **[{seg_names.get(j.segment_id, j.segment_id)}]** Gatilho: {j.trigger_circumstance} -> Progresso: {j.desired_progress}\n"
            f"  - Push: {'; '.join(j.push_forces or []) or 'n/d'} | Pull: {'; '.join(j.pull_forces or []) or 'n/d'}\n"
            f"  - Habit: {'; '.join(j.habit_forces or []) or 'n/d'} | Anxiety: {'; '.join(j.anxiety_forces or []) or 'n/d'}\n"
            f"  - Obs: `{', '.join(j.supporting_observation_ids or []) or 'n/d'}`"
        )
    d1 += [""] + _render_claims_section(claims_by_deliv.get(DeliverableId.CONSUMER_INTELLIGENCE.value) or [], cc_by_claim)

    d2 = _header("Entregavel 02 — Market Intelligence", bundle, gate_status, gate)
    d2 += [
        "## Escopo & Populacao", f"- **Publico-alvo:** {charter.get('target_audience_scope') or 'n/d'}",
        f"- **Geografia:** {charter.get('geography') or 'n/d'}", f"- **Problema:** {charter.get('problem_statement') or 'n/d'}",
        "", "## Fontes Institucionais & Mercado (SHA-256)",
    ]
    for s in bundle["sources"]:
        if s.catalog_source_id in {"competitor_public_web", "primary_human_research"} or s.catalog_source_id in _SOCIAL_VOC_SOURCE_IDS:
            continue
        sn = (snaps_by_src.get(s.id) or [None])[-1]
        d2.append(f"- `{s.catalog_source_id}` | {s.url_or_ref} | hash `{sn.content_hash[:16] if sn else '-'}` | limitacoes: {s.limitations}")
    code_counts = Counter((co.dimension, co.code_label) for co in bundle["coded_observations"])
    d2 += ["", "## Mapa de Codificacao Deterministica"] + [
        f"- `{dim}` / `{label}`: **{count}** observacao(oes)" for (dim, label), count in sorted(code_counts.items())
    ]
    d2 += [""] + _render_claims_section(claims_by_deliv.get(DeliverableId.MARKET_INTELLIGENCE.value) or [], cc_by_claim)

    d3 = _header("Entregavel 03 — Competitive Intelligence", bundle, gate_status, gate)
    d3 += ["## Concorrentes Auditados"] + [
        f"- **{comp.name}** ({comp.website_url or 'n/d'}) — superficies: `{', '.join(comp.funnel_surfaces_audited or [])}` | precos: {comp.pricing_summary or 'n/d'}"
        for comp in bundle["competitors"]
    ]
    d3 += ["", "## Ofertas Observadas"] + [
        f"- **{o.offer_name}** (`{o.performance_class}`) — preco: {o.price_structure or 'n/d'} | garantia: {o.guarantee_type or 'n/d'}"
        for o in bundle["offers"]
    ]
    d3 += ["", "## Criativos, Hooks & CTAs"] + [
        f"- [{a.surface}/{a.format_type}] Hook: *{a.hook or 'n/d'}* | CTA: *{a.cta or 'n/d'}* (`{a.pattern_status}`)"
        for a in bundle["creative_assets"]
    ]
    d3 += [""] + _render_claims_section(claims_by_deliv.get(DeliverableId.COMPETITIVE_INTELLIGENCE.value) or [], cc_by_claim)

    return {
        "01_consumer_intelligence.md": "\n".join(d1).rstrip() + "\n",
        "02_market_intelligence.md": "\n".join(d2).rstrip() + "\n",
        "03_competitive_intelligence.md": "\n".join(d3).rstrip() + "\n",
    }
