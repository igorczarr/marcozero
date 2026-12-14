"""Executa a Fase 2 sobre `output/xray_studies/raw_corpus.json` sem re-gastar coleta.

Gera o Arquivo de Análise Profunda em `output/xray_studies/dossier_analysis.json` usando
os 4 Prompts Especialistas em `gpt-4o` + `build_studio_sample`.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv  # noqa: E402

load_dotenv()

import database.models  # noqa: F401,E402
from modules.prisma_engine.xray_deep_analyzer import export_dossier_analysis, run_deep_analysis  # noqa: E402
from modules.studio.xray_studio_sample import build_studio_sample  # noqa: E402

if __name__ == "__main__":
    out = ROOT / "output" / "xray_studies"
    raw_path = out / "raw_corpus.json"
    if not raw_path.exists():
        raise SystemExit(f"Arquivo bruto não encontrado: {raw_path}")

    raw_corpus = json.loads(raw_path.read_text(encoding="utf-8"))
    business = sys.argv[1] if len(sys.argv) > 1 else "Clínica Kwan"
    segment = sys.argv[2] if len(sys.argv) > 2 else "Odontologia Estética"
    city = sys.argv[3] if len(sys.argv) > 3 else "Curitiba"

    study_view = {
        **raw_corpus,
        "persona": raw_corpus.get("persona_ml") or {},
        "market": raw_corpus.get("market_intel") or {},
    }
    studio_sample = build_studio_sample(study_view, business)
    dossier = run_deep_analysis(
        raw_corpus,
        studio_sample,
        business_name=business,
        segment=segment,
        city=city,
    )
    dest = export_dossier_analysis(dossier, out / "dossier_analysis.json")
    print("OK ->", dest)
    print("editor_mode:", dossier.get("editor_mode"), "| pillar_modes:", dossier.get("pillar_modes"))
