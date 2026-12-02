# modules/generation/copy_chief/generators/gen_ads_meta.py
import sys
import os
import json
from typing import Dict, Any
from sqlalchemy.orm import Session

# A Importação da Alma da Máquina e da Base
from modules.generation.copy_chief.base_generator import BaseGenerator
from modules.generation.copy_chief.master_persona import EightFigureCopywriterPersona

class MetaAdsGenerator(BaseGenerator):
    """
    O ARQUITETO DE ESCALA (Meta Ads Specialist).
    Gera campanhas blindadas contra bloqueios (Copy Oblíqua).
    Foco absoluto em CTR (Click-Through Rate) e quebra de padrão (Pattern Interrupt).
    Agora equipado com o Córtex Mestre de 8 Dígitos via OpenAI.
    """
    def __init__(self, db_session: Session):
        super().__init__(db_session)
        
        # O ESQUEMA DE ESCALA (A Matriz do Gestor de Tráfego)
        self.expected_schema = {
            "compliance_safeguard": "Explicação tática de como a IA evitou gatilhos de bloqueio do algoritmo do Meta ao fazer as promessas.",
            "creative_angles": [
                {
                    "angle_name": "O nome tático do ângulo (Ex: 'A Traição Institucional', 'O Segredo Obscuro', 'Lógica Pura').",
                    "visual_directive": "Instrução para o Designer/Videomaker. Deve ser Lo-Fi, Nativo, UGC. Evitar cara de 'anúncio de agência'.",
                    "primary_text": "A Copy principal. Começa 'In Media Res'. Usa as palavras sagradas do Culto. Quebra linhas para facilitar leitura em mobile.",
                    "headline": "O título em negrito abaixo da imagem. Máx 5 palavras. Puramente clickbait ético.",
                    "link_description": "Micro-texto sob a headline. Usar para prova social (Ex: '⭐️⭐️⭐️⭐️⭐️ (1.402 avaliações)')."
                },
                {
                    "angle_name": "...",
                    "visual_directive": "...",
                    "primary_text": "...",
                    "headline": "...",
                    "link_description": "..."
                },
                {
                    "angle_name": "...",
                    "visual_directive": "...",
                    "primary_text": "...",
                    "headline": "...",
                    "link_description": "..."
                }
            ]
        }

    def _build_ads_prompt(self, brand_identity: Dict[str, Any], memory_context: str, brief: str, parameters: Dict[str, Any]) -> str:
        """O Córtex de Aquisição de Tráfego."""
        
        persona = brand_identity.get("persona", {})
        cult = brand_identity.get("cult", {})
        ocean = brand_identity.get("blue_ocean", {})
        
        core_fear = persona.get("pain_and_friction", {}).get("3am_nightmare", "Medo do fracasso.")
        institutional_enemy = persona.get("enemy_matrix", {}).get("institutional_enemy", "O sistema.")
        us_words = ", ".join(cult.get("lexicon", {}).get("us_words", []))
        category_name = ocean.get("category_design", {}).get("new_category_name", "Nosso Mecanismo Único")
        
        return f"""
        Seu objetivo é extrair cliques ultra-qualificados e baratos, destruindo o custo por clique (CPC) da concorrência no Meta Ads.

        1. O QUE ESTAMOS VENDENDO NESTA CAMPANHA:
        {brief}

        2. A IDENTIDADE DO NOSSO CULTO:
        - O Maior Inimigo da Audiência (Ataque isto): {institutional_enemy}
        - O Pesadelo das 3 da manhã deles: {core_fear}
        - O Nome do Nosso Monopólio/Mecanismo: {category_name}
        - Palavras-chave a usar (Léxico): {us_words}
        - Filtros Adicionais: {json.dumps(parameters)}

        3. TELEMETRIA (Memória do que funciona para nós):
        {memory_context}

        MANDAMENTOS DE META ADS DE ELITE:
        - NUNCA use as palavras "Você" e atributos pessoais diretos de forma negativa (Isso dá BAN automático no FB). Ex: Nunca diga "Você está gordo?". Diga "A ciência explica por que as dietas normais colapsam".
        - Aplique 'Marketing Oblíquo'. Faça a pessoa sentir a dor sem ter que apontar o dedo para ela.
        - Não comece o texto com "Atenção" ou perguntas óbvias. Comece com um soco na cara (Uma declaração polêmica).
        - A instrução visual (Visual Directive) NÃO DEVE pedir fotos de banco de imagens (Shutterstock). Peça fotos cruas, prints de bloco de notas, memes ou estética de 'camera de celular tremida'. Isso converte.

        Crie 3 ângulos brutais e prontos para escalar.
        """

    def generate(self, brand_identity: Dict[str, Any], memory_context: str, brief: str, parameters: Dict[str, Any] = {}) -> Dict[str, Any]:
        """Ataque aos Leilões. Executado pelo chief_orchestrator."""
        print(f"    🎯 [GERADOR: META ADS] Extraindo ângulos visuais e copy oblíqua com Persona Mestre...")
        
        prompt = self._build_ads_prompt(brand_identity, memory_context, brief, parameters)
        sys_prompt = self.master_persona + "\nREGRA CRÍTICA ANTI-ALUCINAÇÃO: Respeite ESTRITAMENTE o produto descrito no Briefing e na Estratégia. Não invente ofertas, bônus gratuitos (mentorias, e-books, consultorias) ou preços falsos que não constem na estrutura original do produto. Seu texto deve vender exatamente o que foi repassado."
        
        max_retries = 3
        for attempt in range(max_retries):
            try:
                ads_json = self._generate_json_with_ai(
                    system_prompt=sys_prompt,
                    user_prompt=prompt,
                    expected_schema=self.expected_schema,
                    temperature=0.6
                )
                
                if not ads_json or "creative_angles" not in ads_json:
                    raise ValueError("O gerador de anúncios retornou um vácuo ou formato inválido.")

                print("    ✅ Criativos de Tráfego Pago forjados e blindados contra bloqueio.")
                
                # Renderiza um texto formatado para leitura rápida se o Frontend precisar apenas de texto
                presentation_body = "=== PACOTE DE ANÚNCIOS META ===\n"
                for i, ad in enumerate(ads_json.get("creative_angles", [])):
                    presentation_body += f"\n[Ângulo {i+1}: {ad.get('angle_name')}]\n"
                    presentation_body += f"🎨 Visual: {ad.get('visual_directive')}\n"
                    presentation_body += f"📝 Copy:\n{ad.get('primary_text')}\n"
                    presentation_body += f"🔥 Headline: {ad.get('headline')}\n"
                    presentation_body += f"🔗 Link Desc: {ad.get('link_description')}\n"
                    presentation_body += "-"*40

                return {
                    "status": "success",
                    "asset_type": "meta_ads",
                    "copy_body": presentation_body,
                    "structured_data": ads_json, 
                    "ai_reasoning": ads_json.get("compliance_safeguard", "Operação de tráfego otimizada.")
                }
                
            except Exception as e:
                print(f"    ⚠️ [Tentativa {attempt + 1}/{max_retries}] Flutuação no Córtex de Anúncios: {e}")
                
        return {
            "status": "error",
            "message": "O Arquiteto de Anúncios falhou ao calcular uma rota de extração no Meta."
        }