import sys
import os
import json

if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(BASE_DIR)

from dotenv import load_dotenv
load_dotenv()

from database.connection import SessionLocal, init_db
from database.models import BrandDossier

def patch_dossier():
    init_db()
    db = SessionLocal()
    dossier = db.query(BrandDossier).filter(BrandDossier.tenant_id == 4).first()
    
    if dossier:
        dossier.persona_profile = {
            "dores_profundas": [
                "Exaustão de replicar formatos genéricos ('dancinhas', '3 dicas') sem retorno financeiro real",
                "O mercado está saturado de 'gurus' que prometem milhões mas não têm negócio estruturado",
                "Falta de um ecossistema que converta retenção em LTV (Lifetime Value) real, operando de forma amadora"
            ],
            "desejos_ocultos": [
                "Ser reconhecido como a única autoridade intelectual de peso no seu nicho",
                "Construir um fosso competitivo (moat) focado em produto e tecnologia, e não apenas em barulho social",
                "Dominar a engenharia reversa de vendas para operar nos bastidores, como um arquiteto, não como um palhaço de palco"
            ]
        }
        
        dossier.cult_branding = {
            "tone_of_voice": "Sombrio, Altamente Técnico, Anti-Guru, Filosófico e Direto. Comunicação em tom de desabafo estratégico e análise fria do mercado.",
            "archetype": "O Arquiteto / O Rebelde Sofisticado",
            "vocabulary": {
                "permitidos": ["Engenharia reversa", "Fosso competitivo", "Assimetria", "Retenção estrutural", "Arquitetura", "Sobrevivência"],
                "proibidos": ["Arrasta pra cima", "Grave esse vídeo", "Você sabia?", "Dinheiro na mesa", "Viralizar sem esforço", "Fórmulas mágicas", "Dica de ouro"]
            },
            "brand_lock": "Eu não ensino truques. Eu construo ecossistemas autônomos que tornam a concorrência irrelevante."
        }
        
        db.commit()
        print("Dossiê do Igor (Tenant 4) atualizado com profundidade anti-superficial.")
    db.close()

if __name__ == "__main__":
    patch_dossier()
