# modules/brand_lock/blue_ocean.py
import sys
import os
import json
from typing import Dict, Any

from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

# Ajuste de PATH

from database.models import Tenant, CompetitorAd
from config.settings import settings
from modules.analytics.ai_engine import AIEngine

class BlueOceanStrategist:
    """
    MOTOR 3 (MONOPÓLIO DEFINITIVO): A MATRIZ DE OCEANO AZUL & CATEGORY DESIGN.
    Destrói o 'Status Quo' da indústria.
    Força o cliente a não competir, mas a criar uma Nova Categoria de Mercado 
    onde a comparação de preços é psicologicamente impossível.
    """
    def __init__(self, db_session: Session):
        self.db = db_session
        self.ai = AIEngine()

    def _prepare_competitor_data(self, tenant_id: int) -> str:
        """Extrai as promessas da concorrência para que a IA saiba exatamente o que NÃO FAZER."""
        ads = self.db.query(CompetitorAd).join(CompetitorAd.tracked_profile).filter(
            CompetitorAd.tracked_profile.has(tenant_id=tenant_id)
        ).order_by(CompetitorAd.last_seen_at.desc()).limit(30).all()
        
        if not ads:
            return "ALERTA: Dados locais da concorrência ausentes. IA DEVE USAR A SATURAÇÃO GLOBAL/CLICHÊS DESTE NICHO COMO ALVO A SER DESTRUÍDO."
            
        formatted_ads = [f"- [Inimigo: {ad.tracked_profile.username}] Promete: {ad.hook_text}" for ad in ads]
        return "\n".join(formatted_ads)

    def _build_monopoly_prompt(self, tenant_context: str, competitor_data: str, persona_data: str, cult_data: str) -> tuple[str, str]:
        """A Planta Estratégica de Design de Categoria."""
        sys_prompt = """
        Você é Peter Thiel (autor de Zero to One) e Christopher Lochhead (mestre em Category Design).
        Sua missão é desenhar um MONOPÓLIO ABSOLUTO para o nosso cliente. A concorrência é irrelevante. Nós não competimos, nós criamos uma nova categoria.
        """
        
        user_prompt = f"""
        1. O CONTEXTO DO NOSSO CLIENTE:
        {tenant_context}
        
        2. A DOR DA PERSONA (O que eles realmente odeiam):
        {persona_data}

        3. A NOSSA RELIGIÃO DE MARCA (O Culto que já fundamos):
        {cult_data}

        4. O OCEANO VERMELHO (O que os idiotas da concorrência estão a oferecer hoje):
        {competitor_data}

        INSTRUÇÕES DIRETAS E RUTHLESS:
        - PROIBIDO usar jargões genéricos de marketing.
        - Invente uma abordagem tecnológica ou metodológica (Mecanismo Único) que resolve a dor de um ângulo que a concorrência nunca pensou. 
        - O Mecanismo Único deve soar como um SERVIÇO DONE-FOR-YOU ou ENTREGA TÉCNICA (ex: Engenharia de Código Puro, UX de Elite), e NUNCA como um curso online ou método abstrato.
        - Desenhe a Nova Oportunidade, não apenas uma melhoria.

        RETORNE O JSON EXATO NESTE FORMATO:
        {{
            "the_status_quo_illusion": "A grande mentira que a indústria conta",
            "errc_matrix": {{
                "eliminate": ["Práticas da indústria que vamos exterminar"],
                "reduce": ["Fricções padrão que vamos reduzir"],
                "raise_standard": ["O que vamos elevar a hiper-luxo/performance"],
                "create_mechanism": ["O Mecanismo Único. A tecnologia ou método exclusivo."]
            }},
            "category_design": {{
                "new_category_name": "Nome da Nova Categoria (2-4 palavras)",
                "pov_statement": "Point of View. Por que a velha categoria morreu.",
                "monopoly_claim": "A frase que torna a concorrência inútil.",
                "new_opportunity": "A Nova Oportunidade que estamos entregando (e não apenas uma melhoria do que já existe)."
            }}
        }}
        """
        return sys_prompt, user_prompt

    def forge_blue_ocean(self, tenant_id: int, persona_json: Dict[str, Any], cult_json: Dict[str, Any]) -> Dict[str, Any]:
        """Gera o Design de Categoria Inquebrável."""
        print(f"\n🌊 [CATEGORY DESIGN] Arquitetando Monopólio Estratégico para Tenant: {tenant_id}...")
        
        tenant = self.db.query(Tenant).filter(Tenant.id == tenant_id).first()
        if not tenant:
            print(" ❌ [CRÍTICO] Tenant não encontrado.")
            return {}

        tenant_context = f"""
        - Indústria/Nicho: {tenant.niche}
        - Keywords de Domínio: {tenant.keywords}
        
        -- BRIEFING DE PRODUTO/SERVIÇO (O QUE NÓS VENDEMOS) --
        - Falsa Crença (Inimigo): {tenant.falsa_crenca}
        - O Maior Medo do Cliente: {tenant.maior_medo}
        - Transformação Entregue: {tenant.transformacao_desejada}
        """
        competitor_data = self._prepare_competitor_data(tenant_id)
        
        persona_str = json.dumps(persona_json, ensure_ascii=False) if persona_json else "Dores da audiência ausentes."
        cult_str = json.dumps(cult_json, ensure_ascii=False) if cult_json else "Identidade pendente."
        
        sys_prompt, user_prompt = self._build_monopoly_prompt(tenant_context, competitor_data, persona_str, cult_str)
        
        print(" ⏳ Injetando Variáveis de Saturação no Córtex Estratégico via AIEngine (JSON Agent)...")
        
        blue_ocean_json = self.ai._call_json_agent(user_prompt, sys_prompt, role="cmo", temperature=0.3)
        
        if blue_ocean_json:
            print(" ✅ Categoria Desenhada. O Oceano Vermelho foi abandonado.")
            return blue_ocean_json
            
        print(" ❌ [FALHA CATASTRÓFICA] Impossível calcular o Monopólio.")
        return {}

# =====================================================================
# BLOCO DE TESTE (Isolado)
# =====================================================================
if __name__ == "__main__":
    from database.connection import init_db, SessionLocal
    init_db()
    
    # Exemplo Mockado Brutal para Teste
    dummy_persona = {"core_fear": "Gastam milhares em cursos de tráfego pago e o Meta Ads bloqueia as contas, deixando-os a zero."}
    dummy_cult = {"the_manifesto": {"core_belief": "O tráfego comprado é um imposto cobrado por bilionários. A retenção autônoma é o único ativo real."}}
    
    with SessionLocal() as db:
        strategist = BlueOceanStrategist(db)
        # resultado = strategist.forge_blue_ocean(tenant_id=1, persona_json=dummy_persona, cult_json=dummy_cult)
        # print(json.dumps(resultado, indent=2, ensure_ascii=False))