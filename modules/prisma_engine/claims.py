"""
MARCO ZERO — Claim Ledger, Hipóteses do Cliente & Atualização Bayesiana por Telemetria (`claims.py`).

Regras centrais do Sprint S1:
1. Toda afirmação estrutural do estudo PRISMA nasce como um `PrismaClaim` rastreável (`C-01`, `C-02`...).
2. Crenças declaradas pelo cliente em `Meu Negócio` / `Tenant` entram como `client_hypothesis` (`H-01`...)
   e recebem veredito empírico (`confirmed`, `partial`, `unverified`).
3. Critério estrito de aceite: `status = "accepted"` exige `>= 3` evidências de `>= 2` fontes independentes;
   caso contrário, `status = "hypothesis"`.
4. Resultados reais de peças do Estúdio (`PrismaClaimFeedback`) atualizam a confiança posterior via log-odds,
   fechando o ciclo Dossiê -> Estúdio -> Telemetria -> Claim.
"""
from __future__ import annotations

import math
import re
import unicodedata
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Sequence, Tuple

from sqlalchemy.orm import Session

from database.marco_zero_models import (
    PrismaClaim,
    PrismaClaimEvidence,
    PrismaClaimFeedback,
    PrismaEvidence,
)
from database.models import ClientBriefing, PersonaStudy, Tenant
from modules.prisma_engine.collectors.base import infer_evidence_class
from modules.prisma_engine.contract import ClaimSummarySchema, ConfidenceReportSchema
from modules.prisma_engine.provenance import (
    extract_non_default_business_profile,
    is_stock_default_value,
)
from modules.prisma_engine.schema_init import ensure_prisma_v3_s1_schema

_STOPWORDS = {
    "para", "como", "mais", "menos", "muito", "muita", "isso", "esse", "essa",
    "este", "esta", "pelo", "pela", "pelos", "pelas", "seus", "suas", "nosso",
    "nossa", "quem", "qual", "quais", "onde", "quando", "porque", "sobre",
    "entre", "sempre", "nunca", "todo", "toda", "todos", "todas", "fazer",
    "feito", "estar", "sendo", "terem", "acha", "achar", "precisa", "cliente",
    "clientes", "mercado", "negocio", "marca", "metodo",
}


def _norm_tokens(text: str) -> set[str]:
    nfkd = unicodedata.normalize("NFKD", (text or "").lower())
    asc = nfkd.encode("ascii", "ignore").decode("ascii")
    words = re.findall(r"[a-z0-9]{4,}", asc)
    return {w for w in words if w not in _STOPWORDS}


def _derive_epistemic_level(
    *,
    kind: str,
    status: str,
    n_ev: int,
    n_src: int,
    matched_pairs: Sequence[Tuple[PrismaEvidence, float]],
) -> str:
    if n_ev <= 0:
        return "E5_unknown"
    if kind == "client_hypothesis" and status != "accepted":
        return "E4_hypothesis"
    if status == "accepted" and n_src >= 2:
        return "E2_corroborated"
    if n_ev >= 1 and any(w >= 0.95 for _ev, w in matched_pairs):
        return "E1_observed" if n_src >= 2 else "E3_inferred"
    if status == "hypothesis":
        return "E4_hypothesis"
    return "E3_inferred"


def _claim_evidence_classes(matched_pairs: Sequence[Tuple[PrismaEvidence, float]]) -> List[str]:
    classes: List[str] = []
    seen: set[str] = set()
    for ev, _w in matched_pairs:
        cls_name = infer_evidence_class(
            str(getattr(ev, "platform", None) or "web"),
            str(getattr(ev, "licence_basis", None) or ""),
        )
        if cls_name not in seen:
            seen.add(cls_name)
            classes.append(cls_name)
    return classes


def _logit(p: float) -> float:
    clamped = min(0.99, max(0.01, float(p)))
    return math.log(clamped / (1.0 - clamped))


def _sigmoid(x: float) -> float:
    x_clamped = min(8.0, max(-8.0, float(x)))
    return 1.0 / (1.0 + math.exp(-x_clamped))


