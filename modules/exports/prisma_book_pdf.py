"""
MARCO ZERO · VRTICE — Exportação Editorial do Strategic Intelligence Book (`prisma_book_pdf.py`).
Compila o payload 4 Peças / 11 Partes do `book_compiler` em Markdown completo, HTML A4
na paleta VRTICE (#090909, #131E34, #3E2B1D, #C7A86F, #EFEBE0, #FFFFFF) e PDF binário.
Respeita ADR-04 (zero ocorrências de 'dossiê').
"""

from __future__ import annotations

import html
import os
import re
from typing import Any, Dict, List, Tuple

from modules.exports.prisma_book_domain2_md import (
    render_corpus_audit_and_graph_markdown,
    render_domain2_part_markdown,
)
from modules.exports.xray_editorial_charts import BASE_DIR, encode_image_data_uri
from modules.exports.xray_editorial_styles import SOVEREIGN_PRINT_CSS


def _e(val: Any) -> str:
    return html.escape(str(val or "").strip(), quote=True)


def _slugify(val: str) -> str:
    clean = re.sub(r"[^a-zA-Z0-9]+", "-", (val or "VRTICE").strip()).strip("-")
    return clean[:48] or "VRTICE"


def _fmt_table(headers: List[str], rows: List[List[Any]]) -> str:
    if not rows:
        return "_Sem registros nesta seção._\n"
    head = "| " + " | ".join(headers) + " |"
    sep = "| " + " | ".join(["---"] * len(headers)) + " |"
    body = ["| " + " | ".join(str(c or "-").replace("|", "/").replace("\n", " ") for c in r) + " |" for r in rows]
    return "\n".join([head, sep, *body]) + "\n"


