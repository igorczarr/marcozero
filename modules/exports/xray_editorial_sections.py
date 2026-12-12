"""
MARCO ZERO · VRTICE — Conteúdo dos Capítulos 01 a 05 (`xray_editorial_sections.py`).

Renderiza as páginas internas com parágrafos curtos, ilhas de leitura, listas com
bullets e léxico humano direto para reduzir fricção cognitiva.
"""
from __future__ import annotations

import html
import re
from typing import Any, Dict, List

from modules.exports.xray_editorial_charts import (
    encode_image_data_uri,
    render_absa_chart_svg,
    render_positioning_map_svg,
    render_source_distribution_svg,
)

TOTAL_PAGES = 15


def _e(value: Any, default: str = "") -> str:
    txt = str(value if value is not None else default).strip()
    return html.escape(txt or default)


def _to_bullets(text: Any, max_items: int = 3) -> str:
    """Quebra parágrafos densos em bullets curtos e escaneáveis."""
    raw = str(text or "").strip()
    if not raw:
        return ""
    parts = [p.strip() for p in re.split(r"(?<=[.!?])\s+|\s*;\s*", raw) if p.strip()]
    items = parts[:max_items] if parts else [raw]
    return '<ul class="editorial-list">' + "".join(f"<li>{_e(p)}</li>" for p in items) + "</ul>"


def _topbar(biz: str, section_label: str) -> str:
    return (
        '<div class="page-topbar">'
        '<div class="topbar-brand">marco zero<span style="color:#C7A96F">.</span></div>'
        f'<div class="topbar-meta">{_e(biz)} · {_e(section_label)}</div>'
        "</div>"
    )


def _footer(page_num: int, seg: str, city: str) -> str:
    return (
        '<div class="page-footer">'
        f"<span>CONFIDENCIAL · {_e(seg.upper())} · {_e(city.upper())}</span>"
        f"<span>PÁGINA {page_num:02d} / {TOTAL_PAGES:02d} · VRTICE · MARCO ZERO</span>"
        "</div>"
    )


def render_cap1_presence(d: Dict[str, Any], biz: str, seg: str, city: str, avatar_uri: str | None) -> str:
    ig = d.get("client_instagram") or {}
    p1 = d.get("pillar1_persona") or {}
    audit = p1.get("client_profile_audit") or {}
    tel = d.get("source_telemetry") or {}
    posts = [p for p in (ig.get("recent_posts") or []) if isinstance(p, dict)][:4]

    thumbs = ""
    for idx, p in enumerate(posts, start=1):
        uri = encode_image_data_uri(p.get("local_image_path"))
        if uri:
            thumbs += (
                '<div class="ig-post-thumb">'
                f'<img src="{uri}" alt="Post {idx}" />'
                f'<div class="ig-post-meta"><span>{_e(p.get("type") or "Post")}</span>'
                f'<span>♥ {int(p.get("likes") or 0)} · 💬 {int(p.get("comments") or 0)}</span></div>'
                "</div>"
            )

    ig_block = (
        '<div class="island" style="background:#F3EFE6">'
        '<div class="ig-header">'
        + (f'<img class="ig-avatar" src="{avatar_uri}" alt="Perfil" />' if avatar_uri else "")
        + "<div>"
        f'<div class="card-kicker">PERFIL AUDITADO · @{_e(ig.get("username") or "nao_informado")}</div>'
        f'<h3 class="card-title">{_e(ig.get("full_name") or biz)}</h3>'
        f'<div style="font-size:8.2pt;color:#6E5D4F">{_e(ig.get("biography") or "Bio não informada.")}</div>'
        "</div></div>"
        '<div class="grid-4">'
        f'<div class="ig-kpi"><div class="ig-kpi-val">{int(ig.get("followers_count") or 0):,}</div><div class="ig-kpi-lbl">Seguidores</div></div>'
        f'<div class="ig-kpi"><div class="ig-kpi-val">{int(ig.get("posts_count") or 0):,}</div><div class="ig-kpi-lbl">Publicações</div></div>'
        f'<div class="ig-kpi"><div class="ig-kpi-val">{float(ig.get("avg_likes") or 0):.1f} / {float(ig.get("avg_comments") or 0):.1f}</div><div class="ig-kpi-lbl">Média Curt. / Com.</div></div>'
        f'<div class="ig-kpi"><div class="ig-kpi-val">{float(ig.get("engagement_rate_pct") or 0):.2f}%</div><div class="ig-kpi-lbl">Engajamento</div></div>'
        "</div>"
        + (f'<div class="ig-gallery">{thumbs}</div>' if thumbs else "")
        + "</div>"
    )

    diag_block = (
        '<div class="island-clean">'
        '<div class="card-kicker">O QUE OS NÚMEROS MOSTRAM</div>'
        f'<h3 class="card-title">{_e(audit.get("headline") or "Leitura direta da sua vitrine atual")}</h3>'
        '<div class="grid-2">'
        f'<div><strong style="font-size:8.4pt">Bio e Clareza:</strong>{_to_bullets(audit.get("bio_diagnosis"), 2)}</div>'
        f'<div><strong style="font-size:8.4pt">Ritmo e Resposta:</strong>{_to_bullets(str(audit.get("engagement_reading") or "") + " " + str(audit.get("content_pattern") or ""), 2)}</div>'
        "</div>"
        f'<div class="pull-quote"><strong>Ajuste em 24 horas:</strong> {_e(audit.get("immediate_fix"))}</div>'
        "</div>"
    )

    svg_src = render_source_distribution_svg(tel.get("sources") or [])
    sources_block = (
        '<div><div class="card-kicker">FONTES REAIS CONSULTADAS PARA ESTE ESTUDO</div>'
        f"{svg_src}</div>"
    )

    return (
        '<section class="page">'
        + _topbar(biz, "CAPÍTULO 01 · SUA PRESENÇA HOJE")
        + '<div class="section-eyebrow">RAIO-X DO INSTAGRAM &amp; BASE DE EVIDÊNCIAS</div>'
        + '<h2 class="section-title">Como o cliente enxerga sua marca ao abrir o perfil</h2>'
        + ig_block
        + diag_block
        + sources_block
        + _footer(4, seg, city)
        + "</section>"
    )


