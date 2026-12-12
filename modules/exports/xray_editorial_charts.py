"""
MARCO ZERO — Gráficos SVG Nativos & Ativos Visuais Sovereign (`xray_editorial_charts.py`).

Gera SVGs editoriais vetoriais (nítidos em impressão A4/PDF) e converte imagens locais
capturadas do Instagram do cliente em Data URIs base64 autocontidos.
"""
from __future__ import annotations

import base64
import html
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

BASE_DIR = Path(__file__).resolve().parents[2]

_SOURCE_LABELS = {
    "youtube": "YouTube VoC",
    "google_autocomplete": "Google Autocomplete",
    "google_seo_serp": "Google SERP / SEO",
    "google_seo": "Google SERP / SEO",
    "reclame_aqui": "Reclame Aqui",
    "meta_ads_library": "Meta Ad Library",
    "google_business": "Google Business / Maps",
    "amazon": "Amazon Reviews",
    "reddit": "Reddit Brasil",
    "x": "X / Twitter",
}

_ASPECT_LABELS = {
    "preco": "Preço & Transparência",
    "resultado": "Previsibilidade do Resultado",
    "bonus_entregaveis": "Entregáveis & Bônus",
    "suporte": "Acolhimento & Suporte",
    "atendimento": "Triagem & Atendimento",
    "tempo": "Prazo & Espera",
    "dor": "Conforto & Segurança",
    "garantia": "Garantia & Critério",
}


def encode_image_data_uri(path_value: Any) -> Optional[str]:
    """Lê uma imagem local e retorna data URI base64 autocontida; None se ausente."""
    if not path_value:
        return None
    raw = str(path_value).strip()
    if not raw:
        return None
    p = Path(raw)
    if not p.is_absolute():
        p = BASE_DIR / p
    if not p.exists() or not p.is_file():
        return None
    ext = p.suffix.lower().lstrip(".")
    mime = {
        "jpg": "image/jpeg",
        "jpeg": "image/jpeg",
        "png": "image/png",
        "webp": "image/webp",
    }.get(ext, "image/jpeg")
    try:
        encoded = base64.b64encode(p.read_bytes()).decode("ascii")
        return f"data:{mime};base64,{encoded}"
    except Exception:
        return None


def _human_aspect(aspect: str) -> str:
    key = (aspect or "").strip().lower()
    if key in _ASPECT_LABELS:
        return _ASPECT_LABELS[key]
    return key.replace("_", " ").capitalize() or "Critério"


def render_source_distribution_svg(sources: Any) -> str:
    """Gráfico horizontal limpo com a distribuição de evidências coletadas por canal."""
    rows: List[Tuple[str, int, str]] = []
    if isinstance(sources, dict):
        for k, v in sources.items():
            cnt = int(v or 0)
            if cnt > 0:
                rows.append((_SOURCE_LABELS.get(str(k), str(k)), cnt, "ok"))
    elif isinstance(sources, list):
        for item in sources:
            if not isinstance(item, dict):
                continue
            src_key = str(item.get("source") or item.get("name") or "")
            cnt = int(item.get("items") or item.get("count") or 0)
            status = str(item.get("status") or "ok")
            if cnt > 0:
                rows.append((_SOURCE_LABELS.get(src_key, src_key or "Canal"), cnt, status))

    rows.sort(key=lambda r: r[1], reverse=True)
    rows = rows[:8]
    if not rows:
        rows = [("Memória Viva PRISMA", 1, "ok")]

    max_val = max(r[1] for r in rows) or 1
    row_h = 20
    top_pad = 6
    width = 460
    height = top_pad + len(rows) * row_h + 8
    bar_x = 158
    bar_max_w = 246

    svg_parts = [
        f'<svg viewBox="0 0 {width} {height}" style="display:block;width:100%;height:auto" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Distribuição de fontes">'
    ]
    for idx, (label, cnt, _st) in enumerate(rows):
        y = top_pad + idx * row_h
        bar_w = max(8.0, (cnt / max_val) * bar_max_w)
        fill = "#C7A96F" if idx == 0 else ("#8A6832" if idx == 1 else "#261810")
        lbl_esc = html.escape(label[:22])
        svg_parts.append(
            f'<text x="{bar_x - 10}" y="{y + 13}" text-anchor="end" '
            f'font-family="Montserrat, sans-serif" font-size="10.5" font-weight="600" fill="#261810">{lbl_esc}</text>'
            f'<rect x="{bar_x}" y="{y + 4}" width="{bar_max_w}" height="10" rx="5" fill="#EDE7DA" />'
            f'<rect x="{bar_x}" y="{y + 4}" width="{bar_w:.1f}" height="10" rx="5" fill="{fill}" />'
            f'<text x="{bar_x + bar_max_w + 10}" y="{y + 13}" text-anchor="start" '
            f'font-family="JetBrains Mono, monospace" font-size="10" font-weight="600" fill="#6E5D4F">{cnt}</text>'
        )
    svg_parts.append("</svg>")
    return "".join(svg_parts)