def _render_part_md(part: Dict[str, Any]) -> str:
    roman = str(part.get("roman") or "")
    title = str(part.get("title") or "")
    dims = ", ".join(part.get("dimensions_covered") or [])
    cap = str(part.get("epistemic_cap") or "E4_hypothesis")
    summary = str(part.get("summary") or "")
    c = part.get("content") or {}

    lines = [f"### Parte {roman} — {title}", f"*Dimensões:* `{dims}` · *Teto Epistemológico:* `{cap}`", "", summary, ""]
    num = int(part.get("part_number") or 0)

    if num == 2 and c.get("D01"):
        pestel = (c["D01"].get("pestel_matrix") or [])
        lines.append("#### Matriz PESTEL (D01)")
        lines.append(_fmt_table(["Eixo", "Evidências", "Nível"], [[p.get("label"), p.get("evidence_count"), p.get("epistemic_level")] for p in pestel]))
        porter = (c.get("D02") or {}).get("porter_five_forces") or []
        lines.append("#### 5 Forças de Porter & Estrutura (D02)")
        lines.append(_fmt_table(["Força", "Leitura", "Nível"], [[f.get("force"), f.get("status"), f.get("epistemic_level")] for f in porter]))
    elif num == 3 and c.get("D04"):
        lines.append(render_domain2_part_markdown(c.get("D04") or {}, c.get("D05") or {}, c.get("D06") or {}))
    elif num == 4 and c.get("D07"):
        rows = c["D07"].get("brand_reality_gap_table") or []
        lines.append("#### Brand Reality Gap (D07)")
        lines.append(_fmt_table(["Dimensão", "Pretensão", "Percepção", "Entrega", "Nível"], [[r.get("dimension"), r.get("pretensao_empresa"), r.get("percepcao_publica"), r.get("evidencia_entrega"), r.get("epistemic_level")] for r in rows]))
    elif num == 5 and c.get("D03"):
        comp = ((c["D03"].get("five_groups") or {}).get("concorrentes_diretos") or [])
        lines.append("#### Concorrentes Diretos / SERP Observados (D03)")
        lines.append(_fmt_table(["Domínio", "Posição", "Headline", "Preços"], [[x.get("name"), x.get("serp_position"), x.get("headline"), ", ".join(x.get("pricing_mentions") or []) or "-"] for x in comp]))
    elif num == 6 and c.get("D09"):
        led = c["D09"].get("mechanism_ledger") or {}
        lines.append(f"- **Mecanismo analisado:** {led.get('claimed_mechanism')}")
        lines.append(f"- **Regra Epistemológica:** {led.get('epistemic_separation_rule')}")
        lines.append(f"- **Status de Alegações:** `{led.get('allowed_claims_status')}`\n")
    elif num == 7 and c.get("D10"):
        opps = c["D10"].get("opportunities") or []
        lines.append("#### Oportunidades Prioritárias (D10)")
        lines.append(_fmt_table(["ID", "Oportunidade", "Status", "Nível"], [[o.get("opportunity_id"), o.get("title"), o.get("validation_status"), o.get("epistemic_level")] for o in opps]))
        alts = (c.get("D11") or {}).get("positioning_alternatives") or []
        lines.append("#### Alternativas de Posicionamento (D11)")
        lines.append(_fmt_table(["Opção", "Categoria de Referência", "Proposta", "Sacrifício Principal"], [[a.get("title"), a.get("categoria_referencia"), a.get("proposta_valor"), ", ".join(a.get("sacrificios_estrategicos") or [])] for a in alts]))
    elif num == 8 and c.get("D12"):
        se = c["D12"].get("seven_elements") or {}
        def _fmt_d12_val(val: Any) -> str:
            if isinstance(val, list):
                return ", ".join(str(x) for x in val)
            if isinstance(val, dict):
                return "; ".join(
                    f"{k}: {', '.join(str(z) for z in v) if isinstance(v, list) else v}"
                    for k, v in val.items()
                )
            return str(val)
        lines.append(_fmt_table(["Elemento", "Definição"], [[k, _fmt_d12_val(v)] for k, v in se.items()]))
    elif num == 9 and c.get("D13"):
        ch = c["D13"].get("recommended_channels") or []
        lines.append(_fmt_table(["Canal", "Prioridade", "Papel Estratégico", "Métrica"], [[x.get("channel"), x.get("priority"), x.get("role"), x.get("metric")] for x in ch]))
    elif num == 10 and c.get("D14"):
        alloc = c["D14"].get("allocation_parameters") or {}
        lines.append(f"- **Mix Marca vs. Ativação:** `{(alloc.get('brand_vs_activation_split') or {}).get('ratio')}` (`{(alloc.get('brand_vs_activation_split') or {}).get('status')}`)")
        lines.append(f"- **Mix Olavo:** `{(alloc.get('olavo_mix') or {}).get('ratio')}` (`{(alloc.get('olavo_mix') or {}).get('status')}`)")
        sched = c["D14"].get("E_cronograma_execucao") or []
        lines.append(_fmt_table(["Atividade", "Prazo", "Canal", "Indicador"], [[s.get("atividade"), s.get("prazo"), s.get("canal"), s.get("indicador")] for s in sched]))
    elif num == 11 and c.get("D15"):
        exps = c["D15"].get("causal_experiments_plan") or []
        lines.append("#### Experimentos, Pilotos & Monitoramento (D15)")
        lines.append(_fmt_table(["Código", "Tipo de Estudo", "Desenho", "Baseline", "Amostra/Braço", "Amostra Total", "Poder", "Métrica"], [[e.get("experiment_code"), e.get("study_type") or "controlled_experiment", e.get("causal_design"), e.get("baseline_status"), e.get("sample_size_per_arm") or "-", e.get("total_sample_size") or e.get("minimum_sample_size"), e.get("power") or "-", e.get("primary_metric")] for e in exps]))

    return "\n".join(lines) + "\n"