def render_cap2a_buyer(d: Dict[str, Any], biz: str, seg: str, city: str) -> str:
    p1 = d.get("pillar1_persona") or {}
    anth = p1.get("buyer_anthropology") or {}
    snap = d.get("persona_snapshot") or {}
    triggers = (p1.get("decision_triggers") or [])[:3]
    quotes = (snap.get("voice_quotes") or [])[:3]

    emotions = anth.get("dominant_emotions") or snap.get("dominant_emotions") or []
    lex = (snap.get("lexicon_top") or [])[:8]
    pills = "".join(f'<span class="pill pill-gold">{_e(em)}</span>' for em in emotions[:4])
    pills += "".join(f'<span class="pill">{_e(lx)}</span>' for lx in lex)

    quotes_html = ""
    if quotes:
        quotes_html = (
            '<div class="island-clean">'
            '<div class="card-kicker">FALAS REAIS COLETADAS DE CLIENTES DO MERCADO</div>'
            + "".join(
                f'<div class="pull-quote"><strong>[{_e(q.get("code") or "E001")}]</strong> ({_e(q.get("platform") or "web")}) — “{_e(q.get("quote"))}”</div>'
                for q in quotes
            )
            + "</div>"
        )

    trig_html = ""
    if triggers:
        cols = "grid-template-columns:repeat(3,1fr)" if len(triggers) == 3 else ""
        trig_html = (
            '<div class="grid-2" style="' + cols + '">'
            + "".join(
                '<div class="island" style="margin-bottom:0">'
                f'<div class="card-kicker">GATILHO · [{_e(t.get("evidence_code"))}]</div>'
                f'<div style="font-weight:700;color:#261810;margin-bottom:4px">{_e(t.get("trigger"))}</div>'
                f'<div style="font-size:8.2pt">{_e(t.get("how_to_activate"))}</div>'
                "</div>"
                for t in triggers
            )
            + "</div>"
        )

    return (
        '<section class="page">'
        + _topbar(biz, "CAPÍTULO 02 · QUEM COMPRA DE VOCÊ")
        + '<div class="section-eyebrow">PSICOLOGIA DA ESCOLHA &amp; VOCABULÁRIO DO CLIENTE</div>'
        + '<h2 class="section-title">O que passa na cabeça de quem pesquisa antes de chamar</h2>'
        + '<div class="island">'
        + f'<p style="margin:0 0 6px 0"><strong>Como decide:</strong> {_e(anth.get("decision_profile"))}</p>'
        + f'<p style="margin:0 0 6px 0"><strong>O que deseja em silêncio:</strong> {_e(anth.get("hidden_desire"))}</p>'
        + f'<p style="margin:0 0 6px 0"><strong>Palavras mais repetidas nas buscas:</strong> {_e(anth.get("tribal_lexicon_insight"))}</p>'
        + f'<div class="pill-row">{pills}</div>'
        + "</div>"
        + quotes_html
        + '<div class="card-kicker" style="margin-top:4px">O QUE FAZ O CLIENTE CONFIAR E AGENDAR</div>'
        + trig_html
        + _footer(6, seg, city)
        + "</section>"
    )


