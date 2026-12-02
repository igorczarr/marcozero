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
from database.models import BrandDossier, BrandIdentity, AudienceIntel, ContentScript, ContentPlan, ContentPiece
from modules.analytics.ai_engine import AIEngine
from modules.content_forge.script_engine import ScriptForgeEngine

class ContentPieceCraftsman:
    """
    O Artesão de Conteúdo (Fase 4)
    Consome o calendário editorial do plano e gera a peça final para publicação, 
    criando as legendas, CTAs e a linha de tracking.
    """
    def __init__(self, openai_api_key: str = None):
        self.db = SessionLocal()
        self.ai = AIEngine(openai_api_key)
        self.script_engine = ScriptForgeEngine(openai_api_key)

    def craft_piece(self, tenant_id: int, plan_id: int, slot: dict) -> ContentPiece:
        """Gera uma peça individual baseada no slot do calendário editorial."""
        
        dossier = self.db.query(BrandDossier).filter(BrandDossier.tenant_id == tenant_id).first()
        identity = self.db.query(BrandIdentity).filter(BrandIdentity.tenant_id == tenant_id).first()
        
        # Inteligência Fresca (Trending/Cultura)
        trends = self.db.query(AudienceIntel).filter(AudienceIntel.tenant_id == tenant_id, AudienceIntel.intel_type == 'trending').all()
        trends_context = [t.topic for t in trends] if trends else "Sem trending momentâneo."
        
        # O script base
        script_id = slot.get("script_id")
        base_script = None
        if script_id:
            base_script = self.db.query(ContentScript).filter(ContentScript.id == script_id).first()
            
        sys_prompt = """Você é o Copywriter Sênior e Produtor de Redes Sociais.
        Sua missão é pegar o Esqueleto Estratégico (ou o Pilar do Conteúdo) e transformá-lo na PEÇA FINAL PRONTA PARA PUBLICAR.
        
        REGRAS DE OURO:
        - A primeira linha da Legenda (Caption) DEVE SER EXTREMAMENTE ÚNICA e impactante. Ela será usada como um 'código de rastreio' pelo nosso robô de scraping para encontrar o post publicado.
        - Não use emojis na primeira linha da legenda. A primeira linha deve terminar com ponto final.
        - Use o tom de voz da marca com precisão cirúrgica.
        """
        
        # Se temos o script do Vault, apenas refinamos e criamos a legenda
        if base_script:
            user_prompt = f"""
            Temos um Script de Ouro validado pelo Vault:
            Formato: {base_script.format_type}
            Gancho: {base_script.hook}
            Corpo do Script: {base_script.script_body}
            Argumento: {base_script.argumentative_line}
            
            Tom de voz e Restrições:
            {json.dumps(identity.dna_payload if identity else {}, ensure_ascii=False)}
            
            Com base nesse script validado, gere a embalagem final (Legenda, Título interno e Hashtags).
            RETORNE ESTE SCHEMA JSON EXATO:
            {{
                "title": "Um título interno para controle no sistema (Ex: Reel - A mentira do CAC)",
                "caption": "A legenda completa e formatada. A PRIMEIRA LINHA deve ser limpa de emojis e muito marcante.",
                "tracking_first_line": "A PRIMEIRA LINHA EXATA da legenda gerada acima, idêntica.",
                "hashtags": ["#tag1", "#tag2", "#tag3"],
                "cta": "{base_script.cta}",
                "full_script": "Cópia exata do corpo do script, pronta para o cliente gravar ou desenhar."
            }}
            """
        else:
            # Não temos script no vault, precisa forjar do zero usando o pilar temático
            user_prompt = f"""
            Não temos um script pronto. Crie a peça inteira do ZERO baseada neste Pilar e Formato.
            Formato Exigido: {slot.get('format')}
            Pilar Temático: {slot.get('pillar')}
            Objetivo de Engajamento: {slot.get('goal')}
            
            Trending Topics de hoje (Use se fizer sentido): {trends_context}
            
            Tom de voz e Restrições da Marca:
            {json.dumps(identity.dna_payload if identity else {}, ensure_ascii=False)}
            
            RETORNE ESTE SCHEMA JSON EXATO:
            {{
                "title": "Um título interno para controle no sistema",
                "hook": "O gancho dos primeiros 3 segundos ou título da imagem",
                "full_script": "O roteiro completo com pausas ou o texto da imagem/carrossel",
                "caption": "A legenda completa. A PRIMEIRA LINHA deve ser limpa de emojis e muito marcante.",
                "tracking_first_line": "A PRIMEIRA LINHA EXATA da legenda gerada acima, idêntica.",
                "hashtags": ["#tag1", "#tag2", "#tag3"],
                "cta": "O Call to action final",
                "awareness_level": "Problem Aware, Solution Aware, etc."
            }}
            """
            
        print(f"    📝 O Artesão está gerando a peça final ({slot.get('format')} - Pilar: {slot.get('pillar')})...")
        try:
            result = self.ai._call_json_agent(user_prompt, sys_prompt, role="social_writer", temperature=0.6)
        except Exception as e:
            print(f"    ❌ Erro ao gerar peça final: {e}")
            return None
            
        if not result:
            return None
            
        piece = ContentPiece(
            plan_id=plan_id,
            tenant_id=tenant_id,
            script_id=script_id,
            format_type=slot.get("format", base_script.format_type if base_script else "unknown"),
            title=result.get("title", "Sem título"),
            hook=result.get("hook", base_script.hook if base_script else ""),
            full_script=result.get("full_script", ""),
            caption=result.get("caption", ""),
            hashtags=result.get("hashtags", []),
            cta=result.get("cta", ""),
            tracking_first_line=result.get("tracking_first_line", ""),
            content_pillar=slot.get("pillar", ""),
            engagement_target=slot.get("goal", ""),
            awareness_level=result.get("awareness_level", "Unknown"),
            publish_status="draft"
        )
        return piece

    def craft_full_month(self, tenant_id: int, plan_id: int) -> bool:
        """Gera todas as peças de um plano mensal com base no calendário editorial."""
        print(f"\n[CRAFTSMAN] ========================================================")
        print(f"[CRAFTSMAN] INICIANDO PRODUÇÃO EM MASSA - Plano {plan_id}")
        print(f"[CRAFTSMAN] ========================================================\n")
        
        plan = self.db.query(ContentPlan).filter(ContentPlan.id == plan_id).first()
        if not plan or not plan.editorial_calendar:
            print("    ❌ Plano não encontrado ou sem calendário editorial.")
            return False
            
        # Verificar se as peças já foram geradas
        existing_pieces = self.db.query(ContentPiece).filter(ContentPiece.plan_id == plan_id).count()
        if existing_pieces >= len(plan.editorial_calendar):
            print("    ✅ As peças deste plano já foram geradas.")
            return True
            
        calendar = plan.editorial_calendar
        sucessos = 0
        
        for slot in calendar:
            # Pula slots que talvez já tenham sido gerados parcialmente
            # Simplificação: gera o que falta, mas como o calendário não guarda ID da peça, 
            # na vida real cruzaríamos os dias. Aqui vamos gerar tudo.
            
            piece = self.craft_piece(tenant_id, plan_id, slot)
            if piece:
                self.db.add(piece)
                self.db.commit()
                sucessos += 1
                
            time.sleep(2) # Rate limit da IA
            
        print(f"\n[CRAFTSMAN] ========================================================")
        print(f"[CRAFTSMAN] PRODUÇÃO CONCLUÍDA. {sucessos}/{len(calendar)} peças forjadas.")
        print(f"[CRAFTSMAN] ========================================================\n")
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
    worker = ContentPieceCraftsman(OPENAI_API_KEY)
    
    # Exemplo de uso: Rodar para o último plano criado do tenant 1
    session = SessionLocal()
    last_plan = session.query(ContentPlan).filter(ContentPlan.tenant_id == 1).order_by(ContentPlan.id.desc()).first()
    session.close()
    
    if last_plan:
        worker.craft_full_month(tenant_id=1, plan_id=last_plan.id)
    worker.fechar_conexao()
