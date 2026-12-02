# modules/generation/copy_chief/generators/gen_optin.py
import sys
import os
import json
from typing import Dict, Any
from sqlalchemy.orm import Session
from modules.generation.copy_chief.base_generator import BaseGenerator

# Ajuste de PATH


# A Importação da Alma da Máquina
from modules.generation.copy_chief.master_persona import EightFigureCopywriterPersona

class OptinGenerator(BaseGenerator):
    """
    O ARQUITETO DE CAPTURA (Squeeze Page Specialist).
    Focado na conversão extrema (60%+) de visitantes em Leads.
    Utiliza Copy Cega (Blind Copy) e Fascination Bullets para forçar o Opt-in.
    Equipado com o Córtex Mestre de 8 Dígitos.
    """
    def __init__(self, db_session: Session):
        super().__init__(db_session)
        
        self.expected_schema = {
            "type": "OBJECT",
            "properties": {
                "page_strategy": {
                    "type": "STRING",
                    "description": "A justificativa tática de por que esta página vai converter acima de 50% (O ângulo da Isca Digital)."
                },
                "the_hero_section": {
                    "type": "OBJECT",
                    "properties": {
                        "pre_headline": {"type": "STRING", "description": "Filtro de Audiência (Ex: 'Atenção Agências de Marketing:' ou 'Para quem está cansado de dietas...')."},
                        "main_headline": {"type": "STRING", "description": "A Grande Promessa. O benefício supremo sem a dor suprema (Fórmula: Como [Benefício] sem [Dor])."},
                        "sub_headline": {"type": "STRING", "description": "Aceleração de tempo ou prova de autoridade. (Ex: '...mesmo que você tenha pouco dinheiro, em apenas 14 dias')."}
                    }
                },
                "fascination_bullets": {
                    "type": "ARRAY",
                    "description": "3 a 5 'Blind Bullets'. Devem gerar curiosidade extrema, dizendo O QUÊ o lead vai descobrir, mas NUNCA o COMO.",
                    "items": {"type": "STRING"}
                },
                "conversion_elements": {
                    "type": "OBJECT",
                    "properties": {
                        "cta_button": {"type": "STRING", "description": "Texto do botão em primeira pessoa (Ex: 'Quero Liberar Meu Acesso Gratuito Agora'). NUNCA usar 'Enviar' ou 'Cadastrar'."},
                        "micro_copy_trust": {"type": "STRING", "description": "Texto minúsculo abaixo do botão para quebrar objeção de privacidade (Ex: '100% Gratuito. Odiamo spam tanto quanto você.')."}
                    }
                }
            },
            "required": ["page_strategy", "the_hero_section", "fascination_bullets", "conversion_elements"]
        }

    def _build_optin_prompt(self, brand_identity: Dict[str, Any], memory_context: str, brief: str, parameters: Dict[str, Any]) -> str:
        """O Córtex de Aquisição de Leads."""
        
        persona = brand_identity.get("persona", {})
        cult = brand_identity.get("cult", {})
        ocean = brand_identity.get("blue_ocean", {})
        
        core_fear = persona.get("pain_and_friction", {}).get("3am_nightmare", "Estagnação.")
        institutional_enemy = persona.get("enemy_matrix", {}).get("institutional_enemy", "O Método Tradicional.")
        mechanism = ocean.get("category_design", {}).get("new_category_name", "Nosso Novo Mecanismo")
        us_words = ", ".join(cult.get("lexicon", {}).get("us_words", []))
        
        return f"""
        Sua missão operacional agora é criar a Copy de uma "Squeeze Page" (Página de Captura) de altíssima conversão.
        O objetivo é fazer o visitante trocar o e-mail dele por uma Isca Digital (Lead Magnet) de forma irracional.

        1. A ISCA DIGITAL (O que estamos dando de graça em troca do lead):
        {brief}

        2. A BÍBLIA IDENTITÁRIA:
        - O Inimigo que ele quer destruir: {institutional_enemy}
        - O Medo Central dele: {core_fear}
        - O Mecanismo Secreto que vamos revelar: {mechanism}
        - Jargão tribal a ser usado: {us_words}
        - Diretrizes Extras: {json.dumps(parameters)}

        3. TELEMETRIA E HISTÓRICO DE CAPTURA:
        {memory_context}

        DIRETRIZES DE 8 DÍGITOS PARA OPT-IN:
        - BLIND COPY (Copy Cega): É PROIBIDO explicar o método na página. Você apenas atiça a curiosidade. Exemplo: "O truque bizarro de 5 minutos que..."
        - FASCINATION BULLETS: Os bullets devem ser ultra-específicos, muitas vezes citando "Página X" ou "Minuto Y" (Ex: 'O erro fatal revelado no minuto 4 que está destruindo seu ROI...').
        - CLAREZA ABSOLUTA: O visitante tem exatos 3 segundos para ler a Headline e entender o que ganha. 
        - O BOTÃO: O CTA deve representar o "Pote de Ouro". Deve ser escrito na primeira pessoa do singular ("Eu quero...").

        Gere a armadilha de captura perfeita.
        """

    def generate(self, brand_identity: Dict[str, Any], memory_context: str, brief: str, parameters: Dict[str, Any] = {}) -> Dict[str, Any]:
        """Constrói a página de Opt-in. Acionado pelo chief_orchestrator."""
        print(f"    🧲 [GERADOR: OPT-IN PAGE] Desenhando armadilha de curiosidade com Persona Mestre...")
        
        prompt = self._build_optin_prompt(brand_identity, memory_context, brief, parameters)
        
        max_retries = 3
        for attempt in range(max_retries):
            try:
                
                sys_prompt = self.master_persona + "\nREGRA CRÍTICA ANTI-ALUCINAÇÃO: Respeite ESTRITAMENTE o produto descrito no Briefing e na Estratégia. Não invente ofertas, bônus gratuitos (mentorias, e-books, consultorias) ou preços falsos que não constem na estrutura original do produto. Seu texto deve vender exatamente o que foi repassado."
                
                optin_json = self._generate_json_with_ai(
                    system_prompt=sys_prompt,
                    user_prompt=prompt,
                    expected_schema=self.expected_schema,
                    temperature=0.6
                )
                
                if not optin_json:
                    raise ValueError("A IA retornou um vácuo ou formato inválido.")
    
                print("    ✅ Página de Captura finalizada. Fascination Bullets armados.")
                
                # Formatação para o FrontEnd
                hero = optin_json.get("the_hero_section", {})
                conversion = optin_json.get("conversion_elements", {})
                
                presentation_body = "=== SQUEEZE PAGE DE ALTA CONVERSÃO (BLIND COPY) ===\n\n"
                presentation_body += f"🧠 ESTRATÉGIA: {optin_json.get('page_strategy', '')}\n"
                presentation_body += "="*60 + "\n\n"
                
                presentation_body += f"🎯 [PRE-HEADLINE]: {hero.get('pre_headline')}\n"
                presentation_body += f"🚨 [HEADLINE]: {hero.get('main_headline')}\n"
                presentation_body += f"💡 [SUB-HEADLINE]: {hero.get('sub_headline')}\n\n"
                
                presentation_body += "--- O QUE VOCÊ VAI DESCOBRIR (Fascination Bullets) ---\n"
                for bullet in optin_json.get("fascination_bullets", []):
                    presentation_body += f"✓ {bullet}\n"
                    
                presentation_body += "\n--- ÁREA DE CAPTURA (FORMULÁRIO) ---\n"
                presentation_body += f"📥 [Botão de CTA]: {conversion.get('cta_button')}\n"
                presentation_body += f"🔒 [Micro-Copy]: {conversion.get('micro_copy_trust')}\n"

                return {
                    "status": "success",
                    "asset_type": "optin_page",
                    "copy_body": presentation_body,
                    "structured_data": optin_json, 
                    "ai_reasoning": "Uso de 'Blind Copy' e quebra de objeções instantâneas (Trust Micro-Copy) para maximizar a conversão de tráfego frio em leads qualificados."
                }
                
            except Exception as e:
                print(f"    ⚠️ [Tentativa {attempt + 1}/{max_retries}] Flutuação no Córtex de Captura: {e}")
                
        return {
            "status": "error",
            "message": "O Arquiteto de Opt-in falhou ao desenhar a página de captura."
        }