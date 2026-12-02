# modules/workers/worker_digital_strategist.py
import os
import sys
import json
from fpdf import FPDF
from dotenv import load_dotenv

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from database.connection import SessionLocal, init_db
from database.models import BrandDossier
from modules.analytics.ai_engine import AIEngine

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

class StrategyPDF(FPDF):
    """PDF formatter for the Social Media Strategy."""
    def __init__(self):
        super().__init__()
        self.add_font("ArialUni", "", "C:/Windows/Fonts/arial.ttf", uni=True)
        self.add_font("ArialUni", "B", "C:/Windows/Fonts/arialbd.ttf", uni=True)
        self.add_font("ArialUni", "I", "C:/Windows/Fonts/ariali.ttf", uni=True)

    def header(self):
        self.set_font("ArialUni", "B", 16)
        self.set_text_color(30, 30, 30)
        self.cell(0, 12, "Estratégia de Social Media — Autoridade 8 Dígitos", new_x="LMARGIN", new_y="NEXT", align="C")
        self.set_font("ArialUni", "I", 9)
        self.set_text_color(120, 120, 120)
        self.cell(0, 6, "Kotler | Eugene Schwartz | Gary Vaynerchuk", new_x="LMARGIN", new_y="NEXT", align="C")
        self.ln(6)
        self.set_draw_color(200, 200, 200)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(4)

    def footer(self):
        self.set_y(-15)
        self.set_font("ArialUni", "I", 8)
        self.set_text_color(150, 150, 150)
        self.cell(0, 10, f"Página {self.page_no()}/{{nb}}", align="C")

    def section_title(self, title):
        self.set_font("ArialUni", "B", 14)
        self.set_text_color(20, 60, 120)
        self.set_fill_color(230, 240, 255)
        self.multi_cell(0, 10, title, fill=True)
        self.ln(3)

    def section_subtitle(self, subtitle):
        self.set_font("ArialUni", "B", 11)
        self.set_text_color(60, 60, 60)
        self.cell(0, 8, subtitle, new_x="LMARGIN", new_y="NEXT")
        self.ln(2)

    def body_text(self, text):
        self.set_font("ArialUni", "", 10)
        self.set_text_color(40, 40, 40)
        self.multi_cell(0, 6, text)
        self.ln(4)

class DigitalStrategistWorker:
    """
    O ESTRATEGISTA DIGITAL MESTRE (SOCIAL MEDIA).
    Baseado em Kotler, Schwartz e Gary V.
    """
    def __init__(self, openai_api_key: str = None):
        self.db = SessionLocal()
        self.ai = AIEngine()
        
        if openai_api_key:
            os.environ["OPENAI_API_KEY"] = openai_api_key

    def _read_campaign_file(self):
        filepath = os.path.join(OUTPUT_DIR, "campanha_conteudo_refinada.txt")
        if not os.path.exists(filepath):
            print("⚠️ Campanha refinada não encontrada. Execute o Copy Chief antes.")
            return ""
        with open(filepath, "r", encoding="utf-8") as f:
            return f.read()

    def build_and_deploy_strategy(self, tenant_id: int):
        print(f"\n[ESTRATEGISTA] ========================================================")
        print(f"[ESTRATEGISTA] INICIANDO O ESTRATEGISTA DE SOCIAL MEDIA (Tenant {tenant_id})")
        print(f"[ESTRATEGISTA] ========================================================\n")

        # 1. Load Context
        dossier = self.db.query(BrandDossier).filter(BrandDossier.tenant_id == tenant_id).first()
        if not dossier:
            print("❌ Dossiê de Marca não encontrado.")
            return

        brand_data = {
            "persona": dossier.persona_profile or {},
            "cult": dossier.cult_branding or {},
            "blue_ocean": dossier.errc_matrix or {}
        }
        
        campaign_text = self._read_campaign_file()
        if not campaign_text:
            return
            
        print("    🧠 Lendo a Campanha Base e o Dossiê da Marca...")
        print("    ⏳ Estrategista está formulando o plano de conteúdo social...")

        # 2. Generate AI Strategy
        try:
            strategy_json = self.ai.run_social_content_strategist(
                campaign_text=campaign_text,
                brand_dossier=brand_data
            )
            
            if not strategy_json:
                print("    ❌ Falha na geração da estratégia.")
                return
                
            print("    ✅ Estratégia de Conteúdo formulada com sucesso!")
            
            # 3. Export to PDF
            pdf = StrategyPDF()
            pdf.alias_nb_pages()
            
            core = strategy_json.get("strategy_core", {})
            pillars = strategy_json.get("content_pillars", [])
            calendar = strategy_json.get("editorial_calendar_first_week", [])
            
            # Página 1: Core Strategy
            pdf.add_page()
            pdf.section_title("1. Estratégia Base (Core Strategy)")
            pdf.section_subtitle("Philip Kotler: Marketing de Comunidade")
            pdf.body_text(core.get("kotler_community_value", ""))
            
            pdf.section_subtitle("Gary Vaynerchuk: Jab vs. Right Hook")
            pdf.body_text(core.get("garyv_jab_hook_ratio", ""))
            
            pdf.section_subtitle("Eugene Schwartz: Mapeamento de Funil")
            funnel = core.get("schwartz_funnel_mapping", {})
            pdf.body_text(f"TOFU (Topo): {funnel.get('tofu_unaware_problem', '')}")
            pdf.body_text(f"MOFU (Meio): {funnel.get('mofu_solution_product', '')}")
            pdf.body_text(f"BOFU (Fundo): {funnel.get('bofu_most_aware', '')}")
            
            # Página 2: Pilares
            pdf.add_page()
            pdf.section_title("2. Pilares de Conteúdo (Content Pillars)")
            for p in pillars:
                pdf.section_subtitle(f"{p.get('name')} [{p.get('funnel_stage')}]")
                pdf.body_text(f"Formato Ideal: {p.get('format')}\nDescrição: {p.get('description')}")
                
            # Página 3: Calendário
            pdf.add_page()
            pdf.section_title("3. Calendário Editorial (Semana 1)")
            for d in calendar:
                pdf.section_subtitle(f"{d.get('day')} — {d.get('type')}")
                pdf.body_text(f"Formato: {d.get('post_format')}\nGancho (Hook): {d.get('hook_idea')}\nLegenda: {d.get('caption_summary')}\nCTA: {d.get('call_to_action')}")
                
            # Save PDF
            pdf_path = os.path.join(OUTPUT_DIR, "estrategia_social_media.pdf")
            pdf.output(pdf_path)
            print(f"\n    [FINALIZADO] PDF Estratégico salvo em: {pdf_path}")
            
            # Save JSON for programmatic access
            json_path = os.path.join(OUTPUT_DIR, "estrategia_social_media.json")
            with open(json_path, "w", encoding="utf-8") as f:
                json.dump(strategy_json, f, ensure_ascii=False, indent=2)
            
        except Exception as e:
            print(f"    ❌ Erro crítico no Estrategista Digital: {e}")
        finally:
            self.db.close()

if __name__ == "__main__":
    load_dotenv()
    init_db()
    worker = DigitalStrategistWorker()
    worker.build_and_deploy_strategy(tenant_id=21) # Note: tenant_id was 21 in previous worker call