def render_absa_chart_svg(absa_items: List[Dict[str, Any]]) -> str:
    """Gráfico horizontal de severidade dos atritos ABSA no mercado."""
    clean = [it for it in (absa_items or []) if isinstance(it, dict)][:5]
    if not clean:
        clean = [
            {"aspect": "preco", "negative_rate": 94.0},
            {"aspect": "resultado", "negative_rate": 91.0},
            {"aspect": "suporte", "negative_rate": 82.0},
        ]

    width = 360
    row_h = 30
    height = 10 + len(clean) * row_h
    bar_x = 12
    bar_w_max = 285

    parts = [
        f'<svg viewBox="0 0 {width} {height}" style="display:block;width:100%;height:140px" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Insatisfação ABSA">'
    ]
    for idx, item in enumerate(clean):
        y = 8 + idx * row_h
        rate = float(item.get("negative_rate") or 0.0)
        rate_clamped = max(4.0, min(100.0, rate))
        fill_w = (rate_clamped / 100.0) * bar_w_max
        lbl = html.escape(_human_aspect(str(item.get("aspect") or "")))
        fill = "#8A6832" if idx == 0 else "#261810"
        parts.append(
            f'<text x="{bar_x}" y="{y + 11}" font-family="Montserrat, sans-serif" font-size="10" '
            f'font-weight="600" fill="#261810">{lbl}</text>'
            f'<text x="{bar_x + bar_w_max + 48}" y="{y + 11}" text-anchor="end" '
            f'font-family="JetBrains Mono, monospace" font-size="10" font-weight="600" fill="#8A6832">{rate:.1f}%</text>'
            f'<rect x="{bar_x}" y="{y + 16}" width="{bar_w_max + 48}" height="7" rx="3.5" fill="#EDE7DA" />'
            f'<rect x="{bar_x}" y="{y + 16}" width="{fill_w:.1f}" height="7" rx="3.5" fill="{fill}" />'
        )
    parts.append("</svg>")
    return "".join(parts)


def _norm_score(val: Any, default: float = 50.0) -> float:
    try:
        num = float(val)
    except (TypeError, ValueError):
        return default
    if num <= 10.0:
        num *= 10.0
    return max(8.0, min(94.0, num))