def render_cap2b_objections(d: Dict[str, Any], biz: str, seg: str, city: str) -> str:
    p1 = d.get("pillar1_persona") or {}
    objs = (p1.get("deep_objections") or [])[:3]
    if not objs:
        objs = [
            {
                "title": p.get("pain"),
                "evidence_codes": [p.get("evidence_code") or "E001"],
                "verbatim_anchor": p.get("buyer_inner_monologue"),
                "psychological_root": p.get("psychological_root") or "Receio de erro e falta de critério prévio.",
                "commercial_bleed": p.get("commercial_impact"),
                "communication_antidote": p.get("antidote"),
            }
            for p in (d.get("top_audience_pains") or [])[:3]
        ]

    blocks = ""
    for idx, o in enumerate(objs, start=1):
        codes = ", ".join(f"[{c}]" for c in (o.get("evidence_codes") or []))
        blocks += (
            '<div class="island">'
            f'<div class="card-kicker">TRAVA {idx:02d} · BASEADO EM {_e(codes or "[E001]")}</div>'
            f'<h3 class="card-title">{_e(o.get("title"))}</h3>'
            f'<div class="pull-quote">“{_e(o.get("verbatim_anchor"))}”</div>'
            '<div class="grid-2">'
            f'<div><strong style="font-size:8.2pt">Por que trava e como pesa no caixa:</strong>{_to_bullets(str(o.get("psychological_root") or "") + " " + str(o.get("commercial_bleed") or ""), 2)}</div>'
            f'<div><strong style="font-size:8.2pt">Como responder sem parecer vendedor:</strong>{_to_bullets(o.get("communication_antidote"), 2)}</div>'
            "</div></div>"
        )

    return (
        '<section class="page">'
        + _topbar(biz, "CAPÍTULO 02 · AS 3 TRAVAS DE COMPRA")
        + '<div class="section-eyebrow">OBJEÇÕES REAIS DO PÚBLICO</div>'
        + '<h2 class="section-title">Os 3 medos que fazem o interessado esfriar — e como virar o jogo</h2>'
        + '<p class="section-lead">Cada ponto abaixo veio de comentários, reclamações e buscas reais. Use como roteiro para vídeos e respostas no WhatsApp.</p>'
        + blocks
        + _footer(7, seg, city)
        + "</section>"
    )


def render_cap3_market(d: Dict[str, Any], biz: str, seg: str, city: str) -> str:
    p2 = d.get("pillar2_market") or {}
    snap = d.get("market_snapshot") or {}
    seo = p2.get("seo_and_search_intelligence") or {}
    ads = p2.get("meta_ads_teardown") or {}
    blind = p2.get("competitor_blindspot") or d.get("competitor_blindspot") or {}
    comp_map = p2.get("local_competition_map") or []

    pos_svg = render_positioning_map_svg(comp_map, biz)
    absa_svg = render_absa_chart_svg(snap.get("absa_critical") or [])
    kw_pills = "".join(f'<span class="pill">{_e(k)}</span>' for k in (seo.get("top_keywords_to_attack") or [])[:4])
    hook_list = "".join(f"<li>{_e(h)}</li>" for h in (ads.get("dominant_hooks") or [])[:3])

    return (
        '<section class="page">'
        + _topbar(biz, "CAPÍTULO 03 · O MERCADO NA SUA CIDADE")
        + '<div class="section-eyebrow">CONCORRÊNCIA, BUSCAS GOOGLE &amp; ANÚNCIOS DA META</div>'
        + '<h2 class="section-title">Onde seus concorrentes disputam igual — e onde sobra espaço</h2>'
        + f'<div class="island-clean" style="padding-top:2px">{_to_bullets(p2.get("market_reality_thesis"), 3)}</div>'
        + '<div class="grid-2" style="margin-bottom:10px">'
        + f'<div><div class="card-kicker">MAPA 2×2 · PRAÇA {_e(city.upper())}</div>{pos_svg}</div>'
        + f'<div><div class="card-kicker">ONDE O MERCADO MAIS FALHA HOJE</div>{absa_svg}</div>'
        + "</div>"
        + '<div class="grid-2" style="margin-bottom:10px">'
        + '<div class="island" style="margin-bottom:0">'
        + '<div class="card-kicker">QUEM APARECE NO GOOGLE HOJE</div>'
        + _to_bullets(f"{str(seo.get('who_owns_google') or '').rstrip('.')}. Oportunidade: {seo.get('missing_opportunity_in_serp', '')}", 2)
        + f'<div class="pill-row">{kw_pills}</div>'
        + "</div>"
        + '<div class="island" style="margin-bottom:0">'
        + '<div class="card-kicker">ANÚNCIOS ATIVOS NO INSTAGRAM / META</div>'
        + f'<ul class="editorial-list">{hook_list}</ul>'
        + f'<p style="margin:6px 0 0 0;font-size:8.2pt"><strong>Como se destacar:</strong> {_e(ads.get("counter_angle"))}</p>'
        + "</div>"
        + "</div>"
        + '<div class="island-dark" style="margin-bottom:0">'
        + '<div class="card-kicker">OPORTUNIDADE QUE A CONCORRÊNCIA NÃO ESTÁ VENDO</div>'
        + f'<h3 class="card-title">{_e(blind.get("title"))}</h3>'
        + _to_bullets(f"{blind.get('summary', '')} {blind.get('strategic_warning', '')}", 2)
        + "</div>"
        + _footer(9, seg, city)
        + "</section>"
    )


