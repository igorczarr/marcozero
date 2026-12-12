"""MARCO ZERO · VRTICE — Exportação Editorial HTML/PDF do Estudo PRISMA Completo (`prisma_complete_pdf.py`).

Renderiza o Estudo PRISMA Completo (6 Módulos + Evidências [E0xx]) na paleta oficial VRTICE
(#090909, #131E34, #3E2B1D, #C7A86F, #EFEBE0 + #FFFFFF), sem tons rosados e sem a palavra 'dossiê'.
"""
from __future__ import annotations

import html
import os
import re
from datetime import datetime
from typing import Any, Dict, List, Tuple

from modules.exports.xray_editorial_charts import BASE_DIR, encode_image_data_uri
from modules.exports.xray_editorial_styles import SOVEREIGN_PRINT_CSS


def _e(val: Any) -> str:
    return html.escape(str(val or "").strip(), quote=True)


def _slugify(val: str) -> str:
    clean = re.sub(r"[^a-zA-Z0-9]+", "-", (val or "Marca").strip()).strip("-")
    return clean[:48] or "Marca"


def _render_kv_cards(items: List[Tuple[str, str]]) -> str:
    blocks = []
    for k, v in items:
        if not v:
            continue
        blocks.append(
            f'<div style="background:#FFFFFF;border:1px solid #D9D2C4;border-radius:10px;padding:10px 12px;margin-bottom:8px;">'
            f'<div style="font-size:8pt;font-weight:700;letter-spacing:0.12em;text-transform:uppercase;color:#3E2B1D;margin-bottom:4px;">{_e(k)}</div>'
            f'<div style="font-size:9.5pt;color:#090909;line-height:1.45;">{_e(v)}</div>'
            f"</div>"
        )
    return "".join(blocks) or '<p style="font-size:9.5pt;color:#3E2B1D;">Sem registros adicionais neste bloco.</p>'


