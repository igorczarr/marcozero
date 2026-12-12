"""
MARCO ZERO · VRTICE — Orquestrador Editorial HTML/PDF v2 (`xray_editorial_html.py`).

Monta a edição completa de 15 páginas:
Capa Vrtice -> Sumário Clicável -> 5 Capítulos (cada um com Capa de Seção própria) -> Contracapa Vrtice.
"""
from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

from modules.exports.xray_editorial_charts import BASE_DIR, encode_image_data_uri
from modules.exports.xray_editorial_sections import (
    _e,
    render_cap1_presence,
    render_cap2a_buyer,
    render_cap2b_objections,
    render_cap3_market,
    render_cap4_branding,
    render_cap5a_script,
    render_cap5b_whatsapp,
)
from modules.exports.xray_editorial_styles import SOVEREIGN_PRINT_CSS


def _screen_nav() -> str:
    return (
        '<nav class="screen-nav" aria-label="Navegação do Estudo">'
        '<a href="#capa">Capa</a>'
        '<a href="#sumario">Sumário</a>'
        '<a href="#cap-01">01 · Perfil</a>'
        '<a href="#cap-02">02 · Cliente</a>'
        '<a href="#cap-03">03 · Mercado</a>'
        '<a href="#cap-04">04 · Marca</a>'
        '<a href="#cap-05">05 · Roteiro</a>'
        '<a href="#contracapa">Fechamento</a>'
        '<button class="nav-cta" onclick="window.print()">Salvar PDF</button>'
        "</nav>"
    )


def _page_cover(
    d: Dict[str, Any],
    biz: str,
    seg: str,
    city: str,
    avatar_uri: str | None,
    logo_uri: str | None,
) -> str:
    ig = d.get("client_instagram") or {}
    tel = d.get("source_telemetry") or {}
    sec = d.get("sector_intelligence") or {}
    meta = d.get("meta_ads") or {}
    ev_total = int(tel.get("total_evidence_corpus") or (tel.get("memory") or {}).get("total_used") or len(d.get("evidence_index") or []) or 1)
    ads_total = int(meta.get("total_ads") or 0)
    raw_stage = str(sec.get("sophistication_label") or f"Estágio {sec.get('sophistication_stage', 4)}")
    stage_lbl = raw_stage.split("(")[0].strip()
    username = str(ig.get("username") or "").lstrip("@")
    date_str = datetime.now().strftime("%d/%m/%Y")

    logo_html = (
        f'<img class="vrtice-logo-sm" src="{logo_uri}" alt="VRTICE" />'
        if logo_uri
        else '<span class="wordmark">VRTICE</span>'
    )
    avatar_html = f'<img class="cover-avatar" src="{avatar_uri}" alt="Avatar" />' if avatar_uri else ""

    return (
        '<section id="capa" class="page page-cover">'
        '<div class="cover-scrim"></div>'
        '<div class="cover-top">'
        '<div class="vrtice-lockup">'
        f"{logo_html}"
        '<span style="color:rgba(199,169,111,0.45)">|</span>'
        '<div class="wordmark">marco zero<span class="wordmark-dot">.</span></div>'
        "</div>"
        '<div class="cover-seal">EDIÇÃO NOMINAL · USO PRIVADO</div>'
        "</div>"
        '<div class="cover-hero">'
        '<div class="cover-eyebrow">RAIO-X DE MERCADO &amp; DIREÇÃO ESTRATÉGICA</div>'
        f'<h1 class="cover-title">{_e(biz)}</h1>'
        f'<p class="cover-subtitle">Leitura real do seu cliente, da concorrência em <strong>{_e(city)}</strong> '
        f'e do caminho prático para crescer em <strong>{_e(seg)}</strong> sem entrar em guerra de preço.</p>'
        '<div class="cover-client-pill">'
        f"{avatar_html}"
        "<div>"
        f'<span class="cover-handle">@{_e(username or biz.lower().replace(" ", ""))}</span>'
        f'<span class="cover-scope">{_e(sec.get("canonical_subniche") or seg)} · {_e(city)}</span>'
        "</div></div></div>"
        '<div class="cover-bottom">'
        '<div class="cover-kpis">'
        f'<div class="cover-kpi"><div class="cover-kpi-num">{ev_total}</div><div class="cover-kpi-lbl">Sinais Reais Analisados</div></div>'
        f'<div class="cover-kpi"><div class="cover-kpi-num">{ads_total}</div><div class="cover-kpi-lbl">Anúncios Ativos na Meta</div></div>'
        f'<div class="cover-kpi"><div class="cover-kpi-num">Estágio {int(sec.get("sophistication_stage") or 4)}</div><div class="cover-kpi-lbl">{_e(stage_lbl)}</div></div>'
        "</div>"
        '<div class="cover-sign">'
        f'<span>EMITIDO EM {date_str} · NORMA SETORIAL: {_e(sec.get("regulatory_body") or "VIGENTE")}</span>'
        '<span>UM PRODUTO VRTICE</span>'
        "</div></div></section>"
    )