def render_cap4_branding(d: Dict[str, Any], biz: str, seg: str, city: str) -> str:
    p3 = d.get("pillar3_branding") or {}
    pos = p3.get("positioning_opportunity") or d.get("positioning_opportunity") or {}
    mech = p3.get("proprietary_mechanism") or {}
    errc = p3.get("errc_action_plan") or d.get("errc_action_plan") or {}
    offer = p3.get("offer_and_risk_reversal") or {}
    ceps = (p3.get("category_entry_points") or [])[:3]

    steps = "".join(
        f'<div class="pill" style="border-radius:4px;padding:5px 9px">{_e(s)}</div>'
        for s in (mech.get("how_it_works_3_steps") or [])[:3]
    )
    avoid = "".join(
        f'<span class="pill" style="text-decoration:line-through;color:#6E5D4F">{_e(a)}</span>'
        for a in (pos.get("saturated_promises_to_avoid") or [])[:3]
    )
    cep_rows = "".join(
        f'<li><strong>{_e(c.get("moment"))}:</strong> “{_e(c.get("buyer_thought"))}” → {_e(c.get("angle_to_publish"))}</li>'
        for c in ceps
    )

    return (
        '<section class="page">'
        + _topbar(biz, "CAPÍTULO 04 · POSICIONAMENTO & OCEANO AZUL")
        + '<div class="section-eyebrow">DIFERENCIAÇÃO REAL NA MENTE DO CLIENTE</div>'
        + f'<h2 class="section-title">{_e(pos.get("title") or "Como sair da comparação por preço")}</h2>'
        + '<div class="island-clean" style="padding-top:2px">'
        + _to_bullets(pos.get("executive_argument") or pos.get("summary"), 3)
        + f'<div class="grid-2" style="margin-top:6px;font-size:8.3pt"><div><strong>Ideia Central:</strong> {_e(pos.get("category_pov"))}</div>'
        + f'<div><strong>O que combater no discurso:</strong> {_e(pos.get("common_enemy"))}</div></div>'
        + f'<div class="pill-row"><span class="card-kicker" style="align-self:center;margin:0 4px 0 0">NÃO USAR:</span>{avoid}</div>'
        + "</div>"
        + '<div class="island">'
        + '<div class="card-kicker">SEU MÉTODO PRÓPRIO EM 3 PASSOS</div>'
        + f'<h3 class="card-title">{_e(mech.get("name"))} — <span style="font-weight:400;font-size:10.5pt;color:#6E5D4F">{_e(mech.get("tagline"))}</span></h3>'
        + f'<div class="pill-row">{steps}</div>'
        + "</div>"
        + '<div class="grid-2" style="margin-bottom:10px">'
        + f'<div class="island" style="margin-bottom:0;background:#FAF8F4"><div class="card-kicker">PARAR DE DIZER</div><div style="font-size:8.4pt">{_e(errc.get("eliminar"))}</div></div>'
        + f'<div class="island" style="margin-bottom:0;background:#FAF8F4"><div class="card-kicker">REDUZIR FRICÇÃO</div><div style="font-size:8.4pt">{_e(errc.get("reduzir"))}</div></div>'
        + f'<div class="island" style="margin-bottom:0"><div class="card-kicker">AUMENTAR CLAREZA</div><div style="font-size:8.4pt">{_e(errc.get("elevar"))}</div></div>'
        + f'<div class="island" style="margin-bottom:0"><div class="card-kicker">CRIAR DE NOVO (OCEANO AZUL)</div><div style="font-size:8.4pt">{_e(errc.get("criar"))}</div></div>'
        + "</div>"
        + '<div class="grid-2">'
        + '<div><div class="card-kicker">PRIMEIRO PASSO SEGURO PARA O CLIENTE</div>'
        + f'<ul class="editorial-list"><li><strong>Entrada:</strong> {_e(offer.get("entry_ritual"))}</li>'
        + f'<li><strong>Segurança ética:</strong> {_e(offer.get("ethical_guarantee"))}</li></ul></div>'
        + f'<div><div class="card-kicker">MOMENTOS EM QUE O CLIENTE PROCURA VOCÊ</div><ul class="editorial-list">{cep_rows}</ul></div>'
        + "</div>"
        + _footer(11, seg, city)
        + "</section>"
    )


