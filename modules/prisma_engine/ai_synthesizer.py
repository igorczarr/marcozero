"""
PRISMA 2.1 — Camada 4: AI Synthesis Plane & Auditor Epistemológico Pós-IA (`ai_synthesizer.py`).

Separa a inteligência da redação: a IA recebe um `StudyBundleV21` pré-auditado (nunca 10k
registros brutos), produz saída validada por Pydantic/JSON Schema e passa por auditoria
determinística que bloqueia códigos alucinados e rebaixa alegações superestimadas.
"""
from __future__ import annotations

import json
import os
import re
import time
from typing import Any, Dict, List, Optional, Sequence

import httpx
from openai import OpenAI

from modules.prisma_engine.contracts_v21 import (
    AttributedItemV21,
    BehavioralSegmentV21,
    BundleClaimItemV21,
    BundleEvidenceItemV21,
    BuyingCircumstanceV21,
    CommercialHypothesisV21,
    CurrentAlternativeV21,
    DomainIIHumanIntelligenceOutputV21,
    LanguageArchitectureV21,
    NeedItemV21,
    PainsTriadV21,
    PrimaryValidationPlanV21,
    SegmentJTBDV21,
    SelectionCriterionV21,
    StudyBundleV21,
    SwitchingBarrierV21,
    SynthesisAuditReportV21,
    TraceableObjectionV21,
)
from modules.prisma_engine.voc_classifier import classify_objection_eligibility

PRISMA_2_1_SYSTEM_PROMPT = """Você é o Sintetizador Analítico PRISMA 2.1 (VRTICE · Marco Zero).
MISSÃO: Transformar o StudyBundleV21 validado em inteligência profunda e rastreável para o Domínio II (Human & Customer Intelligence), preenchendo integralmente os 12 entregáveis do schema JSON.

REGRAS EPISTEMOLÓGICAS INEGOCIÁVEIS:
1. Utilize sempre "Estudo Estratégico" ou "Strategic Intelligence Book"; é PROIBIDO usar o termo legado iniciado por "doss..." em qualquer campo (ADR-04).
2. CITE EXCLUSIVAMENTE códigos [E0xx] presentes em `eligible_evidences`. Jamais invente códigos ou estatísticas.
3. DISTINÇÃO DE PLANOS VoC: avaliações de uso pós-adoção (`insatisfacao`, `pos_compra`, `experiencia`) NÃO são evidência direta de intenção de compra B2B; rotule objeções derivadas delas como `inferred_from_usage_friction` (`E3_inferred`).
4. BENCHMARKS ADJACENTES (`adjacent_benchmarks`) servem apenas como hipótese contextual de UX/suporte (`adjacent_benchmark_hypothesis`, `E3_inferred`), nunca como prova de demanda B2B direta.
5. SEGMENTOS com `sample_size < 15` DEVEM receber `epistemic_level = "E4_hypothesis"`.
6. ENTREGUE PROFUNDIDADE SUBSTANTIVA em todos os 12 blocos: needs_map, behavioral_segments, jtbd_by_segment, pains_triad, buying_circumstances, switching_barriers, selection_criteria, language_architecture, traceable_objections, current_alternatives, commercial_hypotheses e primary_validation_plan.
7. Responda EXCLUSIVAMENTE com um objeto JSON válido compatível com o contrato DomainIIHumanIntelligenceOutputV21."""


def _scrub_forbidden_word(obj: Any) -> Any:
    if isinstance(obj, str):
        return re.sub(r"dossi[eê]", "estudo", obj, flags=re.IGNORECASE)
    if isinstance(obj, list):
        return [_scrub_forbidden_word(x) for x in obj]
    if isinstance(obj, dict):
        return {k: _scrub_forbidden_word(v) for k, v in obj.items()}
    return obj


