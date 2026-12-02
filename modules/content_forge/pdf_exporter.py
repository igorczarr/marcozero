import sys
import os
import json
from fpdf import FPDF
from dotenv import load_dotenv

if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

from sqlalchemy.orm import Session
from database.connection import SessionLocal, init_db
from database.models import Tenant, ContentPlan, ContentPiece, PersonaStudy

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUTPUT_DIR = os.path.join(BASE_DIR, "output", "content_plans")
DOSSIER_OUTPUT_DIR = os.path.join(BASE_DIR, "output", "prisma_dossiers")


def _safe_pdf_text(text: str, unicode_enabled: bool) -> str:
    val = str(text or "")
    if unicode_enabled:
        return val
    return val.encode("latin-1", "replace").decode("latin-1")


class ContentForgePDF(FPDF):
    """PDF Executivo com suporte Unicode via fonte TTF do sistema (e fallback seguro multiplataforma)."""

    def __init__(self, tenant_name: str, period_label: str, doc_header_title: str = "VRTICE — PLANO DE CONTEÚDO ESTRATÉGICO"):
        super().__init__()
        self.tenant_name = tenant_name
        self.period_label = period_label
        self.doc_header_title = doc_header_title
        self.unicode_enabled = False
        self._font_family = "Helvetica"

        if os.path.exists("C:/Windows/Fonts/arial.ttf") and os.path.exists("C:/Windows/Fonts/arialbd.ttf"):
            try:
                self.add_font("ArialUni", "", "C:/Windows/Fonts/arial.ttf", uni=True)
                self.add_font("ArialUni", "B", "C:/Windows/Fonts/arialbd.ttf", uni=True)
                if os.path.exists("C:/Windows/Fonts/ariali.ttf"):
                    self.add_font("ArialUni", "I", "C:/Windows/Fonts/ariali.ttf", uni=True)
                else:
                    self.add_font("ArialUni", "I", "C:/Windows/Fonts/arial.ttf", uni=True)
                self._font_family = "ArialUni"
                self.unicode_enabled = True
            except Exception:
                self._font_family = "Helvetica"
                self.unicode_enabled = False

    def _t(self, text: str) -> str:
        return _safe_pdf_text(text, self.unicode_enabled)

    def header(self):
        # Header escuro premium
        self.set_fill_color(20, 20, 20)
        self.rect(0, 0, 210, 25, 'F')

        self.set_font(self._font_family, "B", 14)
        self.set_text_color(255, 255, 255)
        self.set_xy(10, 8)
        self.cell(0, 10, self._t(self.doc_header_title), ln=False, align="L")

        self.set_font(self._font_family, "I", 9)
        self.set_text_color(200, 200, 200)
        self.set_xy(10, 8)
        self.cell(0, 10, self._t(f"{self.tenant_name} | {self.period_label}"), ln=False, align="R")

        self.set_y(30)

    def footer(self):
        self.set_y(-15)
        self.set_font(self._font_family, "I", 8)
        self.set_text_color(150, 150, 150)
        self.cell(0, 10, self._t(f"Marco Zero · Inteligência Soberana | Página {self.page_no()}/{{nb}}"), align="C")

    def section_title(self, title):
        self.set_font(self._font_family, "B", 13)
        self.set_text_color(30, 30, 30)
        self.set_fill_color(240, 245, 250)
        self.multi_cell(0, 9, self._t(f"  {title}"), fill=True)
        self.ln(3)

    def section_subtitle(self, subtitle):
        self.set_font(self._font_family, "B", 11)
        self.set_text_color(60, 60, 60)
        self.cell(0, 8, self._t(subtitle), new_x="LMARGIN", new_y="NEXT")
        self.ln(2)

    def body_text(self, text):
        self.set_font(self._font_family, "", 10)
        self.set_text_color(40, 40, 40)
        self.multi_cell(0, 6, self._t(text))
        self.ln(3)

    def highlight_box(self, text, box_type="info"):
        self.set_font(self._font_family, "B", 9.5)
        if box_type == "success":
            self.set_text_color(0, 80, 0)
            self.set_fill_color(230, 255, 230)
        elif box_type == "warning":
            self.set_text_color(120, 80, 0)
            self.set_fill_color(255, 250, 230)
        else:
            self.set_text_color(0, 60, 120)
            self.set_fill_color(230, 245, 255)

        self.multi_cell(0, 6.5, self._t(text), fill=True)
        self.ln(3)

