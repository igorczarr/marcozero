"""
MARCO ZERO — Gerador Executivo de PDF do Raio-X de Mercado (`xray_pdf_generator.py`).

Diagrama um Dossiê Executivo A4 de alta apresentação na identidade oficial Sovereign
(Obsidiana #111113, Marfim Imperial #FAF8F4, Ouro #C7A96F / #8A6832 e Café #261810),
entregando o diagnóstico completo, matriz ERRC, objeções reais, roteiro moldado no
Swipe File, playbook de fechamento no WhatsApp e plano de ação de 72 horas.
"""
from __future__ import annotations

import logging
import os
import re
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

from fpdf import FPDF

from modules.exports.xray_editorial_html import build_xray_editorial_html

logger = logging.getLogger("marco_zero.xray_pdf")

BASE_DIR = Path(__file__).resolve().parents[2]
XRAY_PDF_DIR = BASE_DIR / "output" / "xray_pdfs"

# Paleta Sovereign Marco Zero
OBSIDIAN = (17, 17, 19)        # #111113
IVORY_BG = (250, 248, 244)     # #FAF8F4
CREAM_BOX = (243, 239, 230)    # #F3EFE6
WHITE = (255, 255, 255)
GOLD = (199, 169, 111)         # #C7A96F
GOLD_DEEP = (138, 104, 50)     # #8A6832
ESPRESSO = (38, 24, 16)        # #261810
MUTED = (110, 93, 79)          # #6E5D4F
BORDER = (222, 213, 196)       # #DED5C4


def _slugify_filename(text: str) -> str:
    clean = re.sub(r"[^a-zA-Z0-9]+", "-", (text or "Marco-Zero").strip()).strip("-")
    return clean[:48] or "Diagnostico"


