"""Executa a Fase 1+ do Raio-X Real: gera o Arquivo Bruto denso (`raw_corpus.json`),
captura o perfil do Instagram via Apify (quando informado) e salva Dossiê JSON + PDF.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from database.connection import SessionLocal  # noqa: E402
from modules.exports.xray_pdf_generator import render_xray_pdf_bytes  # noqa: E402
from modules.prisma_engine.xray_editor import synthesize_executive_dossier  # noqa: E402
from modules.prisma_engine.xray_engine import export_raw_corpus, run_real_xray  # noqa: E402
from modules.studio.xray_studio_sample import build_studio_sample  # noqa: E402

if __name__ == "__main__":
    segment = sys.argv[1] if len(sys.argv) > 1 else "Odontologia Estética"
    business = sys.argv[2] if len(sys.argv) > 2 else "Dra Luciana Amaral"
    city = sys.argv[3] if len(sys.argv) > 3 else "Curitiba"
    handle = sys.argv[4] if len(sys.argv) > 4 else ""

    out = ROOT / "output" / "xray_studies"
    assets_dir = out / "assets"
    out.mkdir(parents=True, exist_ok=True)

    db = SessionLocal()
    try:
        study = run_real_xray(
            db,
            segment=segment,
            business_name=business,
            city=city,
            handle_or_url=handle or None,
            assets_dir=assets_dir,
            dense=True,
            progress=lambda m, p: print(f"[{p:3d}%] {m}", flush=True),
        )
        raw_path = export_raw_corpus(study, out / "raw_corpus.json")

        sample = build_studio_sample(study, business)
        dossier = synthesize_executive_dossier(
            study, sample, business_name=business, segment=segment, city=city
        )
        dossier_path = out / "primeiro_estudo.json"
        dossier_path.write_text(json.dumps(dossier, ensure_ascii=False, indent=2, default=str), encoding="utf-8")

        pdf_path = out / "primeiro_estudo.pdf"
        pdf_path.write_bytes(render_xray_pdf_bytes(dossier))
        print("RAW ->", raw_path)
        print("DOSSIER ->", dossier_path)
        print("PDF ->", pdf_path)
    finally:
        db.rollback()
        db.close()
