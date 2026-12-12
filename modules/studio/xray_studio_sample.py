"""MARCO ZERO — Peca REAL do Estudio (Reels 50/50) para o Raio-X.

Usa o motor oficial do Estudio (`editorial_blueprint` + `SwipeBlueprintIndexer` + `build_visual_direction_brief`),
alimentado pelo DNA derivado dos dados REAIS do `xray_engine` (voz do cliente, lexico, white-space, ABSA).
Blocos `identity_50` e marcadores `[SEU TOQUE AUTORAL...]` permanecem em aberto de proposito: a originalidade
(prova, caso, mecanismo) e do cliente — nem a IA nem o sistema inventam isso.
"""
from __future__ import annotations

import logging
from typing import Any, Dict, List

from modules.studio.batch_production import build_visual_direction_brief
from modules.studio.editorial_blueprint import (
    _short_keyword,
    get_swipe_highlights,
    render_caption_template,
    render_content_template_blocks,
)

logger = logging.getLogger("prisma.xray_studio_sample")


def _first(*vals: Any, default: str = "") -> str:
    for v in vals:
        if v and str(v).strip():
            return str(v).strip()
    return default


def _clean_phrase(val: str, default: str) -> str:
    txt = str(val or "").strip()
    for prefix in (
        "Resposta direta ao tabu/não-dito:",
        "Eliminação segura de:",
        "Acompanhamento próximo e pós-venda assistido sem abandono",
    ):
        if txt.startswith(prefix):
            txt = txt[len(prefix):].strip()
    if not txt or len(txt) < 8:
        return default
    if len(txt) > 90:
        txt = txt[:90].rsplit(" ", 1)[0].rstrip(" ,;:'\"")
    return txt or default


def build_dna_from_real_study(study: Dict[str, Any], business_name: str) -> Dict[str, Any]:
    persona = study.get("persona") or {}
    ident = persona.get("identity") or {}
    market = study.get("market") or {}
    sub = study.get("subniche") or {}
    ws = (market.get("white_spaces") or [{}])[0] or {}
    voice = persona.get("voice_bank") or []
    lex = persona.get("lexicon") or []
    red = ((market.get("gap_field") or {}).get("red_ocean_excesses") or [])
    quote = ""
    for v in voice:
        quote = _first(v.get("quote") if isinstance(v, dict) else v)
        if quote:
            break
    label = sub.get("label") or "seu mercado"
    lex_terms = [x.get("term") for x in lex[:5] if isinstance(x, dict) and x.get("term")]
    top_lex = lex_terms[0] if lex_terms else label
    clean_ws = _clean_phrase(str(ws.get("title") or ""), f"critério técnico transparente em {label}")
    return {
        "niche": label,
        "brand_name": business_name,
        "persona_pain": _first(ident.get("core_pain"), ident.get("daily_symptoms"), quote, default=label),
        "persona_desire": _first(ident.get("core_desire"), default=f"decidir com segurança em {label}"),
        "persona_quote": quote or f"quero decidir sobre {label} sem cair em promessa fácil",
        "persona_objection": _first(ident.get("primary_objection"), default="medo de pagar caro e receber o mesmo que todo mundo"),
        "common_enemy": _first(red[0] if red and isinstance(red[0], str) else (red[0].get("promise") if red and isinstance(red[0], dict) else ""),
                               *(sub.get("red_ocean") or []), default="a promessa genérica que todo concorrente repete"),
        "market_bottleneck": clean_ws,
        "unique_mechanism": f"protocolo de critério sobre {top_lex} da {business_name}",
        "positioning_thesis": _first(ws.get("blue_ocean_angle"), default=f"Em {label}, quem mostra o critério antes do preço sai da guerra de comparação."),
        "cta_keyword": _short_keyword(label, "CRITERIO"),
        "offer": "avaliação diagnóstica",
        "voice_tone": "Sóbrio, direto e autoral",
        "lexicon": [{"term": t} for t in lex_terms],
        "voice_bank": voice[:8],
        "prisma_ready": True,
    }


