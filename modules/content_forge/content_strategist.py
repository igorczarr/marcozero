import sys
import os
import json
from datetime import datetime, timezone
from dotenv import load_dotenv

if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

from sqlalchemy.orm import Session
from database.connection import SessionLocal, init_db
from database.models import BrandDossier, BrandIdentity, AudienceIntel, ContentScript, ContentPlan, ContentPiece
from modules.analytics.ai_engine import AIEngine

class ContentStrategist:
    """
    O Cérebro Macro (Fase 3)
    Orquestrador que constrói o plano de conteúdo contínuo, com retroanálise de performance.
    """
    def __init__(self, openai_api_key: str = None):
        self.db = SessionLocal()
        self.ai = AIEngine(openai_api_key)

    def build_content_plan(self, tenant_id: int, period_type: str, period_label: str) -> bool:
        """Gera um plano de conteúdo estruturado para o período."""
        print(f"\n[STRATEGIST] ========================================================")
        print(f"[STRATEGIST] INICIANDO PLANEJAMENTO ESTRATÉGICO - Tenant {tenant_id}")
        print(f"[STRATEGIST] Período: {period_label} ({period_type})")
        print(f"[STRATEGIST] ========================================================\n")
        
        dossier = self.db.query(BrandDossier).filter(BrandDossier.tenant_id == tenant_id).first()
        identity = self.db.query(BrandIdentity).filter(BrandIdentity.tenant_id == tenant_id).first()
        
        if not dossier:
            print("    ❌ BrandDossier não encontrado.")
            return False

        # 1. Coletar a Inteligência de Audiência Ativa
        intel_records = self.db.query(AudienceIntel).filter(AudienceIntel.tenant_id == tenant_id).all()
        intel_data = {
            "beliefs": [i.topic for i in intel_records if i.intel_type == 'belief'],
            "fears": [i.topic for i in intel_records if i.intel_type == 'fear'],
            "dreams": [i.topic for i in intel_records if i.intel_type == 'dream'],
            "cultural_refs": [i.topic for i in intel_records if i.intel_type == 'cultural_ref'],
            "trending": [i.topic for i in intel_records if i.intel_type == 'trending']
        }
        
        # 2. Coletar o Vault de Scripts Disponíveis
        vault_scripts = self.db.query(ContentScript).filter(
            ContentScript.tenant_id == tenant_id, 
            ContentScript.status == 'vault'
        ).limit(50).all()
        
        scripts_summary = [{"id": s.id, "format": s.format_type, "hook": s.hook, "framework": s.retention_framework} for s in vault_scripts]
        
        # 3. Retroanálise do último plano (se existir)
        last_plan = self.db.query(ContentPlan).filter(
            ContentPlan.tenant_id == tenant_id,
            ContentPlan.period_type == period_type
        ).order_by(ContentPlan.created_at.desc()).first()
        
        performance_feedback = "Sem histórico anterior."
        if last_plan and last_plan.performance_review:
            performance_feedback = last_plan.performance_review

        # 4. Formular o Prompt
        brand_dna = identity.dna_payload if identity else {}
        persona = dossier.persona_profile
        
        sys_prompt = """Você é o Content Strategist Head (CMO).
        Sua missão é gerar um Plano de Conteúdo matador para a marca, baseado no estudo antropológico da audiência,
        nas regras da marca (DNA/Cult) e no acervo de scripts de alta performance (Vault).
        
        O objetivo central do conteúdo é a Engenharia de Atenção: Retenção (1º), Salvamento (2º), Comentário (3º).
        """
        
        user_prompt = f"""
        PERFIL DA MARCA: {json.dumps(persona, ensure_ascii=False)}
        BRAND DNA (Semiótica/Regras): {json.dumps(brand_dna, ensure_ascii=False)}
        
        INTELIGÊNCIA DE AUDIÊNCIA (O que eles amam, temem e o que está em alta agora):
        {json.dumps(intel_data, ensure_ascii=False)}
        
        RETROANÁLISE DO ÚLTIMO PERÍODO:
        {json.dumps(performance_feedback, ensure_ascii=False)}
        
        SCRIPTS NO VAULT (Já escritos baseados em autópsias virais):
        {json.dumps(scripts_summary, ensure_ascii=False)}
        
        PERÍODO A PLANEJAR: {period_label} ({period_type})
        
        Gere o plano estratégico completo para este período.
        RETORNE ESTE SCHEMA JSON EXATO:
        {{
            "strategic_goals": {{
                "primary": "Objetivo principal do período",
                "secondary": "Objetivo secundário",
                "target_metrics": "Expectativa de views/saves/comments globais"
            }},
            "content_pillars": [
                {{"name": "Pilar 1", "description": "Descrição", "weight": "40%"}}
            ],
            "format_distribution": {{
                "reel": 60,
                "carousel": 30,
                "static": 10
            }},
            "ai_reasoning": "Sua justificativa de CMO sobre o porquê essa estratégia vai destruir a concorrência e engajar a persona."
        }}
        """
        
        # Se for mensal, exige calendário editorial detalhado de 20 slots (5 por semana, 4 semanas)
        if period_type == 'month':
            user_prompt += """
            ALÉM DISSO, como o plano é MENSAL, adicione ao JSON a chave "editorial_calendar" com 20 slots de conteúdo (5 por semana).
            Em cada slot, se aplicável, atribua o "script_id" de um dos scripts disponíveis no Vault. Se não houver script adequado no Vault, deixe null para que o Craftsman crie um do zero.
            "editorial_calendar": [
                {
                    "day": 1,
                    "format": "reel|carousel|static",
                    "pillar": "Nome do pilar",
                    "script_id": 123, // ID numérico do script, ou null
                    "goal": "retention|save|comment"
                }
                // ... total de 20 slots ...
            ]
            """
            
        print("    🧠 A IA está formulando a Estratégia de Conteúdo...")
        try:
            result = self.ai._call_json_agent(user_prompt, sys_prompt, role="cmo", temperature=0.5)
        except Exception as e:
            print(f"    ❌ Erro ao gerar plano: {e}")
            return False
            
        if not result:
            print("    ⚠️ Falha ao obter JSON estratégico.")
            return False
            
        # Determina versão
        current_version = 1
        if last_plan and last_plan.period_label == period_label:
            current_version = last_plan.version + 1
            
        new_plan = ContentPlan(
            tenant_id=tenant_id,
            period_type=period_type,
            period_label=period_label,
            version=current_version,
            status="draft",
            strategic_goals=result.get("strategic_goals", {}),
            content_pillars=result.get("content_pillars", []),
            format_distribution=result.get("format_distribution", {"reel": 60, "carousel": 30, "static": 10}),
            editorial_calendar=result.get("editorial_calendar"),
            ai_reasoning=result.get("ai_reasoning", "")
        )
        
        self.db.add(new_plan)
        self.db.commit()
        
        # Se scripts do vault foram atribuídos, marcá-lxos como 'planned'
        if new_plan.editorial_calendar:
            assigned_script_ids = [slot["script_id"] for slot in new_plan.editorial_calendar if slot.get("script_id")]
            if assigned_script_ids:
                for s_id in assigned_script_ids:
                    s = self.db.query(ContentScript).filter(ContentScript.id == s_id).first()
                    if s:
                        s.status = 'planned'
                self.db.commit()
                print(f"    ✅ {len(assigned_script_ids)} scripts do Vault foram atribuídos ao calendário.")
                
        print(f"    ✅ Plano {period_label} (v{current_version}) criado com sucesso!")
        print(f"\n[STRATEGIST] ========================================================")
        print(f"[STRATEGIST] PLANEJAMENTO CONCLUÍDO")
        print(f"[STRATEGIST] ========================================================\n")
        return True

    def review_period_performance(self, tenant_id: int, period_label: str) -> bool:
        """Retroanálise. Lê ContentPieces com métricas reais, compara com plano e salva feedback."""
        plan = self.db.query(ContentPlan).filter(ContentPlan.tenant_id == tenant_id, ContentPlan.period_label == period_label).first()
        if not plan:
            return False
            
        pieces = self.db.query(ContentPiece).filter(ContentPiece.plan_id == plan.id).all()
        if not pieces:
            return False
            
        # Calcula totais
        total_views = sum([p.actual_views for p in pieces if p.actual_views])
        total_saves = sum([p.actual_saves for p in pieces if p.actual_saves])
        
        plan.performance_review = {
            "total_views": total_views,
            "total_saves": total_saves,
            "pieces_count": len(pieces),
            "top_piece": max(pieces, key=lambda x: x.actual_saves or 0).id if pieces else None
        }
        
        plan.status = "completed"
        self.db.commit()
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
    worker = ContentStrategist(OPENAI_API_KEY)
    worker.build_content_plan(tenant_id=1, period_type="month", period_label="2026-08")
    worker.fechar_conexao()