def build_study_bundle_v21(
    *,
    study_id: Optional[int],
    client_name: str,
    vertical_slug: str,
    modality: str,
    briefing: Dict[str, Any],
    corpus_manifest: Dict[str, Any],
    voc_result: Dict[str, Any],
    evidences: Sequence[Any],
    adjacent_benchmarks: Optional[Sequence[Any]] = None,
    persona_v2: Optional[Dict[str, Any]] = None,
    evidence_graph_summary: Optional[Dict[str, Any]] = None,
) -> StudyBundleV21:
    """Constrói e valida o pacote estruturado `StudyBundleV21` que alimenta a IA Sintetizadora."""
    voc_by_code = {str(r.get("code") or "").upper(): r for r in (voc_result.get("classified_records") or [])}

    def _to_item(ev: Any, default_tier: str) -> BundleEvidenceItemV21:
        def g(k: str, d: Any = "") -> Any:
            return ev.get(k, d) if isinstance(ev, dict) else getattr(ev, k, d)
        code = str(g("code", "") or "")
        v_rec = voc_by_code.get(code.upper(), {})
        return BundleEvidenceItemV21(
            code=code,
            platform=str(g("platform", "web") or "web"),
            territory=str(g("territory", "voz_consumidor") or "voz_consumidor"),
            evidence_type=str(g("evidence_type", "dor") or "dor"),
            voc_plane=str(v_rec.get("voc_plane") or g("voc_plane", "problema") or "problema"),
            relevance_tier=str(g("relevance_tier", default_tier) or default_tier),
            b2b_category=g("b2b_category", None),
            objection_basis=str(v_rec.get("objection_basis") or "inferred_from_usage_friction"),
            source_url=str(g("source_url", "") or ""),
            source_title=str(g("source_title", "") or "")[:160],
            excerpt=str(g("excerpt", "") or g("text", "") or "")[:360],
        )

    el_items = [_to_item(ev, "core_b2b") for ev in evidences if str((ev.get("code") if isinstance(ev, dict) else getattr(ev, "code", "")) or "")]
    adj_items = [_to_item(ev, "adjacent_benchmark") for idx, ev in enumerate(adjacent_benchmarks or [], 1)]
    for idx, item in enumerate(adj_items, 1):
        if not item.code:
            item.code = f"ADJ-{idx:02d}"

    claims_items = [
        BundleClaimItemV21(
            code=str(c.get("code") or ""), kind=str(c.get("kind") or "dor"), text=str(c.get("text") or ""),
            dominant_voc_plane=str(c.get("dominant_voc_plane") or "problema"), status=str(c.get("status") or "hypothesis"),
            epistemic_level=c.get("epistemic_level") or "E3_inferred",
            n_evidences=int(c.get("n_evidences") or 0), n_sources=int(c.get("n_sources") or 0),
            support_evidence_codes=list(c.get("support_evidence_codes") or []),
            counter_evidence_codes=list(c.get("counter_evidence_codes") or []),
        )
        for c in (voc_result.get("claim_candidates") or [])
    ]
    planes_compact = {k: {"count": (v or {}).get("count", 0), "share_pct": (v or {}).get("share_pct", 0.0)} for k, v in (voc_result.get("eight_planes") or {}).items()}
    return StudyBundleV21(
        study_id=study_id, client_name=client_name, vertical_slug=vertical_slug, modality=modality,
        briefing=briefing, corpus_manifest=corpus_manifest, voc_eight_planes=planes_compact,
        coding_reliability=voc_result.get("coding_reliability") or {},
        eligible_evidences=el_items[:160], adjacent_benchmarks=adj_items[:24], claims=claims_items,
        behavioral_clusters_raw=list((persona_v2 or {}).get("subpersonas") or [])[:8],
        evidence_graph_summary=evidence_graph_summary or {},
    )


