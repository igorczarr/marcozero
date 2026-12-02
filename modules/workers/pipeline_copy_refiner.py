# modules/workers/pipeline_copy_refiner.py
import sys
import os
import fitz  # PyMuPDF
from fpdf import FPDF
from dotenv import load_dotenv

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from modules.workers.worker_copy_refiner import CopyRefiner
from modules.workers.worker_copy_chief_pdf import CampaignPDF

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

def extract_content():
    doc = fitz.open(os.path.join(OUTPUT_DIR, "campanha_final_copy.pdf"))
    text = ""
    for page in doc:
        text += page.get_text("text") + "\n"
    doc.close()
    return text

def parse_original(text):
    vsl = ""
    lsl = ""
    ads = ""
    
    # Simple extraction logic based on headers
    if "Video Sales Letter (VSL)" in text and "Long Sales Letter" in text:
        vsl_start = text.find("Video Sales Letter (VSL)")
        lsl_start = text.find("Long Sales Letter (Carta de Vendas)")
        ads_start = text.find("Anuncios Meta Ads (3 Pecas)")
        audit_start = text.find("Auditoria do Checklist")
        
        vsl = text[vsl_start:lsl_start]
        lsl = text[lsl_start:ads_start]
        ads = text[ads_start:audit_start]
        
    return vsl, lsl, ads

def run():
    print("Iniciando Refinamento da Campanha...")
    refiner = CopyRefiner()
    
    text = extract_content()
    vsl, lsl, ads = parse_original(text)
    
    ctx = "Servico DFY 'Bio que Vende' por R$ 50. O publico sao profissionais frustrados sem tempo/habilidade tecnica. O foco e a TRANSFORMACAO (invisivel para Autoridade Imediata)."
    
    feedback_vsl = """
    - A headline não utiliza os 'Four U's' de forma eficaz.
    - O mecanismo único (Bio que Vende) não é suficientemente destacado.
    - Faltam bônus ou garantias que reduzam a percepção de risco.
    - Faltam PROVAS CIENTÍFICAS E EMPÍRICAS (Foco no design e neuromarketing. PROIBIDO inventar depoimentos).
    - A transformação de vida do cliente (Antes x Depois) está fraca.
    - Faltam garantias absolutas e alerta de risco para transparência.
    """
    
    feedback_lsl = """
    - A headline não utiliza os 'Four U's'.
    - Faltam bônus.
    - Falta focar brutalmente na Transformação (o estado pós-compra da carreira do cliente).
    - Faltam provas empíricas e lógicas de mercado (Sem depoimentos fakes).
    - Urgência fraca.
    - Faltam garantias absolutas e alerta de risco.
    """
    
    feedback_ads = """
    - Faltam bônus.
    - Falta focar na Transformação e nas Vantagens Competitivas.
    - Falta Prova Científica (estatísticas de atenção visual e conversão) nos ads.
    - Faltam gatilhos de escassez e urgência severa.
    - Falta garantia absoluta explícita nos ads.
    """
    
    new_vsl = refiner.refine_piece("VSL", vsl, feedback_vsl, ctx)
    new_lsl = refiner.refine_piece("Long Sales Letter", lsl, feedback_lsl, ctx)
    new_ads = refiner.refine_piece("Anuncios Meta Ads", ads, feedback_ads, ctx)
    
    print("\n[PDF] Gerando PDF Refinado...")
    pdf = CampaignPDF()
    pdf.alias_nb_pages()

    pdf.add_page()
    pdf.section_title("Video Sales Letter (VSL) — REFINADA (8 Digitos)")
    pdf.body_text(new_vsl)

    pdf.add_page()
    pdf.section_title("Long Sales Letter — REFINADA (8 Digitos)")
    pdf.body_text(new_lsl)

    pdf.add_page()
    pdf.section_title("Anuncios Meta Ads — REFINADOS (8 Digitos)")
    pdf.body_text(new_ads)
    
    out_path = os.path.join(OUTPUT_DIR, "campanha_final_copy_REFINADA.pdf")
    pdf.output(out_path)
    print(f"\n[SUCESSO] PDF Refinado salvo em: {out_path}")

    # Salva o texto bruto para fácil visualização
    txt_path = os.path.join(OUTPUT_DIR, "campanha_conteudo_refinada.txt")
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write("=== VSL ===\n" + new_vsl + "\n\n=== LSL ===\n" + new_lsl + "\n\n=== ADS ===\n" + new_ads)
    print(f"[SUCESSO] TXT Refinado salvo em: {txt_path}")

if __name__ == "__main__":
    run()
