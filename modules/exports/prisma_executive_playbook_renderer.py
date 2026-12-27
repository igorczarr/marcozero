"""
PRISMA 2.4 · Renderizador Editorial do Livro Executivo (Peça 1: Markdown + 3 SVGs VRTICE + PDF Playwright).

Mantém a paleta oficial VRTICE (#090909, #131E34, #3E2B1D, #C7A86F, #EFEBE0, #FFFFFF),
zero tons rosados e zero uso da palavra proibida (ADR-04, ADR-01 < 300 linhas).
"""
from __future__ import annotations

import html
import re
from typing import Any, Dict, List, Tuple

import markdown as md_lib

from modules.exports.xray_editorial_charts import BASE_DIR, encode_image_data_uri
from modules.exports.xray_pdf_generator import _render_playwright_pdf_bytes


def _scrub_exec(text: str) -> str:
    clean = re.sub(r"dossi[eê]", "playbook", text, flags=re.IGNORECASE)
    return re.sub(r"\{\{gov:([a-z_]+)\}\}", "", clean)


def build_vrtice_method_svg() -> str:
    """Fluxograma SVG das 4 Fases Canônicas do Método de Implantação Progressiva."""
    phases = [
        ("FASE 1", "Diagnóstico", "Mapeamento + Liberdade de Vetar"),
        ("FASE 2", "1 Processo Crítico", "Escopo Fixo & Marco de Entrega"),
        ("FASE 3", "Expansão Modular", "Integração Progressiva"),
        ("FASE 4", "Gestão Assistida", "Rotina + Margem Mensurada"),
    ]
    boxes = []
    for idx, (tag, title, sub) in enumerate(phases):
        x = 18 + idx * 184
        fill = "#131E34" if idx != 1 else "#3E2B1D"
        boxes.append(
            f'<rect x="{x}" y="24" width="160" height="86" rx="8" fill="{fill}" stroke="#C7A86F" stroke-width="1.6"/>'
            f'<text x="{x+12}" y="44" fill="#C7A86F" font-size="10" font-weight="700">{tag}</text>'
            f'<text x="{x+12}" y="66" fill="#FFFFFF" font-size="13" font-weight="700">{html.escape(title)}</text>'
            f'<text x="{x+12}" y="86" fill="#EFEBE0" font-size="9.5">{html.escape(sub)}</text>'
        )
        if idx < 3:
            ax = x + 162
            boxes.append(f'<line x1="{ax}" y1="67" x2="{ax+18}" y2="67" stroke="#C7A86F" stroke-width="2"/><polygon points="{ax+18},62 {ax+24},67 {ax+18},72" fill="#C7A86F"/>')
    return (
        '<svg viewBox="0 0 760 132" xmlns="http://www.w3.org/2000/svg" style="width:100%;max-width:740px;margin:10px 0;">'
        '<rect width="760" height="132" rx="8" fill="#EFEBE0" stroke="#C7A86F" stroke-width="1"/>'
        + "".join(boxes) + "</svg>"
    )


def build_three_progressions_svg(quality_gate: Dict[str, Any], corpus_manifest: Dict[str, Any]) -> str:
    """Painel SVG das 3 Progressões Independentes + Distribuição Limpa do Corpus."""
    prog = quality_gate.get("three_progressions") or {}
    rows = [
        ("Maturidade Metodológica", str((prog.get("methodological_maturity") or {}).get("level") or "EXPLORATORY"), int((prog.get("methodological_maturity") or {}).get("score") or 58)),
        ("Validação de Mercado (Classe A)", str((prog.get("market_validation") or {}).get("level") or "NOT_STARTED"), 100 if (prog.get("market_validation") or {}).get("has_class_a") else 12),
        ("Validação Comercial (Classe B)", str((prog.get("commercial_validation") or {}).get("level") or "NOT_STARTED"), 100 if (prog.get("commercial_validation") or {}).get("has_class_b") else 12),
    ]
    bars = []
    for idx, (label, lvl, pct) in enumerate(rows):
        y = 26 + idx * 42
        w = max(16, int((pct / 100.0) * 320))
        bars.append(
            f'<text x="18" y="{y+14}" fill="#090909" font-size="11" font-weight="600">{html.escape(label)}</text>'
            f'<rect x="235" y="{y}" width="320" height="18" rx="4" fill="#EFEBE0" stroke="#3E2B1D" stroke-width="0.8"/>'
            f'<rect x="235" y="{y}" width="{w}" height="18" rx="4" fill="#131E34"/>'
            f'<text x="566" y="{y+13}" fill="#3E2B1D" font-size="10.5" font-weight="700">{html.escape(lvl)}</text>'
        )
    sel = corpus_manifest.get("selected_by_platform") or {}
    cap = f"Amostra Saneada: {sum(int(v or 0) for v in sel.values())} registros ({len(sel)} fontes) | Gate: {quality_gate.get('gate_level', 'G1_EXPLORATORY')}"
    return (
        '<svg viewBox="0 0 760 172" xmlns="http://www.w3.org/2000/svg" style="width:100%;max-width:740px;margin:10px 0;">'
        '<rect width="760" height="172" rx="8" fill="#FFFFFF" stroke="#C7A86F" stroke-width="1.2"/>'
        + "".join(bars)
        + f'<text x="18" y="156" fill="#3E2B1D" font-size="10">{html.escape(cap)}</text></svg>'
    )