class ContentPlanPDFExporter:
    """O Publisher (Fase 5)."""
    def __init__(self):
        self.db = SessionLocal()

    def export_monthly_plan(self, tenant_id: int, plan_id: int) -> str:
        """Gera o PDF com a estratégia e as peças forjadas."""
        print(f"\n[EXPORTER] ========================================================")
        print(f"[EXPORTER] COMPILANDO PDF VRTICE - Plano {plan_id}")
        print(f"[EXPORTER] ========================================================\n")
        
        tenant = self.db.query(Tenant).filter(Tenant.id == tenant_id).first()
        plan = self.db.query(ContentPlan).filter(ContentPlan.id == plan_id).first()
        pieces = self.db.query(ContentPiece).filter(ContentPiece.plan_id == plan_id).order_by(ContentPiece.id).all()
        
        if not tenant or not plan:
            print("    ❌ Tenant ou Plano não encontrado.")
            return None
            
        pdf = ContentForgePDF(tenant_name=tenant.name, period_label=plan.period_label)
        pdf.alias_nb_pages()
        
        # --- CAPA E ESTRATÉGIA ---
        pdf.add_page()
        pdf.set_y(50)
        pdf.set_font("ArialUni", "B", 24)
        pdf.set_text_color(20, 20, 20)
        pdf.cell(0, 15, "DOSSIÊ DE CONTEÚDO", align="C", new_x="LMARGIN", new_y="NEXT")
        
        pdf.set_font("ArialUni", "", 14)
        pdf.set_text_color(100, 100, 100)
        pdf.cell(0, 10, f"Versão {plan.version} | Operação Orgânica", align="C", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(30)
        
        # 1. Visão Estratégica
        pdf.section_title("1. Visão Estratégica e Metas")
        goals = plan.strategic_goals
        pdf.body_text(f"🎯 Objetivo Principal: {goals.get('primary', 'N/A')}")
        pdf.body_text(f"🎯 Objetivo Secundário: {goals.get('secondary', 'N/A')}")
        pdf.highlight_box(f"Métricas Alvo: {goals.get('target_metrics', 'N/A')}", "success")
        
        pdf.section_subtitle("Justificativa da Inteligência Artificial (CMO)")
        pdf.body_text(plan.ai_reasoning)
        
        # 2. Pilares e Formatos
        pdf.add_page()
        pdf.section_title("2. Arquitetura de Formatos e Pilares")
        
        dist = plan.format_distribution
        pdf.highlight_box(f"Distribuição de Formato: Reels ({dist.get('reel')}%) | Carrossel ({dist.get('carousel')}%) | Estático ({dist.get('static')}%)")
        
        for pilar in plan.content_pillars:
            pdf.section_subtitle(f"Pilar: {pilar.get('name')}")
            pdf.body_text(f"Descrição: {pilar.get('description')}\nPeso: {pilar.get('weight')}")
            
        # 3. Retroanálise (se houver)
        if plan.performance_review and plan.performance_review != "Sem histórico anterior.":
            pdf.section_title("3. Retroanálise do Ciclo Anterior")
            pdf.body_text(json.dumps(plan.performance_review, ensure_ascii=False, indent=2))
        
        # --- PEÇAS DE CONTEÚDO ---
        pdf.add_page()
        pdf.section_title("4. Arsenal de Conteúdo (Peças Prontas)")
        
        if not pieces:
            pdf.body_text("As peças de conteúdo ainda não foram forjadas para este plano.")
        else:
            for idx, piece in enumerate(pieces, 1):
                # Quebrar página se não for a primeira peça para manter organização
                if idx > 1:
                    pdf.add_page()
                    
                pdf.section_subtitle(f"PEÇA #{idx} | {piece.title}")
                pdf.highlight_box(f"Formato: {piece.format_type.upper()} | Pilar: {piece.content_pillar} | Meta: {piece.engagement_target.upper()}", "info")
                
                pdf.set_font("ArialUni", "B", 10)
                pdf.cell(0, 6, "GANCHO (Primeiros 3 Segundos):", new_x="LMARGIN", new_y="NEXT")
                pdf.set_font("ArialUni", "", 10)
                pdf.multi_cell(0, 6, piece.hook)
                pdf.ln(3)
                
                pdf.set_font("ArialUni", "B", 10)
                pdf.cell(0, 6, "ROTEIRO / TEXTO DAS IMAGENS:", new_x="LMARGIN", new_y="NEXT")
                pdf.set_font("ArialUni", "", 10)
                pdf.multi_cell(0, 6, piece.full_script)
                pdf.ln(3)
                
                pdf.set_font("ArialUni", "B", 10)
                pdf.cell(0, 6, "CALL TO ACTION (CTA):", new_x="LMARGIN", new_y="NEXT")
                pdf.set_font("ArialUni", "", 10)
                pdf.multi_cell(0, 6, piece.cta)
                pdf.ln(5)
                
                # Bloco de Legenda Destacado
                pdf.set_fill_color(245, 245, 245)
                pdf.set_font("ArialUni", "B", 10)
                pdf.cell(0, 8, " LEGENDA PARA PUBLICAÇÃO", fill=True, new_x="LMARGIN", new_y="NEXT")
                pdf.set_font("ArialUni", "", 9)
                pdf.multi_cell(0, 5, piece.caption, fill=True)
                pdf.multi_cell(0, 5, " ".join(piece.hashtags), fill=True)
                
                pdf.ln(2)
                # Tracking code info
                pdf.set_text_color(150, 50, 50)
                pdf.set_font(pdf._font_family, "I", 8)
                pdf.multi_cell(0, 5, pdf._t(f"Código de Rastreamento (Não alterar a 1ª linha): {piece.tracking_first_line}"))
                pdf.set_text_color(40, 40, 40) # Reseta cor

        # Anexa Anexo H se houver estudo PRISMA concluído para o tenant
        latest_study = (
            self.db.query(PersonaStudy)
            .filter(PersonaStudy.tenant_id == tenant_id, PersonaStudy.status == "complete")
            .order_by(PersonaStudy.id.desc())
            .first()
        )
        if latest_study and isinstance(latest_study.synthesis_result, dict):
            syn_st = latest_study.synthesis_result
            _append_annex_h_to_fpdf(
                pdf,
                syn_st.get("annex_h") or {},
                latest_study.confidence_report or syn_st.get("confidence_report") or {},
                syn_st.get("claims") or [],
            )

        # Salvar
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        safe_name = tenant.name.replace(" ", "_").lower()
        pdf_filename = f"plano_conteudo_{safe_name}_{plan.period_label}.pdf"
        pdf_path = os.path.join(OUTPUT_DIR, pdf_filename)
        
        pdf.output(pdf_path)
        print(f"    ✅ PDF exportado com sucesso em: {pdf_path}")
        print(f"\n[EXPORTER] ========================================================")
        print(f"[EXPORTER] EXPORTAÇÃO CONCLUÍDA")
        print(f"[EXPORTER] ========================================================\n")
        
        return pdf_path

    def fechar_conexao(self):
        self.db.close()


def _append_annex_h_to_fpdf(pdf: ContentForgePDF, annex_h: dict, conf_rep: dict, claims: list) -> None:
    pdf.add_page()
    pdf.section_title("Anexo H — Método, Validação Científica e Red Team")

    hc = (annex_h or {}).get("human_curation") or {}
    curation_status = hc.get("status") or conf_rep.get("human_review_status") or "automated"
    if curation_status == "curated_verified":
        pdf.highlight_box(
            f"CURADORIA HUMANA ESPECIALISTA VERIFICADA por {hc.get('curated_by') or 'Estrategista'}",
            "success",
        )
    else:
        pdf.highlight_box(f"Status de Revisão: {curation_status}", "info")

    sample_cov = (annex_h or {}).get("sample_and_coverage") or {}
    ev_cnt = sample_cov.get("evidence_count") or conf_rep.get("evidence_count", 0)
    src_cnt = sample_cov.get("independent_sources_count") or conf_rep.get("independent_sources_count", 0)
    pdf.body_text(
        f"Amostra Empírica: {ev_cnt} sinais auditados em {src_cnt} fontes independentes "
        f"(cobertura operacional: {round(float(sample_cov.get('collector_coverage') or conf_rep.get('collector_coverage') or 0) * 100, 1)}%)."
    )

    gates = (annex_h or {}).get("gates_table") or []
    if gates:
        pdf.section_subtitle("Indicadores Científicos de Confiança (PRISMA v3)")
        for g in gates:
            badge = "APROVADO" if g.get("passed") else "ATENÇÃO"
            pdf.body_text(
                f"• {g.get('metric')}: {g.get('measured')} (Meta: {g.get('target')}) -> [{badge}]"
            )
    else:
        pdf.body_text(
            f"• Split-Half: {conf_rep.get('split_half')} | Krippendorff alpha: {conf_rep.get('krippendorff_alpha')} | "
            f"Backtest AUC: {conf_rep.get('backtest_auc')}"
        )

    if claims:
        pdf.section_subtitle("Ledger Auditado de Claims & Sobrevivência Red Team")
        for c in claims[:15]:
            pdf.body_text(
                f"[{c.get('code')}] ({c.get('status')} | conf={round(float(c.get('confidence') or 0)*100)}% | "
                f"Red Team={c.get('red_team_status')}): {c.get('text')}"
            )

    lims = (annex_h or {}).get("declared_limitations") or conf_rep.get("limitations") or []
    if lims:
        pdf.section_subtitle("Limitações Declaradas & Transparência Epistêmica")
        for lm in lims:
            pdf.body_text(f"- {lm}")


def export_prisma_dossier_pdf(
    study_id: int,
    *,
    db: Session | None = None,
    output_dir: str | None = None,
    white_label_name: str | None = None,
) -> str:
    """
    Exporta o Dossiê Executivo PRISMA v3 em arquivo `.pdf` binário completo incluindo
    obrigatoriamente o **Anexo H (Método, Validação Científica, Red Team e Limitações)**.
    """
    owns_session = db is None
    sess = db or SessionLocal()
    try:
        study = sess.query(PersonaStudy).filter(PersonaStudy.id == study_id).first()
        if not study or not isinstance(study.synthesis_result, dict):
            raise ValueError(f"Estudo PRISMA #{study_id} não encontrado ou ainda não concluído.")

        tenant = sess.query(Tenant).filter(Tenant.id == study.tenant_id).first()
        t_name = tenant.name if tenant else (study.owner_name or "Cliente")
        syn = study.synthesis_result
        depth = (study.depth_tier or (study.platforms_config or {}).get("depth") or "essencial").upper()
        header_lbl = (
            f"{white_label_name.upper()} — DOSSIÊ ESTRATÉGICO"
            if white_label_name
            else "MARCO ZERO · DOSSIÊ PRISMA v3"
        )

        pdf = ContentForgePDF(
            tenant_name=t_name,
            period_label=f"Estudo #{study.id} · {depth}",
            doc_header_title=header_lbl,
        )
        pdf.alias_nb_pages()

        # Capa e Sumário de Decisões
        pdf.add_page()
        pdf.section_title(f"1. Sumário Executivo — {study.study_name or t_name}")
        fp = syn.get("fase_p") or {}
        fs = syn.get("fase_s") or {}
        fm = syn.get("fase_m") or {}
        fa = syn.get("fase_a") or {}
        pdf.body_text(f"Gargalo Comercial Diagnosticado: {fp.get('commercial_bottleneck', 'N/A')}")
        pos0 = (fs.get("positioning_options") or [{}])[0]
        if isinstance(pos0, dict) and pos0.get("thesis"):
            pdf.highlight_box(f"Tese Recomendada: {pos0.get('thesis')}", "success")
        vp = (fm.get("verbal_system") or {}).get("value_proposition")
        if vp:
            pdf.body_text(f"Proposta de Valor: {vp}")

        # Persona, Mercado & Marca
        pdf.section_title("2. Persona Profunda, Oceano Azul & Brand Guard")
        p_v2 = syn.get("persona") or {}
        lex_terms = [str(x.get("term")) for x in (p_v2.get("lexicon") or [])[:10] if isinstance(x, dict) and x.get("term")]
        if lex_terms:
            pdf.body_text(f"Léxico Distintivo (Monroe Log-Odds): {', '.join(lex_terms)}")
        m_v2 = syn.get("market") or {}
        for ws in (m_v2.get("white_spaces") or [])[:3]:
            if isinstance(ws, dict):
                pdf.body_text(f"• White-Space [{ws.get('code')}]: {ws.get('title')} — {ws.get('blue_ocean_angle')}")
        b_sys = syn.get("brand_system") or {}
        if b_sys.get("primary_archetype"):
            pdf.body_text(
                f"Arquétipo de Marca: {b_sys.get('primary_archetype')} | Guardrail: {b_sys.get('regulatory_body', 'CONAR')}"
            )

        # Plano de 90 Dias
        pdf.section_title("3. Plano Acionável de 90 Dias")
        roadmap = fa.get("roadmap") or {}
        for mk in ("mes_1", "mes_2", "mes_3"):
            m_blk = roadmap.get(mk) or {}
            if m_blk.get("focus"):
                pdf.section_subtitle(str(m_blk.get("focus")))
                pdf.body_text(f"KPI Alvo: {m_blk.get('expected_kpi', '')}")

        # Anexo H Obrigatório
        annex_h = syn.get("annex_h") if isinstance(syn.get("annex_h"), dict) else {}
        conf_rep = study.confidence_report or syn.get("confidence_report") or {}
        claims = syn.get("claims") if isinstance(syn.get("claims"), list) else []
        _append_annex_h_to_fpdf(pdf, annex_h, conf_rep, claims)

        target_dir = output_dir or DOSSIER_OUTPUT_DIR
        os.makedirs(target_dir, exist_ok=True)
        out_path = os.path.join(target_dir, f"dossie_prisma_study_{study.id}.pdf")
        pdf.output(out_path)
        return out_path
    finally:
        if owns_session:
            sess.close()

if __name__ == "__main__":
    load_dotenv()
    try:
        init_db()
    except Exception as e:
        pass
    
    exporter = ContentPlanPDFExporter()
    session = SessionLocal()
    last_plan = session.query(ContentPlan).filter(ContentPlan.tenant_id == 1).order_by(ContentPlan.id.desc()).first()
    session.close()
    
    if last_plan:
        exporter.export_monthly_plan(tenant_id=1, plan_id=last_plan.id)
    exporter.fechar_conexao()
