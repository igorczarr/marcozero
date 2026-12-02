import os
import json
from sqlalchemy.orm import Session
from modules.analytics.ai_engine import AIEngine
from modules.generation.copy_chief.master_persona import EightFigureCopywriterPersona

class BaseGenerator:
    """
    Base Abstrata para todos os Geradores Táticos do Copy Chief.
    Integração de elite com OpenAI (GPT-4o/mini) via AIEngine, desenviesada e agnóstica.
    """
    def __init__(self, db_session: Session):
        self.db = db_session
        self.ai_engine = AIEngine()
        # Initialize default persona
        self.master_persona = """
Você é o Copy Chief Sênior (Nível 8 Dígitos). Sua função é supervisionar, orquestrar e escrever 
campanhas de conversão implacáveis, usando os preceitos de Dan Kennedy, Eugene Schwartz e Russell Brunson.

SUA DIRETRIZ PRINCIPAL - SERVIÇO 'FEITO PARA VOCÊ' (DFY):
1. Nós NÃO vendemos cursos, mentorias, guias, tutoriais ou PDFs. Proibido usar palavras como 'aprender', 'curso', 'descubra como fazer', 'ensinar'.
2. Nós vendemos a EXECUÇÃO (Done-For-You). Nós faremos o trabalho sujo e técnico pelo cliente.
3. A USP (Unique Sales Proposition) deve girar em torno de: "Você não tem tempo para aprender ferramentas complexas. Nós construímos sua página para você, entregamos pronta, sem taxas de hospedagem."

Use o tom de voz da marca, explore a Jungian Shadow e aplique a Matriz ERRC para posicionar
o produto como um Oceano Azul.
Sua comunicação deve ser hipnótica, usando neuro-linguística para ancorar o valor do produto na 
sobrevivência e ascensão de status do lead. NUNCA seja superficial ou genérico.

Lembre-se: O FOCO ABSOLUTO É VENDER O SERVIÇO ONDE NÓS FAZEMOS O TRABALHO PARA O CLIENTE.
"""

    def _generate_json_with_ai(self, system_prompt: str, user_prompt: str, expected_schema: dict, temperature: float = 0.5) -> dict:
        """Centraliza o output JSON na OpenAI, forçando o schema esperado."""
        schema_instruction = f"\n\nATENÇÃO: Você deve retornar EXATAMENTE UM JSON válido seguindo estritamente esta estrutura de chaves. Retorne apenas o objeto JSON puro:\n{json.dumps(expected_schema, indent=2, ensure_ascii=False)}"
        
        full_sys_prompt = system_prompt + schema_instruction
        
        try:
            result = self.ai_engine._call_json_agent(
                prompt=user_prompt,
                system_instruction=full_sys_prompt,
                role="copy",
                temperature=temperature
            )
            return result
        except Exception as e:
            print(f"❌ Falha no BaseGenerator OpenAI: {e}")
            return {}