def build_positioning_matrix_svg() -> str:
    """Matriz Competitiva SVG 2x2: Acompanhamento Humano vs Estrutura Operacional."""
    pts = [
        (170, 175, "Planilhas & WhatsApp", "#3E2B1D"),
        (210, 72, "ERPs SaaS (Bling / Omie / Conta Azul)", "#131E34"),
        (330, 115, "Gestão de Tarefas (ClickUp)", "#131E34"),
        (540, 130, "Consultorias Tradicionais", "#3E2B1D"),
        (560, 60, "VRTICE · Arquitetura Operacional Assistida", "#C7A86F"),
    ]
    dots = [
        f'<circle cx="{x}" cy="{y}" r="8" fill="{c}" stroke="#090909" stroke-width="1.4"/>'
        f'<text x="{x-45 if x>450 else x+12}" y="{y-12 if y<80 else y+4}" fill="#090909" font-size="10.5" font-weight="700">{html.escape(lbl)}</text>'
        for x, y, lbl, c in pts
    ]
    return (
        '<svg viewBox="0 0 760 220" xmlns="http://www.w3.org/2000/svg" style="width:100%;max-width:740px;margin:10px 0;">'
        '<rect width="760" height="220" rx="8" fill="#EFEBE0" stroke="#C7A86F" stroke-width="1"/>'
        '<line x1="380" y1="24" x2="380" y2="196" stroke="#3E2B1D" stroke-dasharray="4,4"/>'
        '<line x1="40" y1="110" x2="720" y2="110" stroke="#3E2B1D" stroke-dasharray="4,4"/>'
        '<text x="380" y="18" text-anchor="middle" fill="#131E34" font-size="10" font-weight="700">ALTA ESTRUTURA OPERACIONAL</text>'
        '<text x="380" y="212" text-anchor="middle" fill="#131E34" font-size="10" font-weight="700">CONTROLES INFORMAIS</text>'
        '<text x="48" y="104" fill="#3E2B1D" font-size="9.5" font-weight="700">SELF-SERVICE</text>'
        '<text x="595" y="104" fill="#3E2B1D" font-size="9.5" font-weight="700">ACOMPANHAMENTO HUMANO</text>'
        + "".join(dots) + "</svg>"
    )


