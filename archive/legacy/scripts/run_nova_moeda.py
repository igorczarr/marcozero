import os
import sys
import json

if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

from modules.persona_engine.universal_data_collector import UniversalDataCollector
from modules.persona_engine.deep_persona_pipeline import DeepPersonaPipeline

def run_nova_moeda():
    niche_name = "Palestras_e_Empreendedorismo_Nova_Moeda"
    
    keywords_pt = [
        "como atrair clientes para minha loja",
        "como lotar minha agenda",
        "como empreender em 2026",
        "técnicas para atrair clientes",
        "economia da solidão"
    ]
    
    platforms = {
        "youtube": True,
        "google_business": False,
        "google_business_urls": ""
    }
    
    json_path = f"output/UNIVERSAL_data_{niche_name}_RESCUED.json"
    
    print(f"✅ Usando JSON cacheado: {json_path}")
        
    with open(json_path, 'r', encoding='utf-8') as f:
        master_data = json.load(f)
    
    print(f"\n✅ Coleta concluída! Salva em output/UNIVERSAL_data_{niche_name}.json")
    
    strategic_briefing = {
        "niche": "Palestras e Empreendedorismo",
        "owner_name": "A Nova Moeda",
        "owner_instagram": "@anovamoedaa",
        "business_type": "Evento",
        "business_description": "Palestra sobre como a Economia da Solidão funciona no século atual",
        "price_range": "Gratuita",
        "unique_mechanism": "Para se adequar ao mercado, atrair o seu cliente ideal e não sofrer com as transformações econômicas",
        "goals_short_term": "Vender 150 vagas e lotar o evento",
        "goals_mid_term": "Tornar-se um evento reconhecido no estado",
        "goals_long_term": "Tornar-se um evento reconhecido no estado",
        "current_audience_size": "1000 seguidores / 30 pacientes/clientes por mês",
        "desired_audience_profile": "Universitários e Microempreendedores",
        "main_objection_from_clients": "Não tenho tempo, isso é falácia",
        
        # Inteligência extraída
        "audience_intelligence": master_data.get("google_trends", {}),
        "youtube_intelligence": {
            "top_headlines_br": master_data.get("youtube_br", {}).get("top_headlines", []),
            "top_tags_br": master_data.get("youtube_br", {}).get("top_tags", [])
        },
        "google_reviews": []
    }
    
    print("\n🚀 [2/3] Iniciando Deep Persona Pipeline V3 + Protocolo Anti-Clichê...")
    pipeline = DeepPersonaPipeline()
    json_path = f"output/UNIVERSAL_data_{niche_name}_RESCUED.json"
    
    results = pipeline.run(
        json_path=json_path,
        niche_name=niche_name,
        strategic_briefing=strategic_briefing
    )
    
    print("\n🚀 [3/3] PDF gerados e pipeline finalizado com sucesso!")
    print(results)

if __name__ == "__main__":
    run_nova_moeda()
