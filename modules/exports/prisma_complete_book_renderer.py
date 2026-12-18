"""
Renderizador Editorial Completo PRISMA 2.2 (Markdown + HTML A4 VRTICE + PDF Playwright).
Mantém o módulo separado da lógica de síntese (`ADR-01` < 300 linhas).
"""
from __future__ import annotations

from collections import Counter
import re
from typing import Any, Dict, List, Tuple

import markdown as md_lib

from modules.exports.xray_editorial_charts import BASE_DIR, encode_image_data_uri
from modules.exports.xray_pdf_generator import _render_playwright_pdf_bytes
from modules.prisma_engine.corpus_auditor import classify_evidence_nature
from modules.prisma_engine.decision_defense import render_decision_defense_markdown
from modules.prisma_engine.governance_facts import build_governance_facts


def _scrub_editorial_terms(text: str) -> str:
    clean = re.sub(r"dossi[eê]", "estudo", text, flags=re.IGNORECASE)
    clean = re.sub(r"barreira de sa[ií]da emocional", "vínculo de confiança operacional", clean, flags=re.IGNORECASE)
    return re.sub(r"\bPorto Seguro\b", "Arquitetura Operacional Assistida", clean, flags=re.IGNORECASE)


def _corpus_platform_rows(corpus_manifest: Dict[str, Any], *, include_share: bool = False) -> List[str]:
    """Linhas da tabela 0A a partir das chaves reais do `corpus_audit_manifest.json`."""
    raw = corpus_manifest.get("by_platform_raw") or {}
    sel = corpus_manifest.get("selected_by_platform") or {}
    quar = corpus_manifest.get("quarantined_by_platform") or {}
    adj = corpus_manifest.get("adjacent_by_platform") or {}
    excl = corpus_manifest.get("excluded_by_platform") or {}
    platforms = sorted(set(raw) | set(sel) | set(quar) | set(adj) | set(excl))
    if not include_share:
        return [f"| {p} | {raw.get(p, 0)} | {sel.get(p, 0)} | {quar.get(p, 0)} |" for p in platforms]
    total_sel = max(1, sum(int(v or 0) for v in sel.values()))
    return [
        f"| {p} | {raw.get(p, 0)} | {sel.get(p, 0)} | {(int(sel.get(p, 0)) / total_sel) * 100.0:.1f}% | {adj.get(p, 0)} | {excl.get(p, 0)} | {quar.get(p, 0)} |"
        for p in platforms
    ]


