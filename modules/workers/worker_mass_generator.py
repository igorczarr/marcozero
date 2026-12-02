# modules/workers/worker_mass_generator.py
import os
import time
from dotenv import load_dotenv

from database.connection import SessionLocal, init_db
from database.models import Tenant, CopyGenerationLog
from modules.generation.copy_chief.chief_orchestrator import CopyChiefOrchestrator

class MassCopyGeneratorWorker:
    """
    Motor de Disparo Massivo (The Arsenal).
    Itera sobre o funil estratégico e aciona O Diretor de Copy (CopyChiefOrchestrator)
    para produzir TODAS as peças de copywriting em série, guardando-as no banco.
    """
    def __init__(self, openai_api_key: str = None):
        self.db = SessionLocal()
        self.chief = CopyChiefOrchestrator(db_session=self.db)
        if openai_api_key:
            os.environ["OPENAI_API_KEY"] = openai_api_key

    def fire_all_cannons(self, tenant_id: int, product_brief: str):
        """
        Dispara todos os 16 geradores usando o briefing do produto informado.
        """
        print(f"\n🚀 ========================================================")
        print(f"🚀 INICIANDO COPY CHIEF MASS GENERATOR (Tenant {tenant_id})")
        print(f"🚀 Disparando o arsenal bélico para o briefing: '{product_brief[:50]}...'")
        print(f"🚀 ========================================================\n")
        
        # O arsenal completo do ChiefOrchestrator
        target_generators = list(self.chief.generators.keys())
        
        success_count = 0
        failure_count = 0
        
        for generator_key in target_generators:
            print(f"\n========================================================")
            print(f"📡 Acionando Especialista: [{generator_key.upper()}]")
            try:
                # O Orchestrator já faz o logging no banco internamente em caso de sucesso.
                result = self.chief.execute_request(
                    tenant_id=tenant_id,
                    request_type=generator_key,
                    brief=product_brief
                )
                
                if result.get("status") == "success":
                    success_count += 1
                else:
                    failure_count += 1
                    
            except Exception as e:
                print(f"❌ Falha massiva no gerador {generator_key}: {e}")
                failure_count += 1
                
            # Rate limiting soft para não estourar os limites da API muito rápido (TPM)
            time.sleep(1.5)
            
        print(f"\n✅ ========================================================")
        print(f"✅ MASS GENERATOR CONCLUÍDO (Tenant {tenant_id})")
        print(f"✅ Sucessos: {success_count} | Falhas: {failure_count}")
        print(f"✅ ========================================================\n")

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
        worker = MassCopyGeneratorWorker(OPENAI_API_KEY)
        tenants = worker.db.query(Tenant).all()
        for t in tenants:
            # O Briefing aqui define se a máquina vai cuspir copy de Serviços, Produtos Físicos ou Infoprodutos
            product_brief = "LinkPages Premium. Serviço de desenvolvimento técnico (Done-For-You) de páginas de link de biografia feitas em código puro. Custo único de R$ 50,00."
            worker.fire_all_cannons(t.id, product_brief=product_brief)