def build_strategic_book_markdown(book_payload: Dict[str, Any]) -> str:
    """Renderiza as 4 Peças e 11 Partes do Strategic Intelligence Book em Markdown auditável."""
    m = book_payload.get("metadata") or {}
    p1 = book_payload.get("piece_01_executive_brief") or {}
    p2 = book_payload.get("piece_02_strategic_book") or {}
    p3 = book_payload.get("piece_03_evidence_annex") or {}
    p4 = book_payload.get("piece_04_cockpit_state") or {}
    qg = p1.get("quality_gate") or {}

    out: List[str] = [
        f"# PRISMA 2.1 · Strategic Intelligence Book — {m.get('client_name', 'Cliente')}",
        f"**Identidade:** `{m.get('social_handle', '')}` · **Estudo:** `#{m.get('study_id')}` *(Parent: `#{m.get('parent_study_id')}`)* · **Vertical:** `{m.get('vertical_slug')}`",
        f"**Modalidade:** `{m.get('modality')}` · **Quality Gate:** `{m.get('gate_level')}` · **Corpus:** `{m.get('corpus_total_records')}` relatos no Data Lake · **Evidências Indexadas:** `{m.get('evidences_indexed_count')}`",
        "",
        "---",
        "## Peça 01 · Executive Intelligence Brief",
        "",
        "### Quality Gate Multidimensional (8 Dimensões)",
        _fmt_table(["Dimensão", "Score", "Aprovada", "Racional"], [[d.get("label") or d.get("dimension"), d.get("score"), "Sim" if d.get("passed") else "Não", d.get("detail") or d.get("rationale")] for d in (qg.get("dimensions") or [])]),
        "### Decisões Prioritárias",
        _fmt_table(["Código", "Decisão", "Nível", "Experimento"], [[d.get("decision_code"), d.get("title"), d.get("epistemic_level"), d.get("validation_experiment")] for d in (p1.get("priority_decisions") or [])]),
        "### Lacunas Críticas & O Que Não Foi Pesquisado",
        "\n".join(f"- {g}" for g in (p1.get("critical_risks_and_gaps") or [])),
        "",
        "---",
        "## Peça 02 · Strategic Intelligence Book (11 Partes Editoriais)",
        "",
    ]

    for part in p2.get("parts") or []:
        out.append(_render_part_md(part))

    corp = p3.get("corpus_summary") or {}
    by_plat = corp.get("by_platform") or {}
    by_lang = corp.get("by_lang") or {}
    audit_md, graph_md = render_corpus_audit_and_graph_markdown(p3, p4)
    def _fmt_kv(d: Any) -> str:
        if not isinstance(d, dict) or not d:
            return "-"
        return ", ".join(f"{k}: {v}" for k, v in d.items())

    out.extend([
        "---",
        "## Peça 03 · Evidence & Methodology Annex",
        "### Distribuição do Corpus Vertical no Data Lake",
        _fmt_table(["Plataforma", "Registros"], [[k, v] for k, v in by_plat.items()]),
        f"**Idiomas:** {_fmt_kv(by_lang)} · **Classes:** {_fmt_kv(corp.get('by_evidence_class'))} · **Sinais:** {_fmt_kv(corp.get('by_signal_class'))}",
        "",
        audit_md,
        "### Amostra de Evidências Rastreáveis `[E0xx]`",
        _fmt_table(["Código", "Plataforma", "Tipo", "Trecho"], [[e.get("code"), e.get("platform"), e.get("evidence_type"), e.get("excerpt")] for e in (p3.get("evidence_sample_index") or [])[:40]]),
        "---",
        "## Peça 04 · Strategic Intelligence Cockpit",
        f"- **Linhagem:** Estudo `#{ (p4.get('lineage') or {}).get('study_id') }` (reconstrução auditada de `#{ (p4.get('lineage') or {}).get('parent_study_id') }`)",
        f"- **Evidence Graph:** `{(p4.get('evidence_graph_summary') or {}).get('nodes_count', 0)}` nós · `{(p4.get('evidence_graph_summary') or {}).get('edges_count', 0)}` arestas",
        graph_md,
        f"- **Radar Prospectivo:** {', '.join(str(k) for k in ((p4.get('prospective_radar') or {}).get('levels') or {}).keys())}",
    ])
    return "\n".join(out)


