# modules/exports/persona_pdf_engine.py
"""
VRTICE Persona PDF Engine v7.0 (Sovereign Full-Bleed Editorial Edition)
=============================================================================
Gerador de Relatórios em PDF para Apresentação ao Cliente Final.
Formato Vertical (Retrato), Design Editorial Premium.
Imagens em página inteira com textura de grain (analógico) e tipografia sobreposta.
"""
import os
import sys
import json
from typing import Optional, Dict, Any, List
from datetime import datetime
from fpdf import FPDF
from PIL import Image, ImageChops, ImageEnhance

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)

from modules.exports.humanizer_lexicon import sanitize_for_pdf

# ── VRTICE Brand Palette ──
ONYX_BLACK = (10, 10, 10)
IMPERIAL_NAVY = (20, 29, 54)
SURFACE_NAVY = (27, 38, 59)
EXECUTIVE_BROWN = (59, 40, 27)
ROYAL_GOLD = (197, 160, 89)
GOLD_LIGHT = (235, 208, 116)
PEARL_CREAM = (244, 241, 234)
TEXT_MUTED = (160, 165, 175)

LOGO_FULL_PATH = os.path.join(BASE_DIR, "assets", "vrtice_logo.png")
SYMBOL_PATH = os.path.join(BASE_DIR, "assets", "vrtice_symbol.png")
GALERIA_DIR = os.path.join(BASE_DIR, "Galeria")
CACHE_DIR = os.path.join(BASE_DIR, "output", "covers_cache")

def prepare_cover_image(base_img_path, grain_path, output_path):
    """
    Recorta a imagem para proporção horizontal (297:210), adiciona o grain,
    e escurece a imagem para permitir a leitura do texto.
    """
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    if os.path.exists(output_path):
        return output_path
        
    try:
        base_img = Image.open(base_img_path).convert("RGBA")
        # Target aspect ratio: 297/210 = 1.414
        target_aspect = 210.0 / 297.0
        w, h = base_img.size
        img_aspect = w / h
        
        if img_aspect > target_aspect:
            # Too wide
            new_w = int(target_aspect * h)
            offset = (w - new_w) // 2
            base_img = base_img.crop((offset, 0, offset + new_w, h))
        else:
            # Too tall
            new_h = int(w / target_aspect)
            offset = (h - new_h) // 2
            base_img = base_img.crop((0, offset, w, offset + new_h))
            
        base_img = base_img.resize((1050, 1485), Image.LANCZOS) # High res output
        
        if os.path.exists(grain_path):
            grain = Image.open(grain_path).convert("RGBA")
            grain = grain.resize(base_img.size, Image.LANCZOS)
            # Soft light or multiply blend. We'll use blend with alpha for simplicity
            base_img = Image.blend(base_img, grain, alpha=0.3)
            
        # Escurecer a imagem (Dark overlay) para o texto branco/dourado destacar
        dark_overlay = Image.new("RGBA", base_img.size, (10, 10, 10, 180)) # 70% opacity black
        final_img = Image.alpha_composite(base_img, dark_overlay)
        
        final_img.convert("RGB").save(output_path, "JPEG", quality=90)
        return output_path
    except Exception as e:
        print(f"Error processing image {base_img_path}: {e}")
        return base_img_path