def _match_evidences_for_claim(
    claim_text: str,
    claim_kind: str,
    explicit_codes: Sequence[str],
    evidences: Sequence[PrismaEvidence],
) -> List[Tuple[PrismaEvidence, float]]:
    """Associa evidências reais a um claim combinando códigos citados, afinidade de tipo e interseção lexical."""
    by_code = {ev.code.upper(): ev for ev in evidences if ev.code}
    matched: Dict[int, Tuple[PrismaEvidence, float]] = {}

    for raw_c in explicit_codes or []:
        c_up = str(raw_c or "").strip().upper()
        if c_up in by_code:
            ev = by_code[c_up]
            matched[ev.id] = (ev, 1.0)

    claim_toks = _norm_tokens(claim_text)
    preferred_types = {
        "dor": {"dor", "objecao", "medo"},
        "desejo": {"desejo", "transformacao", "criterio"},
        "objecao": {"objecao", "dor", "criterio"},
        "gargalo_mercado": {"anuncio", "oferta", "criterio", "objecao", "dor"},
        "inimigo_comum": {"objecao", "dor", "alternativa"},
        "posicionamento": {"criterio", "desejo", "oferta"},
        "mecanismo_unico": {"criterio", "desejo", "linguagem"},
        "proposta_valor": {"desejo", "criterio"},
        "oportunidade_oceano_azul": {"dor", "desejo", "objecao", "criterio", "oferta", "anuncio"},
        "arbitragem_internacional": {"criterio", "desejo", "oferta", "anuncio", "dor"},
        "client_hypothesis": {"dor", "desejo", "objecao", "criterio", "linguagem"},
    }.get(claim_kind, {"dor", "desejo", "objecao", "criterio"})

    scored_candidates: List[Tuple[float, PrismaEvidence]] = []
    for ev in evidences:
        if ev.id in matched:
            continue
        ev_toks = _norm_tokens(f"{ev.excerpt or ''} {ev.query or ''} {ev.context or ''}")
        overlap = len(claim_toks & ev_toks)
        type_bonus = 0.35 if (ev.evidence_type or "") in preferred_types else 0.0
        conf_bonus = 0.2 if ev.confidence == "alta" else (0.1 if ev.confidence == "moderada" else 0.0)
        lex_score = min(0.65, overlap * 0.22)
        total_score = lex_score + type_bonus + conf_bonus
        # Para hipóteses do cliente, exige ao menos interseção lexical real para confirmar empiricamente
        if claim_kind == "client_hypothesis":
            if overlap >= 1:
                scored_candidates.append((round(total_score, 3), ev))
        else:
            if overlap >= 1 or (type_bonus > 0 and len(evidences) <= 60):
                scored_candidates.append((round(total_score, 3), ev))

    scored_candidates.sort(key=lambda pair: (pair[0], pair[1].weight or 0), reverse=True)
    for sc, ev in scored_candidates[:6]:
        if sc >= 0.35:
            matched[ev.id] = (ev, min(1.0, sc))

    return list(matched.values())


def _compute_prior_confidence(
    n_evidences: int,
    n_sources: int,
    matched_pairs: Sequence[Tuple[PrismaEvidence, float]],
) -> Tuple[str, float]:
    """
    Aplica a regra estrita do PRISMA v3:
    - `accepted`: `n_evidences >= 3` e `n_sources >= 2`
    - `hypothesis`: caso contrário
    """
    status = "accepted" if (n_evidences >= 3 and n_sources >= 2) else "hypothesis"
    if n_evidences == 0:
        return status, 0.30

    ev_term = min(0.28, n_evidences * 0.06)
    src_term = min(0.24, n_sources * 0.10)
    high_conf_count = sum(1 for ev, _w in matched_pairs if ev.confidence == "alta")
    qual_term = min(0.10, high_conf_count * 0.03)

    raw_conf = 0.32 + ev_term + src_term + qual_term
    if status == "hypothesis":
        raw_conf = min(0.68, raw_conf)
    else:
        raw_conf = max(0.70, min(0.92, raw_conf))
    return status, round(raw_conf, 4)