class SovereignXRayPDF(FPDF):
    """Dossiê PDF A4 na estética editorial Sovereign do Marco Zero."""

    def __init__(self, business_name: str, segment: str, city_or_scope: str):
        super().__init__(orientation="P", unit="mm", format="A4")
        self.business_name = business_name
        self.segment = segment
        self.city_or_scope = city_or_scope
        self.unicode_enabled = False
        self.sans = "Helvetica"
        self.serif = "Times"

        # Fontes TTF nativas (Windows / Linux) para suporte total a acentuação e símbolos
        win_fonts = Path("C:/Windows/Fonts")
        arial_reg = win_fonts / "arial.ttf"
        arial_bold = win_fonts / "arialbd.ttf"
        arial_ital = win_fonts / "ariali.ttf"
        georgia_reg = win_fonts / "georgia.ttf"
        georgia_bold = win_fonts / "georgiab.ttf"
        georgia_ital = win_fonts / "georgiai.ttf"

        try:
            if arial_reg.exists() and arial_bold.exists():
                self.add_font("MZSans", "", str(arial_reg))
                self.add_font("MZSans", "B", str(arial_bold))
                self.add_font("MZSans", "I", str(arial_ital if arial_ital.exists() else arial_reg))
                self.sans = "MZSans"
                self.unicode_enabled = True
            if georgia_reg.exists() and georgia_bold.exists():
                self.add_font("MZSerif", "", str(georgia_reg))
                self.add_font("MZSerif", "B", str(georgia_bold))
                self.add_font("MZSerif", "I", str(georgia_ital if georgia_ital.exists() else georgia_reg))
                self.serif = "MZSerif"
                self.unicode_enabled = True
        except Exception:
            self.sans = "Helvetica"
            self.serif = "Times"
            self.unicode_enabled = False

        self.set_margins(15, 24, 15)
        self.set_auto_page_break(auto=True, margin=18)

    def _t(self, text: Any) -> str:
        val = str(text or "").strip()
        if self.unicode_enabled:
            return val
        replacements = {
            "—": "-",
            "–": "-",
            "“": '"',
            "”": '"',
            "’": "'",
            "‘": "'",
            "•": "*",
            "→": "->",
            "×": "x",
        }
        for k, v in replacements.items():
            val = val.replace(k, v)
        return val.encode("latin-1", "replace").decode("latin-1")

    def header(self):
        # Fundo Marfim Imperial sutil na página inteira
        self.set_fill_color(*IVORY_BG)
        self.rect(0, 0, 210, 297, "F")

        # Faixa superior Obsidiana
        self.set_fill_color(*OBSIDIAN)
        self.rect(0, 0, 210, 16, "F")
        self.set_draw_color(*GOLD)
        self.set_line_width(0.5)
        self.line(0, 16, 210, 16)

        self.set_xy(15, 4.5)
        self.set_font(self.serif, "B", 11)
        self.set_text_color(*IVORY_BG)
        self.cell(65, 7, self._t("marco zero."), align="L")

        self.set_xy(80, 5)
        self.set_font(self.sans, "B", 7.5)
        self.set_text_color(*GOLD)
        header_right = f"RAIO-X DE MERCADO  |  {self.business_name.upper()}"
        self.cell(115, 6, self._t(header_right[:68]), align="R")

        self.set_y(22)

    def footer(self):
        self.set_y(-13)
        self.set_draw_color(*BORDER)
        self.set_line_width(0.25)
        self.line(15, self.get_y(), 195, self.get_y())
        self.ln(1.5)
        self.set_font(self.sans, "", 7.5)
        self.set_text_color(*MUTED)
        self.cell(
            120,
            6,
            self._t("Marco Zero · Inteligência de Mercado, Posicionamento e Resposta Direta"),
            align="L",
        )
        self.cell(60, 6, self._t(f"Página {self.page_no()}/{{nb}}"), align="R")

    def ensure_space(self, min_height_mm: float):
        if self.get_y() + min_height_mm > 276:
            self.add_page()

    def draw_hero_banner(self, diag: Dict[str, Any]):
        sector = diag.get("sector_intelligence") or {}
        self.set_fill_color(*OBSIDIAN)
        start_y = self.get_y()
        self.rect(15, start_y, 180, 38, "F")
        self.set_draw_color(*GOLD)
        self.set_line_width(0.4)
        self.rect(15, start_y, 180, 38, "D")

        self.set_xy(21, start_y + 5)
        self.set_font(self.sans, "B", 7.5)
        self.set_text_color(*GOLD)
        date_str = datetime.now().strftime("%d/%m/%Y")
        kicker = f"DOSSIÊ EXECUTIVO DE INTERVENÇÃO IMEDIATA  ·  EMITIDO EM {date_str}"
        self.cell(168, 5, self._t(kicker), new_x="LMARGIN", new_y="NEXT")

        self.set_x(21)
        self.set_font(self.serif, "B", 16)
        self.set_text_color(*IVORY_BG)
        title = f"{diag.get('business_name', self.business_name)} — {diag.get('segment', self.segment)}"
        self.cell(168, 8, self._t(title[:72]), new_x="LMARGIN", new_y="NEXT")

        self.set_x(21)
        self.set_font(self.sans, "", 8.5)
        self.set_text_color(215, 210, 200)
        sub_line = (
            f"Praça: {diag.get('city_or_scope', 'Brasil')}  |  "
            f"Sofisticação de Mercado: {sector.get('sophistication_label', 'Estágio 4/5')}  |  "
            f"Regulação: {sector.get('regulatory_body', 'LGPD / CONAR')}"
        )
        self.cell(168, 5.5, self._t(sub_line[:105]), new_x="LMARGIN", new_y="NEXT")

        self.set_x(21)
        self.set_font(self.sans, "B", 8)
        self.set_text_color(*GOLD)
        bands = ", ".join(sector.get("typical_price_bands") or []) or "Ticket consultivo sob medida"
        self.cell(168, 6, self._t(f"Referência de Ticket no Setor: {bands[:92]}"), new_x="LMARGIN", new_y="NEXT")

        self.set_y(start_y + 43)

    def section_heading(self, number_tag: str, title: str):
        self.ensure_space(22)
        self.ln(2)
        self.set_font(self.sans, "B", 8)
        self.set_text_color(*GOLD_DEEP)
        self.cell(0, 4.5, self._t(number_tag.upper()), new_x="LMARGIN", new_y="NEXT")

        self.set_font(self.serif, "B", 13.5)
        self.set_text_color(*OBSIDIAN)
        self.cell(0, 7, self._t(title), new_x="LMARGIN", new_y="NEXT")

        self.set_draw_color(*GOLD)
        self.set_line_width(0.45)
        self.line(15, self.get_y() + 1, 65, self.get_y() + 1)
        self.set_draw_color(*BORDER)
        self.set_line_width(0.2)
        self.line(65, self.get_y() + 1, 195, self.get_y() + 1)
        self.ln(4)

    def card_paragraph(self, label: str, body: str, dark: bool = False):
        self.ensure_space(20)
        if dark:
            self.set_fill_color(*OBSIDIAN)
            self.set_draw_color(*GOLD)
        else:
            self.set_fill_color(*WHITE)
            self.set_draw_color(*BORDER)

        self.set_x(15)
        if label:
            self.set_font(self.sans, "B", 8)
            self.set_text_color(*(GOLD if dark else GOLD_DEEP))
            self.multi_cell(180, 5.5, self._t(f"  {label.upper()}"), border="LTR", fill=True)

        self.set_x(15)
        self.set_font(self.sans, "", 9.2)
        self.set_text_color(*(IVORY_BG if dark else ESPRESSO))
        self.multi_cell(180, 5.2, self._t(body), border="LBR" if label else 1, fill=True)
        self.ln(2.5)

    def bullet_list(self, items: List[str], prefix_char: str = "•"):
        for item in items:
            if not item:
                continue
            self.ensure_space(10)
            self.set_x(17)
            self.set_font(self.sans, "B", 9)
            self.set_text_color(*GOLD_DEEP)
            self.cell(5, 5, self._t(prefix_char))
            self.set_font(self.sans, "", 9)
            self.set_text_color(*ESPRESSO)
            self.multi_cell(173, 5, self._t(item))
            self.ln(0.8)
        self.ln(1.5)


