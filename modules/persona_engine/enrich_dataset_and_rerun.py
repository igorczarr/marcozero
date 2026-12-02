import os
import sys
import json

# Pontar para a raiz do projeto (subir 3 níveis de modules/persona_engine/enrich_dataset_and_rerun.py)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)

from dotenv import load_dotenv
load_dotenv(os.path.join(BASE_DIR, '.env'))

from modules.persona_engine.extractors.reclame_aqui_deep_complaints import ReclameAquiDeepExtractor
from modules.persona_engine.deep_persona_pipeline import DeepPersonaPipeline

def main():
    print("=" * 80)
    print("🔄 ENRIQUECIMENTO DE RECLAMAÇÕES DO RECLAME AQUI & RE-EXECUÇÃO DO PIPELINE")
    print("=" * 80)

    # 1. Minerar reclamações profundas do Reclame Aqui
    deep_extractor = ReclameAquiDeepExtractor()
    deep_complaints = deep_extractor.extract_deep_complaints()

    # 2. Carregar JSON massivo existente
    json_path = os.path.join(BASE_DIR, "output", "MASSIVE_dossie_bruto_design_socialmedia_b2b.json")
    print(f"[Data Lake] Lendo arquivo: {json_path}")
    with open(json_path, 'r', encoding='utf-8') as f:
        master_data = json.load(f)

    # 3. Anexar as novas reclamações profundas
    existing_ra = master_data.get("reclame_aqui_complaints", [])
    master_data["reclame_aqui_complaints"] = existing_ra + deep_complaints

    # Salvar o JSON atualizado
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(master_data, f, ensure_ascii=False, indent=4)

    total_yt = len(master_data.get("youtube_objections", []))
    total_ra = len(master_data.get("reclame_aqui_complaints", []))
    print(f"\n[Data Lake] ✅ Dataset enriquecido e salvo em {json_path}")
    print(f"            📊 Comentários YouTube: {total_yt}")
    print(f"            📊 Reclamações Reclame Aqui: {total_ra}")
    print(f"            📊 Total Geral: {total_yt + total_ra} entradas de dados viscerais!")

    # 4. Rodar novamente o Deep Persona Pipeline de 3 Estágios
    print("\n" + "=" * 80)
    print("🚀 DISPARANDO PIPELINE DE 3 ESTÁGIOS COM OS DADOS ENRIQUECIDOS")
    print("=" * 80)

    strategic_briefing = {
        "niche": "Design e Social Media para Prestadores de Serviço (B2B)",
        "audience": "Empreendedores adultos que vendem serviços (não produtos). Médicos, advogados, consultores, arquitetos.",
        "product": "Identidade Visual e Gerenciamento de Instagram",
        "competitors": "Ana Couto (Branding Corporativo), Marcelo Kimura (ID Visual Premium), Gabriel Eich (Design de Conversão/Carrosséis)",
        "common_enemy": "A ilusão de que 'postar todo dia' ou usar 'templates do Canva' atrai clientes qualificados. O social media genérico focado em likes vazios e agências que prometem milagres e não entregam relatórios nem artes.",
        "unique_mechanism": "Branding Estratégico de Percepção de Valor — elevar a embalagem visual e a entrega técnica para comandar preços premium e atrair High-Ticket.",
    }

    pipeline = DeepPersonaPipeline()
    pipeline.run(
        json_path=json_path,
        niche_name="Design_SocialMedia_B2B",
        strategic_briefing=strategic_briefing,
        batch_size=40
    )

if __name__ == "__main__":
    main()