def generate_claims_for_study(
    db: Session,
    study: PersonaStudy,
    synthesis_result: Dict[str, Any],
    evidences: Optional[Sequence[PrismaEvidence]] = None,
) -> Tuple[List[PrismaClaim], Dict[str, Any]]:
    """
    Extrai, vincula evidências e persiste os `PrismaClaim`s de um estudo PRISMA concluído,
    incluindo as hipóteses declaradas pelo cliente (`client_hypothesis`), sem alterar o contrato v1.
    """
    if db.bind is not None:
        ensure_prisma_v3_s1_schema(db.bind)

    ev_list: List[PrismaEvidence] = (
        list(evidences)
        if evidences is not None
        else db.query(PrismaEvidence).filter(PrismaEvidence.study_id == study.id).all()
    )

    # Limpa claims anteriores deste mesmo estudo para reexecução idempotente (inclusive filhas em SQLite)
    old_claim_ids = [c.id for c in db.query(PrismaClaim.id).filter(PrismaClaim.study_id == study.id).all()]
    if old_claim_ids:
        from database.marco_zero_models import PrismaClaimFeedback

        db.query(PrismaClaimFeedback).filter(PrismaClaimFeedback.claim_id.in_(old_claim_ids)).delete(synchronize_session=False)
        db.query(PrismaClaimEvidence).filter(PrismaClaimEvidence.claim_id.in_(old_claim_ids)).delete(synchronize_session=False)
    db.query(PrismaClaim).filter(PrismaClaim.study_id == study.id).delete(synchronize_session=False)
    db.flush()

    fp = synthesis_result.get("fase_p") or {}
    fi = synthesis_result.get("fase_i") or {}
    fs = synthesis_result.get("fase_s") or {}
    fm = synthesis_result.get("fase_m") or {}

    candidate_specs: List[Tuple[str, str, str, List[str]]] = []

    # 1. Persona (Fase I)
    for seg in (fi.get("segments") or [])[:2]:
        if not isinstance(seg, dict):
            continue
        cited = seg.get("cited_evidences") if isinstance(seg.get("cited_evidences"), list) else []
        if seg.get("anxieties"):
            candidate_specs.append(("dor", "persona", str(seg["anxieties"]).strip(), cited))
        if seg.get("habit_inertia"):
            candidate_specs.append(("objecao", "persona", str(seg["habit_inertia"]).strip(), cited))
    for odi in (fi.get("odi_outcomes") or [])[:2]:
        if isinstance(odi, dict) and odi.get("outcome"):
            cited = odi.get("cited_evidences") if isinstance(odi.get("cited_evidences"), list) else []
            candidate_specs.append(("desejo", "persona", str(odi["outcome"]).strip(), cited))

    # 2. Mercado (Fase P & ERRC)
    if fp.get("commercial_bottleneck"):
        candidate_specs.append(("gargalo_mercado", "mercado", str(fp["commercial_bottleneck"]).strip(), []))
    errc = fs.get("errc_matrix") if isinstance(fs.get("errc_matrix"), dict) else {}
    elim = errc.get("eliminar") if isinstance(errc.get("eliminar"), list) else []
    if elim and str(elim[0]).strip():
        candidate_specs.append(("inimigo_comum", "branding", str(elim[0]).strip(), []))

    # 3. Branding & Posicionamento (Fase S)
    pos_opts = fs.get("positioning_options") if isinstance(fs.get("positioning_options"), list) else []
    if pos_opts and isinstance(pos_opts[0], dict):
        top_p = pos_opts[0]
        cited = top_p.get("cited_evidences") if isinstance(top_p.get("cited_evidences"), list) else []
        if top_p.get("thesis"):
            candidate_specs.append(("posicionamento", "branding", str(top_p["thesis"]).strip(), cited))
        mech = top_p.get("right_to_win") or top_p.get("name")
        if mech:
            candidate_specs.append(("mecanismo_unico", "branding", str(mech).strip(), cited))

    # 4. Estratégia & Proposta de Valor (Fase M)
    verbal = fm.get("verbal_system") if isinstance(fm.get("verbal_system"), dict) else {}
    if verbal.get("value_proposition"):
        candidate_specs.append(("proposta_valor", "estrategia", str(verbal["value_proposition"]).strip(), []))

    # 4.5 Enriquecimento S3 Persona ML (`crenca_limitante` & `nao_dito`)
    persona_v2 = synthesis_result.get("persona") if isinstance(synthesis_result.get("persona"), dict) else {}
    p_identity = persona_v2.get("identity") if isinstance(persona_v2.get("identity"), dict) else {}
    if p_identity.get("limiting_belief"):
        candidate_specs.append(("crenca_limitante", "persona", str(p_identity["limiting_belief"]).strip(), []))
    unspoken_block = persona_v2.get("unspoken") if isinstance(persona_v2.get("unspoken"), dict) else {}
    for un_it in (unspoken_block.get("unspoken_items") or [])[:1]:
        if isinstance(un_it, dict) and un_it.get("thought"):
            u_codes = un_it.get("evidence_codes") if isinstance(un_it.get("evidence_codes"), list) else []
            candidate_specs.append(("nao_dito", "persona", str(un_it["thought"]).strip(), u_codes))

    # 4.6 Enriquecimento S4 Market Intel (`oportunidade_oceano_azul` com prova bilateral Demanda × Oferta)
    market_v2 = synthesis_result.get("market") if isinstance(synthesis_result.get("market"), dict) else {}
    ws_meta_by_text: Dict[str, Dict[str, Any]] = {}
    for ws in (market_v2.get("white_spaces") or [])[:3]:
        if not isinstance(ws, dict) or not ws.get("title"):
            continue
        bp = ws.get("bilateral_proof") if isinstance(ws.get("bilateral_proof"), dict) else {}
        dem_codes = bp.get("demand_evidence_codes") if isinstance(bp.get("demand_evidence_codes"), list) else []
        sup_codes = bp.get("supply_evidence_codes") if isinstance(bp.get("supply_evidence_codes"), list) else []
        bilateral_codes = list(dict.fromkeys([str(c) for c in (dem_codes + sup_codes) if c]))
        ws_txt = f"{ws.get('title', '').strip()} — {ws.get('blue_ocean_angle', '').strip()}".strip(" —")
        norm_ws = " ".join(ws_txt.split()).strip().lower()
        ws_meta_by_text[norm_ws] = {
            "white_space_code": ws.get("code"),
            "gap_score": float(ws.get("gap_score") or 0.0),
            "demand_evidence_codes": dem_codes,
            "supply_evidence_codes": sup_codes,
        }
        candidate_specs.append(("oportunidade_oceano_azul", "mercado", ws_txt, bilateral_codes))

    # 4.7 Enriquecimento S5 Radar Internacional (`arbitragem_internacional` com defasagem de difusão)
    intl_v2 = synthesis_result.get("international") if isinstance(synthesis_result.get("international"), dict) else {}
    for ib in (intl_v2.get("briefs") or [])[:2]:
        if not isinstance(ib, dict) or not ib.get("title"):
            continue
        ib_codes = ib.get("evidence_codes") if isinstance(ib.get("evidence_codes"), list) else []
        ib_txt = (
            f"[Arbitragem {ib.get('origin_market', 'INTL')} · Defasagem ~{ib.get('diffusion_lag_months', 9)}m] "
            f"{ib.get('title', '').strip()} — {ib.get('foreign_mechanism', '').strip()}"
        ).strip(" —")
        norm_ib = " ".join(ib_txt.split()).strip().lower()
        ws_meta_by_text[norm_ib] = {
            "intl_brief_code": ib.get("code"),
            "origin_market": ib.get("origin_market"),
            "diffusion_lag_months": int(ib.get("diffusion_lag_months") or 9),
            "gap_score": float(ib.get("arbitrage_score") or 0.78),
        }
        candidate_specs.append(("arbitragem_internacional", "mercado", ib_txt, [str(c) for c in ib_codes if c]))

    created_claims: List[PrismaClaim] = []
    seen_texts: set[str] = set()
    c_idx = 1

    for kind, pillar, text_val, explicit_codes in candidate_specs:
        norm_txt = " ".join(text_val.split()).strip()
        if len(norm_txt) < 8 or norm_txt.lower() in seen_texts:
            continue
        seen_texts.add(norm_txt.lower())

        matched_pairs = _match_evidences_for_claim(norm_txt, kind, explicit_codes, ev_list)
        n_ev = len(matched_pairs)
        n_src = len({ev.platform for ev, _w in matched_pairs if ev.platform})
        status, conf = _compute_prior_confidence(n_ev, n_src, matched_pairs)

        extra_meta = dict(ws_meta_by_text.get(norm_txt.lower()) or {})
        extra_meta["evidence_codes"] = [ev.code for ev, _w in matched_pairs]
        extra_meta["evidence_classes"] = _claim_evidence_classes(matched_pairs)
        extra_meta["epistemic_level"] = _derive_epistemic_level(
            kind=kind,
            status=status,
            n_ev=n_ev,
            n_src=n_src,
            matched_pairs=matched_pairs,
        )

        claim = PrismaClaim(
            study_id=study.id,
            tenant_id=study.tenant_id,
            code=f"C-{c_idx:02d}",
            kind=kind,
            pillar=pillar,
            text=norm_txt,
            prior_confidence=conf,
            confidence=conf,
            status=status,
            n_evidences=n_ev,
            n_sources=n_src,
            recency_score=1.0,
            red_team_status="pending",
            metadata_json=extra_meta,
        )
        db.add(claim)
        db.flush()

        seen_ev_ids: set[int] = set()
        for ev, weight in matched_pairs:
            if ev.id in seen_ev_ids:
                continue
            seen_ev_ids.add(ev.id)
            cur_cids = list(ev.claim_ids or []) if isinstance(getattr(ev, "claim_ids", None), list) else []
            if claim.code not in cur_cids:
                ev.claim_ids = cur_cids + [claim.code]
            db.add(
                PrismaClaimEvidence(
                    claim_id=claim.id,
                    evidence_id=ev.id,
                    role="support",
                    weight=weight,
                )
            )
        created_claims.append(claim)
        c_idx += 1

    # 5. Hipóteses declaradas pelo cliente ("Sua crença × a evidência")
    tenant = db.query(Tenant).filter(Tenant.id == study.tenant_id).first()
    briefing = db.query(ClientBriefing).filter(ClientBriefing.tenant_id == study.tenant_id).first()
    raw_data = briefing.raw_data if (briefing and isinstance(briefing.raw_data, dict)) else {}
    non_default_bp = extract_non_default_business_profile(raw_data)

    client_beliefs: List[Tuple[str, str]] = []
    if tenant:
        if tenant.falsa_crenca and not is_stock_default_value("false_belief", tenant.falsa_crenca):
            client_beliefs.append(("falsa_crenca", tenant.falsa_crenca))
        if tenant.maior_medo and not is_stock_default_value("core_pain", tenant.maior_medo):
            client_beliefs.append(("maior_medo", tenant.maior_medo))
        if tenant.transformacao_desejada and not is_stock_default_value("core_promise", tenant.transformacao_desejada):
            client_beliefs.append(("transformacao_desejada", tenant.transformacao_desejada))

    for bpf in ("core_pain", "false_belief", "sales_objection"):
        if non_default_bp.get(bpf):
            client_beliefs.append((bpf, str(non_default_bp[bpf])))

    h_idx = 1
    seen_beliefs: set[str] = set()
    for belief_field, belief_text in client_beliefs:
        clean_b = " ".join(str(belief_text).split()).strip()
        if len(clean_b) < 6 or clean_b.lower() in seen_beliefs:
            continue
        seen_beliefs.add(clean_b.lower())

        matched_pairs = _match_evidences_for_claim(clean_b, "client_hypothesis", [], ev_list)
        n_ev = len(matched_pairs)
        n_src = len({ev.platform for ev, _w in matched_pairs if ev.platform})
        status, conf = _compute_prior_confidence(n_ev, n_src, matched_pairs)
        verdict = "confirmed" if status == "accepted" else ("partial" if n_ev >= 1 else "unverified")

        h_claim = PrismaClaim(
            study_id=study.id,
            tenant_id=study.tenant_id,
            code=f"H-{h_idx:02d}",
            kind="client_hypothesis",
            pillar="persona",
            text=f"Hipótese do cliente ({belief_field}): {clean_b}",
            client_belief_text=clean_b,
            verdict=verdict,
            prior_confidence=conf,
            confidence=conf,
            status=status,
            n_evidences=n_ev,
            n_sources=n_src,
            recency_score=1.0,
            red_team_status="pending",
            metadata_json={
                "belief_field": belief_field,
                "evidence_codes": [ev.code for ev, _w in matched_pairs],
                "evidence_classes": _claim_evidence_classes(matched_pairs),
                "epistemic_level": _derive_epistemic_level(
                    kind="client_hypothesis",
                    status=status,
                    n_ev=n_ev,
                    n_src=n_src,
                    matched_pairs=matched_pairs,
                ),
            },
        )
        db.add(h_claim)
        db.flush()
        for ev, weight in matched_pairs:
            db.add(
                PrismaClaimEvidence(
                    claim_id=h_claim.id,
                    evidence_id=ev.id,
                    role="support",
                    weight=weight,
                )
            )
        created_claims.append(h_claim)
        h_idx += 1

    # 6. Monta ConfidenceReportSchema
    distinct_sources = {ev.platform for ev in ev_list if ev.platform}
    collector_runs = (synthesis_result.get("stats") or {}).get("collector_runs") or []
    cov_vals = [float(r.get("coverage") or 0.0) for r in collector_runs if r.get("status") != "skipped"]
    collector_cov = round(sum(cov_vals) / len(cov_vals), 3) if cov_vals else (1.0 if ev_list else 0.0)

    limitations: List[str] = []
    if len(distinct_sources) < 2:
        limitations.append("Menos de 2 fontes independentes coletadas; claims permanecem como hipóteses.")
    if len(ev_list) < 15:
        limitations.append("Amostra reduzida de sinais (<15); recomenda-se executar profundidade 'profundo'.")
    for r in collector_runs:
        r_status = r.get("status")
        deg = r.get("degradation_reason")
        if r_status in ("error", "skipped"):
            limitations.append(f"Fonte '{r.get('source')}': {r_status} ({r.get('error') or deg or 'sem detalhes'}).")
        elif r_status == "degraded" or deg:
            limitations.append(
                f"Fonte '{r.get('source')}' operou em modo degradado público ({deg or 'fallback indexado'})."
            )

    apify_budget = (synthesis_result.get("stats") or {}).get("apify_budget") or {}
    if apify_budget and not apify_budget.get("apify_configured", True):
        limitations.append("APIFY_TOKEN ausente: redes sociais analisadas exclusivamente via busca pública indexada.")
    elif apify_budget and float(apify_budget.get("remaining_monthly_usd", 5.0)) <= 0.05:
        limitations.append("Cota gratuita mensal do Apify esgotada; coleta social degradada para índice público.")

    accepted_cnt = sum(1 for c in created_claims if c.status == "accepted")
    hyp_cnt = sum(1 for c in created_claims if c.status == "hypothesis")
    client_h_cnt = sum(1 for c in created_claims if c.kind == "client_hypothesis")
    avg_conf = (
        round(sum(c.confidence for c in created_claims) / len(created_claims), 4)
        if created_claims
        else 0.0
    )

    persona_val = ((synthesis_result.get("persona") or {}).get("validation") or {})
    split_half_val = persona_val.get("split_half")
    specificity_val = persona_val.get("specificity_score")
    if split_half_val is not None and float(split_half_val) < 0.85:
        limitations.append(
            f"Confiabilidade split-half ({float(split_half_val):.2f}) abaixo da meta (0.85); recomenda-se ampliar coleta para estabilizar clusters."
        )
    if specificity_val is not None and float(specificity_val) < 0.85:
        limitations.append(
            f"Especificidade discriminante ({float(specificity_val):.2f}) abaixo da meta (0.85); refine palavras-chave específicas do nicho."
        )

    report = ConfidenceReportSchema(
        schema_version=2,
        total_claims=len(created_claims),
        accepted_claims=accepted_cnt,
        hypothesis_claims=hyp_cnt,
        client_hypotheses_tested=client_h_cnt,
        avg_claim_confidence=avg_conf,
        evidence_count=len(ev_list),
        independent_sources_count=len(distinct_sources),
        saturation_reached=len(ev_list) >= 40 and len(distinct_sources) >= 2,
        split_half=round(float(split_half_val), 4) if split_half_val is not None else None,
        specificity_score=round(float(specificity_val), 4) if specificity_val is not None else None,
        collector_coverage=collector_cov,
        limitations=limitations,
    ).model_dump()

    db.flush()
    return created_claims, report