def audit_and_enforce_domain2_output(
    output: DomainIIHumanIntelligenceOutputV21,
    bundle: StudyBundleV21,
) -> DomainIIHumanIntelligenceOutputV21:
    """Audita citações [E0xx], força tetos epistemológicos (<15 / uso pós-compra) e higieniza ADR-04."""
    clean_dict = _scrub_forbidden_word(output.model_dump())
    out = DomainIIHumanIntelligenceOutputV21.model_validate(clean_dict)
    valid_map = {e.code.upper(): e for e in bundle.eligible_evidences}
    adj_codes = {e.code.upper() for e in bundle.adjacent_benchmarks}
    cited: set[str] = set()
    invalid_removed: List[str] = []
    downgrades: List[str] = []

    def _filter_codes(codes: List[str]) -> List[str]:
        kept: List[str] = []
        for raw in codes:
            c = str(raw or "").strip().upper()
            if c in valid_map:
                cited.add(c)
                if c not in kept:
                    kept.append(c)
            elif c:
                if c not in invalid_removed:
                    invalid_removed.append(c)
        return kept

    for n in out.needs_map:
        n.evidence_codes = _filter_codes(n.evidence_codes)
    for seg in out.behavioral_segments:
        seg.evidence_codes = _filter_codes(seg.evidence_codes)
        if seg.sample_size < 15 and seg.epistemic_level in ("E1_observed", "E2_corroborated"):
            seg.epistemic_level = "E4_hypothesis"
            downgrades.append(f"{seg.segment_id}:n={seg.sample_size}<15->E4_hypothesis")
    for jb in out.jtbd_by_segment:
        jb.evidence_codes = _filter_codes(jb.evidence_codes)
    for lst in (out.pains_triad.functional_pains, out.pains_triad.emotional_pains, out.pains_triad.social_pains):
        for it in lst:
            it.evidence_codes = _filter_codes(it.evidence_codes)
    for bc in out.buying_circumstances:
        bc.evidence_codes = _filter_codes(bc.evidence_codes)
    for sb in out.switching_barriers:
        sb.evidence_codes = _filter_codes(sb.evidence_codes)
    for sc in out.selection_criteria:
        sc.evidence_codes = _filter_codes(sc.evidence_codes)
    for alt in out.current_alternatives:
        alt.evidence_codes = _filter_codes(alt.evidence_codes)
    for hyp in out.commercial_hypotheses:
        hyp.supporting_codes = _filter_codes(hyp.supporting_codes)
        hyp.counter_evidence_codes = _filter_codes(hyp.counter_evidence_codes)

    for obj in out.traceable_objections:
        c = str(obj.evidence_code or "").strip().upper()
        if c not in valid_map:
            if c:
                invalid_removed.append(c)
            obj.evidence_code = ""
            obj.epistemic_level = "E5_unknown"
        else:
            cited.add(c)
            ev = valid_map[c]
            elig = classify_objection_eligibility(
                {"relevance_tier": "adjacent_benchmark" if c in adj_codes else ev.relevance_tier, "platform": ev.platform, "evidence_type": ev.evidence_type, "text": ev.excerpt},
                {"voc_plane": ev.voc_plane},
            )
            if elig["objection_basis"] != "direct_buying_objection":
                if obj.epistemic_level in ("E1_observed", "E2_corroborated") or obj.fact_or_inference == "direct_buying_objection":
                    downgrades.append(f"{obj.card_id}:{c}->{elig['objection_basis']}/E3_inferred")
                obj.fact_or_inference = elig["objection_basis"]  # type: ignore[assignment]
                obj.epistemic_level = "E3_inferred"

    deliverables_ok = sum([
        bool(out.needs_map), bool(out.behavioral_segments), bool(out.jtbd_by_segment),
        bool(out.pains_triad.functional_pains or out.pains_triad.emotional_pains or out.pains_triad.social_pains),
        bool(out.buying_circumstances), bool(out.switching_barriers), bool(out.selection_criteria),
        bool(out.language_architecture.usage_vs_buying_distinction), bool(out.traceable_objections),
        bool(out.current_alternatives), bool(out.commercial_hypotheses), bool(out.primary_validation_plan.interview_blocks),
    ])
    out.audit_report = SynthesisAuditReportV21(
        cited_evidence_codes=sorted(cited),
        invalid_evidence_codes_removed=sorted(set(invalid_removed)),
        epistemic_downgrades_applied=downgrades,
        deliverables_present_count=deliverables_ok,
        passed=(len(invalid_removed) == 0 and deliverables_ok == 12),
    )
    return out


_EPI_MAP = {
    "e1_observed": "E1_observed", "e2_corroborated": "E2_corroborated",
    "e3_inferred": "E3_inferred", "e4_hypothesis": "E4_hypothesis", "e5_unknown": "E5_unknown",
}
_PRIORITY_MAP = {"alta": "alta", "high": "alta", "media": "media", "medium": "media", "exploratoria": "exploratoria", "baixa": "exploratoria", "low": "exploratoria"}
_IMPORTANCE_MAP = {"decisiva": "decisiva", "critica": "decisiva", "alta": "alta", "high": "alta", "media": "media", "medium": "media"}
_BARRIER_MAP = {"operacional": "operacional", "financeira": "financeira", "psicologica": "psicologica", "suporte_tecnico": "suporte_tecnico", "contrato": "contrato"}
_CAT_MAP = {"nao_consumo_informal": "nao_consumo_informal", "saas_self_service": "saas_self_service", "erp_tradicional": "erp_tradicional", "planilha_manual": "planilha_manual"}
_FACT_MAP = {"direct_buying_objection": "direct_buying_objection", "inferred_from_usage_friction": "inferred_from_usage_friction", "adjacent_benchmark_hypothesis": "adjacent_benchmark_hypothesis"}


