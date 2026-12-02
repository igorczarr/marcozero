"""
MARCO ZERO — Integração PRISMA -> Meu Negócio via Propostas Auditáveis (`suggestions.py`).

Regra de ouro:
- O PRISMA NUNCA sobrescreve silenciosamente um campo `declared` pelo cliente em `Meu Negócio`.
- Gera registros em `prisma_suggestions` vinculados aos `claim_ids` e `evidence_codes` do estudo.
- O cliente decide:
  - `accept`: aplica o valor proposto em `business_profile` com `source = "prisma_accepted"`.
  - `edit`: aplica o valor ajustado pelo cliente com `source = "declared"`.
  - `reject`: descarta a proposta mantendo `business_profile` intacto.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Sequence, Tuple

from sqlalchemy.orm import Session

from database.marco_zero_models import PrismaClaim, PrismaSuggestion
from database.models import ClientBriefing, PersonaStudy, Tenant, User
from modules.prisma_engine.dossier_store import get_latest_dossier
from modules.prisma_engine.provenance import resolve_business_profile_with_provenance
from modules.prisma_engine.schema_init import ensure_prisma_v3_s1_schema

FIELD_LABELS: Dict[str, str] = {
    "core_pain": "Dor Central da Persona",
    "core_desire": "Desejo / Resultado Esperado",
    "sales_objection": "Principal Objeção de Compra",
    "false_belief": "Crença Limitante do Público",
    "daily_symptoms": "Sintomas Cotidianos da Persona",
    "target_buyer_role": "Papel do Comprador Ideal",
    "demographics": "Perfil Demográfico & Comportamental",
    "common_enemy": "Inimigo Comum da Categoria",
    "unique_mechanism": "Mecanismo Único da Oferta",
    "core_promise": "Promessa Central de Valor",
    "tone_of_voice": "Tom de Voz da Marca",
    "brand_archetype": "Arquétipo Primário da Marca (Primal Branding)",
    "forbidden_terms": "Termos Proibidos & Guardrails Verbais",
    "editorial_pillars": "Pilares Editoriais da Marca",
    "persona_lexicon": "Léxico Distintivo da Persona (Monroe Log-Odds)",
    "subpersonas_summary": "Sub-Personas Latentes (HDBSCAN + c-TF-IDF)",
}


def _extract_tone_str(verbal_system: Dict[str, Any]) -> str:
    if not isinstance(verbal_system, dict):
        return ""
    raw_tone = verbal_system.get("voice_tone") or verbal_system.get("tone_of_voice")
    if isinstance(raw_tone, str) and raw_tone.strip():
        return raw_tone.strip()
    if isinstance(raw_tone, dict):
        adjs = raw_tone.get("adjectives")
        if isinstance(adjs, list) and adjs:
            return ", ".join(str(a).strip() for a in adjs if str(a).strip())
    return ""


def apply_prisma_to_business_memory(
    db: Session,
    *,
    study: PersonaStudy,
    synthesis_result: Dict[str, Any],
    claims: Optional[Sequence[PrismaClaim]] = None,
) -> List[PrismaSuggestion]:
    """
    Extrai propostas do estudo PRISMA para `Meu Negócio` e persiste em `prisma_suggestions`.
    Idempotente por `(study_id, field)` enquanto `status == 'pending'`.
    """
    if db.bind is not None:
        ensure_prisma_v3_s1_schema(db.bind)

    tenant = db.query(Tenant).filter(Tenant.id == study.tenant_id).first()
    if not tenant:
        return []
    owner = db.query(User).filter(User.id == tenant.owner_id).first()
    briefing = db.query(ClientBriefing).filter(ClientBriefing.tenant_id == tenant.id).first()
    raw_data = briefing.raw_data if (briefing and isinstance(briefing.raw_data, dict)) else {}

    current_vals, current_meta = resolve_business_profile_with_provenance(
        tenant=tenant,
        current_user=owner,
        raw_data=raw_data,
        linkpage_data=tenant.linkpage_data if isinstance(tenant.linkpage_data, dict) else {},
    )

    claim_rows: List[PrismaClaim] = (
        list(claims)
        if claims is not None
        else db.query(PrismaClaim).filter(PrismaClaim.study_id == study.id).all()
    )
    claims_by_kind: Dict[str, List[PrismaClaim]] = {}
    for c in claim_rows:
        claims_by_kind.setdefault(c.kind, []).append(c)

    fi = synthesis_result.get("fase_i") or {}
    fs = synthesis_result.get("fase_s") or {}
    fm = synthesis_result.get("fase_m") or {}
    persona_v2 = synthesis_result.get("persona") if isinstance(synthesis_result.get("persona"), dict) else {}
    market_v2 = synthesis_result.get("market") if isinstance(synthesis_result.get("market"), dict) else {}
    p_identity = persona_v2.get("identity") if isinstance(persona_v2.get("identity"), dict) else {}
    p_lexicon = persona_v2.get("lexicon") if isinstance(persona_v2.get("lexicon"), list) else []
    p_subs = persona_v2.get("subpersonas") if isinstance(persona_v2.get("subpersonas"), list) else []
    m_ws = market_v2.get("white_spaces") if isinstance(market_v2.get("white_spaces"), list) else []
    top_ws = m_ws[0] if m_ws and isinstance(m_ws[0], dict) else {}

    segs = fi.get("segments") if isinstance(fi.get("segments"), list) else []
    first_seg = segs[0] if segs and isinstance(segs[0], dict) else {}
    odis = fi.get("odi_outcomes") if isinstance(fi.get("odi_outcomes"), list) else []
    first_odi = odis[0] if odis and isinstance(odis[0], dict) else {}
    pos_opts = fs.get("positioning_options") if isinstance(fs.get("positioning_options"), list) else []
    top_pos = pos_opts[0] if pos_opts and isinstance(pos_opts[0], dict) else {}
    errc = fs.get("errc_matrix") if isinstance(fs.get("errc_matrix"), dict) else {}
    elim_list = errc.get("eliminar") if isinstance(errc.get("eliminar"), list) else []
    verbal = fm.get("verbal_system") if isinstance(fm.get("verbal_system"), dict) else {}
    brand_sys = synthesis_result.get("brand_system") if isinstance(synthesis_result.get("brand_system"), dict) else {}

    lex_preview = ", ".join(
        f"{x.get('term')} (z={x.get('z_score')})"
        for x in p_lexicon[:10]
        if isinstance(x, dict) and x.get("term")
    )
    subs_preview = " | ".join(
        f"{s.get('segment_name')} ({s.get('share_pct', 0)}% · {', '.join((s.get('c_tfidf_keywords') or [])[:3])})"
        for s in (p_subs or segs)[:3]
        if isinstance(s, dict) and s.get("segment_name")
    )
    forb_preview = ", ".join(str(t) for t in (brand_sys.get("forbidden_terms") or [])[:10] if str(t).strip())
    pillars_preview = " | ".join(str(p) for p in (brand_sys.get("editorial_pillars") or [])[:5] if str(p).strip())

    # (field, proposed_text, claim_kind, rationale)
    proposals_spec: List[Tuple[str, str, str, str]] = [
        (
            "core_pain",
            str(first_seg.get("anxieties") or p_identity.get("core_pain") or "").strip(),
            "dor",
            "Extraído das tensões e ansiedades dominantes identificadas na Fase I / Persona ML do PRISMA.",
        ),
        (
            "core_desire",
            str(first_odi.get("outcome") or first_seg.get("job_emotional") or "").strip(),
            "desejo",
            "Resultado prioritário subatendido identificado no mapeamento ODI quantitativo do PRISMA.",
        ),
        (
            "sales_objection",
            str(first_seg.get("habit_inertia") or p_identity.get("primary_objection") or "").strip(),
            "objecao",
            "Força de inércia/objeção recorrente que trava a decisão de troca na categoria.",
        ),
        (
            "false_belief",
            str(p_identity.get("limiting_belief") or (fi.get("forces_of_progress") or {}).get("anxiety") or "").strip(),
            "crenca_limitante",
            "Crença limitante e racionalização não-dita minerada pelo motor antropológico Persona ML (S3).",
        ),
        (
            "daily_symptoms",
            str(p_identity.get("daily_symptoms") or first_seg.get("trigger_event") or "").strip(),
            "dor",
            "Sintomas cotidianos e gatilhos emocionais observados nos relatos reais do público (S3).",
        ),
        (
            "target_buyer_role",
            str(p_identity.get("target_buyer_role") or "").strip(),
            "dor",
            "Papel decisório inferido do segmento dominante de maior poder de compra × intensidade de dor (S3).",
        ),
        (
            "demographics",
            str(p_identity.get("demographics_inferred") or "").strip(),
            "dor",
            "Recorte demográfico e comportamental compatível com o vocabulário e poder de compra observados (S3).",
        ),
        (
            "common_enemy",
            str((market_v2.get("errc") or {}).get("eliminar", [None])[0] or (elim_list[0] if elim_list else "")).strip(),
            "inimigo_comum",
            "Prática saturada do Oceano Vermelho quantificada na matriz ERRC+ (S4) para contraste imediato.",
        ),
        (
            "unique_mechanism",
            str(top_ws.get("blue_ocean_angle") or top_pos.get("right_to_win") or top_pos.get("name") or "").strip(),
            "oportunidade_oceano_azul" if top_ws.get("blue_ocean_angle") else "mecanismo_unico",
            "Ângulo de Oceano Azul com prova bilateral (Demanda × Oferta) descoberto no Gap-Field do PRISMA (S4).",
        ),
        (
            "core_promise",
            str(top_pos.get("thesis") or verbal.get("value_proposition") or "").strip(),
            "posicionamento" if top_pos.get("thesis") else "proposta_valor",
            "Tese central de posicionamento ancorada no maior espaço em branco de mercado e Sistema Verbal.",
        ),
        (
            "tone_of_voice",
            _extract_tone_str(verbal) or str(brand_sys.get("tone_of_voice") or (persona_v2.get("status_vocabulary") or {}).get("recommended_authority_posture") or "").strip(),
            "proposta_valor",
            "Diretriz verbal calibrada pelo vocabulário de status e psicometria da persona.",
        ),
        (
            "brand_archetype",
            str(brand_sys.get("primary_archetype") or "").strip(),
            "posicionamento",
            "Arquétipo Primal Branding calibrado pela postura de autoridade e expectativa da categoria (S6).",
        ),
        (
            "forbidden_terms",
            forb_preview,
            "inimigo_comum",
            "Guardrails verbais verificáveis do Brand Guard (termos vetados, clichês de IA e conformidade regulatória — S6).",
        ),
        (
            "editorial_pillars",
            pillars_preview,
            "posicionamento",
            "Pilares editoriais derivados dos territórios de maior oportunidade e mecanismo único da marca (S6).",
        ),
        (
            "persona_lexicon",
            lex_preview,
            "dor",
            "Palavras e expressões estatisticamente exclusivas desta persona (Monroe Log-Odds Ratio — S3).",
        ),
        (
            "subpersonas_summary",
            subs_preview,
            "dor",
            "Segmentos latentes descobertos via HDBSCAN + c-TF-IDF ponderados por poder de compra e dor (S3).",
        ),
    ]

    # Remove sugestões ainda pendentes de estudos anteriores para não acumular duplicatas obsoletas
    db.query(PrismaSuggestion).filter(
        PrismaSuggestion.tenant_id == tenant.id,
        PrismaSuggestion.status == "pending",
    ).delete(synchronize_session=False)
    db.flush()

    created: List[PrismaSuggestion] = []
    for field, proposed, c_kind, rationale in proposals_spec:
        if len(proposed) < 5:
            continue

        cur_val = str(current_vals.get(field) or "").strip()
        cur_src = (current_meta.get(field) or {}).get("source", "default")

        # Se o cliente já declarou exatamente o mesmo texto, não cria sugestão redundante
        if cur_src in ("declared", "prisma_accepted") and cur_val.lower() == proposed.lower():
            continue

        linked_claims = claims_by_kind.get(c_kind, [])
        c_codes = [c.code for c in linked_claims]
        ev_codes: List[str] = []
        for c in linked_claims:
            for ec in (c.metadata_json or {}).get("evidence_codes") or []:
                if ec not in ev_codes:
                    ev_codes.append(ec)
        conf = round(float(linked_claims[0].confidence), 4) if linked_claims else 0.55
        if any((c.red_team_status or "") == "challenged" for c in linked_claims):
            rt_status = "challenged"
        elif any((c.red_team_status or "") == "survived" for c in linked_claims):
            rt_status = "survived"
        else:
            rt_status = "pending"

        sug = PrismaSuggestion(
            tenant_id=tenant.id,
            study_id=study.id,
            field=field,
            field_label=FIELD_LABELS.get(field, field),
            current_value=cur_val if cur_src != "default" else None,
            proposed_value=proposed,
            rationale=rationale,
            claim_ids=c_codes,
            evidence_codes=ev_codes[:8],
            confidence=conf,
            red_team_status=rt_status,
            status="pending",
        )
        db.add(sug)
        created.append(sug)

    db.commit()
    for s in created:
        db.refresh(s)
    return created


def serialize_suggestion(s: PrismaSuggestion) -> Dict[str, Any]:
    return {
        "id": s.id,
        "study_id": s.study_id,
        "field": s.field,
        "field_label": s.field_label,
        "current_value": s.current_value,
        "proposed_value": s.proposed_value,
        "final_value": s.final_value,
        "rationale": s.rationale,
        "claim_ids": s.claim_ids or [],
        "evidence_codes": s.evidence_codes or [],
        "confidence": round(float(s.confidence or 0.5), 4),
        "red_team_status": getattr(s, "red_team_status", None) or "pending",
        "status": s.status,
        "decided_at": s.decided_at.isoformat() if s.decided_at else None,
        "created_at": s.created_at.isoformat() if s.created_at else None,
    }


def list_prisma_suggestions(
    db: Session,
    tenant_id: int,
    *,
    status_filter: Optional[str] = None,
) -> List[Dict[str, Any]]:
    if db.bind is not None:
        ensure_prisma_v3_s1_schema(db.bind)

    q = db.query(PrismaSuggestion).filter(PrismaSuggestion.tenant_id == tenant_id)
    if status_filter:
        q = q.filter(PrismaSuggestion.status == status_filter)
    rows = q.order_by(PrismaSuggestion.confidence.desc(), PrismaSuggestion.id.asc()).all()
    return [serialize_suggestion(r) for r in rows]


def decide_prisma_suggestion(
    db: Session,
    *,
    tenant: Tenant,
    suggestion_id: int,
    action: str,
    edited_value: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Aplica a decisão do cliente (`accept` | `edit` | `reject`) sobre uma proposta do PRISMA.
    - `accept`: grava em `business_profile` com `source = "prisma_accepted"` (sem marcar estudo como `stale`).
    - `edit`: grava o valor editado com `source = "declared"`.
    - `reject`: marca como `rejected` sem alterar `business_profile`.
    """
    if db.bind is not None:
        ensure_prisma_v3_s1_schema(db.bind)

    norm_action = (action or "").strip().lower()
    if norm_action not in ("accept", "edit", "reject"):
        raise ValueError("Ação inválida. Use 'accept', 'edit' ou 'reject'.")

    sug = (
        db.query(PrismaSuggestion)
        .filter(PrismaSuggestion.id == suggestion_id, PrismaSuggestion.tenant_id == tenant.id)
        .first()
    )
    if not sug:
        raise LookupError("Proposta do PRISMA não encontrada.")

    now = datetime.now(timezone.utc)
    now_iso = now.isoformat()

    if norm_action == "reject":
        sug.status = "rejected"
        sug.decided_at = now
        db.commit()
        db.refresh(sug)
        return {
            "success": True,
            "action": "reject",
            "suggestion": serialize_suggestion(sug),
        }

    chosen_val = (
        str(edited_value or "").strip()
        if norm_action == "edit"
        else str(sug.proposed_value or "").strip()
    )
    if not chosen_val:
        raise ValueError("O valor final não pode ser vazio.")

    target_source = "prisma_accepted" if norm_action == "accept" else "declared"
    sug.status = "accepted" if norm_action == "accept" else "edited"
    sug.final_value = chosen_val
    sug.decided_at = now

    briefing = db.query(ClientBriefing).filter(ClientBriefing.tenant_id == tenant.id).first()
    if not briefing:
        briefing = ClientBriefing(tenant_id=tenant.id, raw_data={}, answers={})
        db.add(briefing)
        db.flush()

    raw = dict(briefing.raw_data or {})
    bp = dict(raw.get("business_profile") or {})
    meta = dict(raw.get("business_profile_meta") or {})

    field = sug.field
    if field == "editorial_pillars":
        parsed_pillars = [p.strip() for p in chosen_val.replace("\n", "|").split("|") if p.strip()]
        if len(parsed_pillars) == 1 and "," in parsed_pillars[0]:
            parsed_pillars = [p.strip() for p in parsed_pillars[0].split(",") if p.strip()]
        bp[field] = parsed_pillars
    else:
        bp[field] = chosen_val
    meta[field] = {
        "source": target_source,
        "status": "preenchido",
        "updated_at": now_iso,
        "study_id": sug.study_id,
        "claim_ids": list(sug.claim_ids or []),
        "red_team_status": getattr(sug, "red_team_status", None) or "pending",
        "suggestion_id": sug.id,
    }
    raw["business_profile"] = bp
    raw["business_profile_meta"] = meta
    raw["last_prisma_suggestion_applied_at"] = now_iso
    if norm_action == "edit":
        raw["business_profile_updated_at"] = now_iso

    # Espelha nos campos canônicos equivalentes para propagação imediata ao DNA do Estúdio, BrandEquity e StrategicMap
    from database.models import BrandEquity
    be = db.query(BrandEquity).filter(BrandEquity.tenant_id == tenant.id).first()

    if field == "core_pain":
        tenant.maior_medo = chosen_val
        raw["voice_objections"] = chosen_val
    elif field == "core_desire":
        if not tenant.transformacao_desejada:
            tenant.transformacao_desejada = chosen_val
    elif field == "core_promise":
        tenant.transformacao_desejada = chosen_val
        raw["problem_solved"] = chosen_val
    elif field == "false_belief":
        tenant.falsa_crenca = chosen_val
        raw["voice_common_complaint"] = chosen_val
    elif field == "unique_mechanism":
        raw["differentiation"] = chosen_val
    elif field == "common_enemy":
        raw["attention_thief"] = chosen_val
        if be:
            be.mimetic_rival = chosen_val[:240]
    elif field == "tone_of_voice":
        raw["current_tone"] = chosen_val
        if be:
            be.tone_of_voice = chosen_val[:220]
    elif field == "brand_archetype":
        raw["brand_archetype"] = chosen_val
        if be:
            be.archetype = chosen_val[:80]
    elif field == "forbidden_terms":
        raw["forbidden_terms"] = chosen_val
        if be:
            be.lexicon_taboo = [t.strip() for t in chosen_val.split(",") if t.strip()][:20]
    elif field == "editorial_pillars":
        raw["editorial_pillars"] = bp["editorial_pillars"]
    elif field == "target_buyer_role":
        raw["buyer_occupation"] = chosen_val
    elif field == "persona_lexicon":
        raw["persona_lexicon"] = chosen_val
    elif field == "subpersonas_summary":
        tenant.personas = [s.strip() for s in chosen_val.split("|") if s.strip()]

    briefing.raw_data = raw
    db.commit()
    db.refresh(sug)

    return {
        "success": True,
        "action": norm_action,
        "field": field,
        "applied_value": chosen_val,
        "provenance_source": target_source,
        "suggestion": serialize_suggestion(sug),
    }