def serialize_claims_for_study(db: Session, study_id: int) -> List[Dict[str, Any]]:
    """Serializa os `PrismaClaim`s de um estudo no formato `ClaimSummarySchema`."""
    if db.bind is not None:
        ensure_prisma_v3_s1_schema(db.bind)

    rows = (
        db.query(PrismaClaim)
        .filter(PrismaClaim.study_id == study_id)
        .order_by(PrismaClaim.id.asc())
        .all()
    )
    out: List[Dict[str, Any]] = []
    for r in rows:
        meta = r.metadata_json or {}
        ev_codes = meta.get("evidence_codes") or []
        cnt_codes = meta.get("counter_evidence_codes") or []
        out.append(
            ClaimSummarySchema(
                id=r.id,
                code=r.code,
                kind=r.kind,
                pillar=r.pillar,
                text=r.text,
                client_belief_text=r.client_belief_text,
                verdict=r.verdict,
                confidence=round(float(r.confidence or 0.0), 4),
                status=r.status if r.status in ("accepted", "hypothesis", "rejected") else "hypothesis",
                n_evidences=int(r.n_evidences or 0),
                n_sources=int(r.n_sources or 0),
                evidence_codes=list(ev_codes),
                counter_evidence_codes=list(cnt_codes),
                red_team_status=r.red_team_status or "pending",
                human_verdict=getattr(r, "human_verdict", None),
                epistemic_level=str(
                    meta.get("epistemic_level")
                    or (
                        "E5_unknown"
                        if int(r.n_evidences or 0) == 0
                        else ("E2_corroborated" if r.status == "accepted" and int(r.n_sources or 0) >= 2 else "E4_hypothesis")
                    )
                ),
                evidence_classes=list(meta.get("evidence_classes") or []),
            ).model_dump()
        )
    return out


