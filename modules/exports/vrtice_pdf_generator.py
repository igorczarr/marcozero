"""
VRTICE PDF Generator v2.0
=========================
Gera relatorios executivos premium com a identidade visual VRTICE.
Paleta: Gold #d4af37, Dark Matter #0A0A0A, Abhaya Libre + Montserrat
"""
import os
import sys
import json

if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)

from dotenv import load_dotenv
from fpdf import FPDF
from database.connection import SessionLocal, init_db
from database.models import Tenant, BrandDossier, AudienceIntel, ContentPlan, ContentPiece

# ── VRTICE Brand Palette ──
PRIMARY_GOLD = (212, 175, 55)     # #d4af37
GOLD_LIGHT = (235, 208, 116)      # #ebd074
GOLD_DARK = (153, 122, 21)        # #997a15
BG_DARK = (10, 10, 10)            # #0A0A0A
SURFACE = (20, 20, 20)            # #141414
TEXT_PRIMARY = (248, 249, 250)     # #F8F9FA
TEXT_MUTED = (156, 163, 175)      # #9CA3AF
SUCCESS_GREEN = (16, 185, 129)    # #10B981


class VrticePDF(FPDF):
    """PDF com estética VRTICE: fundo escuro, acentos dourados, tipografia premium."""

    def __init__(self):
        super().__init__()
        self.add_font("ArialUni", "", "C:/Windows/Fonts/arial.ttf", uni=True)
        self.add_font("ArialUni", "B", "C:/Windows/Fonts/arialbd.ttf", uni=True)
        self.add_font("ArialUni", "I", "C:/Windows/Fonts/ariali.ttf", uni=True)
        self.set_auto_page_break(auto=True, margin=20)

    def _dark_bg(self):
        self.set_fill_color(*SURFACE)
        self.rect(0, 0, 210, 297, 'F')

    def header(self):
        self._dark_bg()
        self.set_font("ArialUni", "B", 9)
        self.set_text_color(*PRIMARY_GOLD)
        self.cell(0, 8, "VRTICE  |  GROWTH OPERATING SYSTEM", new_x="LMARGIN", new_y="NEXT", align="L")
        self.set_draw_color(*PRIMARY_GOLD)
        self.set_line_width(0.5)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(6)

    def footer(self):
        self.set_y(-15)
        self.set_font("ArialUni", "I", 7)
        self.set_text_color(*TEXT_MUTED)
        self.cell(0, 10, f"Pagina {self.page_no()}/{{nb}}  |  Documento Confidencial  |  VRTICE", align="C")

    def section_title(self, title):
        self.ln(4)
        self.set_font("ArialUni", "B", 14)
        self.set_text_color(*PRIMARY_GOLD)
        self.cell(0, 10, title, new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(*GOLD_DARK)
        self.set_line_width(0.3)
        self.line(10, self.get_y(), 120, self.get_y())
        self.ln(4)

    def body_text(self, text, style=""):
        self.set_font("ArialUni", style, 10)
        self.set_text_color(*TEXT_PRIMARY)
        safe_text = str(text) if text else ""
        self.multi_cell(0, 5.5, safe_text)
        self.ln(2)

    def muted_text(self, text):
        self.set_font("ArialUni", "I", 9)
        self.set_text_color(*TEXT_MUTED)
        self.multi_cell(0, 5, str(text) if text else "")
        self.ln(2)

    def highlight_box(self, text):
        self.set_font("ArialUni", "B", 10)
        self.set_text_color(0, 0, 0)
        self.set_fill_color(*GOLD_LIGHT)
        self.multi_cell(0, 6.5, str(text) if text else "", fill=True)
        self.ln(3)

    def divider(self):
        self.ln(3)
        self.set_draw_color(*GOLD_DARK)
        self.set_line_width(0.15)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(5)

    def label_value(self, label, value):
        self.set_font("ArialUni", "B", 10)
        self.set_text_color(*PRIMARY_GOLD)
        self.cell(45, 6, f"{label}:", new_x="END")
        self.set_font("ArialUni", "", 10)
        self.set_text_color(*TEXT_PRIMARY)
        self.multi_cell(0, 6, str(value) if value else "N/A")
        self.ln(1)


class VrticeReportGenerator:
    """Gerador de relatorios executivos VRTICE."""

    def __init__(self, db=None):
        self.db = db or SessionLocal()
        self._owns_db = db is None

    def close(self):
        if self._owns_db:
            self.db.close()

    def generate_monthly_report(self, tenant_id: int, period_label: str):
        tenant = self.db.query(Tenant).filter_by(id=tenant_id).first()
        if not tenant:
            print(f"  Tenant {tenant_id} nao encontrado.")
            return None

        dossier = self.db.query(BrandDossier).filter_by(tenant_id=tenant_id).first()
        
        # Buscar planos por periodo
        month_plan = self.db.query(ContentPlan).filter_by(
            tenant_id=tenant_id, period_type="month", period_label=period_label
        ).first()
        semester_plan = self.db.query(ContentPlan).filter_by(
            tenant_id=tenant_id, period_type="semester"
        ).order_by(ContentPlan.created_at.desc()).first()
        quarter_plan = self.db.query(ContentPlan).filter_by(
            tenant_id=tenant_id, period_type="quarter"
        ).order_by(ContentPlan.created_at.desc()).first()

        intel_records = self.db.query(AudienceIntel).filter_by(tenant_id=tenant_id).all()
        
        pieces = []
        if month_plan:
            pieces = self.db.query(ContentPiece).filter_by(plan_id=month_plan.id).all()

        # ── Construir PDF ──
        pdf = VrticePDF()
        pdf.alias_nb_pages()

        # ═══ CAPA ═══
        pdf.add_page()
        pdf.ln(60)
        pdf.set_font("ArialUni", "B", 28)
        pdf.set_text_color(*PRIMARY_GOLD)
        pdf.cell(0, 15, "PLANO ESTRATEGICO", align="C", new_x="LMARGIN", new_y="NEXT")
        pdf.cell(0, 15, "DE CONTEUDO", align="C", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(8)
        pdf.set_font("ArialUni", "", 16)
        pdf.set_text_color(*TEXT_PRIMARY)
        pdf.cell(0, 10, tenant.name, align="C", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(4)
        pdf.set_font("ArialUni", "I", 13)
        pdf.set_text_color(*TEXT_MUTED)
        pdf.cell(0, 10, f"Periodo: {period_label}", align="C", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(20)
        pdf.set_draw_color(*PRIMARY_GOLD)
        pdf.set_line_width(1)
        pdf.line(60, pdf.get_y(), 150, pdf.get_y())

        # ═══ SECAO 1: ESTRATEGIA ═══
        pdf.add_page()
        pdf.section_title("1. ESTRATEGIA SEMESTRAL E TRIMESTRAL")

        if semester_plan:
            pdf.body_text("Metas do Semestre:", style="B")
            goals = semester_plan.strategic_goals
            if isinstance(goals, list):
                for g in goals:
                    pdf.body_text(f"  - {g}")
            elif isinstance(goals, dict):
                for k, v in goals.items():
                    pdf.body_text(f"  {k}: {v}")
            else:
                pdf.body_text(str(goals))
            pdf.ln(3)
            pdf.body_text("Pilares de Conteudo:", style="B")
            pillars = semester_plan.content_pillars
            if isinstance(pillars, list):
                for p in pillars:
                    if isinstance(p, dict):
                        pdf.body_text(f"  - {p.get('name', p.get('pillar', str(p)))}")
                    else:
                        pdf.body_text(f"  - {p}")
            elif isinstance(pillars, dict):
                for k, v in pillars.items():
                    pdf.body_text(f"  {k}: {v}")
        else:
            pdf.muted_text("Plano semestral ainda nao gerado.")

        pdf.divider()

        if quarter_plan:
            pdf.body_text("Metas do Trimestre:", style="B")
            goals = quarter_plan.strategic_goals
            if isinstance(goals, list):
                for g in goals:
                    pdf.body_text(f"  - {g}")
            elif isinstance(goals, dict):
                for k, v in goals.items():
                    pdf.body_text(f"  {k}: {v}")
        else:
            pdf.muted_text("Plano trimestral ainda nao gerado.")

        # ═══ SECAO 2: INTELIGENCIA DE AUDIENCIA ═══
        pdf.add_page()
        pdf.section_title("2. INTELIGENCIA DE AUDIENCIA")

        categories = {
            "youtube_viral": "Conteudos Virais (YouTube)",
            "trending": "Trending Topics",
            "psychology": "Psicologia da Persona (Medos/Sonhos/Crencas)",
            "cultural_ref": "Referencias Culturais (Series/Filmes/Marcas)",
            "competitor_viral": "Conteudos de Concorrentes"
        }

        for intel_type, label in categories.items():
            records = [r for r in intel_records if r.intel_type == intel_type]
            if records:
                pdf.body_text(f"{label}:", style="B")
                for r in records[:8]:
                    pdf.label_value(r.topic, r.description)
                pdf.divider()

        if not intel_records:
            pdf.muted_text("Nenhuma inteligencia de audiencia registrada para este tenant.")

        # ═══ SECAO 3: CALENDARIO EDITORIAL ═══
        pdf.add_page()
        pdf.section_title("3. CALENDARIO EDITORIAL DO MES")

        if month_plan and month_plan.editorial_calendar:
            calendar = month_plan.editorial_calendar
            if isinstance(calendar, list):
                for i, slot in enumerate(calendar, 1):
                    if isinstance(slot, dict):
                        pdf.set_font("ArialUni", "B", 10)
                        pdf.set_text_color(*GOLD_LIGHT)
                        date_str = slot.get("date", f"Slot {i}")
                        fmt = slot.get("format_type", slot.get("format", "N/A"))
                        pdf.cell(0, 6, f"[{date_str}] {fmt.upper()}", new_x="LMARGIN", new_y="NEXT")
                        pdf.set_font("ArialUni", "", 9)
                        pdf.set_text_color(*TEXT_PRIMARY)
                        topic = slot.get("topic_suggestion", slot.get("topic", ""))
                        pillar = slot.get("content_pillar", "")
                        pdf.cell(0, 5, f"  Pilar: {pillar}  |  Tema: {topic}", new_x="LMARGIN", new_y="NEXT")
                        pdf.ln(2)
            elif isinstance(calendar, dict):
                for key, val in calendar.items():
                    pdf.label_value(key, str(val))
        else:
            pdf.muted_text("Calendario editorial ainda nao gerado para este periodo.")

        # ═══ SECAO 4: PECAS DE CONTEUDO ═══
        if pieces:
            pdf.add_page()
            pdf.section_title(f"4. PECAS DE CONTEUDO ({len(pieces)} pecas)")

            for i, piece in enumerate(pieces, 1):
                pdf.set_font("ArialUni", "B", 11)
                pdf.set_text_color(*PRIMARY_GOLD)
                pdf.cell(0, 7, f"Peca #{i}: {piece.format_type.upper()} — {piece.title}", new_x="LMARGIN", new_y="NEXT")
                pdf.ln(2)

                if piece.hook:
                    pdf.body_text("Gancho (Hook):", style="B")
                    pdf.highlight_box(piece.hook)

                if piece.full_script:
                    pdf.body_text("Roteiro Completo:", style="B")
                    pdf.body_text(piece.full_script)

                if piece.caption:
                    pdf.body_text("Legenda:", style="B")
                    pdf.body_text(piece.caption)

                if piece.hashtags:
                    tags = piece.hashtags
                    if isinstance(tags, list):
                        tags = " ".join(tags)
                    pdf.body_text("Hashtags:", style="B")
                    pdf.muted_text(str(tags))

                if piece.cta:
                    pdf.body_text("Call to Action:", style="B")
                    pdf.highlight_box(piece.cta)

                pdf.divider()

        # ── Salvar ──
        output_dir = os.path.join(BASE_DIR, "output")
        os.makedirs(output_dir, exist_ok=True)
        safe_name = tenant.name.replace(" ", "_").replace("[", "").replace("]", "")
        filename = f"VRTICE_Plano_{safe_name}_{period_label}.pdf"
        filepath = os.path.join(output_dir, filename)
        pdf.output(filepath)
        print(f"  [PDF] Relatorio salvo: {filepath}")
        return filepath


if __name__ == "__main__":
    load_dotenv()
    init_db()
    db = SessionLocal()
    generator = VrticeReportGenerator(db)
    generator.generate_monthly_report(4, "2026-08")
    db.close()