def _render_playwright_pdf_bytes(html_content: str) -> bytes:
    """Renderiza HTML/SVG editorial em PDF A4 vetorial via Chromium headless (Playwright)."""
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        try:
            page = browser.new_page(viewport={"width": 794, "height": 1123})
            page.set_content(html_content, wait_until="load", timeout=20000)
            try:
                page.evaluate(
                    "() => Promise.race(["
                    "(document.fonts ? document.fonts.ready : Promise.resolve()),"
                    "new Promise((r) => setTimeout(r, 3000))"
                    "])"
                )
            except Exception:
                pass
            pdf_bytes = page.pdf(
                format="A4",
                print_background=True,
                prefer_css_page_size=True,
                margin={"top": "0", "right": "0", "bottom": "0", "left": "0"},
            )
            return bytes(pdf_bytes)
        finally:
            browser.close()


def render_xray_pdf_bytes(diagnostic: Dict[str, Any], *, engine: str = "auto") -> bytes:
    """Compila o diagnóstico do Raio-X em PDF Sovereign (Playwright HTML->PDF com fallback FPDF)."""
    use_playwright = engine == "playwright" or (
        engine == "auto" and "PYTEST_CURRENT_TEST" not in os.environ
    )
    if use_playwright:
        try:
            html_content = build_xray_editorial_html(diagnostic)
            return _render_playwright_pdf_bytes(html_content)
        except Exception as exc:
            if engine == "playwright":
                raise
            logger.warning("Playwright PDF fallback para FPDF (%s): %s", type(exc).__name__, exc)

    return _render_fpdf_fallback_bytes(diagnostic)