def get_tenant_prisma_memory_status(db: Session, tenant: Tenant) -> Dict[str, Any]:
    """Resumo de estado do PRISMA para `GET /api/business-memory`."""
    if db.bind is not None:
        ensure_prisma_v3_s1_schema(db.bind)

    study = get_latest_dossier(db, tenant.id, only_completed=True)
    pending_count = (
        db.query(PrismaSuggestion)
        .filter(PrismaSuggestion.tenant_id == tenant.id, PrismaSuggestion.status == "pending")
        .count()
    )
    if not study:
        return {
            "status": "not_started",
            "study_id": None,
            "confidence": 0.0,
            "last_study_at": None,
            "stale": False,
            "pending_suggestions": pending_count,
        }

    briefing = db.query(ClientBriefing).filter(ClientBriefing.tenant_id == tenant.id).first()
    raw = briefing.raw_data if (briefing and isinstance(briefing.raw_data, dict)) else {}
    stale = False
    bp_upd = raw.get("business_profile_updated_at")
    st_dt = study.completed_at or study.created_at
    if bp_upd and st_dt:
        try:
            bp_dt = datetime.fromisoformat(str(bp_upd).replace("Z", "+00:00"))
            if bp_dt.tzinfo is None:
                bp_dt = bp_dt.replace(tzinfo=timezone.utc)
            if st_dt.tzinfo is None:
                st_dt = st_dt.replace(tzinfo=timezone.utc)
            stale = bp_dt > st_dt
        except Exception:
            stale = False

    conf_rep = study.confidence_report or (study.synthesis_result or {}).get("confidence_report") or {}
    stale_fields = list(raw.get("prisma_stale_changed_fields") or []) if stale else []
    return {
        "status": study.status,
        "study_id": study.id,
        "schema_version": study.schema_version or (study.synthesis_result or {}).get("schema_version") or 1,
        "depth": study.depth_tier or (study.platforms_config or {}).get("depth") or "essencial",
        "human_review_status": getattr(study, "human_review_status", None) or "automated",
        "confidence": round(float(conf_rep.get("avg_claim_confidence") or 0.0), 4),
        "accepted_claims": int(conf_rep.get("accepted_claims") or 0),
        "total_claims": int(conf_rep.get("total_claims") or 0),
        "red_team_survival_rate": conf_rep.get("red_team_survival_rate"),
        "krippendorff_alpha": conf_rep.get("krippendorff_alpha"),
        "last_study_at": st_dt.isoformat() if st_dt else None,
        "stale": stale,
        "stale_changed_fields": stale_fields,
        "pending_suggestions": pending_count,
    }
