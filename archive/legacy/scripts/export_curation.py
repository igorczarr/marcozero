import os
import sys

# Ajuste de path para o app
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(BASE_DIR)

from sqlalchemy.orm import Session
from database.connection import SessionLocal, init_db
from database.models import ContentScript, CognitiveAutopsy, SwipeAsset

def generate_curation_doc():
    init_db()
    db = SessionLocal()
    
    # Pega todos os scripts que vieram de uma autopsia
    scripts = db.query(ContentScript).filter(ContentScript.autopsy_id.isnot(None)).all()
    
    output_path = r"C:\Users\igorc\.gemini\antigravity\brain\4660136b-71f5-4dbb-a2a3-00a552bef577\curadoria_scripts.md"
    
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("# Dossiê de Curadoria: Cartas de Ouro vs Scripts Gerados\n\n")
        f.write("Este documento apresenta as cartas de vendas/vídeos originais (Swipe File) lado a lado com os scripts de redes sociais gerados pela IA do Content Forge, permitindo uma curadoria humana fina.\n\n")
        f.write("---\n\n")
        
        if not scripts:
            f.write("> **Nenhum script atrelado a uma autópsia foi encontrado no banco de dados ainda.**\n")
            return
            
        for s in scripts:
            autopsy = db.query(CognitiveAutopsy).filter(CognitiveAutopsy.id == s.autopsy_id).first()
            if not autopsy:
                continue
                
            asset = db.query(SwipeAsset).filter(SwipeAsset.id == autopsy.asset_id).first()
            if not asset:
                continue
                
            f.write(f"## {asset.title_or_hook}\n")
            f.write(f"**Fonte Original**: {asset.original_url if asset.original_url else 'N/A'}\n\n")
            
            f.write("### 📜 1. A Carta/Conteúdo Original (Swipe)\n")
            f.write("```text\n")
            f.write(f"{asset.clean_content}\n")
            f.write("```\n\n")
            
            f.write("### 🧠 2. Autópsia Cognitiva (Engenharia Reversa)\n")
            f.write(f"- **Big Idea**: {autopsy.big_idea}\n")
            f.write(f"- **Emoção Central**: {autopsy.core_emotion}\n")
            f.write(f"- **Framework Estrutural**: {autopsy.structural_framework}\n")
            f.write(f"- **Nível de Consciência**: {autopsy.awareness_level}\n\n")
            
            f.write("### 🎬 3. O Script Gerado (Content Forge)\n")
            f.write(f"- **Formato**: {s.format_type.upper()}\n")
            f.write(f"- **Gancho (Hook)**: {s.hook}\n")
            f.write(f"- **Retenção Framework**: {s.retention_framework}\n\n")
            f.write("**Roteiro:**\n")
            f.write(f"> {s.script_body}\n\n")
            f.write(f"**CTA:** {s.cta}\n\n")
            
            f.write("---\n\n")
            
    print(f"Documento gerado com sucesso em {output_path}")

if __name__ == "__main__":
    generate_curation_doc()