def _norm_enum(val: Any, table: Dict[str, str], default: str) -> str:
    k = str(val or "").strip().lower()
    return table.get(k, default)


def _normalize_domain2_raw_dict(data: Dict[str, Any]) -> Dict[str, Any]:
    """Normaliza casing/Literais da saída do LLM para evitar falhas triviais de Pydantic."""
    if not isinstance(data, dict):
        return {}
    for i, item in enumerate(data.get("needs_map") or [], 1):
        if isinstance(item, dict):
            item["need_id"] = str(item.get("need_id") or f"NEED-{i:02d}")
            item["priority"] = _norm_enum(item.get("priority"), _PRIORITY_MAP, "media")
            item["epistemic_level"] = _norm_enum(item.get("epistemic_level"), _EPI_MAP, "E3_inferred")
    seen_seg: set[str] = set()
    for i, seg in enumerate(data.get("behavioral_segments") or [], 1):
        if isinstance(seg, dict):
            sid = str(seg.get("segment_id") or f"SEG-{i:02d}")
            if sid in seen_seg:
                sid = f"SEG-{i:02d}"
            seen_seg.add(sid)
            seg["segment_id"] = sid
            seg["epistemic_level"] = _norm_enum(seg.get("epistemic_level"), _EPI_MAP, "E4_hypothesis")
    for jb in data.get("jtbd_by_segment") or []:
        if isinstance(jb, dict):
            jb["epistemic_level"] = _norm_enum(jb.get("epistemic_level"), _EPI_MAP, "E3_inferred")
    triad = data.get("pains_triad") or {}
    if isinstance(triad, dict):
        for k in ("functional_pains", "emotional_pains", "social_pains"):
            for it in triad.get(k) or []:
                if isinstance(it, dict):
                    it["epistemic_level"] = _norm_enum(it.get("epistemic_level"), _EPI_MAP, "E3_inferred")
    for i, bc in enumerate(data.get("buying_circumstances") or [], 1):
        if isinstance(bc, dict):
            bc["cep_id"] = str(bc.get("cep_id") or f"CEP-{i:02d}")
            bc["epistemic_level"] = _norm_enum(bc.get("epistemic_level"), _EPI_MAP, "E3_inferred")
    for sb in data.get("switching_barriers") or []:
        if isinstance(sb, dict):
            sb["barrier_type"] = _norm_enum(sb.get("barrier_type"), _BARRIER_MAP, "operacional")
            sb["epistemic_level"] = _norm_enum(sb.get("epistemic_level"), _EPI_MAP, "E3_inferred")
    for sc in data.get("selection_criteria") or []:
        if isinstance(sc, dict):
            sc["importance"] = _norm_enum(sc.get("importance"), _IMPORTANCE_MAP, "alta")
            sc["epistemic_level"] = _norm_enum(sc.get("epistemic_level"), _EPI_MAP, "E3_inferred")
    la = data.get("language_architecture")
    if isinstance(la, dict):
        la["epistemic_level"] = _norm_enum(la.get("epistemic_level"), _EPI_MAP, "E3_inferred")
    for i, obj in enumerate(data.get("traceable_objections") or [], 1):
        if isinstance(obj, dict):
            obj["card_id"] = str(obj.get("card_id") or f"OBJ-{i:02d}")
            obj["fact_or_inference"] = _norm_enum(obj.get("fact_or_inference"), _FACT_MAP, "inferred_from_usage_friction")
            obj["epistemic_level"] = _norm_enum(obj.get("epistemic_level"), _EPI_MAP, "E3_inferred")
    for alt in data.get("current_alternatives") or []:
        if isinstance(alt, dict):
            alt["category"] = _norm_enum(alt.get("category"), _CAT_MAP, "nao_consumo_informal")
            alt["epistemic_level"] = _norm_enum(alt.get("epistemic_level"), _EPI_MAP, "E3_inferred")
    for i, hyp in enumerate(data.get("commercial_hypotheses") or [], 1):
        if isinstance(hyp, dict):
            hyp["hypothesis_id"] = f"HYP-{i:02d}"
            hyp["epistemic_level"] = _norm_enum(hyp.get("epistemic_level"), _EPI_MAP, "E4_hypothesis")
    return data