def _page_toc(biz: str, seg: str, city: str) -> str:
    chapters = [
        ("01", "#cap-01", "Sua Presença Hoje", "Raio-X do Instagram real do cliente, o que falta na bio e de onde vieram os dados.", "PÁG. 03"),
        ("02", "#cap-02", "Quem Compra de Você", "Como o seu cliente decide, palavras reais que ele usa, gatilhos e as 3 travas de compra.", "PÁG. 05"),
        ("03", "#cap-03", "O Mercado na Sua Cidade", "Mapa 2×2 da concorrência, onde o mercado falha, buscas no Google e anúncios na Meta.", "PÁG. 08"),
        ("04", "#cap-04", "Seu Posicionamento &amp; Oceano Azul", "Tese central, método próprio em 3 passos, o que parar de dizer e momento certo de compra.", "PÁG. 10"),
        ("05", "#cap-05", "Roteiro Pronto &amp; Plano de 72 Horas", "Roteiro falado de 60 segundos feito sob medida, respostas de WhatsApp e próximos 3 dias.", "PÁG. 12"),
    ]
    rows = "".join(
        f'<a class="toc-item" href="{href}">'
        '<div style="display:flex;align-items:baseline;gap:14px">'
        f'<span class="toc-num">{num}</span>'
        f'<div><div class="toc-title">{title}</div><div class="toc-desc">{desc}</div></div>'
        "</div>"
        f'<span class="toc-pg">{pg}</span>'
        "</a>"
        for num, href, title, desc, pg in chapters
    )

    return (
        '<section id="sumario" class="page">'
        '<div class="page-topbar">'
        '<div class="topbar-brand">marco zero<span style="color:#C7A96F">.</span></div>'
        f'<div class="topbar-meta">{_e(biz)} · SUMÁRIO EXECUTIVO</div>'
        "</div>"
        '<div class="section-eyebrow">MAPA DE LEITURA</div>'
        '<h2 class="section-title">Como aproveitar este estudo em 10 minutos</h2>'
        '<p class="section-lead">Cada capítulo começa com uma folha divisória clara e vai direto ao que muda o seu caixa e a sua comunicação esta semana.</p>'
        f'<div class="toc-list">{rows}</div>'
        '<div class="island">'
        '<div class="card-kicker">REGRA DE AUTORALIDADE · ESTÚDIO 50/50</div>'
        '<p style="margin:0;font-size:8.6pt">'
        'Este material combina <strong>50% de inteligência de dados e estrutura validada</strong> com '
        '<strong>50% da sua verdade</strong>. Nos quadros dourados pontilhados do Capítulo 05, inserimos espaços abertos '
        'para você colocar seu caso real e sua experiência — é isso que separa sua marca de qualquer texto genérico de IA.'
        "</p></div>"
        '<div class="page-footer">'
        f"<span>CONFIDENCIAL · {_e(seg.upper())} · {_e(city.upper())}</span>"
        "<span>PÁGINA 02 / 15 · VRTICE · MARCO ZERO</span>"
        "</div></section>"
    )


