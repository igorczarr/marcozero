import os
import sys

if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

from modules.persona_engine.deep_persona_pipeline import DeepPersonaPipeline

def run_ai_only():
    print("🚀 Iniciando AI Pipeline V3 a partir do cache JSON...")
    
    json_path = "output/UNIVERSAL_data_marketing_e_gestao_linkpage_v3.json"
    if not os.path.exists(json_path):
        print(f"❌ Erro: Arquivo {json_path} não encontrado!")
        return
        
    pipeline = DeepPersonaPipeline()
    
    strategic_briefing = {
        "owner_name": "Igor",
        "owner_instagram": "@igorvrtice",
        "business_type": "servico",
        "business_description": "LinkPage profissional por R$ 50,00 sem custo de domínio, hospedagem ou mensalidade (pagamento único a preço de custo).",
        "price_range": "R$ 50,00 (pagamento único)",
        "unique_mechanism": "LinkPage profissional sem mensalidade, sem custo de domínio ou hospedagem, produto entregue a preço de custo com taxa única de R$ 50.",
        "goals_short_term": "Venda Direta",
        "goals_mid_term": "Venda Direta",
        "goals_long_term": "Venda Direta",
        "current_audience_size": 10000,
        "desired_audience_profile": "Profissional autônomo / MEI com o sentimento de que está ficando para trás e precisa profissionalizar seu processo de captura de clientes.",
        "main_objection_from_clients": "Existe gratuito / Deixa para depois",
        "custom_study_name": "Marketing_e_Gestao_LinkPage_V3"
    }
    
    results = pipeline.run(
        json_path=json_path,
        niche_name="Marketing e Gestão",
        strategic_briefing=strategic_briefing
    )
    
    print("✅ Pipeline de IA V3 concluído com sucesso!")
    print(results.keys())

if __name__ == '__main__':
    run_ai_only()