def _deterministic_domain2_fallback(bundle: StudyBundleV21) -> DomainIIHumanIntelligenceOutputV21:
    evs = bundle.eligible_evidences
    codes = [e.code for e in evs[:6]]
    obj_evs = [e for e in evs if e.voc_plane in ("insatisfacao", "pos_compra", "decisao_compra") or e.evidence_type == "objecao"] or evs[:4]
    clusters = bundle.behavioral_clusters_raw or [{"name": "Gestor de PME em transição de planilhas para operação estruturada", "sample_size": min(14, len(evs))}]
    segments = [
        BehavioralSegmentV21(
            segment_id=f"SEG-{i:02d}", name=str(c.get("name") or f"Segmento {i}"),
            profile_summary=str(c.get("pain") or c.get("trigger") or "Empresa de serviços com operação fragmentada em WhatsApp e planilhas."),
            operational_context="PME em busca de previsibilidade comercial e financeira sem sobrecarga da equipe.",
            sample_size=int(c.get("sample_size") or 0), share_pct=None,
            salminen_criteria={"identificabilidade": True, "relevancia": True, "dimensao_economica": "E5_unknown", "acessibilidade": "E4_hypothesis", "resposta_diferencial": "E4_hypothesis", "viabilidade_margem": "E5_unknown", "potencial_estrategico": "E4_hypothesis"},
            evidence_codes=codes[:3], epistemic_level="E2_corroborated" if int(c.get("sample_size") or 0) >= 15 else "E4_hypothesis",
        )
        for i, c in enumerate(clusters[:4], 1)
    ]
    return DomainIIHumanIntelligenceOutputV21(
        needs_map=[NeedItemV21(need_id="NEED-01", need="Centralizar histórico comercial e fluxo financeiro com implantação guiada", category="operacao_crm", priority="alta", evidence_codes=codes[:3], epistemic_level="E2_corroborated" if len(codes) >= 3 else "E3_inferred")],
        behavioral_segments=segments,
        jtbd_by_segment=[SegmentJTBDV21(segment_id=segments[0].segment_id, functional_jobs=["Organizar funil comercial e contas a pagar/receber"], emotional_jobs=["Reduzir ansiedade com perda de dados"], social_jobs=["Transmitir profissionalismo ao cliente"], desired_outcomes=["Operação delegável com visibilidade diária"], evidence_codes=codes[:3], epistemic_level="E3_inferred")],
        pains_triad=PainsTriadV21(
            functional_pains=[AttributedItemV21(statement="Retrabalho manual e falha de suporte na implantação de ERPs/CRMs", literal_quote=evs[0].excerpt[:180] if evs else None, evidence_codes=codes[:2], epistemic_level="E1_observed" if evs else "E5_unknown")],
            emotional_pains=[AttributedItemV21(statement="Sobrecarga do gestor e frustração com chamados sem resposta", evidence_codes=codes[:2], epistemic_level="E3_inferred")],
            social_pains=[AttributedItemV21(statement="Risco de parecer amador diante de atrasos e cobranças incorretas", evidence_codes=codes[:2], epistemic_level="E4_hypothesis")],
        ),
        buying_circumstances=[BuyingCircumstanceV21(cep_id="CEP-01", trigger_situation="Perda de histórico ou falha de cobrança ao crescer equipe", context="Transição de controles informais para sistema", urgency_driver="Erro operacional recorrente", evidence_codes=codes[:2], epistemic_level="E3_inferred")],
        switching_barriers=[SwitchingBarrierV21(barrier="Medo de pagar mensalidade e abandonar implantação por falta de suporte", barrier_type="suporte_tecnico", mechanism="Curva de aprendizado e migração sem acompanhamento", evidence_codes=codes[:2], epistemic_level="E3_inferred")],
        selection_criteria=[SelectionCriterionV21(criterion="Acompanhamento prático na implantação e resposta rápida do suporte", importance="decisiva", how_buyers_evaluate="Comparando tempo da equipe até operar o fluxo crítico", evidence_codes=codes[:2], epistemic_level="E3_inferred")],
        language_architecture=LanguageArchitectureV21(plane_distribution_commentary=f"Distribuição nos 8 planos VoC: {bundle.voc_eight_planes}", spontaneous_lexicon=["planilha", "suporte", "implantação", "cancelar"], commercial_lexicon=["orçamento", "mensalidade", "migração"], usage_vs_buying_distinction="Avaliações de uso pós-adoção foram separadas de intenção direta de compra.", epistemic_level="E2_corroborated"),
        traceable_objections=[TraceableObjectionV21(card_id=f"OBJ-{i:02d}", objection=e.excerpt[:120], literal_quote=e.excerpt[:260], evidence_code=e.code, platform=e.platform, voc_plane=e.voc_plane, relevance_tier=e.relevance_tier, fact_or_inference="direct_buying_objection" if e.objection_basis == "direct_buying_objection" else "inferred_from_usage_friction", epistemic_level="E1_observed" if e.objection_basis == "direct_buying_objection" else "E3_inferred", response_hypothesis="Validar onboarding guiado por etapas com critério de aceite.") for i, e in enumerate(obj_evs[:5], 1)],
        current_alternatives=[CurrentAlternativeV21(alternative="Planilhas + WhatsApp", category="planilha_manual", perceived_strength="Zero custo de licença e familiaridade imediata", operational_friction="Perda de histórico e retrabalho ao escalar", evidence_codes=codes[:2], epistemic_level="E3_inferred")],
        commercial_hypotheses=[CommercialHypothesisV21(hypothesis_id=f"HYP-{idx:02d}", statement=c.text[:180], supporting_codes=c.support_evidence_codes[:4], counter_evidence_codes=c.counter_evidence_codes[:3], epistemic_level=c.epistemic_level, what_would_falsify="Entrevistas Classe A apontando preferência por self-service puro") for idx, c in enumerate(bundle.claims[:4], 1)] or [CommercialHypothesisV21(hypothesis_id="HYP-01", statement="Implantação guiada supera SaaS self-service para PMEs sem TI", supporting_codes=codes[:2], epistemic_level="E4_hypothesis", what_would_falsify="Recusa de taxa de setup em 8 de 10 entrevistas")],
        primary_validation_plan=PrimaryValidationPlanV21(target_interviews=10, recruitment_profile="Sócios/gestores de PMEs (5–40 colaboradores) em troca ou adoção de CRM/ERP", interview_blocks=["Contexto operacional atual", "Gatilho de busca (CEP)", "Experiência com alternativas", "Barreiras de migração", "Teste de oferta modular e preço"], anti_bias_rules=["Não apresentar solução antes do bloco 4", "Perguntar comportamento passado real, não intenção hipotética"], quant_followup_design="Survey MaxDiff pós-entrevistas (n>=60) para priorizar entregáveis e sensibilidade a preço", hypotheses_to_test=["HYP-01"]),
        synthesis_mode="deterministic_fallback",
    )


