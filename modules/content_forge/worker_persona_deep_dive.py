import sys
import os
import json
import time
from datetime import datetime, timezone
from dotenv import load_dotenv

if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

from sqlalchemy.orm import Session
from database.connection import SessionLocal, init_db
from database.models import BrandDossier, PersonaDossier, SocialInsight, AudienceIntel
from modules.analytics.ai_engine import AIEngine

class PersonaDeepDiveWorker:
    """
    O Antropólogo Cultural (Fase 2)
    Mergulha na persona e extrai crenças, medos, sonhos, fontes de admiração e desprezo,
    alimentando a tabela AudienceIntel.
    """
    def __init__(self, openai_api_key: str = None):
        self.db = SessionLocal()
        self.ai = AIEngine(openai_api_key)

    def deep_dive(self, tenant_id: int) -> bool:
        """Executa a imersão profunda na persona e salva os insights."""
        print(f"\n[DEEP DIVE] ========================================================")
        print(f"[DEEP DIVE] INICIANDO ANTROPÓLOGO CULTURAL - Tenant {tenant_id}")
        print(f"[DEEP DIVE] ========================================================\n")
        
        brand_dossier = self.db.query(BrandDossier).filter(BrandDossier.tenant_id == tenant_id).first()
        persona_dossiers = self.db.query(PersonaDossier).filter(PersonaDossier.tenant_id == tenant_id).all()
        social_insights = self.db.query(SocialInsight).filter(SocialInsight.tenant_id == tenant_id).order_by(SocialInsight.created_at.desc()).limit(50).all()
        
        if not brand_dossier:
            print("    ❌ BrandDossier não encontrado para este Tenant. Execute o mapeamento de marca primeiro.")
            return False
            
        persona_data = brand_dossier.persona_profile
        cult_data = brand_dossier.cult_branding
        
        dossiers_data = []
        for d in persona_dossiers:
            dossiers_data.append({
                "macro_sentiment": d.macro_sentiment,
                "core_desire": d.core_desire,
                "hidden_objection": d.hidden_objection,
                "golden_quotes": d.golden_quotes
            })
            
        insights_data = [{"quote": s.quote, "category": s.category, "intensity": s.intensity} for s in social_insights]
        
        sys_prompt = """Você é um Antropólogo Cultural e Psicanalista de Massas operando em um ecossistema de conteúdo viral.
        Sua missão é ler toda a documentação da marca e da persona, e dissecar a mente da audiência em blocos atômicos de inteligência.
        Esses blocos serão usados para criar roteiros extremamente persuasivos (hooks, VSLs, Carrosséis).
        
        Não forneça análises genéricas. Seja visceral. Encontre os 'pesadelos das 3h da manhã' e os 'sonhos inconfessáveis'.
        """
        
        user_prompt = f"""
        PERFIL DA MARCA/PERSONA:
        {json.dumps(persona_data, ensure_ascii=False)}
        
        CULT BRANDING:
        {json.dumps(cult_data, ensure_ascii=False)}
        
        DOSSIÊS COMPORTAMENTAIS:
        {json.dumps(dossiers_data, ensure_ascii=False)}
        
        SOCIAL INSIGHTS (Ouvidoria Bruta):
        {json.dumps(insights_data, ensure_ascii=False)}
        
        Analise esses dados e extraia inteligência atômica.
        RETORNE ESTE SCHEMA JSON EXATO:
        {{
            "intel": [
                {{
                    "intel_type": "belief", // ou 'fear', 'dream', 'despise', 'admire', 'cultural_ref'
                    "topic": "Tópico central curto (Ex: O medo de falir, Admiração por Elon Musk, Crença de que o mercado está saturado)",
                    "description": "Descrição profunda do porquê eles sentem isso e como a marca pode explorar isso na copy.",
                    "relevance_score": 95 // De 0 a 100
                }}
            ]
        }}
        
        Certifique-se de extrair pelo menos 2 exemplos para cada tipo: belief (crença forte), fear (medo), dream (sonho/desejo), despise (o que eles odeiam/desprezam), admire (quem ou o que admiram), cultural_ref (séries, filmes, arquétipos que eles consomem).
        """
        
        print("    🧠 A IA está dissecando a psique da persona...")
        try:
            result = self.ai._call_json_agent(user_prompt, sys_prompt, role="anthropologist", temperature=0.7)
        except Exception as e:
            print(f"    ❌ Erro ao extrair inteligência via IA: {e}")
            return False
            
        if not result or "intel" not in result:
            print("    ⚠️ Falha ao obter JSON estruturado da IA.")
            return False
            
        print(f"    ✅ Obtidos {len(result['intel'])} insights. Salvando no AudienceIntel...")
        
        # Limpar inteligência antiga gerada via persona_study para não duplicar, ou apenas adicionar?
        # É melhor adicionar ou substituir as antigas do mesmo source. Vamos remover as antigas do tipo 'persona_study'
        self.db.query(AudienceIntel).filter(AudienceIntel.tenant_id == tenant_id, AudienceIntel.source == 'persona_study').delete()
        
        sucessos = 0
        for item in result["intel"]:
            try:
                new_intel = AudienceIntel(
                    tenant_id=tenant_id,
                    intel_type=item.get("intel_type", "unknown"),
                    topic=item.get("topic", "Sem tópico"),
                    description=item.get("description", ""),
                    source="persona_study",
                    relevance_score=item.get("relevance_score", 50)
                )
                self.db.add(new_intel)
                sucessos += 1
            except Exception as e:
                print(f"    ❌ Erro ao preparar insight: {e}")
                
        self.db.commit()
        print(f"    ✅ {sucessos} insights atômicos persistidos com sucesso.")
        print(f"\n[DEEP DIVE] ========================================================")
        print(f"[DEEP DIVE] ANTROPOLOGIA CONCLUÍDA")
        print(f"[DEEP DIVE] ========================================================\n")
        return True

    def fechar_conexao(self):
        self.db.close()

if __name__ == "__main__":
    load_dotenv()
    try:
        init_db()
    except Exception as e:
        pass
    
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    worker = PersonaDeepDiveWorker(OPENAI_API_KEY)
    worker.deep_dive(tenant_id=1)
    worker.fechar_conexao()
