import os
import json
from typing import Dict, Any, Optional
from openai import OpenAI

class AIEngine:
    """
    Motor Principal de Inteligência Artificial Puramente OpenAI.
    Suporta síntese estratégica, análise competitiva e respostas em formato JSON estruturado.
    """
    
    def __init__(self, primary_provider: str = "openai"):
        self.primary_provider = "openai"
        self.openai_key = os.getenv("OPENAI_API_KEY")
        if not self.openai_key:
            print("⚠️ Aviso: OPENAI_API_KEY não encontrada. O Córtex Central falhará.")
            raise ValueError("OPENAI_API_KEY obrigatória.")
        self.client = OpenAI(api_key=self.openai_key)

    def generate_completion(self, prompt: str, system_instruction: Optional[str] = None) -> str:
        """Gera resposta usando OpenAI GPT-4o-mini sem fallbacks para outros provedores."""
        
        try:
            messages = []
            if system_instruction:
                messages.append({"role": "system", "content": system_instruction})
            messages.append({"role": "user", "content": prompt})

            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages
            )
            if response.choices and response.choices[0].message.content:
                return response.choices[0].message.content
        except Exception as e:
            print(f"[AIEngine] Erro Crítico ao chamar OpenAI: {e}")
            raise e

        raise ValueError("OpenAI falhou em retornar um conteúdo de mensagem válido.")

    def generate_json(self, prompt: str, system_instruction: Optional[str] = None) -> Dict[str, Any]:
        """Gera resposta em formato JSON válido, forçando JSON format nativo do OpenAI."""
        try:
            messages = []
            if system_instruction:
                messages.append({"role": "system", "content": system_instruction})
            messages.append({"role": "user", "content": prompt})

            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages,
                response_format={"type": "json_object"}
            )
            raw_text = response.choices[0].message.content
            return json.loads(raw_text.strip())
        except Exception as e:
            print(f"[AIEngine] Erro ao gerar JSON via OpenAI: {e}")
            raise e

    def analyze_competitor_intel(self, competitor_name: str, posts_data: list) -> Dict[str, Any]:
        """Realiza a necropsia estratégica de um concorrente."""
        prompt = f"Analise o concorrente {competitor_name} com base em seus últimos posts: {posts_data}"
        system = "Você é um Copy Chief e Engenheiro de Posicionamento Institucional especialista em Monopólio B2B."
        
        analysis = self.generate_completion(prompt, system_instruction=system)
        return {
            "competitor": competitor_name,
            "strategic_summary": analysis,
            "status": "completed"
        }