def _call_gemini_json(system_prompt: str, user_prompt: str, *, model: str = "gemini-3-flash-preview", max_tokens: int = 8192) -> str:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY ausente")
    candidates_models = [model] + [m for m in ("gemini-flash-latest", "gemini-3.1-flash-lite") if m != model]
    last_exc: Optional[Exception] = None
    for idx_m, m_name in enumerate(candidates_models):
        for backoff in (2, 5):
            try:
                cfg: Dict[str, Any] = {"responseMimeType": "application/json", "temperature": 0.2, "maxOutputTokens": max(24576, max_tokens)}
                if "gemini-3" in m_name:
                    cfg["thinkingConfig"] = {"thinkingBudget": 1024}
                resp = httpx.post(
                    f"https://generativelanguage.googleapis.com/v1beta/models/{m_name}:generateContent",
                    headers={"x-goog-api-key": api_key, "Content-Type": "application/json"},
                    json={"systemInstruction": {"parts": [{"text": system_prompt}]}, "contents": [{"parts": [{"text": user_prompt}]}], "generationConfig": cfg},
                    timeout=150.0,
                )
                if resp.status_code in (429, 503):
                    last_exc = httpx.HTTPStatusError(f"HTTP {resp.status_code}", request=resp.request, response=resp)
                    time.sleep(backoff)
                    continue
                resp.raise_for_status()
                parts = resp.json()["candidates"][0].get("content", {}).get("parts") or []
                raw = "".join(p.get("text", "") for p in parts if not p.get("thought")).strip()
                if raw.startswith("```"):
                    raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw, flags=re.IGNORECASE | re.DOTALL).strip()
                raw = re.sub(r"\\u(?![0-9a-fA-F]{4})", r"\\\\u", raw)
                raw = re.sub(r'\\(?!["\\/bfnrtu])', r"\\\\", raw)
                return raw
            except httpx.HTTPStatusError as exc:
                last_exc = exc
                if exc.response.status_code in (404, 429, 503) and idx_m < len(candidates_models) - 1:
                    break
                raise
    if last_exc is not None:
        raise last_exc
    raise RuntimeError("Falha ao consultar Gemini")