def _page_divider(
    *,
    num: str,
    anchor_id: str,
    title: str,
    lead: str,
    bullets: List[str],
    page_num: int,
    seg: str,
    city: str,
    sym_uri: str | None,
) -> str:
    sym_html = f'<img class="divider-symbol" src="{sym_uri}" alt="VRTICE" />' if sym_uri else ""
    li_html = "".join(f"<li>{_e(b)}</li>" for b in bullets)
    return (
        f'<section id="{anchor_id}" class="page page-divider">'
        '<div class="cover-scrim"></div>'
        '<div class="cover-top">'
        f'<div class="vrtice-lockup">{sym_html}<span class="cover-eyebrow" style="margin:0">CAPÍTULO {num}</span></div>'
        '<div class="cover-seal">VRTICE · MARCO ZERO</div>'
        "</div>"
        '<div class="divider-center">'
        f'<div class="divider-num">{num}</div>'
        f'<h2 class="divider-title">{title}</h2>'
        f'<p class="divider-lead">{lead}</p>'
        f'<ul class="divider-bullets">{li_html}</ul>'
        "</div>"
        '<div class="cover-sign" style="position:relative;z-index:2;border-top:1px solid rgba(199,169,111,0.22);padding-top:12px">'
        f"<span>{_e(seg.upper())} · {_e(city.upper())}</span>"
        f"<span>PÁGINA {page_num:02d} / 15</span>"
        "</div></section>"
    )


def _page_backcover(biz: str, city: str, logo_uri: str | None) -> str:
    logo_html = (
        f'<img class="backcover-logo" src="{logo_uri}" alt="VRTICE" />'
        if logo_uri
        else '<div class="wordmark" style="font-size:28pt">VRTICE</div>'
    )
    return (
        '<section id="contracapa" class="page page-backcover">'
        '<div class="cover-scrim"></div>'
        '<div style="position:relative;z-index:2;font-family:JetBrains Mono,monospace;font-size:7.5pt;letter-spacing:0.2em;color:#C7A96F">'
        "DOCUMENTO FINALIZADO"
        "</div>"
        '<div style="position:relative;z-index:2;max-width:136mm">'
        f"{logo_html}"
        '<div class="wordmark" style="font-size:24pt;margin-bottom:10px">marco zero<span class="wordmark-dot">.</span></div>'
        '<p style="font-size:10pt;color:rgba(250,248,244,0.8);line-height:1.65;margin:0 0 18px 0">'
        f"Estudo preparado nominalmente para <strong>{_e(biz)}</strong> ({_e(city)}). "
        "Decisões sólidas nascem quando você enxerga o mercado pelo olhar real do cliente — antes de gravar o próximo conteúdo."
        "</p>"
        '<div style="display:inline-block;border:1px solid rgba(199,169,111,0.45);padding:9px 20px;border-radius:999px;font-family:JetBrains Mono,monospace;font-size:8pt;letter-spacing:0.12em;color:#C7A96F">'
        "MARCO ZERO · UM PRODUTO VRTICE"
        "</div></div>"
        '<div style="position:relative;z-index:2;font-family:JetBrains Mono,monospace;font-size:7pt;color:rgba(250,248,244,0.5);letter-spacing:0.1em">'
        "USO CONFIDENCIAL DO DESTINATÁRIO · PROIBIDA A REPRODUÇÃO PARA TERCEIROS"
        "</div></section>"
    )


