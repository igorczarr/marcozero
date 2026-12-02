import os
import sys

if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

from modules.exports.persona_pdf_engine import PersonaPDFEngine

def run_pdf_only():
    print("🚀 Gerando PDFs a partir dos JSONs...")
    
    niche_name = "Marketing e Gestão"
    pdf_engine = PersonaPDFEngine()
    
    # We already have these in output/:
    # UNIVERSAL_data_marketing_e_gestão.json
    # insights_consolidado_marketing_e_gestão.json
    # archetypes_marketing_e_gestão.json
    # ESTUDO_FINAL_persona_marketing_e_gestão.md
    
    results = pdf_engine.generate_all_suite(niche_name)
    print("✅ PDFs gerados com sucesso!")
    print(results)

if __name__ == '__main__':
    run_pdf_only()
