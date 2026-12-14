"""
MARCO ZERO — Fase 3: Gerador do Dossiê PDF Editorial Sovereign (`run_phase3_pdf.py`).

Consome `output/xray_studies/dossier_analysis.json` (sem custos extras de coleta/LLM)
e renderiza a apresentação editorial A4 via Playwright Chromium + SVGs + imagens reais.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from modules.exports.xray_editorial_html import build_xray_editorial_html  # noqa: E402
from modules.exports.xray_pdf_generator import render_xray_pdf_bytes  # noqa: E402


def main() -> int:
    analysis_path = BASE_DIR / "output" / "xray_studies" / "dossier_analysis.json"
    if not analysis_path.exists():
        print(f"Erro: arquivo não encontrado em {analysis_path}")
        return 1

    dossier = json.loads(analysis_path.read_text(encoding="utf-8"))
    html_out = BASE_DIR / "output" / "xray_studies" / "dossie_sovereign_clinica_kwan.html"
    pdf_out = BASE_DIR / "output" / "xray_studies" / "dossie_sovereign_clinica_kwan.pdf"

    html_content = build_xray_editorial_html(dossier)
    html_out.write_text(html_content, encoding="utf-8")

    pdf_bytes = render_xray_pdf_bytes(dossier, engine="playwright")
    pdf_out.write_bytes(pdf_bytes)

    page_count = len(re.findall(rb"/Type\s*/Page\b", pdf_bytes))
    data_uris = html_content.count("data:image/")
    svg_count = html_content.count("<svg ")

    print(f"HTML salvo em: {html_out} ({len(html_content):,} chars)")
    print(f"PDF salvo em:  {pdf_out} ({len(pdf_bytes):,} bytes)")
    print(f"Páginas A4: {page_count} | SVGs vetoriais: {svg_count} | Imagens base64: {data_uris}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
