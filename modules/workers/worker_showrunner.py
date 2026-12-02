# modules/workers/worker_showrunner.py
import sys
import os
import json
from datetime import datetime, timezone
from dotenv import load_dotenv

# Ajuste de PATH
from database.connection import SessionLocal, init_db
from database.models import Tenant, BrandDossier, CopyGenerationLog
from modules.analytics.ai_engine import AIEngine
from modules.generation.copy_chief.memory_cortex import MemoryCortex

class ShowrunnerWorker:
    def __init__(self, openai_api_key: str = None):
        self.db = SessionLocal()
        self.ai = AIEngine()
        self.memory = MemoryCortex(self.db)
        if openai_api_key:
            os.environ["OPENAI_API_KEY"] = openai_api_key

    def generate_master_narrative(self, tenant_id: int, product_brief: str = ""):
        print(f"\n🎬 ========================================================")
        print(f"🎬 INICIANDO THE SHOWRUNNER (Tenant {tenant_id})")
        print(f"🎬 Orquestrando a Narrativa Final de Vendas...")
        print(f"🎬 ========================================================\n")

        # 1. Carregar a Base de Inteligência
        dossier = self.db.query(BrandDossier).filter(BrandDossier.tenant_id == tenant_id).first()
        if not dossier:
            print("❌ Dossiê de Marca não encontrado. Execute a Fase 5 primeiro.")
            return

        strategy = dossier.funnel_strategy
        if not strategy:
            print("❌ Estratégia de Funil não definida. Execute a Fase 5 primeiro.")
            return

        # 2. Resgatar as referências vencedoras do Swipe File via RAG (Memória)
        print("    🧠 Acessando o Cortex de Memória e Swipe File...")
        # Usa o ângulo principal da estratégia para buscar copies vencedoras
        search_query = strategy.get("main_acquisition_angle", "Estratégias de vendas de alta conversão")
        swipefile_context = self.memory.get_swipefile_references(query=search_query, limit=3)

        # 3. Construir o Prompt Definitivo para o Motor (OpenAI GPT-4o)
        sys_prompt = """Você é um Copy Chief de Elite, focado em conversão brutal e Direta.
Seu objetivo é roteirizar a Narrativa Master de Vendas de um cliente.
REGRA DE OURO: Analise profundamente a estrutura e o tom de voz do Swipe File (Referências Vencedoras) anexado. 
Você DEVE utilizar a cadência, a agressividade e o modelo de VSL/Carta de Vendas longa das referências. Não seja "criativo" inventando padrões novos, COPIE A ESTRUTURA VENCEDORA.
Adapte-a à estratégia (Serviço vs Produto), ao Oceano Azul e à Persona.
Mantenha o tom de voz profissional e cirúrgico, sem parecer um "guru de marketing amador".
REGRA CRÍTICA ANTI-ALUCINAÇÃO: Respeite ESTRITAMENTE o produto descrito no Briefing e na Estratégia. Não invente ofertas, bônus gratuitos (mentorias, e-books, consultorias, aulas extras) ou preços falsos que não constem na estrutura original do produto. Seu texto deve vender exatamente o que foi repassado."""

        user_prompt = f"""
== DOSSIÊ DO CLIENTE ==
PRODUTO/SERVIÇO A SER VENDIDO: {product_brief}

1. Persona:
{json.dumps(dossier.persona_profile, ensure_ascii=False)}

2. Culto e Oceano Azul:
{json.dumps(dossier.cult_branding, ensure_ascii=False)}
{json.dumps(dossier.errc_matrix, ensure_ascii=False)}

3. Estratégia do Funil Definida (Fase 5):
{json.dumps(strategy, ensure_ascii=False)}

4. SWIPE FILE APLICÁVEL (Use esta ESTRUTURA DE COPYRIGTHG):
{swipefile_context}

Com base em tudo isso, RETORNE ESTE SCHEMA JSON EXATO:
{{
    "swipe_file_analysis": "Explique o porquê escolheu esse ângulo do Swipe File e como a estrutura dele foi mapeada para o Serviço do cliente.",
    "master_big_idea": "A premissa irresistível formatada para um Serviço.",
    "status_quo_break": "Como quebrar a crença do mercado nos primeiros 10 segundos da copy",
    "vsl_lead_script": "Escreva o LEAD COMPLETO (Primeiros 2 minutos da VSL) usando a estrutura do Swipe File",
    "argumentative_lines": [
        "Ataque Lógico (Serviço VS Dor)",
        "Ataque Emocional (O Pesadelo das 3 da Manhã)",
        "Diferencial Tecnológico do Serviço"
    ],
    "the_godfather_offer": "A oferta empacotada de forma irrecusável",
    "ads_blueprint": [
        {{
            "ad_name": "Nome do Anúncio",
            "hook": "Gancho agressivo baseado no Swipe File",
            "body_copy": "Corpo longo contando história ou batendo na dor",
            "cta": "Chamada para a Ação clara"
        }}
    ]
}}
"""
        print("    ⏳ The Showrunner está escrevendo o Roteiro Final (via OpenAI)...")
        
        try:
            narrative_json = self.ai._call_json_agent(user_prompt, sys_prompt, role="cmo", temperature=0.4)
            
            if narrative_json:
                print("    ✅ Plano Narrativo forjado com sucesso!")
                print(f"    🎯 Big Idea: {narrative_json.get('master_big_idea')}")
                
                # 4. Salvar no CopyGenerationLog (O Diário de Bordo do Copy Chief)
                log = CopyGenerationLog(
                    tenant_id=tenant_id,
                    asset_type="master_narrative",
                    briefing="Fase 6: Geração Autônoma pelo Worker The Showrunner baseado na Fase 5",
                    generated_copy=json.dumps(narrative_json, ensure_ascii=False, indent=2),
                    ai_reasoning="Construído sintetizando Persona, Oceano Azul, Estratégia de Funil e Swipe File."
                )
                self.db.add(log)
                self.db.commit()
                print("    💾 Master Narrative arquivada no CopyGenerationLog.")
            else:
                print("    ⚠️ IA não conseguiu gerar a narrativa no formato JSON.")
                
        except Exception as e:
            print(f"    ❌ Falha na geração da narrativa: {e}")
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
        worker = ShowrunnerWorker(OPENAI_API_KEY)
        # Teste local para o Tenant 1 (ou todos se quiser iterar)
        tenants = worker.db.query(Tenant).all()
        for t in tenants:
            worker.generate_master_narrative(t.id)
