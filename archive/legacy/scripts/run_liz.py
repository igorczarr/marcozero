import os
import sys
import json

if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

from modules.persona_engine.universal_data_collector import UniversalDataCollector
from modules.persona_engine.deep_persona_pipeline import DeepPersonaPipeline

def run_liz():
    niche_name = "Design_e_Marketing_Liz_V1"
    
    keywords_pt = [
        "como vender no instagram",
        "como ser reconhecido no instagram",
        "como vender na internet",
        "marketing digital",
        "identidade visual",
        "como fazer um lançamento semente",
        "como criar uma logo",
        "o que postar no instagram",
        "como postar no instagram",
        "como atrair clientes no instagram"
    ]
    
    platforms = {
        "youtube": True,
        "google_business": False,
        "google_business_urls": ""
    }
    
    json_path = f"output/UNIVERSAL_data_{niche_name}.json"
    
    if not os.path.exists(json_path):
        print("🚀 [1/3] Iniciando Universal Data Collector para Liz (Bypass do Banco)...")
        collector = UniversalDataCollector(output_dir="output")
        config = {
            "keywords": keywords_pt,
            "platforms": platforms
        }
        json_path = collector.collect(
            study_name=niche_name,
            config=config
        )
    else:
        print(f"✅ Usando JSON cacheado: {json_path}")
        
    with open(json_path, 'r', encoding='utf-8') as f:
        master_data = json.load(f)
    
    print(f"\n✅ Coleta concluída! Salva em output/UNIVERSAL_data_{niche_name}.json")
    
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
    json_path = f"output/UNIVERSAL_data_{niche_name}.json"
    
    results = pipeline.run(
        json_path=json_path,
        niche_name=niche_name,
        strategic_briefing=strategic_briefing
    )
    
    print("\n🚀 [3/3] PDF gerados e pipeline finalizado com sucesso!")
    print(results)

if __name__ == "__main__":
    run_liz()