def build_strategic_book_html(book_payload: Dict[str, Any]) -> str:
    """Compila HTML A4 oficial VRTICE para o Strategic Intelligence Book (4 Peças · 11 Partes)."""
    m = book_payload.get("metadata") or {}
    p1 = book_payload.get("piece_01_executive_brief") or {}
    p2 = book_payload.get("piece_02_strategic_book") or {}
    p3 = book_payload.get("piece_03_evidence_annex") or {}
    p4 = book_payload.get("piece_04_cockpit_state") or {}
    qg = p1.get("quality_gate") or {}
    d2_part = next((pt for pt in (p2.get("parts") or []) if pt.get("part_number") == 3), {})
    d04 = (d2_part.get("content") or {}).get("D04") or {}
    d06 = (d2_part.get("content") or {}).get("D06") or {}
    eg_sum = p4.get("evidence_graph_summary") or {}
    d2_badge = f"Needs={len(d04.get('needs_map') or [])} · Objeções={len(d06.get('traceable_objections') or d06.get('objection_cards') or [])} · Hipóteses={len(d06.get('commercial_hypotheses') or [])}"
    eg_badge = f"Nós={eg_sum.get('nodes_count', 0)} · Arestas={eg_sum.get('edges_count', 0)} · Órfãs={eg_sum.get('orphan_decisions_count', 0)} · Integridade={eg_sum.get('chain_integrity_ratio', 0.0)}"

    logo_uri = encode_image_data_uri(BASE_DIR / "assets" / "vrtice_logo.png")
    logo_html = f'<img class="vrtice-logo-sm" src="{logo_uri}" alt="VRTICE" />' if logo_uri else '<span class="wordmark">VRTICE</span>'

    dim_rows = "".join(
        f"<tr><td>{_e(d.get('label') or d.get('dimension'))}</td><td><strong>{_e(d.get('score'))}/100</strong></td><td>{_e('PASS' if d.get('passed') else 'ATENÇÃO')}</td></tr>"
        for d in (qg.get("dimensions") or [])
    )
    parts_html = "".join(
        f'<div style="background:#FFFFFF;border:1px solid #D9D2C4;border-left:4px solid #C7A86F;border-radius:10px;padding:12px 14px;margin-bottom:10px;">'
        f'<div style="font-size:8pt;font-weight:700;color:#3E2B1D;letter-spacing:0.1em;text-transform:uppercase;">Parte {_e(pt.get("roman"))} · {_e(", ".join(pt.get("dimensions_covered") or []))} · Teto {_e(pt.get("epistemic_cap"))}</div>'
        f'<div style="font-size:11pt;font-weight:700;color:#090909;margin:3px 0;">{_e(pt.get("title"))}</div>'
        f'<div style="font-size:9pt;color:#131E34;line-height:1.45;">{_e(pt.get("summary"))}</div>'
        f"</div>"
        for pt in (p2.get("parts") or [])
    )
    ev_rows = "".join(
        f"<tr><td><strong>{_e(ev.get('code'))}</strong></td><td>{_e(ev.get('platform'))}</td><td>{_e(str(ev.get('excerpt'))[:150])}</td></tr>"
        for ev in (p3.get("evidence_sample_index") or [])[:20]
    )

    pages = [
        f"""
        <section class="page page-dark" style="background:#090909;color:#EFEBE0;">
          <div class="header-bar">{logo_html}<div class="page-tag">PRISMA 2.0 · STRATEGIC INTELLIGENCE BOOK</div></div>
          <div style="margin-top:26mm;">
            <div style="color:#C7A86F;font-size:9pt;letter-spacing:0.18em;text-transform:uppercase;">Peça 01 · Executive Intelligence Brief</div>
            <h1 style="font-size:26pt;margin:8px 0;color:#FFFFFF;">{_e(m.get('client_name'))}</h1>
            <p style="color:#EFEBE0;font-size:11pt;">{_e(m.get('subniche_name'))} · Modalidade <strong>{_e(m.get('modality'))}</strong> · Portão <strong>{_e(m.get('gate_level'))}</strong></p>
            <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-top:16px;">
              <div style="border:1px solid #3E2B1D;padding:10px;border-radius:8px;background:#131E34;"><div style="font-size:8pt;color:#C7A86F;">CORPUS SILVER</div><div style="font-size:18pt;font-weight:700;">{_e(m.get('corpus_total_records'))}</div></div>
              <div style="border:1px solid #3E2B1D;padding:10px;border-radius:8px;background:#131E34;"><div style="font-size:8pt;color:#C7A86F;">EVIDÊNCIAS</div><div style="font-size:18pt;font-weight:700;">{_e(m.get('evidences_indexed_count'))}</div></div>
              <div style="border:1px solid #3E2B1D;padding:10px;border-radius:8px;background:#131E34;"><div style="font-size:8pt;color:#C7A86F;">LINHAGEM</div><div style="font-size:14pt;font-weight:700;">#{_e(m.get('study_id'))} ← #{_e(m.get('parent_study_id'))}</div></div>
            </div>
          </div>
          <div style="margin-top:14mm;background:#131E34;padding:12px;border-radius:10px;">
            <table style="width:100%;font-size:8.5pt;color:#EFEBE0;"><thead><tr><th>Dimensão Quality Gate</th><th>Score</th><th>Status</th></tr></thead><tbody>{dim_rows}</tbody></table>
          </div>
        </section>
        """,
        f"""
        <section class="page" style="background:#EFEBE0;color:#090909;">
          <div class="header-bar">{logo_html}<div class="page-tag">PEÇA 02 · 11 PARTES EDITORIAIS (D01–D15)</div></div>
          {parts_html}
        </section>
        """,
        f"""
        <section class="page" style="background:#FFFFFF;color:#090909;">
          <div class="header-bar">{logo_html}<div class="page-tag">PEÇA 03–04 · ANEXO DE EVIDÊNCIAS & COCKPIT</div></div>
          <div style="background:#131E34;color:#EFEBE0;padding:10px 12px;border-radius:8px;margin-bottom:10px;border-left:4px solid #C7A86F;font-size:8.5pt;">
            <div><strong>Domínio II (Human Intelligence):</strong> {_e(d2_badge)}</div>
            <div style="margin-top:4px;"><strong>Evidence Graph:</strong> {_e(eg_badge)}</div>
          </div>
          <table style="width:100%;font-size:8.5pt;border-collapse:collapse;"><thead><tr><th>Código</th><th>Fonte</th><th>Trecho Auditável</th></tr></thead><tbody>{ev_rows}</tbody></table>
        </section>
        """,
    ]
    return (
        "<!DOCTYPE html><html lang='pt-BR'><head><meta charset='utf-8'/>"
        f"<title>Strategic Intelligence Book · {_e(m.get('client_name'))}</title>"
        f"<style>{SOVEREIGN_PRINT_CSS}</style>"
        "</head><body style='background:#090909;margin:0;'>"
        + "".join(pages)
        + "</body></html>"
    )