def build_prisma_complete_html(complete_payload: Dict[str, Any]) -> str:
    """Compila o HTML editorial A4 VRTICE com os 6 Módulos do Estudo PRISMA Completo."""
    biz = str(complete_payload.get("client_name") or "Cliente Marco Zero")
    handle = str(complete_payload.get("social_handle") or "")
    niche = str(complete_payload.get("niche") or "Posicionamento Estratégico")
    tax = complete_payload.get("taxonomy") or {}
    sub_name = str(tax.get("subniche_name") or niche)
    stats = complete_payload.get("stats") or {}
    mods = complete_payload.get("modules") or {}
    ev_index = complete_payload.get("evidence_index") or []
    reg = complete_payload.get("regulatory_audit") or {}

    logo_uri = encode_image_data_uri(BASE_DIR / "assets" / "vrtice_logo.png")
    logo_html = (
        f'<img class="vrtice-logo-sm" src="{logo_uri}" alt="VRTICE" />'
        if logo_uri
        else '<span class="wordmark">VRTICE</span>'
    )
    date_str = datetime.now().strftime("%d/%m/%Y")

    m1 = mods.get("m1_voice_and_persona") or {}
    m2 = mods.get("m2_competition_and_ads") or {}
    m3 = mods.get("m3_positioning_and_offer") or {}
    m4 = mods.get("m4_funnel_and_ceps") or {}
    m5 = mods.get("m5_editorial_and_topics") or {}
    m6 = mods.get("m6_action_and_goals") or {}

    quotes_html = "".join(
        f'<div style="background:#FFFFFF;border-left:3px solid #C7A86F;padding:8px 12px;margin-bottom:8px;border-radius:6px;">'
        f'<div style="font-size:8pt;font-weight:700;color:#131E34;">[{_e(q.get("code"))}] · {_e(q.get("platform"))}</div>'
        f'<div style="font-size:9pt;color:#090909;font-style:italic;margin-top:2px;">"{_e(q.get("quote"))}"</div>'
        f"</div>"
        for q in (m1.get("voice_quotes") or [])[:5]
    )

    segments_str = ", ".join(
        str(s.get("segment_name") or s.get("name") or s)
        for s in (m1.get("segments") or [])[:4]
    )
    comp_str = ", ".join(
        str(c.get("name") or c.get("title") or c)
        for c in (m2.get("competitors") or [])[:5]
    )
    ceps_str = " | ".join(
        str(c.get("cep") or c.get("trigger") or c)
        for c in (m4.get("category_entry_points") or [])[:6]
    )
    territories_str = ", ".join(
        str(t.get("name") or t.get("title") or t)
        for t in (m5.get("editorial_territories") or [])[:6]
    )
    topics_rows = "".join(
        f'<li style="margin-bottom:4px;font-size:9pt;color:#090909;"><strong>{idx}.</strong> {_e(t.get("title") if isinstance(t, dict) else t)}</li>'
        for idx, t in enumerate((m5.get("topic_bank") or [])[:12], start=1)
    )
    actions_rows = "".join(
        f'<li style="margin-bottom:4px;font-size:9pt;color:#090909;">{_e(a.get("title") or a.get("action") if isinstance(a, dict) else a)}</li>'
        for a in (m6.get("horizon_priorities") or [])[:8]
    )
    ev_rows = "".join(
        f'<tr><td style="padding:5px;border-bottom:1px solid #E2DACA;font-weight:700;color:#131E34;">{_e(ev.get("code"))}</td>'
        f'<td style="padding:5px;border-bottom:1px solid #E2DACA;color:#3E2B1D;">{_e(ev.get("platform"))}</td>'
        f'<td style="padding:5px;border-bottom:1px solid #E2DACA;color:#090909;">{_e((ev.get("excerpt") or "")[:160])}</td></tr>'
        for ev in ev_index[:12]
    )

    reg_badge = (
        "Conforme (Regras Setoriais Verificadas)"
        if reg.get("passed", True)
        else f"Alerta Regulatório ({len(reg.get('violations') or [])} ocorrência(s))"
    )

    pages = [
        # Capa
        f"""
        <section id="capa" class="page page-cover">
          <div class="cover-top">
            <div>{logo_html}</div>
            <div class="cover-kicker">UM PRODUTO VRTICE · ESTUDO PRISMA COMPLETO</div>
          </div>
          <div class="cover-main">
            <div class="cover-eyebrow">{_e(sub_name)} {f"· {_e(handle)}" if handle else ""}</div>
            <h1 class="cover-title">{_e(biz)}</h1>
            <p class="cover-sub">Estudo Estratégico Completo em 6 Módulos: Voz do Mercado, Concorrência, Posicionamento, Funil &amp; CEPs, Linha Editorial 50/50 e Metas.</p>
          </div>
          <div class="cover-meta">
            <div><span>Evidências [E0xx]</span><strong>{int(stats.get("total_evidences") or 0)}</strong></div>
            <div><span>CEPs Mapeados</span><strong>{int(stats.get("ceps_count") or 0)}</strong></div>
            <div><span>Auditoria</span><strong>{_e(reg_badge)}</strong></div>
            <div><span>Emissão</span><strong>{date_str}</strong></div>
          </div>
        </section>
        """,
        # Sumário + Módulo 1
        f"""
        <section class="page" style="background:#EFEBE0;color:#090909;padding:18mm 16mm;">
          <div style="font-size:8pt;font-weight:700;letter-spacing:0.16em;text-transform:uppercase;color:#3E2B1D;">SUMÁRIO ESTRATÉGICO · 6 MÓDULOS</div>
          <h2 style="font-family:'Abhaya Libre',Georgia,serif;font-size:20pt;color:#090909;margin:4px 0 12px;">01 · {_e(m1.get("title") or "Voz do Mercado & Persona")}</h2>
          {_render_kv_cards([
            ("Gargalo Comercial", str(m1.get("commercial_bottleneck") or "")),
            ("JTBD Central", str(m1.get("jtbd_summary") or "")),
            ("Segmentos Prioritários", segments_str),
          ])}
          <div style="font-size:8pt;font-weight:700;letter-spacing:0.14em;text-transform:uppercase;color:#131E34;margin:10px 0 6px;">Vozes Orgânicas Reais [E0xx]</div>
          {quotes_html or '<p style="font-size:9pt;color:#3E2B1D;">Aguardando coleta de citações públicas.</p>'}
        </section>
        """,
        # Módulo 2 + Módulo 3
        f"""
        <section class="page" style="background:#EFEBE0;color:#090909;padding:18mm 16mm;">
          <div style="font-size:8pt;font-weight:700;letter-spacing:0.16em;text-transform:uppercase;color:#3E2B1D;">INTELIGÊNCIA COMPETITIVA &amp; POSICIONAMENTO</div>
          <h2 style="font-family:'Abhaya Libre',Georgia,serif;font-size:19pt;color:#090909;margin:4px 0 10px;">02 · {_e(m2.get("title"))} &amp; 03 · {_e(m3.get("title"))}</h2>
          {_render_kv_cards([
            ("Concorrentes Mapeados", comp_str),
            ("Instagram & Meta Ads", f"@{str((m2.get('client_instagram') or {}).get('clean_handle') or handle).lstrip('@')} · {int((m2.get('meta_ads') or {}).get('total_ads') or 0)} anúncio(s) analisado(s)"),
            ("Big Idea Central", str(m3.get("big_idea") or "")),
            ("Mecanismo Único", str(m3.get("unique_mechanism") or "")),
          ])}
        </section>
        """,
        # Módulo 4 + Módulo 5
        f"""
        <section class="page" style="background:#EFEBE0;color:#090909;padding:18mm 16mm;">
          <div style="font-size:8pt;font-weight:700;letter-spacing:0.16em;text-transform:uppercase;color:#3E2B1D;">FUNIL &amp; PRODUÇÃO 50/50</div>
          <h2 style="font-family:'Abhaya Libre',Georgia,serif;font-size:19pt;color:#090909;margin:4px 0 10px;">04 · {_e(m4.get("title"))} &amp; 05 · {_e(m5.get("title"))}</h2>
          {_render_kv_cards([
            ("Gatilhos de Entrada (CEPs)", ceps_str),
            ("Territórios Editoriais (60/40)", territories_str),
            ("Regra do Estúdio 50/50", str(m5.get("studio_50_50_rule") or "")),
          ])}
          <div style="background:#FFFFFF;border:1px solid #D9D2C4;border-radius:10px;padding:10px 14px;margin-top:8px;">
            <div style="font-size:8pt;font-weight:700;text-transform:uppercase;color:#131E34;margin-bottom:6px;">Banco de Pautas Prioritárias</div>
            <ul style="padding-left:14px;margin:0;">{topics_rows or '<li style="font-size:9pt;">Gere o plano de pautas no Estúdio.</li>'}</ul>
          </div>
        </section>
        """,
        # Módulo 6 + Índice de Evidências
        f"""
        <section class="page" style="background:#EFEBE0;color:#090909;padding:18mm 16mm;">
          <div style="font-size:8pt;font-weight:700;letter-spacing:0.16em;text-transform:uppercase;color:#3E2B1D;">EXECUÇÃO &amp; RASTREABILIDADE</div>
          <h2 style="font-family:'Abhaya Libre',Georgia,serif;font-size:19pt;color:#090909;margin:4px 0 10px;">06 · {_e(m6.get("title") or "Plano de Ação, Prioridades & Metas")}</h2>
          <div style="background:#FFFFFF;border:1px solid #D9D2C4;border-radius:10px;padding:10px 14px;margin-bottom:10px;">
            <div style="font-size:8pt;font-weight:700;text-transform:uppercase;color:#131E34;margin-bottom:6px;">Prioridades de Execução</div>
            <ul style="padding-left:16px;margin:0;">{actions_rows or '<li style="font-size:9pt;">Conectar metas Sharp &amp; Romaniuk + Resposta Direta no painel.</li>'}</ul>
          </div>
          <div style="background:#FFFFFF;border:1px solid #D9D2C4;border-radius:10px;padding:10px 14px;">
            <div style="font-size:8pt;font-weight:700;text-transform:uppercase;color:#131E34;margin-bottom:6px;">Índice de Evidências Reais [E0xx]</div>
            <table style="width:100%;border-collapse:collapse;font-size:8.2pt;">
              <thead><tr><th align="left">Código</th><th align="left">Fonte</th><th align="left">Evidência</th></tr></thead>
              <tbody>{ev_rows or '<tr><td colspan="3">Sem evidências indexadas neste estudo.</td></tr>'}</tbody>
            </table>
          </div>
        </section>
        """,
    ]

    return (
        "<!DOCTYPE html><html lang='pt-BR'><head><meta charset='utf-8'/>"
        f"<title>Estudo PRISMA Completo · {_e(biz)}</title>"
        f"<style>{SOVEREIGN_PRINT_CSS}</style>"
        "</head><body style='background:#090909;margin:0;'>"
        + "".join(pages)
        + "</body></html>"
    )