def _format_module_7_markdown(
    m7: Dict[str, Any],
    swipe: Dict[str, Any],
    *,
    gate_level: str = "G1_EXPLORATORY",
    has_class_b: bool = False,
) -> str:
    parts = [
        "---",
        "## Módulo 7 — Central de Ativação Comercial & Copy Aplicável (Modelada no Swipe File)",
    ]
    gl_upper = str(gate_level or "G1_EXPLORATORY").upper()
    if gl_upper in ("G0_BLOCKED", "G1_EXPLORATORY") or not (gl_upper == "G3_VALIDATED" and has_class_b):
        parts.extend([
            f"> **[BLOQUEIO COMERCIAL — {gl_upper}]** Este módulo reúne hipóteses criativas (`E4`/`E5`) para validação qualitativa. **NÃO veicular anúncios pagos nem escalar VSL/LSL** antes das entrevistas Classe A e dos 3–5 pilotos pagos Classe B.",
            "",
        ])
    parts.extend([
        f"**Carta-Modelo Selecionada:** `{swipe.get('title')}` *({swipe.get('category')} · {swipe.get('author')})*",
        f"**Framework:** `{swipe.get('framework')}` · **Big Idea Base:** {swipe.get('reusable_big_idea')}",
        f"**Por que esta carta:** {m7.get('swipe_adaptation_rationale') or swipe.get('fit_reason')}",
        "", "### 7.1 Ganchos (Hooks) por Nível de Consciência",
        "| Consciência | Gancho | Ângulo Estratégico |", "| --- | --- | --- |",
        *[f"| {h.get('awareness')} | {str(h.get('hook') or '').replace('|', '/')} | {str(h.get('angle') or '').replace('|', '/')} |" for h in (m7.get("hooks") or []) if isinstance(h, dict)],
        "", "### 7.2 Temas & Calendário Editorial Executável (4 Semanas)",
        *[f"- **{t.get('theme')}**: {t.get('objective')} *(Prova: {t.get('proof_angle')})*" for t in (m7.get("editorial_themes") or []) if isinstance(t, dict)],
        "", "| Semana | Canal | Formato | Tema | Gancho | CTA | KPI Primário |", "| --- | --- | --- | --- | --- | --- | --- |",
        *[f"| {c.get('week')} | {c.get('channel')} | {c.get('format')} | {c.get('theme')} | {str(c.get('hook') or '').replace('|', '/')} | {c.get('cta')} | {c.get('kpi')} |" for c in (m7.get("editorial_calendar_4_weeks") or []) if isinstance(c, dict)],
        "", "### 7.3 Linha Argumentativa & Quebra de Status Quo",
        *[f"{i}. {step}" for i, step in enumerate(m7.get("argumentative_line") or [], 1)],
        "", f"**Quebra de Status Quo:** {m7.get('status_quo_break') or '-'}",
        "", f"**Construção de Comunidade:** {m7.get('community_architecture') or '-'}",
        "", "### 7.4 Oferta & Garantia de Escopo",
        str(m7.get("offer_and_guarantee_copy") or "-"),
        "",
    ])
    vsl = m7.get("vsl_script") or {}
    parts.extend([f"### 7.5 Roteiro de VSL — {vsl.get('title') or 'VRTICE'} ({vsl.get('estimated_minutes', 6)} min)"])
    for st in vsl.get("sections") or []:
        if isinstance(st, dict):
            parts.extend([f"**[{st.get('stage')}]**", str(st.get("script") or ""), ""])
    lsl = m7.get("lsl_blueprint") or {}
    parts.extend([
        "### 7.6 Estrutura da LSL (Página de Vendas)",
        f"**Headline:** {lsl.get('headline') or '-'}",
        f"**Subheadline:** {lsl.get('subheadline') or '-'}",
        f"**Lead:** {lsl.get('lead') or '-'}",
        *[f"- {b}" for b in (lsl.get("body_blocks") or [])],
        f"**Stack da Oferta:** {lsl.get('offer_stack') or '-'}",
        f"**Garantia:** {lsl.get('guarantee_box') or '-'}",
        *[f"- **Pergunta:** {f.get('q')} — *Resposta:* {f.get('a')}" for f in (lsl.get("faq") or []) if isinstance(f, dict)],
        f"**CTA Final:** {lsl.get('cta') or '-'}",
        "", "### 7.7 Pacote de Anúncios Prontos para Teste (B2B)",
        "| ID | Canal | Papel Decisório | Gancho | Texto Principal | CTA | Métrica |", "| --- | --- | --- | --- | --- | --- | --- |",
        *[f"| {a.get('ad_id')} | {a.get('channel')} | {a.get('target_role')} | {str(a.get('hook') or '').replace('|', '/')} | {str(a.get('primary_text') or '').replace('|', '/')} | {a.get('cta')} | {a.get('primary_metric')} |" for a in (m7.get("ads_pack") or []) if isinstance(a, dict)],
    ])
    return "\n".join(parts)