def _pick_letter(label: str) -> Dict[str, Any]:
    letters = get_swipe_highlights(label, limit=25)
    for lt in letters:
        scenes = (((lt.get("module_3_deliverables") or {}).get("reels_template") or {}).get("scenes") or [])
        if len(scenes) < 3:
            continue
        titles = " ".join(str(sc.get("title") or "") for sc in scenes).upper()
        if "FUNÇÃO +" in titles or "FALA +" in titles:
            continue
        return lt
    for lt in letters:
        scenes = (((lt.get("module_3_deliverables") or {}).get("reels_template") or {}).get("scenes") or [])
        if len(scenes) >= 3:
            return lt
    return letters[0] if letters else {}


def build_studio_sample(study: Dict[str, Any], business_name: str) -> Dict[str, Any]:
    dna = build_dna_from_real_study(study, business_name)
    letter = _pick_letter(dna["niche"])
    if not letter:
        return {"available": False, "reason": "acervo do Swipe File indisponível neste ambiente"}

    topic = f"o que ninguém explica antes de escolher {dna['niche']}"
    try:
        piece = render_content_template_blocks("carta_01_bifurcacao", dna, topic, "Reels", "Autoridade & Critério", swipe_override=letter)
        caption = render_caption_template("legenda_01_contraste", dna, topic, "Autoridade & Critério", swipe_override=letter)
        art = build_visual_direction_brief(
            format_slug="reels", role_family="brand", content_tier="brand", title=topic, distinctive_assets={}, dna=dna
        )
    except Exception as exc:
        logger.warning("Peça do Estúdio falhou: %s", exc)
        return {"available": False, "reason": f"falha ao montar a peça: {exc}"}

    voice_code = ""
    for v in dna["voice_bank"]:
        if isinstance(v, dict) and v.get("code"):
            voice_code = v["code"]
            break
    blocks: List[Dict[str, Any]] = []
    for b in (piece.get("blocks") or [])[:6]:
        blocks.append(
            {
                "tag": b.get("tag"),
                "role": b.get("role"),
                "template_pattern": b.get("template_pattern"),
                "content": b.get("content"),
                "markers": [
                    {"label": m.get("label"), "pillar": m.get("pillar"), "suggestion": m.get("suggestion")}
                    for m in (b.get("markers") or [])[:3]
                ],
                "evidence_code": voice_code if b.get("role") == "swipe_50" else "",
            }
        )
    raw_scenes_src = (((letter.get("module_3_deliverables") or {}).get("reels_template") or {}).get("scenes") or [])
    raw_swipe_scenes = [
        {
            "scene_number": int(sc.get("scene_number") or idx),
            "timing": str(sc.get("timing") or ""),
            "title": str(sc.get("title") or ""),
            "structure_blueprint": " ".join(str(sc.get("script") or "").splitlines())[:180],
        }
        for idx, sc in enumerate(raw_scenes_src[:5], start=1)
        if isinstance(sc, dict)
    ]
    return {
        "available": True,
        "format": "Reels",
        "letter": {
            "title": letter.get("title"),
            "author": letter.get("author"),
            "category": letter.get("category"),
            "framework": letter.get("framework"),
            "big_idea": letter.get("reusable_big_idea"),
        },
        "raw_swipe_scenes": raw_swipe_scenes,
        "blocks": blocks,
        "caption": {
            "hook_line": caption.get("hook_line"),
            "body": caption.get("body"),
            "cta_line": caption.get("cta_line"),
            "template": caption.get("caption_template_name"),
        },
        "art_direction": {"summary": art.get("summary"), "checklist": art.get("checklist")},
        "human_slots_note": (
            "Os trechos em [SEU TOQUE AUTORAL] e os blocos de identidade ficam em aberto: "
            "prova, caso e mecanismo são seus. É aí que está a originalidade que nenhuma IA entrega."
        ),
        "dna_used": {k: dna[k] for k in ("persona_quote", "persona_pain", "common_enemy", "positioning_thesis")},
    }
