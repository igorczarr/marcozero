# modules/brand_lock/cult_branding.py
import sys
import os
import json
from typing import Dict, Any

from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

# Ajuste de PATH

from database.models import Tenant
from config.settings import settings
from modules.analytics.ai_engine import AIEngine

class CultBrandingEngineer:
    """
    MOTOR 2 (DEFINITIVO): A ENGENHARIA DE CULTO.
    Transforma a marca numa religião comercial polarizadora.
    Utiliza Structured Outputs nativos para garantir 100% de precisão de esquema JSON.
    Cruza o Dossiê Psicológico da Persona com o framework Primal Branding.
    """
    def __init__(self, db_session: Session):
        self.db = db_session
        self.ai = AIEngine()

    def _build_cult_prompt(self, tenant_context: str, persona_data: str) -> tuple[str, str]:
        """Retorna (sys_prompt, user_prompt) para a Engenharia de Religião de Marca."""
        sys_prompt = """
        Você é o CMO de uma agência de Growth Hacking de Elite (nível Fortune 500).
        Seu trabalho não é fazer "marketing bonito". Seu trabalho é construir um CULTO DE MARCA 
        intransigente, utilizando o framework "Primal Branding" (Patrick Hanlon).
        """
        
        user_prompt = f"""
        Temos um cliente com o seguinte contexto base:
        {tenant_context}

        Dossiê Psicológico da nossa Persona (Dores, Objeções e Jargões):
        {persona_data}

        INSTRUÇÕES DE ENGENHARIA DE CULTO:
        1. A marca é a CURA DEFINITIVA para a dor e o maior medo da Persona.
        2. A marca deve atacar o INIMIGO INSTITUCIONAL que foi revelado no perfil da persona (seja ele a concorrência amadora, o mercado ou a tecnologia). A concorrência é o "Falso Deus".
        3. A solução não é um "cursinho online". A solução é um SERVIÇO DONE-FOR-YOU ou ENTREGA TÉCNICA (conforme definido no contexto).
        4. Polarização: Quem não pertence à nossa tribo deve ser repelido ativamente.
        5. O 'Mito de Origem' deve soar como o roubo do fogo de Prometeu. Descobrimos o segredo que a indústria escondeu.

        RETORNE O JSON EXATO NESTE FORMATO:
        {{
            "archetypal_matrix": {{
                "primary_archetype": "string",
                "shadow_risk": "O que a marca deve evitar tornar-se"
            }},
            "the_manifesto": {{
                "core_belief": "A frase polarizadora. Nossa verdade.",
                "the_false_god": "A solução mentirosa do mercado.",
                "the_salvation": "A promessa inquebrável."
            }},
            "origin_myth": {{
                "the_betrayal": "Momento em que percebemos que o sistema era mentira.",
                "the_epiphany": "A descoberta do Mecanismo Único."
            }},
            "lexicon": {{
                "us_words": ["palavra1", "palavra2"],
                "them_words": ["palavra1", "palavra2"],
                "sacred_concepts": ["Nomes próprios para os nossos métodos"]
            }},
            "polarization": {{
                "the_pagans": "Quem repelimos ativamente.",
                "the_martyrs": "Quem juramos proteger."
            }},
            "rituals": {{
                "initiation_ritual": "O que o lead faz no Topo de Funil.",
                "ascension_ritual": "Ritual de quem compra High-Ticket."
            }},
            "voice_and_posture": {{
                "cadence": "Ritmo da cópia",
                "forbidden_words": ["proibida1"]
            }}
        }}
        """
        return sys_prompt, user_prompt

    def forge_cult(self, tenant_id: int, persona_json: Dict[str, Any]) -> Dict[str, Any]:
        print(f"\n🔥 [CULT BRANDING] Iniciando Engenharia de Religião para Tenant: {tenant_id}...")
        
        tenant = self.db.query(Tenant).filter(Tenant.id == tenant_id).first()
        if not tenant:
            print(" ❌ [CRÍTICO] Falha Tática: Tenant não encontrado.")
            return {}

        if not persona_json or "jungian_shadow" not in persona_json:
            print(" ❌ [CRÍTICO] Falha Tática: Dossiê Psicológico incompleto ou ausente.")
            return {}

        tenant_context = f"""
        - Indústria/Nicho: {tenant.niche}
        - Vetores de Busca: {tenant.keywords}
        
        -- BRIEFING DE PRODUTO/SERVIÇO --
        - O que acreditamos/Falsa Crença do Mercado: {tenant.falsa_crenca}
        - Maior Medo do Cliente: {tenant.maior_medo}
        - A Transformação Real que Entregamos: {tenant.transformacao_desejada}
        """
        persona_str = json.dumps(persona_json, indent=2, ensure_ascii=False)
        
        sys_prompt, user_prompt = self._build_cult_prompt(tenant_context, persona_str)
        
        print(" ⏳ Injetando Doutrina no Córtex do CMO via AIEngine (JSON Agent)...")
        
        cult_json = self.ai._call_json_agent(user_prompt, sys_prompt, role="cmo", temperature=0.5)
        
        if cult_json:
            print(" ✅ Culto Fundado. Código Genético da Marca gravado com precisão.")
            return cult_json
            
        print(" ❌ [FALHA CATASTRÓFICA] O Córtex do CMO colapsou ao fundar o culto.")
        return {}

# =====================================================================
# BLOCO DE TESTE (Isolado)
# =====================================================================
if __name__ == "__main__":
    from database.connection import init_db, SessionLocal
    init_db()
    
    dummy_persona = {
      "jungian_shadow": {
        "secret_shame": "Trabalho 12 horas por dia, finjo estar rico na internet, mas a minha conta está no vermelho.",
        "primal_desire": "Destruir a necessidade de aprovação social e ter capital verdadeiro, oculto e líquido."
      },
      "enemy_matrix": {
        "institutional_enemy": "Os gurus de marketing ostentação e o algoritmo que premia dancinhas em vez de substância."
      },
      "pain_and_friction": {
        "3am_nightmare": "Passar a vida inteira a construir o sonho de outra pessoa e morrer anónimo e endividado."
      }
    }
    
    with SessionLocal() as db:
        engineer = CultBrandingEngineer(db)
        # Descomentar para testar o output brutal gerado
        # resultado = engineer.forge_cult(tenant_id=1, persona_json=dummy_persona)
        # print(json.dumps(resultado, indent=2, ensure_ascii=False))