def render_prisma_complete_pdf_bytes(complete_payload: Dict[str, Any], *, engine: str = "auto") -> Tuple[bytes, str]:
    """Compila o Estudo PRISMA Completo em PDF (Playwright Chromium com fallback FPDF)."""
    html_doc = build_prisma_complete_html(complete_payload)
    biz_slug = _slugify(str(complete_payload.get("client_name") or "Cliente"))
    filename = f"Estudo-PRISMA-Completo-VRTICE-{biz_slug}.pdf"

    use_playwright = engine == "playwright" or (engine == "auto" and "PYTEST_CURRENT_TEST" not in os.environ)
    if use_playwright:
        try:
            from modules.exports.xray_pdf_generator import _render_playwright_pdf_bytes

            return _render_playwright_pdf_bytes(html_doc), filename
        except Exception:
            pass

    from modules.exports.xray_pdf_generator import SovereignXRayPDF

    pdf = SovereignXRayPDF(
        str(complete_payload.get("client_name") or "Cliente"),
        str(complete_payload.get("niche") or "Estratégia"),
        str((complete_payload.get("taxonomy") or {}).get("subniche_name") or ""),
    )
    pdf.add_page()
    pdf.section_heading("Estudo PRISMA Completo", str(complete_payload.get("client_name") or "Marco Zero"))
    for key in (
        "m1_voice_and_persona",
        "m2_competition_and_ads",
        "m3_positioning_and_offer",
        "m4_funnel_and_ceps",
        "m5_editorial_and_topics",
        "m6_action_and_goals",
    ):
        mod = (complete_payload.get("modules") or {}).get(key) or {}
        pdf.card_paragraph(str(mod.get("title") or key), str(mod)[:700], dark=False)
    return bytes(pdf.output()), filename