def render_cap5a_script(d: Dict[str, Any], biz: str, seg: str, city: str) -> str:
    p4 = d.get("pillar4_studio") or {}
    sample = d.get("studio_sample") or {}
    letter = sample.get("letter") or {}
    raw_scenes = sample.get("raw_swipe_scenes") or []
    blocks = (p4.get("reels_50_50_blocks") or [])[:5]
    cap = p4.get("caption_blueprint") or sample.get("caption") or {}
    art = sample.get("art_direction") or {}

    beats_line = " · ".join(
        f"{sc.get('timing', '')} {sc.get('title', '')}".strip() for sc in raw_scenes[:5]
    )
    swipe_banner = (
        '<div class="island" style="padding:7px 12px;margin-bottom:7px">'
        f'<div class="card-kicker">ESTRUTURA EXTRAÍDA DO SWIPE FILE · {_e(letter.get("title") or "Carta Clássica")}</div>'
        f'<div style="font-size:7.6pt;color:#261810;margin-bottom:2px"><strong>Framework:</strong> {_e(letter.get("framework") or "Inimigo Comum + Mecanismo + Prova")}</div>'
        + (f'<div style="font-family:JetBrains Mono,monospace;font-size:6.8pt;color:#6E5D4F">{_e(beats_line)}</div>' if beats_line else "")
        + "</div>"
    )

    scenes = ""
    for idx, b in enumerate(blocks):
        is_human = str(b.get("role") or "") == "identity_50"
        cls = "studio-scene studio-identity" if is_human else "studio-scene"
        origin = str(b.get("swipe_structure_origin") or "").strip()
        badge = (
            '<span class="pill pill-gold">SUA HISTÓRIA REAL · PREENCHA</span>'
            if is_human
            else f'<span class="pill">FALA PRONTA{(" · [" + _e(b.get("evidence_code")) + "]") if b.get("evidence_code") else ""}</span>'
        )
        origin_html = (
            f'<div style="font-family:JetBrains Mono,monospace;font-size:6.7pt;color:#8C6C38;margin-bottom:2px">{_e(origin)}</div>'
            if origin
            else ""
        )
        scenes += (
            f'<div class="{cls}" style="padding:6px 12px;margin-bottom:5px">'
            f'<div class="studio-head" style="margin-bottom:2px"><span class="studio-stage">{_e(b.get("stage"))}</span>{badge}</div>'
            + origin_html
            + f'<div style="font-size:8.1pt;line-height:1.38">{_e(b.get("spoken_copy"))}</div>'
            + "</div>"
        )

    art_bullets = "".join(f"<li>{_e(c)}</li>" for c in (art.get("checklist") or [])[:3])
    return (
        '<section class="page">'
        + _topbar(biz, "CAPÍTULO 05 · ROTEIRO PRONTO PARA GRAVAR")
        + '<div class="section-eyebrow">ESTÚDIO 50/50 · DA CARTA CLÁSSICA AO ROTEIRO DA SUA MARCA</div>'
        + '<h2 class="section-title" style="font-size:19.5pt">Estrutura do Swipe File adaptada ao seu negócio</h2>'
        + swipe_banner
        + scenes
        + '<div class="grid-2" style="margin-top:5px">'
        + '<div class="island" style="margin-bottom:0;padding:8px 12px">'
        + '<div class="card-kicker">LEGENDA DO POST</div>'
        + f'<p style="margin:0 0 3px 0;font-size:8pt"><strong>Gancho:</strong> {_e(cap.get("hook_line"))}</p>'
        + f'<p style="margin:0 0 3px 0;font-size:7.7pt;line-height:1.38">{_e(cap.get("body"))}</p>'
        + f'<p style="margin:0;color:#8C6C38;font-size:7.8pt"><strong>CTA:</strong> {_e(cap.get("cta_line"))}</p></div>'
        + '<div class="island" style="margin-bottom:0;background:#FAF8F4;padding:8px 12px">'
        + '<div class="card-kicker">DIREÇÃO DE CENA E GRAVAÇÃO</div>'
        + f'<p style="margin:0 0 4px 0;font-size:7.8pt;line-height:1.38">{_e(art.get("summary") or "Vídeo vertical 9:16 com corte direto no início e boa iluminação frontal.")}</p>'
        + (f'<ul class="editorial-list" style="font-size:7.6pt">{art_bullets}</ul>' if art_bullets else "")
        + "</div></div>"
        + _footer(13, seg, city)
        + "</section>"
    )