def select_claims_for_studio_piece(
    db: Session,
    tenant_id: int,
    *,
    pillar: str = "",
    role_family: str = "brand",
    topic_hint: str = "",
    limit: int = 2,
) -> List[str]:
    """
    Seleciona os códigos de claims (`C-01`, `H-01`...) do último estudo concluído do tenant
    mais aderentes ao pilar/objetivo da peça do Estúdio, para rastrear qual tese o conteúdo testa.
    """
    from modules.prisma_engine.dossier_store import get_latest_dossier

    if db.bind is not None:
        ensure_prisma_v3_s1_schema(db.bind)

    study = get_latest_dossier(db, tenant_id, only_completed=True)
    if not study:
        return []

    claims = (
        db.query(PrismaClaim)
        .filter(PrismaClaim.study_id == study.id, PrismaClaim.kind != "client_hypothesis")
        .order_by(PrismaClaim.confidence.desc(), PrismaClaim.id.asc())
        .all()
    )
    if not claims:
        return []

    pillar_low = (pillar or "").lower()
    hint_toks = _norm_tokens(f"{pillar} {topic_hint}")

    preferred_kinds = set()
    if any(k in pillar_low for k in ("mito", "inimigo", "cren")):
        preferred_kinds.update({"inimigo_comum", "objecao"})
    elif any(k in pillar_low for k in ("mecanismo", "autoridade", "bastidor")):
        preferred_kinds.update({"mecanismo_unico", "posicionamento"})
    elif role_family == "activation" or any(k in pillar_low for k in ("convers", "oferta", "venda", "diagn")):
        preferred_kinds.update({"proposta_valor", "objecao", "desejo"})
    else:
        preferred_kinds.update({"dor", "desejo", "gargalo_mercado"})

    scored: List[Tuple[float, PrismaClaim]] = []
    for c in claims:
        c_toks = _norm_tokens(c.text)
        overlap = len(hint_toks & c_toks)
        kind_bonus = 0.4 if c.kind in preferred_kinds else 0.0
        status_bonus = 0.2 if c.status == "accepted" else 0.0
        score = float(c.confidence or 0.5) + kind_bonus + status_bonus + min(0.3, overlap * 0.1)
        scored.append((score, c))

    scored.sort(key=lambda pair: pair[0], reverse=True)
    return [c.code for _sc, c in scored[: max(1, limit)]]


