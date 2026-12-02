import os
import json
import sys

# Corrige encoding no Windows
sys.stdout.reconfigure(encoding='utf-8')

# Adiciona raiz ao PYTHONPATH
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../')))

from modules.analytics.ai_engine import AIEngine
from database.connection import SessionLocal
from database.models import SocialInsight, SwipeAsset, ClientBriefing, Tenant, WebTrafficIntel

class MarketingPlanOrchestrator:
    def __init__(self):
        self.ai = AIEngine()
        self.db = SessionLocal()

    def generate_full_plan(self, tenant_id: int):
        tenant = self.db.query(Tenant).filter(Tenant.id == tenant_id).first()
        briefing = self.db.query(ClientBriefing).filter(ClientBriefing.tenant_id == tenant_id).first()
        
        if not tenant or not briefing:
            print("❌ Erro: Tenant ou Briefing não encontrado no banco.")
            return

        niche = tenant.niche
        print(f"\n=================================================================")
        print(f"🚀 INICIANDO ORQUESTRAÇÃO DE PLANO DE MARKETING (NICHO: {niche})")
        print(f"=================================================================\n")
        
        # 1. Obter dados reais do banco (Social Insights e Swipe Assets)
        print("🔍 Coletando Dados da Base de Conhecimento...")
        assets = self.db.query(SwipeAsset).filter(SwipeAsset.asset_type == "video_transcript", SwipeAsset.tenant_id == tenant_id).limit(10).all()
        insights = self.db.query(SocialInsight).filter(SocialInsight.tenant_id == tenant_id).limit(50).all()
        
        # Micro-Espionagem (Dados específicos de concorrentes)
        web_intel = self.db.query(WebTrafficIntel).filter(WebTrafficIntel.tenant_id == tenant_id).all()
        competitor_insights = self.db.query(SocialInsight).filter(SocialInsight.tenant_id == tenant_id, SocialInsight.category == "Competitor Sniper").all()
        
        raw_comments = [insight.quote for insight in insights if insight.category != "Competitor Sniper"]
        transcripts = [asset.clean_content for asset in assets]
        
        micro_intel = []
        for wi in web_intel:
            micro_intel.append({
                "url": wi.competitor_url,
                "keywords": wi.top_keywords,
                "sales_page_promise": wi.sales_page_copy
            })
        for ci in competitor_insights:
            micro_intel.append({"competitor_fail": ci.quote})
        
        if not raw_comments:
            print("⚠️ Aviso: Nenhum comentário minerado encontrado. O Antropólogo vai operar com dados limitados.")
        if not micro_intel:
            print("⚠️ Aviso: Nenhum Micro Dado de concorrentes (Sniper) encontrado.")
        
        # 2. Antropólogo
        print("\n🧠 Fase 1: Análise Antropológica e Cultural")
        anthropologist_data = self.ai.run_pillar1_anthropologist(niche, raw_comments)
        print("✅ Antropólogo concluiu a análise do mercado.")

        # 3. Engenharia Reversa
        viral_formulas = []
        if transcripts:
            print("\n🔬 Fase 2: Autópsia Cognitiva de Peças Virais")
            viral_formulas.append(self.ai.run_cognitive_autopsy("Vídeo Top do Nicho", transcripts[0][:3000]))
            print("✅ Autópsia Cognitiva concluída.")

        # 4. Arquiteto de Brand
        print("\n🏛️ Fase 3: Arquitetura de Marca e Culto")
        weak_spots = {"weakness": briefing.scaling_bottlenecks}
        brand_book = self.ai.run_pillar2_brand_architect(niche, anthropologist_data, weak_spots)
        print("✅ Brand Architect concluiu a construção da categoria.")

        # 5. PRODUCT & OFFER ENGINEER
        print("\n🛠️ Fase 4: Engenharia de Produto (Oceano Azul / Matriz ERRC)")
        print(f"💡 Meta e Alvo do Cliente: {briefing.business_goal} | {briefing.target_audience_raw}")
        
        initial_product_idea = f"Produto Atual: {briefing.unique_value_proposition_raw}. Problema Atual: {briefing.current_challenges}. Gargalo: {briefing.scaling_bottlenecks}"
        refined_product = self.ai.run_pillar_product_engineer(initial_product_idea, anthropologist_data, micro_intel, viral_formulas)
        print(f"🎯 Novo Produto Desenhado: {refined_product.get('refined_product_name')}")
        print("✅ Engenheiro de Produto concluiu o redesenho da oferta.")

        # 6. Alquimista (Copy e VSL)
        print("\n💰 Fase 5: Alquimia de Conversão (Copywriting)")
        conversion_assets = self.ai.run_pillar6_alchemist_closer(refined_product, anthropologist_data, brand_book)
        print("✅ Alquimista concluiu a estrutura de Copy.")

        # 7. Estrategista Digital (Plano Macro)
        print("\n📈 Fase 6: Estrategista Digital (Plano de Ação)")
        metrics_history = briefing.funnel_metrics if briefing.funnel_metrics else {"leads": 0, "cac": 0, "ltv": 0}
        strategy_plan = self.ai.run_digital_strategist(briefing.business_goal, brand_book, metrics_history, "Sem dados históricos", viral_formulas)
        print("✅ Estrategista concluiu o Kanban.")
        
        print(f"\n=================================================================")
        print(f"🏁 FASE BASE (V1) CONCLUÍDA. INICIANDO O PADRÃO DE 8-DÍGITOS...")
        print(f"=================================================================\n")
        
        # Consolida V1
        draft_plan = {
            "1_anthropologist": anthropologist_data,
            "2_brand_book": brand_book,
            "3_product_engineering": refined_product,
            "4_copy_and_conversion": conversion_assets,
            "5_macro_strategy": strategy_plan
        }
        
        # 8. O Auditor Científico (Pilar 7)
        print("\n🔬 Fase 7: Auditoria Científica (Destruição do Plano V1)")
        reviewer_feedback = self.ai.run_pillar_scientific_reviewer(draft_plan)
        print("✅ Auditor emitiu o Laudo Crítico.")
        
        # 9. O Recalibrador (Pilar 8) - Primeira Passagem
        print("\n⚙️ Fase 8: Recalibração de Growth (Geração da V2)")
        v2_plan = self.ai.run_pillar_recalibrator(draft_plan, reviewer_feedback)
        print("✅ Recalibrador gerou a Versão 2.")
        
        # 10. Human-in-the-Loop (Simulação do Feedback do Gestor)
        print("\n👨‍💼 Fase 9: Injeção de Feedback Humano (O Gestor)")
        manager_simulated_feedback = "A promessa está boa, mas precisamos focar mais na redução de CAC e garantir que a VSL bata forte na objeção de 'falta de tempo' do lead."
        print(f"Feedback Injetado: '{manager_simulated_feedback}'")
        
        # 11. O Recalibrador (Pilar 8) - Passagem Final
        print("\n⚙️ Fase 10: Recalibração Final (Geração da V3 - Dossiê Definitivo)")
        final_plan = self.ai.run_pillar_recalibrator(v2_plan, reviewer_feedback, manager_simulated_feedback)
        print("✅ Recalibrador gerou a Versão 3 (Ouro).")

        os.makedirs("output_plans", exist_ok=True)
        
        # Salvando as versões para auditoria
        v1_path = f"output_plans/v1_draft_{niche.replace(' ', '_')}.json"
        audit_path = f"output_plans/v1_audit_report_{niche.replace(' ', '_')}.json"
        final_path = f"output_plans/v3_final_plan_{niche.replace(' ', '_')}.json"
        
        with open(v1_path, "w", encoding="utf-8") as f:
            json.dump(draft_plan, f, indent=4, ensure_ascii=False)
        with open(audit_path, "w", encoding="utf-8") as f:
            json.dump(reviewer_feedback, f, indent=4, ensure_ascii=False)
        with open(final_path, "w", encoding="utf-8") as f:
            json.dump(final_plan, f, indent=4, ensure_ascii=False)
            
        print(f"\n=================================================================")
        print(f"🏆 PIPELINE DE 8-DÍGITOS COMPLETADO COM SUCESSO!")
        print(f"V1 salva em: {v1_path}")
        print(f"Laudo do Auditor salvo em: {audit_path}")
        print(f"Dossiê Definitivo (V3) salvo em: {final_path}")
        print(f"=================================================================\n")
        return final_plan

if __name__ == "__main__":
    from database.models import Tenant
    
    orchestrator = MarketingPlanOrchestrator()
    tenant = orchestrator.db.query(Tenant).filter_by(name="Growth Masters LLC").first()
    
    if tenant:
        orchestrator.generate_full_plan(tenant.id)
    else:
        print("❌ Por favor, rode o script seed_real_client.py primeiro para cadastrar o cliente.")