def render_positioning_map_svg(competitors: List[Dict[str, Any]], business_name: str) -> str:
    """Mapa 2x2 de Posicionamento Local com pinos numerados + legenda sem sobreposição."""
    w, h = 380, 198
    pad_l, pad_r, pad_t, pad_b = 34, 16, 16, 26
    plot_w = w - pad_l - pad_r
    plot_h = h - pad_t - pad_b
    mid_x = pad_l + plot_w / 2.0
    mid_y = pad_t + plot_h / 2.0

    biz_lower = (business_name or "").strip().lower()
    items = [c for c in (competitors or []) if isinstance(c, dict)][:5]
    raw_diffs = [_norm_score(c.get("differentiation_score"), 50.0) for c in items]
    raw_auths = [_norm_score(c.get("authority_score"), 55.0) for c in items]
    # Quando concorrentes se concentram no quadrante superior, aplica zoom relativo para leitura clara
    min_d = min(raw_diffs, default=0.0)
    min_a = min(raw_auths, default=0.0)
    d_lo, d_hi = (38.0, 96.0) if min_d >= 42.0 else (0.0, 100.0)
    a_lo, a_hi = (42.0, 96.0) if min_a >= 46.0 else (0.0, 100.0)

    parts = [
        f'<svg viewBox="0 0 {w} {h}" style="display:block;width:100%;height:142px" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Mapa 2x2 de posicionamento">',
        f'<rect x="{mid_x}" y="{pad_t}" width="{plot_w / 2.0}" height="{plot_h / 2.0}" fill="#F3EFE6" />',
        f'<rect x="{pad_l}" y="{pad_t}" width="{plot_w}" height="{plot_h}" fill="none" stroke="#D8CEBE" stroke-width="1" />',
        f'<line x1="{mid_x}" y1="{pad_t}" x2="{mid_x}" y2="{pad_t + plot_h}" stroke="#C7A96F" stroke-width="1" stroke-dasharray="3 3" />',
        f'<line x1="{pad_l}" y1="{mid_y}" x2="{pad_l + plot_w}" y2="{mid_y}" stroke="#C7A96F" stroke-width="1" stroke-dasharray="3 3" />',
        f'<text x="{pad_l + plot_w - 6}" y="{pad_t + 12}" text-anchor="end" font-family="JetBrains Mono, monospace" font-size="7.5" font-weight="600" fill="#8A6832">OCEANO AZUL · LIDERANÇA</text>',
        f'<text x="{pad_l + 6}" y="{pad_t + 12}" font-family="JetBrains Mono, monospace" font-size="7" fill="#9A8C7D">AUTORIDADE DE MASSA</text>',
        f'<text x="{pad_l + 6}" y="{pad_t + plot_h - 6}" font-family="JetBrains Mono, monospace" font-size="7" fill="#9A8C7D">COMMODITY LOCAL</text>',
        f'<text x="{pad_l + plot_w / 2.0}" y="{h - 7}" text-anchor="middle" font-family="Montserrat, sans-serif" font-size="8.5" font-weight="600" fill="#6E5D4F">DIFERENCIAÇÃO PERCEBIDA →</text>',
        f'<text x="12" y="{pad_t + plot_h / 2.0}" text-anchor="middle" transform="rotate(-90 12 {pad_t + plot_h / 2.0})" font-family="Montserrat, sans-serif" font-size="8.5" font-weight="600" fill="#6E5D4F">AUTORIDADE →</text>',
    ]

    placed: List[Tuple[float, float]] = []
    legend_rows: List[str] = []
    for idx, comp in enumerate(items, start=1):
        name = str(comp.get("name") or f"Player {idx}")
        d_pct = max(0.08, min(0.92, (raw_diffs[idx - 1] - d_lo) / max(1.0, d_hi - d_lo)))
        a_pct = max(0.10, min(0.90, (raw_auths[idx - 1] - a_lo) / max(1.0, a_hi - a_lo)))
        cx = pad_l + d_pct * plot_w
        cy = pad_t + (1.0 - a_pct) * plot_h
        for px, py in placed:
            if abs(cx - px) < 16 and abs(cy - py) < 16:
                cx = max(pad_l + 14, min(pad_l + plot_w - 14, cx + (15 if idx % 2 else -15)))
                cy = max(pad_t + 16, min(pad_t + plot_h - 14, cy + 12))
        placed.append((cx, cy))

        is_client = bool(biz_lower and biz_lower in name.lower())
        fill = "#C7A96F" if is_client else "#261810"
        txt_fill = "#261810" if is_client else "#FAF8F4"
        parts.append(
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="8.5" fill="{fill}" stroke="#FAF8F4" stroke-width="1.2" />'
            f'<text x="{cx:.1f}" y="{cy + 3:.1f}" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="8" font-weight="700" fill="{txt_fill}">{idx}</text>'
        )
        short_lbl = html.escape((name[:20] + "…") if len(name) > 21 else name)
        suffix = " (atual)" if is_client else ""
        legend_rows.append(
            f'<span style="display:inline-flex;align-items:center;gap:4px;font-size:6.8pt;color:#261810;white-space:nowrap">'
            f'<strong style="font-family:JetBrains Mono,monospace;color:#8A6832">{idx}.</strong> {short_lbl}{suffix}</span>'
        )

    tx = pad_l + 0.88 * plot_w
    ty = pad_t + 0.14 * plot_h
    parts.append(
        f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="10.5" fill="none" stroke="#8A6832" stroke-width="1.2" stroke-dasharray="2 2" />'
        f'<text x="{tx:.1f}" y="{ty + 3.5:.1f}" text-anchor="middle" font-family="Montserrat, sans-serif" font-size="10" font-weight="700" fill="#8A6832">★</text>'
        "</svg>"
    )
    legend_rows.append(
        '<span style="display:inline-flex;align-items:center;gap:4px;font-size:7pt;font-weight:700;color:#8A6832">'
        '★ Alvo Oceano Azul</span>'
    )
    legend_html = (
        '<div style="display:grid;grid-template-columns:1fr 1fr;gap:3px 8px;margin-top:6px;padding-top:5px;border-top:1px solid rgba(62,43,30,0.1)">'
        + "".join(legend_rows)
        + "</div>"
    )
    return "".join(parts) + legend_html