def render_cap5b_whatsapp(d: Dict[str, Any], biz: str, seg: str, city: str) -> str:
    p4 = d.get("pillar4_studio") or {}
    wa = p4.get("whatsapp_closing_playbook") or d.get("whatsapp_closing_playbook") or {}
    plan = (p4.get("quick_win_72h") or d.get("quick_win_72h") or [])[:3]
    transp = d.get("sample_transparency") or {}

    steps_html = "".join(
        '<div class="timeline-step">'
        f'<span class="step-badge">DIA 0{idx}</span>'
        f'<div style="font-size:9pt">{_e(step)}</div>'
        "</div>"
        for idx, step in enumerate(plan, start=1)
    )

    return (
        '<section class="page">'
        + _topbar(biz, "CAPÍTULO 05 · WHATSAPP & PLANO DE 72 HORAS")
        + '<div class="section-eyebrow">CONVERSÃO NO DIRECT E WHATSAPP</div>'
        + '<h2 class="section-title">Do comentário no vídeo ao agendamento sem guerra de preço</h2>'
        + '<div class="island">'
        + f'<div class="card-kicker">MENSAGENS PRONTAS · PALAVRA-CHAVE: {_e(wa.get("cta_keyword") or "CRITERIO")}</div>'
        + '<ul class="editorial-list">'
        + f'<li><strong>1ª resposta no WhatsApp:</strong> {_e(wa.get("opening_reply"))}</li>'
        + f'<li><strong>Pergunta para entender o momento do cliente:</strong> {_e(wa.get("qualifying_question"))}</li>'
        + f'<li><strong>Quando pedirem apenas o valor:</strong> {_e(wa.get("objection_handling_script"))}</li>'
        + f'<li><strong>Convite seguro para a consulta:</strong> {_e(wa.get("risk_reversal_offer"))}</li>'
        + "</ul></div>"
        + '<div class="island-clean">'
        + '<div class="card-kicker">PLANO DE EXECUÇÃO PARA OS PRÓXIMOS 3 DIAS</div>'
        + steps_html
        + "</div>"
        + '<div class="island-dark">'
        + '<div class="card-kicker">DO RAIO-X PARA A OPERAÇÃO CONTÍNUA</div>'
        + f'<h3 class="card-title">O que muda quando você ativa o Marco Zero completo</h3>'
        + f'<p style="margin:0 0 6px 0;font-size:8.4pt;color:rgba(250,248,244,0.86)">{_e(transp.get("note"))}</p>'
        + '<p style="margin:0;font-size:8.4pt;color:rgba(250,248,244,0.86)">Na plataforma completa (7 dias gratuitos sem cartão), '
        + 'você desbloqueia o estudo completo, 24 pautas mensais e 6 formatos simultâneos no Estúdio 50/50 (Carrossel 12 slides, Reels, Anúncio, Carta de Vendas, Stories e Post), '
        + 'calendário de produção e monitoramento contínuo da sua praça.</p>'
        + "</div>"
        + _footer(14, seg, city)
        + "</section>"
    )