def _render_fpdf_fallback_bytes(diagnostic: Dict[str, Any]) -> bytes:
    """Fallback determinístico e ultrarrápido em `fpdf2` (usado em pytest ou ausência de Chromium)."""
    biz = str(diagnostic.get("business_name") or "Sua Marca")
    seg = str(diagnostic.get("segment") or "Especialista")
    scope = str(diagnostic.get("city_or_scope") or "Brasil")

    pdf = SovereignXRayPDF(biz, seg, scope)
    pdf.alias_nb_pages()
    pdf.add_page()

    # 0. Banner Executivo + Telemetria Real de Fontes
    pdf.draw_hero_banner(diagnostic)

    tel = diagnostic.get("source_telemetry") or {}
    mem = tel.get("memory") or {}
    srcs = tel.get("sources") or []
    if srcs or mem:
        src_bits = [f"{s.get('source')} ({s.get('items', 0)})" for s in srcs if s.get("items", 0) > 0]
        tel_txt = (
            f"Memória Viva do subnicho: {mem.get('warm_signals', 0)} sinais · "
            f"Coleta pontual da praça: {mem.get('new_signals_from_praca', 0)} sinais · "
            f"Tempo de processamento: {tel.get('elapsed_s', '-')}s\n"
            f"Fontes com sinais reais: {', '.join(src_bits) if src_bits else 'coleta em amostra limitada'}"
        )
        pdf.card_paragraph("Telemetria Real de Fontes & Coleta Pública", tel_txt, dark=False)

    sector = diagnostic.get("sector_intelligence") or {}
    if sector.get("porter_diagnosis"):
        pdf.card_paragraph(
            "Leitura Estrutural do Setor (5 Forças & Dinâmica de Margem)",
            str(sector.get("porter_diagnosis")),
            dark=False,
        )

    # 1. Persona Real (Recorte VoC)
    p_snap = diagnostic.get("persona_snapshot") or {}
    pains = diagnostic.get("top_audience_pains") or []
    pdf.section_heading("01 · Persona Real (Recorte VoC)", "Falas Literais, Léxico e Objeções Capturadas")

    lex_top = p_snap.get("lexicon_top") or []
    if lex_top:
        pdf.card_paragraph("Top 5 Termos Reais do Léxico do Comprador (Monroe Log-Odds)", " · ".join(str(t) for t in lex_top[:5]), dark=False)

    v_quotes = p_snap.get("voice_quotes") or []
    if v_quotes:
        q_lines = [f"[{q.get('code', 'E001')}] ({q.get('platform', 'web')}) \"{q.get('quote', '')}\"" for q in v_quotes[:3]]
        pdf.card_paragraph("Falas Literais do Banco de Voz", "\n\n".join(q_lines), dark=False)

    for p in pains:
        rank = p.get("rank", "•")
        pain_title = p.get("pain", "")
        ev_code = p.get("evidence_code") or ""
        quote = p.get("buyer_inner_monologue") or ""
        impact = p.get("commercial_impact", "")
        antidote = p.get("antidote") or ""
        lines = []
        if quote:
            lines.append(f'Voz real [{ev_code}]: "{quote}"')
        if impact:
            lines.append(f"Efeito no seu caixa: {impact}")
        if antidote:
            lines.append(f"Como destravar na comunicação: {antidote}")
        pdf.card_paragraph(f"Objeção #{rank} · {pain_title}", "\n".join(lines), dark=False)

    # 2. Mercado & Concorrentes Reais da Praça
    m_snap = diagnostic.get("market_snapshot") or {}
    blind = diagnostic.get("competitor_blindspot") or {}
    pdf.section_heading("02 · Mercado & Concorrentes Reais da Praça", str(blind.get("title") or "Leitura Competitiva"))

    local_comps = m_snap.get("local_competitors") or []
    if local_comps:
        comp_lines = []
        for c in local_comps[:4]:
            rating = f"{c.get('rating')}/5 ({c.get('reviews', 0)} aval.)" if c.get("rating") is not None else "sem nota"
            obs = f" | Site: {c.get('observed_promise')[:140]}..." if c.get("observed_promise") else ""
            comp_lines.append(f"• {c.get('name')} — {rating}{obs}")
        pdf.card_paragraph("Concorrentes Mapeados no Google Maps / Meu Negócio", "\n".join(comp_lines), dark=False)

    absa_crit = m_snap.get("absa_critical") or []
    if absa_crit:
        absa_lines = [f"• {a.get('aspect', '').upper()}: {a.get('negative_rate', 0)}% menções negativas ({a.get('mentions', 0)} sinais)" for a in absa_crit[:3]]
        pdf.card_paragraph("Aspectos Críticos na Matriz ABSA", "\n".join(absa_lines), dark=False)

    pdf.card_paragraph("Ponto Cego dos Concorrentes", str(blind.get("summary") or ""), dark=False)
    if blind.get("strategic_warning"):
        pdf.card_paragraph("Movimento Tático Recomendado", str(blind.get("strategic_warning")), dark=True)

    # 3. Branding & Oceano Azul
    pos = diagnostic.get("positioning_opportunity") or {}
    pdf.section_heading("03 · Branding & Oceano Azul", str(pos.get("title") or "Posicionamento Recomendado"))
    pdf.card_paragraph("Diretriz Central de Diferenciação", str(pos.get("summary") or ""), dark=False)

    saturated = pos.get("saturated_promises_to_avoid") or []
    if saturated:
        pdf.set_font(pdf.sans, "B", 8.5)
        pdf.set_text_color(*GOLD_DEEP)
        pdf.cell(0, 5, pdf._t("PROMESSAS SATURADAS QUE VOCÊ DEVE ELIMINAR:"), new_x="LMARGIN", new_y="NEXT")
        pdf.bullet_list([str(x) for x in saturated], prefix_char="×")

    errc = diagnostic.get("errc_action_plan") or {}
    if errc:
        errc_lines = []
        for key, label in (("eliminar", "ELIMINAR"), ("reduzir", "REDUZIR"), ("elevar", "ELEVAR"), ("criar", "CRIAR (OCEANO AZUL)")):
            val = errc.get(key)
            if isinstance(val, list):
                val = "; ".join(str(v) for v in val if v)
            if val:
                errc_lines.append(f"{label}: {val}")
        if errc_lines:
            pdf.card_paragraph("Matriz ERRC Aplicada (1 Diretriz por Quadrante)", "\n".join(errc_lines), dark=False)

    # 4. Amostra Real do Estúdio 50/50 (Reels + Legenda + Direção de Arte)
    studio = diagnostic.get("studio_sample") or {}
    script = diagnostic.get("ready_to_record_script") or {}
    weekly = diagnostic.get("weekly_commercial_angle") or {}
    pdf.section_heading("04 · Amostra Real do Estúdio 50/50", str(weekly.get("title") or "Peça Reels do Swipe File"))

    if studio.get("available"):
        lt = studio.get("letter") or {}
        pdf.card_paragraph(
            f"Carta Eleita: {lt.get('title', '')} · {lt.get('author', '')}",
            f"Framework: {lt.get('framework', '')}\nBig Idea: {lt.get('big_idea', '')}\n\n{studio.get('human_slots_note', '')}",
            dark=False,
        )
        for b in (studio.get("blocks") or []):
            role_tag = "SUA IDENTIDADE — PREENCHA COM SUA PROVA REAL" if b.get("role") == "identity_50" else "ESTRUTURA SWIPE 50%"
            ev_ref = f" · [{b.get('evidence_code')}]" if b.get("evidence_code") else ""
            pdf.card_paragraph(f"{b.get('tag', 'BLOCO')} · {role_tag}{ev_ref}", str(b.get("content") or ""), dark=(b.get("role") == "identity_50"))

        cap = studio.get("caption") or {}
        if cap.get("hook_line"):
            cap_txt = f"1ª LINHA (GANCHO): {cap.get('hook_line')}\n\n{cap.get('body', '')}\n\nCTA: {cap.get('cta_line', '')}"
            pdf.card_paragraph(f"Legenda Estruturada ({cap.get('template', 'Swipe')})", cap_txt, dark=False)

        art = studio.get("art_direction") or {}
        if art.get("summary"):
            chk = "\n".join(f"• {c}" for c in (art.get("checklist") or []))
            pdf.card_paragraph("Direção de Arte & Checklist Visual", f"{art.get('summary')}\n\n{chk}".strip(), dark=False)
    else:
        pdf.card_paragraph("Referência Eleita", str(script.get("why_this_structure_works") or ""), dark=False)
        for b in (script.get("blocks") or []):
            pdf.card_paragraph(str(b.get("stage") or "BLOCO"), str(b.get("spoken_copy") or ""), dark=False)

    # 5. WhatsApp & Plano de 72 Horas
    wa = diagnostic.get("whatsapp_closing_playbook") or {}
    if wa:
        pdf.section_heading("05 · WhatsApp & Plano de 72 Horas", "Execução Imediata Sem Baixar Preço")
        wa_text = (
            f"Palavra-chave do CTA: {wa.get('cta_keyword', 'DIAGNOSTICO')}\n\n"
            f"1ª Mensagem: {wa.get('opening_reply', '')}\n\n"
            f"Pergunta de Qualificação: {wa.get('qualifying_question', '')}\n\n"
            f"Inversão de Risco / Bônus Ético: {wa.get('risk_reversal_offer', '')}"
        )
        pdf.card_paragraph("Protocolo de Triagem no WhatsApp", wa_text.strip(), dark=False)

    plan72 = diagnostic.get("quick_win_72h") or []
    if plan72:
        pdf.bullet_list([str(step) for step in plan72], prefix_char="->")

    # Fechamento — O que só a plataforma completa entrega
    pdf.ensure_space(34)
    pdf.ln(2)
    pdf.card_paragraph(
        "Plataforma Completa Marco Zero (7 Dias Gratuitos Sem Cartão)",
        (
            "Este Raio-X entregou um recorte executivo com evidências reais e 1 peça Reels 50/50 do Estúdio. "
            "Na plataforma completa você desbloqueia: Estudo PRISMA completo nas 9 fontes (150+ evidências clicáveis), "
            "24 pautas e 6 formatos em lote (Carrossel 12 slides, Anúncio, Carta de Vendas, Stories, Post), "
            "calendário 60/40, Radar 24h + Internacional e Estudo Delta mensal."
        ),
        dark=True,
    )

    raw_out = pdf.output()
    return bytes(raw_out)


def save_xray_pdf(share_token: str, diagnostic: Dict[str, Any]) -> tuple[Path, bytes, str]:
    """Gera e persiste o PDF em `output/xray_pdfs/{share_token}.pdf`, retornando (path, bytes, download_name)."""
    XRAY_PDF_DIR.mkdir(parents=True, exist_ok=True)
    pdf_bytes = render_xray_pdf_bytes(diagnostic)
    safe_token = re.sub(r"[^a-zA-Z0-9_-]+", "", share_token) or "xray"
    file_path = XRAY_PDF_DIR / f"{safe_token}.pdf"
    file_path.write_bytes(pdf_bytes)

    biz_slug = _slugify_filename(str(diagnostic.get("business_name") or "Negocio"))
    download_filename = f"Estudo-Raio-X-VRTICE-{biz_slug}.pdf"
    return file_path, pdf_bytes, download_filename