class VrticeSovereignPDF(FPDF):
    def __init__(self, doc_title="ESTUDO DE PERSONA"):
        super().__init__(orientation='P', unit='mm', format='A4') # Landscape
        self.doc_title = doc_title
        
        self.add_font("Georgia", "", "C:/Windows/Fonts/georgia.ttf")
        self.add_font("Georgia", "B", "C:/Windows/Fonts/georgiab.ttf")
        self.add_font("Georgia", "I", "C:/Windows/Fonts/georgiai.ttf")
        
        self.add_font("ArialUni", "", "C:/Windows/Fonts/arial.ttf")
        self.add_font("ArialUni", "B", "C:/Windows/Fonts/arialbd.ttf")
        self.add_font("ArialUni", "I", "C:/Windows/Fonts/ariali.ttf")
        
        self.set_auto_page_break(auto=True, margin=25)
        self.set_margins(left=25, top=25, right=25)

    def _dark_bg(self):
        self.set_fill_color(*ONYX_BLACK)
        self.rect(0, 0, 210, 297, 'F')

    def header(self):
        if self.page_no() == 1:
            return
        
        if hasattr(self, 'skip_header') and self.skip_header:
            return
            
        self._dark_bg()

        if os.path.exists(SYMBOL_PATH):
            self.image(SYMBOL_PATH, x=10, y=6, w=7)
            self.set_xy(19, 7)
        else:
            self.set_xy(10, 7)

        self.set_font("Georgia", "B", 8)
        self.set_text_color(*ROYAL_GOLD)
        self.cell(100, 6, "VRTICE  |  ESCRITÓRIO DE GESTÃO", align="L")
        
        self.set_font("ArialUni", "I", 7)
        self.set_text_color(*TEXT_MUTED)
        self.cell(0, 6, "ORDEM GERA PROGRESSO.", align="R", new_x="LMARGIN", new_y="NEXT")
        
        self.set_draw_color(*ROYAL_GOLD)
        self.set_line_width(0.5)
        self.line(10, self.get_y() + 1, 200, self.get_y() + 1)
        self.ln(8)

    def footer(self):
        if self.page_no() == 1:
            return
        if hasattr(self, 'skip_header') and self.skip_header:
            return
            
        self.set_y(-15)
        self.set_font("Georgia", "I", 7)
        self.set_text_color(*TEXT_MUTED)
        self.cell(0, 10, f"Página {self.page_no()}/{{nb}}   •   VRTICE ESCRITÓRIO DE GESTÃO", align="C")

    def cover_page(self, title: str, subtitle: str, bg_image: str = None):
        self.add_page('P')
        self.skip_header = True
        
        if bg_image and os.path.exists(bg_image):
            self.image(bg_image, x=0, y=0, w=210, h=297)
        else:
            self._dark_bg()
        
        self.ln(35)
        if os.path.exists(LOGO_FULL_PATH):
            self.image(LOGO_FULL_PATH, x=82, y=50, w=46)
            self.ln(60)
        else:
            self.ln(35)
            self.set_font("Georgia", "B", 22)
            self.set_text_color(*ROYAL_GOLD)
            self.cell(0, 8, "VRTICE", align="C", new_x="LMARGIN", new_y="NEXT")
            self.set_font("Georgia", "", 10)
            self.set_text_color(*PEARL_CREAM)
            self.cell(0, 5, "ESCRITÓRIO DE GESTÃO", align="C", new_x="LMARGIN", new_y="NEXT")
            self.ln(20)

        self.set_font("Georgia", "B", 38)
        self.set_text_color(*ROYAL_GOLD)
        self.multi_cell(0, 15, sanitize_for_pdf(title.upper()), align="C")
        self.ln(5)
        
        self.set_font("Georgia", "I", 18)
        self.set_text_color(*PEARL_CREAM)
        self.multi_cell(0, 8, sanitize_for_pdf(subtitle), align="C")
        self.ln(25)
        
        self.set_draw_color(*ROYAL_GOLD)
        self.set_line_width(1)
        self.line(75, self.get_y(), 135, self.get_y())
        self.ln(10)
        self.skip_header = False

    def toc_page(self, sections: list):
        self.add_page('P')
        self.ln(10)
        self.set_font("Georgia", "B", 26)
        self.set_text_color(*ROYAL_GOLD)
        self.cell(0, 15, sanitize_for_pdf("ÍNDICE"), align="L", new_x="LMARGIN", new_y="NEXT")
        
        self.set_draw_color(*ROYAL_GOLD)
        self.set_line_width(0.8)
        self.line(25, self.get_y(), 185, self.get_y())
        self.ln(15)

        self.set_font("Georgia", "", 14)
        self.set_text_color(*PEARL_CREAM)
        
        for sec in sections:
            clean_sec = sanitize_for_pdf(sec.replace("**", "").replace("DOSSIÊ", "ESTUDO").replace("DOSSIE", "ESTUDO").strip())
            self.cell(0, 12, clean_sec, align="L", new_x="LMARGIN", new_y="NEXT")

    def back_cover(self, bg_image: str = None):
        self.skip_header = True
        self.add_page('P')
        if bg_image and os.path.exists(bg_image):
            self.image(bg_image, x=0, y=0, w=210, h=297)
        else:
            self._dark_bg()
        
        self.set_y(80)
        if os.path.exists(SYMBOL_PATH):
            self.image(SYMBOL_PATH, x=95, y=110, w=20)
            self.set_y(100)
            
        self.set_font("Georgia", "B", 22)
        self.set_text_color(*ROYAL_GOLD)
        self.cell(0, 10, "V R T I C E", align="C", new_x="LMARGIN", new_y="NEXT")
        
        self.set_font("Georgia", "I", 12)
        self.set_text_color(*GOLD_LIGHT)
        self.cell(0, 8, "ESTRATÉGIA PARA QUEM NÃO ACEITA ESTAR NO MEIO TERMO.", align="C", new_x="LMARGIN", new_y="NEXT")
        
        self.set_y(190)
        self.set_font("ArialUni", "", 9)
        self.set_text_color(160, 165, 175)
        self.cell(0, 5, sanitize_for_pdf("© VRTICE ESCRITÓRIO DE GESTÃO. TODOS OS DIREITOS RESERVADOS."), align="C", new_x="LMARGIN", new_y="NEXT")
        self.skip_header = False

    def chapter_cover(self, title: str, processed_image_path: str, quote: str = ""):
        self.skip_header = True
        self.add_page('P')
        
        if os.path.exists(processed_image_path):
            self.image(processed_image_path, x=0, y=0, w=210, h=297)
        else:
            self._dark_bg()
        
        # Centralized monumental title
        self.set_y(80)
        self.set_font("Georgia", "B", 36)
        self.set_text_color(*ROYAL_GOLD)
        clean_title = sanitize_for_pdf(title.replace("**", "").replace("DOSSIÊ", "ESTUDO").replace("DOSSIE", "ESTUDO").strip().upper())
        self.multi_cell(0, 15, clean_title, align="C")
        
        if quote:
            self.ln(25)
            self.set_font("Georgia", "I", 16)
            self.set_text_color(*PEARL_CREAM)
            self.multi_cell(0, 9, f'"{sanitize_for_pdf(quote)}"', align="C")
            
        self.skip_header = False
        self.add_page('P') # Ensure body text starts on a fresh page

    def section_header(self, title: str):
        self.ln(8)
        self.set_font("Georgia", "B", 18)
        self.set_text_color(*ROYAL_GOLD)
        clean_t = title.replace("**", "").replace("---", "").replace("DOSSIÊ", "ESTUDO").replace("DOSSIE", "ESTUDO").strip()
        self.cell(0, 10, sanitize_for_pdf(clean_t.upper()), new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(*ROYAL_GOLD)
        self.set_line_width(0.5)
        self.line(25, self.get_y(), 120, self.get_y())
        self.ln(6)

    def subsection_header(self, title: str):
        self.ln(5)
        self.set_font("Georgia", "B", 14)
        self.set_text_color(*GOLD_LIGHT)
        clean_t = title.replace("**", "").replace("DOSSIÊ", "ESTUDO").replace("DOSSIE", "ESTUDO").strip()
        self.cell(0, 8, sanitize_for_pdf(clean_t), new_x="LMARGIN", new_y="NEXT")
        self.ln(3)

    def body_paragraph(self, text: str):
        clean_text = text.replace("DOSSIÊ", "Estudo").replace("Dossiê", "Estudo").replace("dossiê", "estudo").strip()
        if not clean_text or clean_text == "---":
            return

        if clean_text.startswith("**") and ":**" in clean_text:
            parts = clean_text.split(":**", 1)
            lbl = parts[0].replace("**", "").strip()
            val = parts[1].replace("**", "").strip() if len(parts) > 1 else ""
            self.key_value_line(lbl, val)
        else:
            clean_text = clean_text.replace("**", "")
            self.set_font("Georgia", "", 12.5)
            self.set_text_color(*PEARL_CREAM)
            self.multi_cell(0, 8.5, sanitize_for_pdf(clean_text))
            self.ln(6)

    def quote_box(self, quote_text: str, author_or_source: str = ""):
        self.ln(4)
        self.set_fill_color(*IMPERIAL_NAVY)
        self.set_draw_color(*ROYAL_GOLD)
        self.set_line_width(0.4)
        
        clean_q = quote_text.replace("**", "").strip()
        formatted_quote = f'"{sanitize_for_pdf(clean_q)}"'
        if author_or_source:
            formatted_quote += f"\n- {sanitize_for_pdf(author_or_source)}"
            
        self.set_font("Georgia", "I", 12)
        self.set_text_color(*PEARL_CREAM)
        self.multi_cell(0, 8, formatted_quote, fill=True, border=1)
        self.ln(5)

    def key_value_line(self, label: str, value: str):
        self.set_font("Georgia", "B", 11.5)
        self.set_text_color(*ROYAL_GOLD)
        clean_lbl = label.replace("**", "").replace("DOSSIÊ", "Estudo").replace("Dossiê", "Estudo").strip()
        clean_val = value.replace("**", "").replace("DOSSIÊ", "Estudo").replace("Dossiê", "Estudo").strip()
        self.cell(55, 6, f"{sanitize_for_pdf(clean_lbl)}:", new_x="END")
        self.set_font("ArialUni", "", 11.5)
        self.set_text_color(*PEARL_CREAM)
        self.multi_cell(0, 6, sanitize_for_pdf(clean_val))
        self.ln(2)

    def render_table(self, headers: list, rows: list, col_widths: list):
        self.ln(4)
        self.set_fill_color(*IMPERIAL_NAVY)
        self.set_draw_color(*ROYAL_GOLD)
        self.set_line_width(0.3)
        self.set_font("Georgia", "B", 11)
        self.set_text_color(*ROYAL_GOLD)
        
        clean_headers = [h.replace("**", "").replace("DOSSIÊ", "Estudo").strip() for h in headers]
        for idx, h in enumerate(clean_headers):
            w = col_widths[idx]
            self.cell(w, 9, sanitize_for_pdf(h), border=1, fill=True, align="C")
        self.ln()
        
        self.set_font("ArialUni", "", 11)
        self.set_text_color(*PEARL_CREAM)
        self.set_fill_color(*SURFACE_NAVY)
        
        for row in rows:
            clean_row = [str(r).replace("**", "").replace("DOSSIÊ", "Estudo").strip() for r in row]
            max_lines = 1
            for idx, cell_text in enumerate(clean_row):
                w = col_widths[idx]
                lines = len(self.multi_cell(w, 7, sanitize_for_pdf(str(cell_text)), dry_run=True, output="LINES"))
                if lines > max_lines:
                    max_lines = lines
            
            row_h = max_lines * 7.5
            
            if self.get_y() + row_h > 265:
                self.add_page('P')
                self.set_fill_color(*IMPERIAL_NAVY)
                self.set_font("Georgia", "B", 11)
                self.set_text_color(*ROYAL_GOLD)
                for idx, h in enumerate(clean_headers):
                    self.cell(col_widths[idx], 9, sanitize_for_pdf(h), border=1, fill=True, align="C")
                self.ln()
                self.set_font("ArialUni", "", 11)
                self.set_text_color(*PEARL_CREAM)
                self.set_fill_color(*SURFACE_NAVY)

            y_before = self.get_y()
            for idx, cell_text in enumerate(clean_row):
                w = col_widths[idx]
                x_before = self.get_x()
                self.multi_cell(w, 7, sanitize_for_pdf(str(cell_text)), border=1, fill=True)
                self.set_xy(x_before + w, y_before)
            self.set_y(y_before + row_h)
            
        self.ln(6)


class PersonaPDFEngine:
    def __init__(self, output_dir: Optional[str] = None):
        self.output_dir = output_dir or os.path.join(BASE_DIR, "output")
        os.makedirs(self.output_dir, exist_ok=True)

    def _get_galeria_images(self):
        images = []
        grains = []
        if os.path.exists(GALERIA_DIR):
            for f in os.listdir(GALERIA_DIR):
                if f.lower().endswith(('.jpg', '.jpeg', '.png')):
                    path = os.path.join(GALERIA_DIR, f)
                    if "grain" in f.lower():
                        grains.append(path)
                    else:
                        images.append(path)
        return images, grains

    def generate_dossier_pdf(self, dossier_md_path: str, niche_name: str) -> str:
        pdf = VrticeSovereignPDF(doc_title="MASTER MARKETING INTELLIGENCE")
        pdf.alias_nb_pages()
        
        galeria_images, galeria_grains = self._get_galeria_images()
        default_grain = galeria_grains[0] if galeria_grains else None

        # Pre-process a cover image if available
        cover_bg = None
        if galeria_images:
            cache_file = os.path.join(CACHE_DIR, f"cover_{os.path.basename(galeria_images[0])}")
            cover_bg = prepare_cover_image(galeria_images[0], default_grain, cache_file)

        pdf.cover_page(
            title="MASTER MARKETING INTELLIGENCE",
            subtitle="SISTEMA DE DECISÃO E COPY",
            bg_image=cover_bg
        )

        with open(dossier_md_path, "r", encoding="utf-8") as f:
            content = f.read()

        lines = content.split("\n")
        
        sections = []
        for line in lines:
            line_str = line.strip()
            if line_str.startswith("## "):
                sec_title = line_str[3:]
                if "Capa" in sec_title or "Metadados" in sec_title:
                    continue
                sections.append(sec_title)
                
        if sections:
            pdf.toc_page(sections)

        quotes = [
            "A estratégia sem tática é o caminho mais lento para a vitória. - Sun Tzu",
            "O design não é apenas o que parece e o que se sente. O design é como funciona. - Steve Jobs",
            "Sua marca é o que as pessoas dizem sobre você quando você não está na sala. - Jeff Bezos",
            "Não encontre clientes para os seus produtos, encontre produtos para os seus clientes. - Seth Godin",
            "O marketing autêntico não é a arte de vender o que você faz, mas de saber o que fazer. - Philip Kotler",
            "A mente que se abre a uma nova ideia jamais voltará ao seu tamanho original. - Albert Einstein",
            "Se você não entende as pessoas, você não entende os negócios. - Simon Sinek",
            "A simplicidade é o último grau de sofisticação. - Leonardo da Vinci",
            "Você não pode apenas perguntar aos clientes o que eles querem e tentar dar a eles. - Steve Jobs"
        ]
        q_idx = 0
        img_idx = 1 # Start from second image if first was used for cover

        in_table = False
        table_headers = []
        table_rows = []
        
        for line in lines:
            line_str = line.strip()
            
            if line_str.startswith("|") and line_str.endswith("|"):
                parts = [p.strip() for p in line_str.split("|")[1:-1]]
                if all(set(p) <= {"-", ":", " "} for p in parts):
                    continue
                if not in_table:
                    in_table = True
                    table_headers = parts
                    table_rows = []
                else:
                    table_rows.append(parts)
                continue
            else:
                if in_table:
                    if table_headers and table_rows:
                        num_cols = len(table_headers)
                        col_w = 160 / num_cols # 297 - 50 = 247
                        pdf.render_table(table_headers, table_rows, [col_w] * num_cols)
                    in_table = False
                    table_headers = []
                    table_rows = []

            if line_str.startswith("# "):
                pass
            elif line_str.startswith("## "):
                sec_title = line_str[3:]
                if "Capa" in sec_title or "Metadados" in sec_title:
                    continue
                
                # Get image for this chapter
                chapter_bg = None
                if galeria_images:
                    raw_img = galeria_images[img_idx % len(galeria_images)]
                    cache_file = os.path.join(CACHE_DIR, f"chapter_{img_idx}_{os.path.basename(raw_img)}")
                    chapter_bg = prepare_cover_image(raw_img, default_grain, cache_file)
                    img_idx += 1
                    
                quote_to_use = quotes[q_idx % len(quotes)]
                pdf.chapter_cover(sec_title, chapter_bg, quote_to_use)
                q_idx += 1
                
            elif line_str.startswith("### "):
                pdf.subsection_header(line_str[4:])
            elif line_str.startswith("#### "):
                pdf.subsection_header(line_str[5:])
            elif line_str.startswith("> ") or line_str.startswith('"'):
                pdf.quote_box(line_str.replace("> ", "").replace('"', ""))
            elif line_str.startswith("- ") or line_str.startswith("* "):
                pdf.body_paragraph(f"  • {line_str[2:]}")
            elif line_str:
                if "Placeholder de Foto" in line_str or "Imagem Representativa" in line_str:
                    continue

                if "Data do Relatório:" in line_str or "**Estudo Executivo Final" in line_str or "Título:" in line_str or "Autor:" in line_str or "Modelo de Negócio:" in line_str or "Objetivo:" in line_str or "Objeção Principal:" in line_str or "Cliente:" in line_str:
                    continue
                pdf.body_paragraph(line_str)

        # Back cover
        back_bg = None
        if galeria_images:
            raw_img = galeria_images[img_idx % len(galeria_images)]
            cache_file = os.path.join(CACHE_DIR, f"back_{os.path.basename(raw_img)}")
            back_bg = prepare_cover_image(raw_img, default_grain, cache_file)

        pdf.back_cover(bg_image=back_bg)

        safe_niche = niche_name.replace("_", " ").title()
        filepath = os.path.join(self.output_dir, f"Master Marketing Intelligence - {safe_niche}.pdf")
        pdf.output(filepath)
        print(f"  [PDF 1] Estudo VRTICE salvo: {filepath}")
        return filepath

    def generate_all_suite(self, niche_name: str, owner_name: str = "") -> dict:
        safe_niche = niche_name.lower().replace(" ", "_")
        estudo_md = os.path.join(self.output_dir, f"ESTUDO_FINAL_persona_{safe_niche}.md")
        dossier_md = os.path.join(self.output_dir, f"DOSSIE_FINAL_persona_{safe_niche}.md")
        target_md = estudo_md if os.path.exists(estudo_md) else dossier_md

        name_to_use = owner_name if owner_name else niche_name

        print("📄 GERANDO O ESTUDO OFICIAL (VRTICE ESCRITÓRIO DE GESTÃO) - HORIZONTAL (COM GALERIA & GRAIN)")
        pdf_1 = None
        if os.path.exists(target_md):
            pdf_1 = self.generate_dossier_pdf(target_md, name_to_use)

        return {
            "pdf_dossier": pdf_1,
            "pdf_archetypes": None,
            "pdf_evidence": None
        }

if __name__ == "__main__":
    engine = PersonaPDFEngine()
    engine.generate_all_suite("Design_SocialMedia_B2B")