def build_xray_editorial_html(diagnostic: Dict[str, Any]) -> str:
    """Compila o estudo completo Vrtice / Marco Zero em 15 páginas A4 exatas."""
    biz = str(diagnostic.get("business_name") or "Negócio Analisado")
    seg = str(diagnostic.get("segment") or "Serviços Especializados")
    city = str(diagnostic.get("city_or_scope") or "Brasil")
    ig = diagnostic.get("client_instagram") or {}

    avatar_uri = encode_image_data_uri(ig.get("local_avatar_path"))
    logo_uri = encode_image_data_uri(BASE_DIR / "assets" / "vrtice_logo.png")
    sym_uri = encode_image_data_uri(BASE_DIR / "assets" / "vrtice_symbol.png")

    pages = [
        _page_cover(diagnostic, biz, seg, city, avatar_uri, logo_uri),
        _page_toc(biz, seg, city),
        _page_divider(
            num="01", anchor_id="cap-01", title="Sua Presença Hoje",
            lead="Antes de olhar para fora, olhamos para a sua vitrine atual: o que o perfil transmite hoje e o que ajustar em 24 horas.",
            bullets=["Leitura real da bio, seguidores e taxa de resposta", "Análise visual das últimas publicações", "Mapa das fontes reais ouvidas neste estudo"],
            page_num=3, seg=seg, city=city, sym_uri=sym_uri,
        ),
        render_cap1_presence(diagnostic, biz, seg, city, avatar_uri),
        _page_divider(
            num="02", anchor_id="cap-02", title="Quem Compra de Você",
            lead="O que o comprador sente antes de chamar no WhatsApp, quais palavras ele pesquisa e os 3 medos que travam a agenda.",
            bullets=["Como o seu público compara opções na prática", "Falas literais coletadas na internet brasileira [E0xx]", "As 3 objeções centrais e como responder com elegância"],
            page_num=5, seg=seg, city=city, sym_uri=sym_uri,
        ),
        render_cap2a_buyer(diagnostic, biz, seg, city),
        render_cap2b_objections(diagnostic, biz, seg, city),
        _page_divider(
            num="03", anchor_id="cap-03", title="O Mercado na Sua Cidade",
            lead="Um retrato claro de quem aparece no Google, o que os concorrentes prometem na Meta e onde sobrou espaço livre.",
            bullets=["Mapa 2×2 de posicionamento local sem sobreposição", "Onde os concorrentes mais recebem críticas", "O ponto cego que você pode ocupar esta semana"],
            page_num=8, seg=seg, city=city, sym_uri=sym_uri,
        ),
        render_cap3_market(diagnostic, biz, seg, city),
        _page_divider(
            num="04", anchor_id="cap-04", title="Seu Posicionamento &amp; Oceano Azul",
            lead="Como sair da guerra de preço com um método claro em 3 passos e uma oferta inicial que transmite segurança.",
            bullets=["O que eliminar da sua comunicação imediatamente", "Seu método próprio organizado para explicar em 30 segundos", "Os momentos exatos em que o cliente procura você"],
            page_num=10, seg=seg, city=city, sym_uri=sym_uri,
        ),
        render_cap4_branding(diagnostic, biz, seg, city),
        _page_divider(
            num="05", anchor_id="cap-05", title="Roteiro Pronto &amp; Plano de 72 Horas",
            lead="Da leitura para a prática: roteiro de 60 segundos pronto para gravar, mensagens de WhatsApp e ações para os próximos 3 dias.",
            bullets=["Roteiro 50/50 conectado ao seu método e às objeções reais", "Espaço aberto para a sua prova real e bastidores humanos", "Sequência de atendimento no WhatsApp sem tabela fria"],
            page_num=12, seg=seg, city=city, sym_uri=sym_uri,
        ),
        render_cap5a_script(diagnostic, biz, seg, city),
        render_cap5b_whatsapp(diagnostic, biz, seg, city),
        _page_backcover(biz, city, logo_uri),
    ]

    return (
        "<!DOCTYPE html>"
        '<html lang="pt-BR">'
        "<head>"
        '<meta charset="utf-8" />'
        f"<title>VRTICE · Marco Zero — {_e(biz)}</title>"
        f"<style>{SOVEREIGN_PRINT_CSS}</style>"
        "</head>"
        f"<body>{_screen_nav()}{''.join(pages)}</body>"
        "</html>"
    )
