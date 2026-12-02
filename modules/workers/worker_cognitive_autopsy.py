import sys
import os
import json
import time
from dotenv import load_dotenv

if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

from sqlalchemy.orm import Session

from database.connection import SessionLocal, init_db
from database.models import SwipeAsset, CognitiveAutopsy
from modules.analytics.ai_engine import AIEngine

class CognitiveAutopsyWorker:
    """
    O MOTOR DE ENGENHARIA REVERSA.
    Rastreia a tabela SwipeAsset em busca de novos conteúdos virais brutos.
    Envia a transcrição/copia para o AIEngine e salva o Debriefing Matemático na tabela CognitiveAutopsy.
    """
    def __init__(self, openai_api_key: str = None):
        self.db = SessionLocal()
        self.ai = AIEngine()
        
        if openai_api_key:
            os.environ["OPENAI_API_KEY"] = openai_api_key

    def process_pending_assets(self, limit: int = 10):
        """Busca os assets sem autópsia e executa a engenharia reversa."""
        print(f"\n[AUTOPSY] ========================================================")
        print(f"[AUTOPSY] INICIANDO ENGENHARIA REVERSA DE CONTEÚDO (Lote de {limit})")
        print(f"[AUTOPSY] ========================================================\n")
        
        # Busca SwipeAssets que não possuem um CognitiveAutopsy correspondente
        pending_assets = self.db.query(SwipeAsset).outerjoin(
            CognitiveAutopsy, SwipeAsset.id == CognitiveAutopsy.asset_id
        ).filter(CognitiveAutopsy.id == None).limit(limit).all()
        
        if not pending_assets:
            print("    ✅ Nenhum conteúdo novo para debriefing. O laboratório está vazio.")
            return

        print(f"    🔬 Encontrados {len(pending_assets)} conteúdos para dissecação.")
        
        sucessos = 0
        for asset in pending_assets:
            print(f"\n      ➡️ Dissecando Asset #{asset.id}: {asset.title_or_hook[:50]}...")
            
            try:
                # O conteúdo bruto para dissecar
                autopsy_json = self.ai.run_cognitive_autopsy(
                    content_title=asset.title_or_hook,
                    content_text=asset.clean_content
                )
                
                if autopsy_json:
                    new_autopsy = CognitiveAutopsy(
                        asset_id=asset.id,
                        awareness_level=autopsy_json.get("awareness_level", "Unknown"),
                        core_emotion=autopsy_json.get("core_emotion", "Unknown"),
                        big_idea=autopsy_json.get("big_idea", "Unknown"),
                        structural_framework=autopsy_json.get("structural_framework", "Unknown"),
                        psychological_triggers=autopsy_json.get("psychological_triggers", [])
                    )
                    
                    self.db.add(new_autopsy)
                    self.db.commit()
                    sucessos += 1
                    print(f"      ✅ Autópsia concluída: [{new_autopsy.structural_framework}] - {new_autopsy.core_emotion}")
                else:
                    print(f"      ⚠️ Falha ao obter JSON de autópsia do Asset #{asset.id}")
            except Exception as e:
                print(f"      ❌ Erro ao dissecar Asset #{asset.id}: {e}")
                self.db.rollback()
                
            time.sleep(1.5) # Pausa entre chamadas da API
            
        print(f"\n[AUTOPSY] ========================================================")
        print(f"[AUTOPSY] LABORATÓRIO ENCERRADO. {sucessos} fórmulas extraídas com sucesso.")
        print(f"[AUTOPSY] ========================================================\n")
        
    def fechar_conexao(self):
        self.db.close()

if __name__ == "__main__":
    load_dotenv()
    try:
        init_db()
    except Exception as e:
        pass
    
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    worker = CognitiveAutopsyWorker(OPENAI_API_KEY)
    worker.process_pending_assets(limit=5)
    worker.fechar_conexao()