def record_claim_telemetry_feedback(
    db: Session,
    *,
    tenant_id: int,
    claim_refs: Sequence[Any],
    metric: str,
    value: float,
    baseline_value: float = 0.0,
    content_asset_id: Optional[int] = None,
    plan_item_id: Optional[int] = None,
    source: str = "studio_telemetry",
    observation_window: str = "post_snapshot",
    dedupe_key: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """
    Registra feedback empírico pós-publicação (`PrismaClaimFeedback`) e atualiza a confiança posterior
    dos claims vinculados via atualização em log-odds (Bayesiana discreta).
    Aceita tanto códigos (`"C-01"`) quanto IDs inteiros em `claim_refs`.
    """
    if not claim_refs:
        return []
    if db.bind is not None:
        ensure_prisma_v3_s1_schema(db.bind)

    from modules.prisma_engine.dossier_store import get_latest_dossier

    latest_study = get_latest_dossier(db, tenant_id, only_completed=True)
    study_id_filter = latest_study.id if latest_study else None

    codes = [str(r).strip().upper() for r in claim_refs if isinstance(r, str) and not str(r).strip().isdigit()]
    int_ids = [int(r) for r in claim_refs if isinstance(r, int) or (isinstance(r, str) and str(r).strip().isdigit())]

    matched_claims: List[PrismaClaim] = []
    if int_ids:
        matched_claims.extend(
            db.query(PrismaClaim)
            .filter(PrismaClaim.tenant_id == tenant_id, PrismaClaim.id.in_(int_ids))
            .all()
        )
    if codes:
        q = db.query(PrismaClaim).filter(PrismaClaim.tenant_id == tenant_id, PrismaClaim.code.in_(codes))
        if study_id_filter is not None:
            q = q.filter(PrismaClaim.study_id == study_id_filter)
        matched_claims.extend(q.all())

    # Deduplica objetos PrismaClaim mantendo ordem
    unique_claims: Dict[int, PrismaClaim] = {c.id: c for c in matched_claims}
    if not unique_claims:
        return []

    # Calcula delta em log-odds
    val_f = float(value or 0.0)
    base_f = float(baseline_value or 0.0)
    if base_f > 0.0:
        rel_lift = (val_f - base_f) / max(base_f, 1.0)
        delta_logit = max(-0.45, min(0.45, 0.35 * rel_lift))
    else:
        if val_f >= 20.0:
            delta_logit = 0.32
        elif val_f >= 5.0:
            delta_logit = 0.20
        elif val_f > 0.0:
            delta_logit = 0.12
        else:
            delta_logit = -0.12

    updates: List[Dict[str, Any]] = []
    touched_study_ids: set[int] = set()

    for claim in unique_claims.values():
        per_claim_dedupe = f"{dedupe_key}:{claim.id}" if dedupe_key else None
        if per_claim_dedupe:
            already = (
                db.query(PrismaClaimFeedback.id)
                .filter(
                    PrismaClaimFeedback.claim_id == claim.id,
                    PrismaClaimFeedback.dedupe_key == per_claim_dedupe,
                )
                .first()
            )
            if already:
                continue

        old_conf = float(claim.confidence or claim.prior_confidence or 0.5)
        new_conf = round(_sigmoid(_logit(old_conf) + delta_logit), 4)
        new_conf = min(0.99, max(0.05, new_conf))
        conf_delta = round(new_conf - old_conf, 4)

        claim.confidence = new_conf
        if new_conf >= 0.75 and claim.n_evidences >= 3 and claim.n_sources >= 2:
            claim.status = "accepted"
        elif new_conf <= 0.18:
            claim.status = "rejected"
        claim.updated_at = datetime.now(timezone.utc)

        fb = PrismaClaimFeedback(
            claim_id=claim.id,
            tenant_id=tenant_id,
            content_asset_id=content_asset_id,
            plan_item_id=plan_item_id,
            source=source,
            metric=metric,
            value=val_f,
            baseline_value=base_f,
            confidence_delta=conf_delta,
            observation_window=observation_window,
            dedupe_key=per_claim_dedupe,
        )
        db.add(fb)
        touched_study_ids.add(claim.study_id)
        updates.append({
            "claim_id": claim.id,
            "code": claim.code,
            "old_confidence": old_conf,
            "new_confidence": new_conf,
            "confidence_delta": conf_delta,
            "status": claim.status,
        })

    db.flush()

    # Sincroniza o espelho em `study.synthesis_result["claims"]` para leitura imediata na API/UI
    for st_id in touched_study_ids:
        st = db.query(PersonaStudy).filter(PersonaStudy.id == st_id).first()
        if st and isinstance(st.synthesis_result, dict):
            res_copy = dict(st.synthesis_result)
            serialized = serialize_claims_for_study(db, st_id)
            res_copy["claims"] = serialized
            if isinstance(res_copy.get("confidence_report"), dict) and serialized:
                cr = dict(res_copy["confidence_report"])
                cr["avg_claim_confidence"] = round(
                    sum(c["confidence"] for c in serialized) / len(serialized), 4
                )
                cr["accepted_claims"] = sum(1 for c in serialized if c["status"] == "accepted")
                cr["hypothesis_claims"] = sum(1 for c in serialized if c["status"] == "hypothesis")
                res_copy["confidence_report"] = cr
                st.confidence_report = cr
            st.synthesis_result = res_copy

    db.flush()
    return updates
