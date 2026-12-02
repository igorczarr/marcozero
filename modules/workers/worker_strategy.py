# modules/workers/worker_strategy.py
import sys
import os
import time
from datetime import datetime, timezone
from dotenv import load_dotenv

# Ajuste de PATH
from database.connection import SessionLocal, init_db
from database.models import Tenant, BrandDossier, CompetitorWarRoom, TrackedProfile
from modules.analytics.ai_engine import AIEngine
import json

class StrategyWorker:
    def __init__(self, openai_api_key: str = None):
        self.db = SessionLocal()
        self.ai = AIEngine()
        # Ensure OpenAI key is set if not passed
        if openai_api_key:
            os.environ["OPENAI_API_KEY"] = openai_api_key

    def define_acquisition_strategy(self, tenant_id: int, product_brief: str = ""):
        print(f"\n🧠 ========================================================")
        print(f"🧠 INICIANDO WORKER DE ESTRATÉGIA (Tenant {tenant_id})")
        print(f"🧠 ========================================================\n")

        # 1. Carrega o Dossiê de Marca (Persona, Culto e Oceano Azul)
        dossier = self.db.query(BrandDossier).filter(BrandDossier.tenant_id == tenant_id).first()
        if not dossier:
            print("❌ Dossiê de Marca não encontrado. Execute a Fase 3 primeiro.")
            return

        # 2. Carrega a Inteligência Competitiva (War Room)
        tracked_profiles = self.db.query(TrackedProfile).filter(TrackedProfile.tenant_id == tenant_id, TrackedProfile.is_client_account == False).all()
        tracked_ids = [p.id for p in tracked_profiles]
        
        competitors = []
        if tracked_ids:
            war_rooms = self.db.query(CompetitorWarRoom).filter(CompetitorWarRoom.tracked_profile_id.in_(tracked_ids)).all()
            for wr in war_rooms:
                competitors.append({
                    "hook": wr.detected_hook,
                    "offer_stack": wr.offer_stack,
                    "market_sophistication": wr.market_sophistication,
                    "gap": wr.market_gap
                })

        # 3. Monta o Prompt para o Cérebro da OpenAI
        sys_prompt = """Você é um Estrategista Chefe (CMO) especializado em Funis de Vendas de Alta Conversão.
Seu objetivo é definir o modelo de aquisição mais lucrativo para este cliente, escolhendo entre Tripwire, Webinar, VSL, High-Ticket, Lançamento Semente ou Funil de Agendamento.
REGRA DE OURO: Analise com precisão a natureza do produto (Se é Serviço "Done-For-You", Produto Físico ou Info-produto). 
REGRA CRÍTICA ANTI-ALUCINAÇÃO: Respeite ESTRITAMENTE o produto descrito no Briefing. Se for um serviço, não ofereça cursos ou vice-versa. Não invente ofertas, entregáveis, bônus gratuitos (mentorias, e-books, consultorias) ou preços que não constem na estrutura do produto atual. Aja estritamente de acordo com o modelo de negócios do produto real.
Sua decisão é a lei militar da campanha."""

        user_prompt = f"""
Análise Estratégica do Cliente:

PRODUTO/SERVIÇO A SER VENDIDO: {product_brief}

1. Dossiê da Persona:
{json.dumps(dossier.persona_profile, ensure_ascii=False)}

2. Branding e Oceano Azul:
{json.dumps(dossier.cult_branding, ensure_ascii=False)}
{json.dumps(dossier.errc_matrix, ensure_ascii=False)}

3. Falhas da Concorrência Encontradas:
{json.dumps(competitors, ensure_ascii=False)}

Com base em tudo isso, RETORNE O JSON EXATO ABAIXO para guiar os copywriters:
{{
    "strategic_reasoning": "Explique passo a passo o MOTIVO estratégico de ter escolhido este funil para ESTE PRODUTO exato (Se for um serviço, explique por que o funil converte serviços).",
    "funnel_type": "Ex: Tripwire, VSL, Webinar, High-Ticket (Agendamento)",
    "main_acquisition_angle": "O ângulo da campanha (ex: 'O fim das páginas lentas', 'Profissionalismo imediato')",
    "traffic_source_focus": "Onde focar o orçamento? Meta Ads, Google Intent, etc",
    "traffic_temperature": "Frio, Morno ou Quente? Qual a temperatura ideal do tráfego de entrada?",
    "front_end_offer": "Qual será a oferta de entrada (Front-End) para este funil?",
    "upsell_strategy": "Qual será a oferta de Upsell/Maximizador de Lucro?",
    "offer_structure": "Como empacotar a oferta (Ancoragem de Preço, Bônus, Garantia)"
}}
"""
        
        print("    ⏳ Estrategista analisando os dados... (Isso pode levar alguns segundos)")
        
        try:
            # Chama o motor da OpenAI garantindo JSON
            strategy_json = self.ai._call_json_agent(user_prompt, sys_prompt, role="cmo", temperature=0.2)
            
            if strategy_json:
                print("    ✅ Estratégia definida com sucesso!")
                print(f"    🎯 Funil Recomendado: {strategy_json.get('funnel_type')}")
                
                # Atualiza o banco
                dossier.funnel_strategy = strategy_json
                self.db.commit()
                print("    💾 Estratégia arquivada no Dossiê da Marca (BrandDossier).")
            else:
                print("    ⚠️ IA não conseguiu gerar a estratégia no formato correto.")
                
        except Exception as e:
            print(f"    ❌ Falha na geração da estratégia: {e}")
        finally:
            self.db.close()

if __name__ == "__main__":
    load_dotenv()
    
    try:
        init_db()
    except Exception as e:
        pass
    
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    if not OPENAI_API_KEY:
        print("❌ Erro: OPENAI_API_KEY não configurada no .env")
    else:
        worker = StrategyWorker(OPENAI_API_KEY)
        # Teste local para o Tenant 1 (ou todos se quiser iterar)
        tenants = worker.db.query(Tenant).all()
        for t in tenants:
            worker.define_acquisition_strategy(t.id)
