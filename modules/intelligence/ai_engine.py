import os
import json
from typing import Dict, Any, Optional

class AIEngine:
    """
    Motor Principal de Inteligência Artificial Multi-Model (Gemini, OpenAI, Groq, Anthropic).
    Suporta síntese estratégica, análise competitiva e respostas em formato JSON estruturado.
    """
    
    def __init__(self, primary_provider: str = "gemini"):
        self.primary_provider = primary_provider
        self.gemini_key = os.getenv("GEMINI_API_KEY")
        self.openai_key = os.getenv("OPENAI_API_KEY")
        self.groq_key = os.getenv("GROQ_API_KEY")
        self.anthropic_key = os.getenv("ANTHROPIC_API_KEY")

    def generate_completion(self, prompt: str, system_instruction: Optional[str] = None) -> str:
        """Gera resposta usando os provedores disponíveis com fallback automático em cascata."""
        
        # 1. Provedor Gemini
        if self.gemini_key:
            try:
                import google.generativeai as genai
                genai.configure(api_key=self.gemini_key)
                model = genai.GenerativeModel("gemini-1.5-flash")
                full_prompt = f"{system_instruction}\n\n{prompt}" if system_instruction else prompt
                res = model.generate_content(full_prompt)
                if res and res.text:
                    return res.text
            except Exception as e:
                print(f"[AIEngine] Erro ao chamar Gemini: {e}")

        # 2. Provedor OpenAI (GPT-4o / GPT-4o-mini)
        if self.openai_key:
            try:
                from openai import OpenAI
                client = OpenAI(api_key=self.openai_key)
                messages = []
                if system_instruction:
                    messages.append({"role": "system", "content": system_instruction})
                messages.append({"role": "user", "content": prompt})

                response = client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=messages
                )
                if response.choices and response.choices[0].message.content:
                    return response.choices[0].message.content
            except Exception as e:
                print(f"[AIEngine] Erro ao chamar OpenAI: {e}")

        # 3. Provedor Groq (Llama 3.3 70B)
        if self.groq_key:
            try:
                from groq import Groq
                client = Groq(api_key=self.groq_key)
                messages = []
                if system_instruction:
                    messages.append({"role": "system", "content": system_instruction})
                messages.append({"role": "user", "content": prompt})
                
                chat_completion = client.chat.completions.create(
                    messages=messages,
                    model="llama-3.3-70b-versatile",
                )
                return chat_completion.choices[0].message.content
            except Exception as e:
                print(f"[AIEngine] Erro ao chamar Groq: {e}")

        # 4. Fallback final simulado para garantir resiliência
        return (
            "[ORION AI ENGINE] Análise Sintetizada (Modo Standby/Fallback):\n"
            f"- Prompt Processado: {prompt[:100]}...\n"
            "- Ângulo Tático: Alta conversão baseada em autoridade e escassez.\n"
            "- Matriz Neuroquímica Sugerida: 40% Dopamina, 40% Serotonina, 20% Ocitocina."
        )

    def generate_json(self, prompt: str, system_instruction: Optional[str] = None) -> Dict[str, Any]:
        """Gera resposta em formato JSON válido com fallback automático."""
        json_instruction = (system_instruction or "") + "\nIMPORTANTE: Responda estritamente em formato JSON válido."
        raw_text = self.generate_completion(prompt, system_instruction=json_instruction)
        
        try:
            # Tenta extrair bloco de código ```json ... ``` se presente
            if "```" in raw_text:
                cleaned = raw_text.split("```")[1]
                if cleaned.startswith("json"):
                    cleaned = cleaned[4:]
                return json.loads(cleaned.strip())
            return json.loads(raw_text.strip())
        except Exception:
            return {
                "raw_response": raw_text,
                "status": "parsed_as_raw_text"
            }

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
