"""Auditoria determinística de coerência cruzada entre capítulos e 10 casos adversariais (PRISMA 2.3)."""

from __future__ import annotations

import re
import unicodedata
from typing import Any, Dict, List, Optional

from modules.prisma_engine.governance_facts import build_governance_facts, find_governance_violations


def _norm(text: Any) -> str:
    s = unicodedata.normalize("NFKD", str(text or ""))
    return "".join(ch for ch in s if not unicodedata.combining(ch)).lower()


def _issue(code: str, location: str, message: str) -> Dict[str, str]:
    return {"code": code, "location": location, "message": message}


def audit_cross_chapter_coherence(
    output_json: Dict[str, Any],
    bundle: Dict[str, Any],
    quality_gate: Optional[Dict[str, Any]] = None,
    corpus_manifest: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Executa 23 verificações determinísticas de coerência inter-capítulos sobre o livro PRISMA 2.4."""
    errors: List[Dict[str, str]] = []
    warnings: List[Dict[str, str]] = []

    findings = list(output_json.get("findings") or [])
    decisions = list(output_json.get("decisions") or [])
    sections = list(output_json.get("sections") or [])
    sec_map = {str(s.get("section_id") or ""): s for s in sections if isinstance(s, dict)}
    ev_items = list(bundle.get("evidence_records") or bundle.get("evidence_items") or [])
    ev_by_id = {str(e.get("evidence_id") or e.get("id") or ""): e for e in ev_items if isinstance(e, dict)}

    all_book_text = _norm(
        " ".join(
            [str(output_json.get("executive_summary") or "")]
            + [str(f.get("statement") or "") for f in findings]
            + [str(d.get("statement") or "") for d in decisions]
            + [str(s.get("content_markdown") or "") for s in sections]
        )
    )

    # Case 1: Contradicao interna E1_OBSERVED vs E5_UNKNOWN & contaminacao pessoal/geodesia
    for f in findings:
        fid = str(f.get("finding_id") or f.get("id") or "finding")
        tier = str(f.get("epistemic_class") or f.get("evidence_tier") or "")
        st_norm = _norm(f.get("statement") or "")
        if tier == "E1_OBSERVED" and "e5_unknown" in st_norm:
            errors.append(_issue("CONTRADICTORY_EVIDENCE_TIER", fid, "Finding marcado como E1_OBSERVED cita E5_UNKNOWN na propria afirmacao."))
        for eid in list(f.get("evidence_ids") or []):
            ev = ev_by_id.get(str(eid), {})
            ev_norm = _norm(f"{ev.get('title', '')} {ev.get('text_excerpt', '')} {ev.get('text', '')} {ev.get('source_url', '')}")
            if any(k in ev_norm for k in ("maregrafica", "geodesia", "cartografica", "primeiro emprego", "casa, carro e moto")):
                errors.append(_issue("OUT_OF_SCOPE_EVIDENCE_IN_FINDING", f"{fid}:{eid}", "Evidencia pessoal/geodesia fora de escopo B2B citada em finding."))

    # Case 2 & 10: Amazon nao pode ser DIRECT/primaria; IBGE geodesia e nota_ em google_business
    for ev in ev_items:
        eid = str(ev.get("evidence_id") or ev.get("id") or "")
        src_url = _norm(ev.get("source_url") or "")
        src_name = _norm(ev.get("source_name") or "")
        etype = str(ev.get("relevance_to_study") or ev.get("evidence_type") or "")
        ev_txt = _norm(f"{ev.get('title', '')} {ev.get('text_excerpt', '')} {ev.get('text', '')}")
        if ("amazon" in src_url or src_name == "amazon") and etype == "DIRECT":
            errors.append(_issue("AMAZON_MISCLASSIFIED_AS_DIRECT", eid, "Registro Amazon catalogado como DIRECT em vez de benchmark/adjacent."))
        if any(k in ev_txt for k in ("maregrafica", "geodesia", "nivel do mar")):
            errors.append(_issue("IBGE_GEODESIA_IN_BUNDLE", eid, "Registro IBGE geodesia/maregrafica presente no bundle ativo."))
        ig = str(ev.get("independence_group") or "")
        if ig.startswith("google_business:") and "_nota_" in ig:
            errors.append(_issue("GOOGLE_BUSINESS_RATING_IN_GROUP", eid, f"Independence group contem sufixo de nota: {ig}"))

    # Case 3: Consistencia reprovada no Quality Gate nao permite READY em secoes de codificacao
    qg = quality_gate or {}
    dims = {str(d.get("dimension") or ""): d for d in list(qg.get("dimensions") or []) if isinstance(d, dict)}
    cons_dim = dims.get("consistencia", {})
    if cons_dim and not bool(cons_dim.get("passed")):
        for sid in ("S04", "S05", "S12"):
            sec = sec_map.get(sid, {})
            if str(sec.get("status") or "").upper() == "READY":
                errors.append(_issue("CONSISTENCY_FAIL_SECTION_READY", sid, "Consistencia reprovada (alpha < 0.667) exige status PARTIAL, nao READY."))
        if not list(qg.get("quality_alerts") or []):
            warnings.append(_issue("MISSING_QUALITY_GATE_ALERT", "quality_gate", "Quality gate sem quality_alerts explicitos para consistencia reprovada."))

    # Case 4: Contadores reconciliados entre findings e secoes
    f_ids = {str(eid) for f in findings for eid in list(f.get("evidence_ids") or [])}
    s_ids = {str(eid) for s in sections for eid in list(s.get("citation_ids") or [])}
    if findings and not f_ids:
        errors.append(_issue("EMPTY_FINDINGS_EVIDENCES", "findings", "Findings nao citam nenhuma evidencia."))
    if not s_ids.issuperset(f_ids) and f_ids:
        warnings.append(_issue("UNREFERENCED_FINDING_EVIDENCES_IN_SECTIONS", "sections", "Parte das evidencias de findings nao aparece nas secoes."))

    # Case 5: Proibido "personas validadas" sem evidencias Classe A; exige arquetipos exploratorios + unidade de decisao
    has_class_a = any(str(e.get("source_class") or "").upper() == "A" or "A_primary" in str(e.get("source_class") or "") for e in ev_items)
    s04_txt = _norm((sec_map.get("S04") or {}).get("content_markdown") or "")
    if not has_class_a and any(
        not any(neg in s04_txt[max(0, m.start() - 40) : m.start()] for neg in ("nao ", "sem ", "nunca ", "nao representa", "nao sao"))
        for m in re.finditer(r"personas?\s+validadas?", s04_txt)
    ):
        errors.append(_issue("PREMATURE_VALIDATED_PERSONAS", "S04", "S04 declara personas validadas sem pesquisa primaria Classe A."))
    if s04_txt and not any(k in s04_txt for k in ("comprador economico", "unidade de decisao", "aprovador", "influenciador")):
        warnings.append(_issue("MISSING_BUYING_UNIT_ROLES", "S04", "S04 deve explicitar os 5 papeis da unidade de decisao B2B."))

    # Case 6: Contradicoes de posicionamento/narrativa
    forbidden_phrases = {
        "porto seguro": "Marca nao deve usar posicionamento 'Porto Seguro'.",
        "amadorismo das planilhas": "Narrativa nao deve atacar planilhas como amadorismo.",
        "barreira de saida emocional": "Proibido usar 'barreira de saida emocional'.",
        "suporte humano sempre vence": "Nao generalizar superioridade absoluta contra IA.",
    }
    for phrase, msg in forbidden_phrases.items():
        if phrase in all_book_text:
            errors.append(_issue("FORBIDDEN_BRAND_NARRATIVE_PHRASE", "book", msg))

    # Case 7: Oferta engessada ("5 fluxos" + "10 horas") / "48h" / "30 dias zero risco" / 80-20 quantitativo nao provado
    s07_txt = _norm((sec_map.get("S07") or {}).get("content_markdown") or "")
    if "5 fluxos" in s07_txt and "10 horas" in s07_txt:
        errors.append(_issue("UNVIABLE_OFFER_SCOPE_5_FLOWS_10H", "S07", "S07 ainda combina '5 fluxos' em '10 horas'."))
    if "migracao gratuita em 48" in all_book_text or "48 horas" in s07_txt:
        errors.append(_issue("UNVALIDATED_48H_MIGRATION_PROMISE", "S07", "Promessa de migracao gratuita em 48h sem piloto."))
    if "30 dias zero risco" in all_book_text:
        errors.append(_issue("ABSOLUTE_30D_REFUND_PROMISE", "S07", "Substituir '30 dias zero risco' por Garantia de Escopo e Marcos."))
    if re.search(r"20%\s+dos\s+dados.{0,40}80%", all_book_text):
        errors.append(_issue("UNPROVEN_QUANTITATIVE_80_20", "book", "Apresentado 20%->80% quantitativo sem prova empirica; usar Implantacao Progressiva."))

    # Case 8: R$ 800 tratado como validado ou sem alerta proximo de hipotese/piloto (sem vazar entre secoes)
    price_units = [
        ("executive_summary", _norm(output_json.get("executive_summary") or "")),
        *[(str(d.get("decision_id") or d.get("recommendation_id") or "decision"), _norm(d.get("statement") or d.get("recommendation") or "")) for d in decisions],
        *[(str(s.get("section_id") or "section"), _norm(s.get("content_markdown") or "")) for s in sections],
    ]
    _r800_guards = ("nao validado", "nao validada", "hipotese", "sujeit", "piloto", "deficit", "antes de escalar", "nao escalar", "requer validacao", "validar o custo")
    r800_flagged = False
    for unit_loc, unit_txt in price_units:
        for m_price in re.finditer(r"r\$\s*800\b", unit_txt):
            win = unit_txt[max(0, m_price.start() - 180) : m_price.end() + 220]
            if not any(k in win for k in _r800_guards):
                errors.append(_issue("R800_TREATED_AS_VALIDATED", unit_loc, "Preco R$ 800 mencionado sem alerta proximo de hipotese nao validada / piloto."))
                r800_flagged = True
                break
        if r800_flagged:
            break

    # Case 9: S11 nao pode citar avaliacao de concorrente/Google Business como prova propria da VRTICE
    s11_txt = _norm((sec_map.get("S11") or {}).get("content_markdown") or "")
    if "prova social da vrtice" in s11_txt or "depoimento da vrtice" in s11_txt:
        errors.append(_issue("COMPETITOR_REVIEW_AS_OWN_PROOF", "S11", "S11 mistura prova de terceiros como depoimento proprio da VRTICE."))
    s11_cits = {str(c) for c in ((sec_map.get("S11") or {}).get("citation_ids") or [])}
    gb_cits = {c for c in s11_cits if "google_business" in str((ev_by_id.get(c) or {}).get("source_name") or "").lower()}
    if gb_cits and any(k in s11_txt for k in ("prova social propria", "depoimento proprio", "caso de sucesso da vrtice")):
        errors.append(_issue("COMPETITOR_GB_AS_OWN_PROOF", "S11", f"S11 usa {sorted(gb_cits)} do Google Business como prova propria."))
    if s11_txt and "calendario" not in s11_txt and "semana" not in s11_txt:
        warnings.append(_issue("MISSING_OPERATIONAL_CALENDAR", "S11", "S11 sem referencia explicita a calendario editorial operacional."))

    # Case 10: Reconciliacao opcional com manifest do corpus
    if corpus_manifest:
        raw_total = int(corpus_manifest.get("raw_total") or 0)
        if raw_total and str(raw_total) in all_book_text and int(corpus_manifest.get("eligible_primary_total") or 0) == 0:
            warnings.append(_issue("CORPUS_MANIFEST_ZERO_ELIGIBLE", "manifest", "Manifest reporta 0 registros primarios elegiveis."))
        if not (corpus_manifest.get("selected_by_platform") or corpus_manifest.get("by_platform_raw")):
            errors.append(_issue("EMPTY_CORPUS_TABLE", "0A", "Manifest sem selected_by_platform/by_platform_raw: tabela 0A sairia vazia."))

    # Case 11-16: Backstop de governanca deterministica (alpha, status, `Validado` sem Classe A/B, placeholders, gate, n amostral, % plataforma)
    gov_facts = build_governance_facts(quality_gate, bundle, corpus_manifest=corpus_manifest)
    gov_targets: List[tuple[str, str]] = []
    if output_json.get("executive_summary"):
        gov_targets.append(("executive_summary", str(output_json.get("executive_summary") or "")))
    for d in decisions:
        d_loc = str(d.get("decision_id") or d.get("recommendation_id") or "decision")
        gov_targets.append((d_loc, str(d.get("statement") or d.get("recommendation") or "")))
    for s in sections:
        gov_targets.append((str(s.get("section_id") or "section"), str(s.get("content_markdown") or "")))
    for loc, txt in gov_targets:
        for code, msg in find_governance_violations(txt, gov_facts):
            errors.append(_issue(code, loc, msg))

    # Case 17-20: Epistemico por plataforma, consistencia 4 fases, estudo de caso concorrente em S11, migracao sem riscos
    s02_txt = _norm((sec_map.get("S02") or {}).get("content_markdown") or "")
    for ln in s02_txt.split("\n"):
        if "e2_corroborated" in ln and any(p in ln for p in ("google_play", "google play", "youtube", "reclame_aqui", "reclame aqui", "sebrae")):
            if not any(k in ln for k in ("nao atribuir", "nao e fonte", "pertence a afirmacao")):
                errors.append(_issue("PLATFORM_LEVEL_EPISTEMIC_LABEL", "S02", "S02 atribui E2_CORROBORATED a uma plataforma inteira em vez de afirmacoes."))
                break
    if any(k in all_book_text for k in ("5 etapas", "cinco etapas", "fase 5", "quinta etapa")):
        errors.append(_issue("INCONSISTENT_METHOD_STAGE_COUNT", "book", "Metodo canonico tem 4 fases (Diagnostico -> 1 Processo -> Expansao -> Gestao); referencia a 5 etapas/fase 5 detectada."))
    if "estudo de caso" in s11_txt and any(c in s11_txt for c in [c.lower() for c in gb_cits]):
        if not any(k in s11_txt for k in ("terceiro", "concorrente", "analise externa")):
            errors.append(_issue("COMPETITOR_CASE_STUDY_IN_S11", "S11", "S11 propoe estudo de caso apoiado em avaliacao de concorrente (Google Business)."))
    if "migracao sem riscos" in all_book_text or ("garantir que a migracao" in all_book_text and "sem interrupcao" in all_book_text):
        errors.append(_issue("ABSOLUTE_ZERO_RISK_MIGRATION", "book", "Promessa absoluta de 'migracao sem riscos' ou 'sem interrupcao' proibida."))

    # Check 21: Secoes redigidas em ingles (todo o corpo deve estar em PT-BR)
    _en_sw = {"the", "this", "that", "with", "from", "which", "between", "their", "these", "must", "should", "addresses", "focusing", "through", "without", "while", "where", "however"}
    _pt_sw = {"que", "para", "com", "uma", "dos", "das", "nao", "por", "mais", "como", "sobre", "entre", "pelo", "pela", "este", "esta", "sao", "em"}
    for sec in sections:
        sid = str(sec.get("section_id") or "section")
        toks = re.findall(r"[a-z]{2,}", _norm(sec.get("content_markdown") or ""))
        en_hits = sum(1 for t in toks if t in _en_sw)
        pt_hits = sum(1 for t in toks if t in _pt_sw)
        if en_hits >= 6 and en_hits > pt_hits:
            errors.append(_issue("NON_PORTUGUESE_SECTION", sid, "Secao redigida majoritariamente em ingles; todo o corpo do estudo deve estar em PT-BR."))

    # Check 22: Ataque direto a planilhas (proibido em M6 / Modulo 7 / livro)
    for atk in ("pare de usar planilhas", "abandone as planilhas", "chega de planilhas", "fim das planilhas"):
        if atk in all_book_text:
            errors.append(_issue("ANTI_SPREADSHEET_ATTACK", "book", "Narrativa ataca planilhas diretamente; substitua por limites de escala sem atacar controles manuais."))
            break

    # Check 23: Cobertura rasa de findings em corpus grande (>=100 evidencias)
    if len(ev_items) >= 100 and (len(findings) < 6 or len(f_ids) < 15):
        errors.append(
            _issue(
                "SHALLOW_FINDINGS_COVERAGE",
                "findings",
                f"Cobertura rasa para corpus de {len(ev_items)} evidencias: {len(findings)} findings e {len(f_ids)} evidencias distintas (minimo exigido: >=6 findings e >=15 evidencias).",
            )
        )

    return {
        "passed": len(errors) == 0,
        "error_count": len(errors),
        "warning_count": len(warnings),
        "errors": errors,
        "warnings": warnings,
        "checks_run": 23,
    }
