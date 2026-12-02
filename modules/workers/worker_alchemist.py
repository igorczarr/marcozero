# modules/workers/worker_alchemist.py
import os
import json
from dotenv import load_dotenv

from database.connection import SessionLocal, init_db
from database.models import Tenant, BrandDossier, CopyGenerationLog
from modules.analytics.ai_engine import AIEngine
from modules.generation.copy_chief.memory_cortex import MemoryCortex

class AlchemistWorker:
    def __init__(self, openai_api_key: str = None):
        self.db = SessionLocal()
        self.ai = AIEngine()
        self.memory = MemoryCortex(self.db)
        if openai_api_key:
            os.environ["OPENAI_API_KEY"] = openai_api_key

    def build_funnel_blueprint(self, tenant_id: int, product_brief: str = ""):
        print(f"\n🧪 ========================================================")
        print(f"🧪 INICIANDO THE ALCHEMIST CLOSER (Pilar 6 - Tenant {tenant_id})")
        print(f"🧪 Forjando o Funnel Blueprint Final...")
        print(f"🧪 ========================================================\n")

        # 1. Carregar Dados de Contexto
        dossier = self.db.query(BrandDossier).filter(BrandDossier.tenant_id == tenant_id).first()
        if not dossier:
            print("❌ Dossiê de Marca não encontrado.")
            return

        # Recupera informações fundamentais
        persona = dossier.persona_profile or {}
        cult = dossier.cult_branding or {}
        ocean = dossier.errc_matrix or {}
        
        # Junta Cult e Ocean como Brand Book
        brand_book = {
            "cult_branding": cult,
            "blue_ocean_strategy": ocean
        }
        
        target_product = {
            "description": product_brief,
            "price": "Consulte o briefing para valores precisos"
        }

        # 2. Chama a Inteligência (Pilar 6)
        print("    ⏳ The Alchemist está criando a Arquitetura de Conversão (via OpenAI)...")
        try:
            funnel_json = self.ai.run_pillar6_alchemist_closer(
                target_product=target_product,
                anthropologist_json=persona,
                brand_book_json=brand_book
            )

            if funnel_json:
                print("    ✅ Funnel Blueprint forjado com sucesso!")
                
                # 3. Salvar no CopyGenerationLog
                log = CopyGenerationLog(
                    tenant_id=tenant_id,
                    asset_type="funnel_blueprint",
                    briefing="Fase 7: O Alquimista - Consolidação do Blueprint de Vendas e Ads",
                    generated_copy=json.dumps(funnel_json, ensure_ascii=False, indent=2),
                    ai_reasoning="Construído com base na Prospect Theory e Cialdini sem inventar ofertas falsas."
                )
                self.db.add(log)
                self.db.commit()
                print("    💾 Funnel Blueprint arquivado no CopyGenerationLog.")
                return funnel_json
            else:
                print("    ⚠️ IA não conseguiu gerar a arquitetura de conversão no formato JSON.")
                
        except Exception as e:
            print(f"    ❌ Falha na geração do blueprint: {e}")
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
        worker = AlchemistWorker(OPENAI_API_KEY)
        tenants = worker.db.query(Tenant).all()
        for t in tenants:
            product_brief = "LinkPages Premium. Serviço de desenvolvimento técnico (Done-For-You) de páginas de link de biografia feitas em código puro. Custo único de R$ 50,00."
            worker.build_funnel_blueprint(t.id, product_brief=product_brief)