def render_strategic_book_pdf_bytes(book_payload: Dict[str, Any], *, engine: str = "auto") -> Tuple[bytes, str]:
    """Gera PDF do Strategic Intelligence Book (Playwright Chromium com fallback FPDF determinístico)."""
    html_doc = build_strategic_book_html(book_payload)
    m = book_payload.get("metadata") or {}
    slug = _slugify(str(m.get("client_name") or "VRTICE"))
    filename = f"Strategic-Intelligence-Book-VRTICE-{slug}.pdf"

    use_playwright = engine == "playwright" or (engine == "auto" and "PYTEST_CURRENT_TEST" not in os.environ)
    if use_playwright:
        try:
            from modules.exports.xray_pdf_generator import _render_playwright_pdf_bytes

            return _render_playwright_pdf_bytes(html_doc), filename
        except Exception:
            pass

    from modules.exports.xray_pdf_generator import SovereignXRayPDF

    pdf = SovereignXRayPDF(
        str(m.get("client_name") or "VRTICE"),
        str(m.get("vertical_slug") or "PRISMA 2.0"),
        str(m.get("subniche_name") or ""),
    )
    pdf.add_page()
    pdf.section_heading("Strategic Intelligence Book", f"{m.get('client_name', 'VRTICE')} ({m.get('gate_level', 'G1')})")
    for pt in ((book_payload.get("piece_02_strategic_book") or {}).get("parts") or []):
        pdf.card_paragraph(
            f"Parte {pt.get('roman')} — {pt.get('title')}",
            f"{pt.get('summary')} [Teto: {pt.get('epistemic_cap')}]",
            dark=False,
        )
    return bytes(pdf.output()), filename
