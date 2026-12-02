# modules/generation/identity/gen_brand_dossier.py
import sys
import os
import json
from typing import Dict, Any
from sqlalchemy.orm import Session

# Ajuste de PATH Sênior
from config.settings import settings
from database.models import Tenant, BrandDossier
from modules.analytics.ai_engine import AIEngine

class BrandDossierGenerator:
    """
    O ARQUITETO DE TRIBOS (Brand & Cult Onboarding Specialist).
    Faz engenharia reversa de um produto comum para criar um Ecossistema de Marca
    baseado em Psicanálise Junguiana, Inimigo Comum e Design de Categoria (Oceano Azul).
    Esta é a Bíblia que alimenta todo o Copy Chief.
    """
    def __init__(self, db_session: Session):
        self.db = db_session
        self.ai = AIEngine()

    def _build_onboarding_prompt(self, brief: str, social_handle: str, competitor: str) -> tuple[str, str]:
        system_instruction = """
        Você é um Estrategista de Marcas de 8 Dígitos, especialista em Design de Categoria e Dinâmicas de Culto (Cult Branding).
        Você não cria 'negócios'. Você cria Movimentos Sociais altamente lucrativos.
        Seu objetivo é pegar um produto ou serviço genérico, analisar a concorrência e o mercado, e forjar uma Identidade de Marca impiedosa.
        Use linguagem visceral, cirúrgica e altamente persuasiva. Não seja genérico. Encontre a 'Sombra Junguiana' (o desejo obscuro e egoísta) do consumidor final.
        """
        
        user_prompt = f"""
        Temos um novo cliente na agência. Preciso que você forje a Matriz de Identidade (Brand Dossier) completa para ele.

        DADOS BRUTOS DO CLIENTE:
        1. O que ele vende (Resumo/Briefing): "{brief}"
        2. Conta do cliente (Contexto de nicho): "{social_handle}"
        3. Maior concorrente ou o método tradicional que ele quer destruir: "{competitor}"

        MISSÃO:
        Analise o que este cliente vende. Destile isso até encontrar a dor mais profunda do público-alvo.
        Defina quem é o verdadeiro inimigo. Invente um léxico (vocabulário) para a marca.
        E o mais importante: crie um 'Novo Mecanismo' (Category Design) para que ele deixe de ser comparado com o concorrente citado.
        
        RETORNE O JSON ESTRITAMENTE NESTE FORMATO:
        {{
            "persona_profile": {{
                "pain_and_friction": {{
                    "3am_nightmare": "O pesadelo real que acorda o cliente às 3 da manhã suando frio.",
                    "daily_frustrations": "Micro-dores do dia a dia."
                }},
                "jungian_shadow": {{
                    "secret_shame": "Do que ele tem vergonha de admitir em público?",
                    "dark_desire": "O que ele quer secretamente? (Vingança, status, preguiça)."
                }},
                "enemy_matrix": {{
                    "institutional_enemy": "O grande vilão do mercado (Ex: Indústria Farmacêutica, O Algoritmo, O Governo).",
                    "status_quo": "A mentira que o mercado conta e que nós vamos destruir."
                }}
            }},
            "cult_branding": {{
                "core_belief": "A crença inabalável da nossa tribo.",
                "lexicon": {{
                    "us_words": ["palavra1", "palavra2"],
                    "them_words": ["palavra3", "palavra4"]
                }},
                "voice_and_posture": {{
                    "tone": "Como escrevemos? (Ex: Cínico e direto, Acolhedor mas firme).",
                    "forbidden_words": ["Curte e compartilha", "Prezado", "Promoção"]
                }}
            }},
            "errc_matrix": {{
                "category_design": {{
                    "new_category_name": "O Nome do nosso Oceano Azul / Mecanismo Único. Deve soar grandioso e patenteado.",
                    "why_it_makes_competition_irrelevant": "Por que não podem comparar nosso preço com os outros?"
                }}
            }}
        }}
        """
        
        return system_instruction, user_prompt

    def generate_and_lock_brand(self, tenant_id: int, brief: str, social_handle: str, competitor: str) -> Dict[str, Any]:
        """
        Executa a Geração e SALVA FISICAMENTE no banco de dados.
        Esta é a ignição que permite o Copy Chief Orchestrator funcionar.
        """
        print(f"\n🧬 [BRAND ARCHITECT] Iniciando Engenharia Reversa de Identidade para Tenant {tenant_id}...")
        
        sys_prompt, user_prompt = self._build_onboarding_prompt(brief, social_handle, competitor)
        
        try:
            dossier_data = self.ai._call_json_agent(user_prompt, sys_prompt, role="cmo", temperature=0.7)
            
            print("    ✅ DNA da Marca Sintetizado. Extraindo Personas, Culto e Oceano Azul.")
            
            # --- PERSISTÊNCIA NO BANCO DE DADOS ---
            existing_dossier = self.db.query(BrandDossier).filter(BrandDossier.tenant_id == tenant_id).first()
            
            if existing_dossier:
                print("    🔄 Dossiê existente encontrado. Sobrescrevendo a matriz...")
                existing_dossier.persona_profile = dossier_data.get("persona_profile")
                existing_dossier.cult_branding = dossier_data.get("cult_branding")
                existing_dossier.errc_matrix = dossier_data.get("errc_matrix")
            else:
                print("    💾 Criando novo Brand Lock no banco de dados...")
                new_dossier = BrandDossier(
                    tenant_id=tenant_id,
                    persona_profile=dossier_data.get("persona_profile"),
                    cult_branding=dossier_data.get("cult_branding"),
                    errc_matrix=dossier_data.get("errc_matrix")
                )
                self.db.add(new_dossier)
                
            self.db.commit()
            print(" 🏆 [BRAND ARCHITECT] Identidade blindada. O Copy Chief agora tem autorização para disparar.")
            
            return {
                "status": "success",
                "message": "Brand Dossier forjado e trancado no banco de dados com sucesso.",
                "data": dossier_data
            }
            
        except Exception as e:
            self.db.rollback()
            print(f" ❌ [FALHA CRÍTICA NO GÊNESIS]: {e}")
            return {
                "status": "error",
                "message": f"Falha ao forjar o Dossiê: {str(e)}"
            }