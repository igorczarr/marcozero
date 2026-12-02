import os
import sys
import json
from dotenv import load_dotenv

load_dotenv()

if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

from modules.persona_engine.synthesizer import ArchetypeSynthesizer
from modules.persona_engine.strategic_narrator import StrategicNarrator
from modules.exports.persona_pdf_engine import PersonaPDFEngine

def run_stages_2_3_4():
    niche_name = "Design_e_Marketing_Liz_V1"
    insights_path = f"output/insights_consolidado_{niche_name}.json"
    
    with open(insights_path, 'r', encoding='utf-8') as f:
        aggregated_insights = json.load(f)
        
    strategic_briefing = {
        "niche": "Design e marketing",
        "owner_name": "Liz",
        "owner_instagram": "@lizdesign.ai",
        "business_type": "Serviço Local",
        "business_description": "Identidade Visual e Gerenciamento de Instagram",
        "price_range": "R$ 1000,00",
        "unique_mechanism": "Criativa de projetos fora do óbvio",
        "goals_short_term": "Lotar a agenda do mês",
        "goals_mid_term": "Tornar-se autoridade estadual, criar Studio",
        "goals_long_term": "Tornar-se autoridade estadual, criar Studio",
        "current_audience_size": "1.000 seguidores, 4 clientes/mês",
        "desired_audience_profile": "Profissionais consolidados, área de saúde",
        "main_objection_from_clients": "Medo de não terem resultados",
    }
    
    print("\n================================================================================")
    print("🧠 ESTÁGIO 2: ARCHETYPE SYNTHESIZER V3 (GPT-4o)")
    print("================================================================================")
    synthesizer = ArchetypeSynthesizer()
    archetypes_data = synthesizer.synthesize(aggregated_insights, strategic_briefing)
    
    archetypes_path = f"output/archetypes_{niche_name}.json"
    with open(archetypes_path, 'w', encoding='utf-8') as f:
        json.dump(archetypes_data, f, ensure_ascii=False, indent=2)
        
    print("\n================================================================================")
    print("📜 ESTÁGIO 3: STRATEGIC NARRATOR V3 (GPT-4o)")
    print("================================================================================")
    narrator = StrategicNarrator()
    dossier_md = narrator.generate_dossier(archetypes_data, strategic_briefing, None, {})
    
    estudo_path = f"output/ESTUDO_FINAL_persona_{niche_name}.md"
    with open(estudo_path, 'w', encoding='utf-8') as f:
        f.write(dossier_md)
        
    print("\n================================================================================")
    print("📄 ESTÁGIO 4: GERADOR DE PDFS DE APRESENTAÇÃO VRTICE")
    print("================================================================================")
    pdf_engine = PersonaPDFEngine(output_dir="output")
    pdf_results = pdf_engine.generate_all_suite(niche_name, owner_name="Liz")
    print("FINALIZADO!")

if __name__ == "__main__":
    run_stages_2_3_4()