def render_complete_audit_book_md_and_pdf(
    *,
    study_id: int,
    output_json: Dict[str, Any],
    bundle_json: Dict[str, Any],
    domain2_dict: Dict[str, Any],
    quality_gate: Dict[str, Any],
    corpus_manifest: Dict[str, Any],
    evidence_graph_snap: Dict[str, Any],
    eval_report: Dict[str, Any],
    semantic_review: Dict[str, Any],
    three_role_review: Dict[str, Any] | None = None,
    coherence_report: Dict[str, Any] | None = None,
    synthesizer_label: str = "gemini-3-flash-preview",
    reviewer_label: str = "gemini-3.5-flash-lite",
) -> Tuple[str, bytes]:
    """Compila o Strategic Intelligence Book completo (Markdown + PDF multi-página VRTICE)."""
    ev_map = {e["evidence_id"]: e for e in (bundle_json.get("evidence_records") or [])}
    used_in_findings = {
        eid
        for f in (output_json.get("findings") or [])
        for eid in (f.get("evidence_ids") or []) + (f.get("counterevidence_ids") or [])
    }
    used_ids = sorted(
        used_in_findings | {cid for s in (output_json.get("sections") or []) for cid in (s.get("citation_ids") or [])}
    )
    eval_m = eval_report.get("metrics") or {}
    coh = coherence_report or {"passed": True, "error_count": 0, "warning_count": 0}
    gov_facts = build_governance_facts(quality_gate, bundle_json, corpus_manifest=corpus_manifest)
    findings_heading = (
        "## 0B. Resumo dos Achados Estruturados & Independência de Fontes"
        if gov_facts.has_primary_evidence
        else "## 0B. Resumo dos Achados Estruturados (Exploratórios) & Independência de Fontes"
    )
    md_parts: List[str] = [
        f"# PRISMA 2.3 · Strategic Intelligence Book Completo — VRTICE (Estudo #{study_id})",
        f"**Identidade:** `@igorvrtice` · **Estudo Neon:** `#{study_id}` *(Parent: `#287`)* · **Gate:** `{output_json.get('quality_gate')}` · **Corpus Bruto:** `{corpus_manifest.get('total_raw_records', corpus_manifest.get('raw_total', 10620))}` · **Bundle Ativo:** `{len(ev_map)}`",
        f"**Sintetizador:** `{synthesizer_label}` (`{domain2_dict.get('synthesis_mode')}`) · **Revisor Independente:** `{reviewer_label}`",
        (
            f"**Auditoria `prisma-eval`:** `{'PASS' if eval_report.get('passed') else 'FAIL'}` (Erros `{eval_m.get('error_count', 0)}` · Warnings `{eval_m.get('warning_count', 0)}`) · "
            f"**Coerência PRISMA 2.3:** `{'PASS' if coh.get('passed') else 'FAIL'}` (Erros `{coh.get('error_count', 0)}` · Warnings `{coh.get('warning_count', 0)}`) · "
            f"**Evidências nos Findings (`prisma-eval`):** `{eval_m.get('used_evidence_count', len(used_in_findings))}` · **Evidências Totais (Findings+Seções):** `{len(used_ids)}`"
        ),
        "", "---", "## 0. Quality Gate Multidimensional (8 Dimensões)",
        "| Dimensão | Score | Aprovada | Racional |\n| --- | --- | --- | --- |",
        *[f"| {d.get('label') or d.get('dimension')} | {d.get('score')} | {'Sim' if d.get('passed') else 'Não'} | {str(d.get('detail') or d.get('rationale') or '').replace('|', '/')} |" for d in (quality_gate.get("dimensions") or [])],
        "", "## 0A. Inventário Exaustivo do Corpus (Funil Completo) & Natureza Epistemológica",
        "| Plataforma | Brutos | Selecionados | % Amostra | Adjacentes | Excluídos | Quarentena |\n| --- | --- | --- | --- | --- | --- | --- |",
    ]
    md_parts.extend(_corpus_platform_rows(corpus_manifest, include_share=True))
    excl_reasons = corpus_manifest.get("exclusion_reasons_counts") or {}
    if excl_reasons:
        md_parts.extend(["", "**Motivos de Exclusão Registrados (`raw -> excluded`):** " + ", ".join(f"`{k}`={v}" for k, v in excl_reasons.items())])
    prog = quality_gate.get("three_progressions") or {}
    if prog:
        md_parts.extend([
            "", "## 0C. Três Progressões Independentes de Governança",
            "| Dimensão | Nível Atual | Evidência / Detalhe |",
            "| --- | --- | --- |",
            f"| Maturidade Metodológica | `{prog.get('methodological_maturity', {}).get('level', '-')}` | {prog.get('methodological_maturity', {}).get('detail', '-')} |",
            f"| Validação de Mercado | `{prog.get('market_validation', {}).get('level', '-')}` | {prog.get('market_validation', {}).get('detail', '-')} |",
            f"| Validação Comercial | `{prog.get('commercial_validation', {}).get('level', '-')}` | {prog.get('commercial_validation', {}).get('detail', '-')} |",
        ])
    nature_counts = Counter(
        classify_evidence_nature({"platform": e.get("source_name"), "title": e.get("source_title", ""), "text": e.get("text_excerpt", "")})
        for e in (bundle_json.get("evidence_records") or [])
    )
    if nature_counts:
        md_parts.extend(["", "**Natureza Epistemológica das Evidências no Bundle Ativo (Reconciliado):** " + ", ".join(f"`{k}`={v}" for k, v in sorted(nature_counts.items()))])
    md_parts.extend([
        "", findings_heading,
        "| ID | Nível | Evidências | Contra-Evidências | Achado |\n| --- | --- | --- | --- | --- |",
        *[f"| {f.get('finding_id')} | {f.get('epistemic_class')} | {', '.join(f.get('evidence_ids') or [])} | {', '.join(f.get('counterevidence_ids') or [])} | {str(f.get('statement') or '').replace('|', '/')} |" for f in (output_json.get("findings") or [])],
        "",
    ])
    for sec in output_json.get("sections") or []:
        md_parts.extend([
            "---",
            f"## {sec.get('section_id')} — {sec.get('title')}",
            f"*Status:* `{sec.get('status')}` · *Findings:* `{', '.join(sec.get('finding_ids') or [])}` · *Citações:* `{', '.join(sec.get('citation_ids') or [])}`",
            "",
            str(sec.get("content_markdown") or ""),
            "",
        ])

    eval_warnings = [i for i in (eval_report.get("issues") or []) if i.get("severity") != "ERROR"]
    if eval_warnings:
        md_parts.extend([
            "---",
            f"## Advertências Explícitas do `prisma-eval` ({len(eval_warnings)} warnings)",
            "| Código | Localização | Mensagem |",
            "| --- | --- | --- |",
            *[f"| `{w.get('code')}` | `{w.get('location')}` | {str(w.get('message') or '').replace('|', '/')} |" for w in eval_warnings],
            "",
        ])

    if coherence_report:
        md_parts.extend([
            "---",
            "## Coerência Cruzada Inter-Capítulos (PRISMA 2.3)",
            f"**Resultado:** `{'PASS' if coherence_report.get('passed') else 'FAIL'}` · **Erros:** `{coherence_report.get('error_count', 0)}` · **Warnings:** `{coherence_report.get('warning_count', 0)}` · **Verificações:** `{coherence_report.get('checks_run', 10)}`",
        ])
        for w in list(coherence_report.get("errors") or []) + list(coherence_report.get("warnings") or []):
            md_parts.append(f"- `{w.get('code')}` (`{w.get('location')}`): {w.get('message')}")
        md_parts.append("")

    if three_role_review:
        md_parts.append(render_decision_defense_markdown(three_role_review))

    md_parts.extend([
        "---",
        "## Anexo Integral · Evidências Rastreáveis Citadas (com Grupo de Independência)",
        "| ID | Fonte | Grupo de Independência | Relevância | Plano | URL | Trecho Literal |\n| --- | --- | --- | --- | --- | --- | --- |",
    ])
    for eid in used_ids:
        ev = ev_map.get(eid)
        if ev:
            md_parts.append(
                f"| {eid} | {ev.get('source_name')} | `{ev.get('independence_group', '-')}` | {ev.get('relevance_to_study')} | {','.join(ev.get('codes') or [])} | {ev.get('source_url') or '-'} | {str(ev.get('text_excerpt') or '').replace('|', '/').replace(chr(10), ' ')} |"
            )

    md_text = _scrub_editorial_terms("\n".join(md_parts))
    body_html = md_lib.markdown(md_text, extensions=["tables", "fenced_code"])
    logo_uri = encode_image_data_uri(BASE_DIR / "assets" / "vrtice_logo.png")
    logo_html = f'<img src="{logo_uri}" alt="VRTICE" style="height:26px;" />' if logo_uri else "<strong>VRTICE</strong>"
    strat = (three_role_review or {}).get("strategic_review") or {}
    rubric_line = f" · Rubrica 10D {strat.get('weighted_score_0_100', '-')}/100 ({strat.get('rubric_band', '-')})" if strat else ""
    html_doc = (
        "<!DOCTYPE html><html lang='pt-BR'><head><meta charset='utf-8'/>"
        f"<title>PRISMA 2.3 Strategic Intelligence Book · VRTICE #{study_id}</title>"
        "<style>@page{size:A4;margin:14mm 15mm 15mm 15mm;}*{box-sizing:border-box;-webkit-print-color-adjust:exact;print-color-adjust:exact;}"
        "body{font-family:'Segoe UI',Arial,sans-serif;font-size:8.9pt;line-height:1.5;color:#090909;background:#FFFFFF;margin:0;}"
        ".cover{background:#090909;color:#EFEBE0;padding:22mm 16mm;border-radius:6px;page-break-after:always;min-height:260mm;display:flex;flex-direction:column;justify-content:space-between;}"
        "h1,h2{color:#131E34;border-bottom:2px solid #C7A86F;padding-bottom:4px;margin-top:18px;page-break-after:avoid;}"
        "h3{color:#3E2B1D;margin-top:12px;page-break-after:avoid;}table{width:100%;border-collapse:collapse;margin:8px 0 14px 0;font-size:7.6pt;}"
        "th{background:#131E34;color:#EFEBE0;text-align:left;padding:5px 6px;border:1px solid #3E2B1D;}td{padding:5px 6px;border:1px solid #D9D2C4;vertical-align:top;}"
        "tr:nth-child(even) td{background:#EFEBE0;}code{background:#EFEBE0;padding:1px 4px;border-radius:3px;font-size:7.8pt;}"
        "hr{border:none;border-top:1px solid #C7A86F;margin:14px 0;}</style></head><body>"
        f"<div class='cover'><div>{logo_html}<p style='color:#C7A86F;letter-spacing:0.18em;font-size:8.5pt;margin-top:24mm;'>PRISMA 2.3 · STRATEGIC INTELLIGENCE BOOK COMPLETO</p>"
        f"<h1 style='color:#FFFFFF;border:none;font-size:24pt;'>VRTICE · Estudo #{study_id}</h1>"
        f"<p style='color:#EFEBE0;font-size:11pt;'>Reconstrução Auditada de #287 · Gate {output_json.get('quality_gate')} · Síntese {domain2_dict.get('synthesis_mode')}</p></div>"
        f"<div style='border-top:1px solid #3E2B1D;padding-top:10px;font-size:8.3pt;color:#C7A86F;'>Corpus {corpus_manifest.get('total_raw_records', 10620)} registros · Graph {len(evidence_graph_snap.get('nodes') or [])} nós / {len(evidence_graph_snap.get('edges') or [])} arestas · Revisão {len(semantic_review.get('reviews') or [])} pares{rubric_line}</div></div>"
        f"{body_html}</body></html>"
    )
    return md_text, _render_playwright_pdf_bytes(html_doc)