def synthesize_domain2_from_bundle(
    bundle: StudyBundleV21,
    *,
    client: Any = None,
    model: str = "gpt-4o",
    use_llm: bool = True,
    allow_fallback: bool = True,
) -> DomainIIHumanIntelligenceOutputV21:
    """Executa síntese do Domínio II (12 entregáveis) via OpenAI ou Gemini + JSON Schema + auditoria pós-IA."""
    provider = os.getenv("PRISMA_SYNTHESIS_PROVIDER", "auto").strip().lower()
    compact_bundle = bundle.model_dump()
    compact_bundle["eligible_evidences"] = compact_bundle["eligible_evidences"][:60]
    compact_bundle["adjacent_benchmarks"] = compact_bundle["adjacent_benchmarks"][:10]
    schema_json = json.dumps(DomainIIHumanIntelligenceOutputV21.model_json_schema(), ensure_ascii=False)
    user_msg = f"SCHEMA OBRIGATÓRIO:\n{schema_json}\n\nSTUDY BUNDLE:\n{json.dumps(compact_bundle, ensure_ascii=False)}"

    llm_client = client
    if llm_client is None and use_llm and provider != "gemini":
        api_key = os.getenv("OPENAI_API_KEY", "").strip()
        if api_key:
            llm_client = OpenAI(api_key=api_key, timeout=90.0, max_retries=2)

    last_err: Optional[Exception] = None
    if use_llm and llm_client is not None:
        messages = [{"role": "system", "content": PRISMA_2_1_SYSTEM_PROMPT}, {"role": "user", "content": user_msg}]
        raw_json = ""
        for attempt in range(3):
            try:
                resp = llm_client.chat.completions.create(
                    model=model, response_format={"type": "json_object"}, temperature=0.2, max_tokens=8000, messages=messages
                )
                raw_json = resp.choices[0].message.content or "{}"
                normalized = _normalize_domain2_raw_dict(json.loads(raw_json))
                parsed = DomainIIHumanIntelligenceOutputV21.model_validate(normalized)
                parsed.synthesis_mode = "openai_validated"
                return audit_and_enforce_domain2_output(parsed, bundle)
            except Exception as exc:
                last_err = exc
                print(f"[WARN] Domain II OpenAI attempt {attempt + 1} failed: {exc}")
                if "credit_balance_exhausted" in str(exc) or "insufficient_quota" in str(exc):
                    break
                if attempt < 2:
                    if raw_json:
                        messages.append({"role": "assistant", "content": raw_json})
                    messages.append({"role": "user", "content": f"O JSON anterior falhou na validação Pydantic ({exc}). Corrija preservando todos os campos obrigatórios e retorne APENAS o JSON válido completo."})

    if use_llm and client is None and os.getenv("GEMINI_API_KEY", "").strip():
        g_model = os.getenv("PRISMA_GEMINI_SYNTH_MODEL", "gemini-3-flash-preview")
        prompt_g = user_msg
        for attempt in range(3):
            try:
                raw_g = _call_gemini_json(PRISMA_2_1_SYSTEM_PROMPT, prompt_g, model=g_model, max_tokens=8192)
                normalized_g = _normalize_domain2_raw_dict(json.loads(raw_g, strict=False))
                parsed_g = DomainIIHumanIntelligenceOutputV21.model_validate(normalized_g)
                parsed_g.synthesis_mode = "gemini_validated"
                return audit_and_enforce_domain2_output(parsed_g, bundle)
            except Exception as exc:
                last_err = exc
                print(f"[WARN] Domain II Gemini attempt {attempt + 1} failed: {exc}")
                prompt_g = f"{user_msg}\n\nATENÇÃO: sua resposta anterior falhou ({exc}). Preencha TODOS os 12 blocos exigidos no SCHEMA OBRIGATÓRIO e retorne apenas JSON válido."

    if not allow_fallback and last_err is not None:
        raise last_err

    return audit_and_enforce_domain2_output(_deterministic_domain2_fallback(bundle), bundle)
