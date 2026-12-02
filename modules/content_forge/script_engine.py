import sys
import os
import json
import time
from dotenv import load_dotenv

if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

from sqlalchemy.orm import Session
from database.connection import SessionLocal, init_db
from database.models import SwipeAsset, CognitiveAutopsy, BrandDossier, ContentScript
from modules.analytics.ai_engine import AIEngine

class ScriptForgeEngine:
    """
    O Motor de Scripts (Fase 1)
    Worker de IA que consome CognitiveAutopsy (debriefing existente) e 
    transforma cada carta/copy dissecada em scripts prontos para conteúdo social.
    """
    def __init__(self, openai_api_key: str = None):
        self.db = SessionLocal()
        self.ai = AIEngine(openai_api_key)

    def forge_scripts_from_autopsy(self, autopsy_id: int, tenant_id: int) -> dict:
        """Gera os scripts para um autopsy específico."""
        
        autopsy = self.db.query(CognitiveAutopsy).filter(CognitiveAutopsy.id == autopsy_id).first()
        if not autopsy:
            print(f"    ❌ Autópsia #{autopsy_id} não encontrada.")
            return None
            
        asset = self.db.query(SwipeAsset).filter(SwipeAsset.id == autopsy.asset_id).first()
        dossier = self.db.query(BrandDossier).filter(BrandDossier.tenant_id == tenant_id).first()
        
        if not asset:
            print(f"    ❌ Asset original não encontrado para autópsia #{autopsy_id}.")
            return None

        # Preparar dados para o prompt
        dossier_data = dossier.persona_profile if dossier else "Sem perfil de persona definido."
        cult_branding = dossier.cult_branding if dossier else "Sem cult branding definido."
        
        sys_prompt = f"""Você é o Copy Chief e Roteirista de Elite do Content Forge.
        Sua ciência: Copywriting de Resposta Direta focado puramente na palavra.
        Seu objetivo: Transformar a engenharia de retenção deduzida de uma Carta Original em scripts focados na audiência e branding.
        Sua audiência e marca: {json.dumps(dossier_data, ensure_ascii=False)}
        Cult Branding e Tom de Voz: {json.dumps(cult_branding, ensure_ascii=False)}
        
        REGRA DE OURO: Forme os scripts seguindo ESTRITAMENTE a mesma ENGENHARIA DE RETENÇÃO descoberta na carta original (ver campo psychological_triggers).
        REGRA 2: Não use comandos de 'câmera', 'visual hook' ou 'b-roll'. Nós estamos focados apenas na estrutura do TEXTO (copy escrita ou falada).
        REGRA 3: Priorize as métricas de engajamento nesta ordem: Retenção > Salvamento > Comentário > Envio > Curtida.
        """
        
        user_prompt = f"""
        BIG IDEA ORIGINAL: {autopsy.big_idea}
        EMOÇÃO PRIMÁRIA: {autopsy.core_emotion}
        ENGENHARIA DEDUZIDA (NOME): {autopsy.structural_framework}
        A ENGENHARIA ESTRUTURAL E DE RETENÇÃO EXATA DA CARTA (OS BLOCOS QUE VOCÊ DEVE SEGUIR): 
        {json.dumps(autopsy.psychological_triggers, ensure_ascii=False)}
        TÍTULO/GANCHO ORIGINAL: {asset.title_or_hook}
        
        Gere os 3 scripts de conteúdo (Reel falado, Carrossel texto, Estático texto) baseados EXCLUSIVAMENTE nessa engenharia deduzida, mas aplicados à nossa persona.
        RETORNE ESTE SCHEMA JSON EXATO:
        {{
            "scripts": [
                {{
                    "format_type": "reel",
                    "hook": "A primeira frase exata do texto (gancho), seguindo o Bloco 1 da engenharia",
                    "script_body": "O roteiro do texto (copy), seguindo todos os blocos subsequentes de retenção mapeados",
                    "cta": "O call to action exato no final do texto",
                    "argumentative_line": "O raciocínio lógico que sustenta este script",
                    "retention_framework": "A engenharia exata que foi aplicada neste script",
                    "estimated_duration": 45,
                    "engagement_priority": {{"retention": 1, "save": 2, "comment": 3, "share": 4, "like": 5}}
                }},
                {{
                    "format_type": "carousel",
                    "slide_count": 7,
                    "hook": "A manchete da capa",
                    "script_body": "O conteúdo texto distribuído pelos slides, seguindo a mesma engenharia de retenção",
                    "cta": "O call to action do último slide",
                    "argumentative_line": "O raciocínio lógico",
                    "retention_framework": "A engenharia aplicada",
                    "estimated_duration": null,
                    "engagement_priority": {{"save": 1, "share": 2, "comment": 3, "retention": 4, "like": 5}}
                }},
                {{
                    "format_type": "static",
                    "hook": "A manchete do post estático",
                    "script_body": "O texto da legenda, respeitando a escalada de tensão da engenharia",
                    "cta": "O call to action curto",
                    "argumentative_line": "A tese defendida",
                    "retention_framework": "A engenharia aplicada",
                    "estimated_duration": null,
                    "engagement_priority": {{"comment": 1, "like": 2, "share": 3, "save": 4, "retention": 5}}
                }}
            ]
        }}
        """
        print(f"🧠 [Script Forge] Gerando scripts para a autópsia #{autopsy_id}...")
        try:
            return self.ai._call_json_agent(user_prompt, sys_prompt, role="script_forge_writer", temperature=0.6)
        except Exception as e:
            print(f"❌ Erro ao gerar scripts: {e}")
            return None

    def process_all_pending(self, tenant_id: int, limit: int = 20):
        """Processa autópsias que ainda não têm scripts derivados para um tenant."""
        print(f"\n[FORGE] ========================================================")
        print(f"[FORGE] INICIANDO SCRIPT ENGINE (Lote de {limit}) - Tenant {tenant_id}")
        print(f"[FORGE] ========================================================\n")
        
        # Buscar autópsias que não estão referenciadas em ContentScript
        pending_autopsies = self.db.query(CognitiveAutopsy).outerjoin(
            ContentScript, CognitiveAutopsy.id == ContentScript.autopsy_id
        ).filter(ContentScript.id == None).limit(limit).all()
        
        if not pending_autopsies:
            print("    ✅ Nenhuma nova autópsia pendente para forjar scripts.")
            return

        print(f"    🔥 Encontradas {len(pending_autopsies)} autópsias para forjar.")
        
        sucessos = 0
        for autopsy in pending_autopsies:
            print(f"\n      ➡️ Forjando scripts para Autópsia #{autopsy.id}: {autopsy.big_idea[:50]}...")
            
            result = self.forge_scripts_from_autopsy(autopsy.id, tenant_id)
            if result and "scripts" in result:
                try:
                    for script_data in result["scripts"]:
                        new_script = ContentScript(
                            tenant_id=tenant_id,
                            autopsy_id=autopsy.id,
                            format_type=script_data.get("format_type", "unknown"),
                            hook=script_data.get("hook", ""),
                            script_body=script_data.get("script_body", ""),
                            cta=script_data.get("cta", ""),
                            argumentative_line=script_data.get("argumentative_line", ""),
                            retention_framework=script_data.get("retention_framework", ""),
                            engagement_priority=script_data.get("engagement_priority", {}),
                            estimated_duration=script_data.get("estimated_duration"),
                            slide_count=script_data.get("slide_count"),
                            status="vault"
                        )
                        self.db.add(new_script)
                    self.db.commit()
                    sucessos += 1
                    print(f"      ✅ Scripts guardados no Vault (Reel, Carousel, Static).")
                except Exception as e:
                    print(f"      ❌ Erro ao persistir scripts: {e}")
                    self.db.rollback()
            else:
                print(f"      ⚠️ Falha ao extrair JSON dos scripts para Autópsia #{autopsy.id}.")
                
            time.sleep(1.5) # Rate limit
            
        print(f"\n[FORGE] ========================================================")
        print(f"[FORGE] FORJA ENCERRADA. {sucessos} cartas processadas com sucesso.")
        print(f"[FORGE] ========================================================\n")
        
    def fechar_conexao(self):
        self.db.close()

if __name__ == "__main__":
    load_dotenv()
    try:
        init_db()
    except Exception as e:
        pass
    
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    worker = ScriptForgeEngine(OPENAI_API_KEY)
    # Exemplo: Rodar para o tenant_id = 1
    worker.process_all_pending(tenant_id=1, limit=5)
    worker.fechar_conexao()
