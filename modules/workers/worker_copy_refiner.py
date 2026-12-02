# modules/workers/worker_copy_refiner.py
import os
import sys
from openai import OpenAI
from dotenv import load_dotenv

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

class CopyRefiner:
    def __init__(self):
        load_dotenv()
        api_key = os.getenv("OPENAI_API_KEY")
        self.client = OpenAI(api_key=api_key)

    def _call_openai(self, system_prompt, user_prompt, temperature=0.7):
        response = self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=temperature,
            max_tokens=4096
        )
        return response.choices[0].message.content

    def refine_piece(self, piece_name, piece_content, feedback, context):
        print(f"\n  [REFINANDO] Aplicando feedback na peça: {piece_name}...")
        
        system_prompt = """Você é um Master Copywriter e Revisor focado em conversão de 8 dígitos. 
Seu objetivo é pegar uma peça de copy existente e reescrevê-la para corrigir TODAS as falhas apontadas no feedback de auditoria.
Não mude o que já está bom, apenas integre os elementos que faltam (provas científicas, bônus, garantias agressivas, 4 U's, etc.) de forma natural e altamente persuasiva. IMPORTANTE: PROIBIDO usar depoimentos falsos ou testemunhos. Se o checklist exigir prova social, compense com PROVA CIENTÍFICA, dados empíricos de mercado, ou fatos de UX/UI."""

        user_prompt = f"""
=== CONTEXTO DO PRODUTO ===
{context}

=== PEÇA ORIGINAL ({piece_name}) ===
{piece_content}

=== FEEDBACK DA AUDITORIA PARA CORRIGIR ===
{feedback}

Por favor, reescreva a peça {piece_name} incorporando as correções acima focando pesadamente na TRANSFORMACAO (Antes x Depois). Seja agressivo na urgência, crie bônus de alto valor percebido, INJETE provas científicas e dados lógicos do porquê a "Bio que Vende" supera a concorrência amadora (É PROIBIDO inventar depoimentos e pessoas fictícias), e implemente uma garantia blindada com alerta de risco. Retorne APENAS a peça reescrita.
"""
        refined_content = self._call_openai(system_prompt, user_prompt)
        print(f"  [OK] {piece_name} refinada.")
        return refined_content