def render_executive_playbook_md_and_pdf(
    *,
    study_id: int,
    playbook: Dict[str, Any],
    quality_gate: Dict[str, Any],
    corpus_manifest: Dict[str, Any],
) -> Tuple[str, bytes]:
    """Compila a Peça 1 (Livro Executivo Aplicável + SVGs + Módulo 7) em Markdown e PDF A4 VRTICE."""
    svg_prog = build_three_progressions_svg(quality_gate, corpus_manifest)
    svg_method = build_vrtice_method_svg()
    svg_pos = build_positioning_matrix_svg()

    md_parts: List[str] = [
        f"# Marco Zero · Playbook Estratégico Executivo — VRTICE (Estudo #{study_id})",
        f"**Gate Metodológico:** `{quality_gate.get('gate_level', 'G1_EXPLORATORY')}` · **Peça 1 de 2 (Executiva Aplicável)** *(Auditoria completa no Anexo Técnico `Study-{study_id}`)*",
        "", "## Síntese Executiva", str(playbook.get("executive_summary") or ""), "",
    ]
    for mod in playbook.get("modules") or []:
        if not isinstance(mod, dict):
            continue
        mid = str(mod.get("module_id") or "")
        md_parts.extend(["---", f"## {mid} — {mod.get('title')}", str(mod.get("markdown") or ""), ""])
        if mid == "M4":
            md_parts.extend(["*Mapa Visual de Posicionamento Competitivo:*", svg_pos, ""])
        elif mid == "M5":
            md_parts.extend(["*Fluxograma Canônico em 4 Fases (Método de Implantação Progressiva):*", svg_method, ""])
    md_parts.extend(["*Painel das Três Progressões Independentes:*", svg_prog, ""])
    gate_lvl = str(quality_gate.get("gate_level") or "G1_EXPLORATORY")
    has_class_b = bool(((quality_gate.get("three_progressions") or {}).get("commercial_validation") or {}).get("has_class_b"))
    md_parts.append(
        _format_module_7_markdown(
            playbook.get("module_7") or {},
            playbook.get("swipe_letter") or {},
            gate_level=gate_lvl,
            has_class_b=has_class_b,
        )
    )

    md_text = _scrub_exec("\n".join(md_parts))
    body_html = md_lib.markdown(md_text, extensions=["tables", "fenced_code"])
    logo_uri = encode_image_data_uri(BASE_DIR / "assets" / "vrtice_logo.png")
    logo_html = f'<img src="{logo_uri}" alt="VRTICE" style="height:28px;" />' if logo_uri else "<strong>VRTICE</strong>"
    html_doc = (
        "<!DOCTYPE html><html lang='pt-BR'><head><meta charset='utf-8'/>"
        f"<title>VRTICE · Playbook Estratégico Executivo #{study_id}</title>"
        "<style>@page{size:A4;margin:15mm;}*{box-sizing:border-box;-webkit-print-color-adjust:exact;print-color-adjust:exact;}"
        "body{font-family:'Segoe UI',Arial,sans-serif;font-size:9.3pt;line-height:1.58;color:#090909;background:#FFFFFF;margin:0;}"
        ".cover{background:#090909;color:#EFEBE0;padding:24mm 18mm;border-radius:6px;page-break-after:always;min-height:255mm;display:flex;flex-direction:column;justify-content:space-between;}"
        "h1,h2{color:#131E34;border-bottom:2px solid #C7A86F;padding-bottom:4px;margin-top:20px;page-break-after:avoid;}"
        "h3{color:#3E2B1D;margin-top:14px;page-break-after:avoid;}table{width:100%;border-collapse:collapse;margin:10px 0 16px 0;font-size:8pt;}"
        "th{background:#131E34;color:#EFEBE0;text-align:left;padding:6px;border:1px solid #3E2B1D;}td{padding:6px;border:1px solid #D9D2C4;vertical-align:top;}"
        "tr:nth-child(even) td{background:#EFEBE0;}code{background:#EFEBE0;padding:1px 4px;border-radius:3px;}blockquote{background:#EFEBE0;border-left:4px solid #C7A86F;color:#3E2B1D;padding:8px 12px;margin:10px 0;}hr{border:none;border-top:1px solid #C7A86F;margin:16px 0;}</style></head><body>"
        f"<div class='cover'><div>{logo_html}<p style='color:#C7A86F;letter-spacing:0.18em;font-size:8.5pt;margin-top:26mm;'>MARCO ZERO · PLAYBOOK ESTRATÉGICO EXECUTIVO</p>"
        f"<h1 style='color:#FFFFFF;border:none;font-size:24pt;'>VRTICE · Arquitetura Operacional Assistida (#{study_id})</h1>"
        f"<p style='color:#EFEBE0;font-size:11pt;'>Peça 1 de 2 · Inteligência Aplicável + Central de Ativação Modelada no Swipe File</p></div>"
        f"<div style='border-top:1px solid #3E2B1D;padding-top:10px;font-size:8.4pt;color:#C7A86F;'>Gate: {quality_gate.get('gate_level', 'G1_EXPLORATORY')} · Carta-Modelo: {html.escape(str((playbook.get('swipe_letter') or {}).get('title') or ''))}</div></div>"
        f"{body_html}</body></html>"
    )
    return md_text, _render_playwright_pdf_bytes(html_doc)
