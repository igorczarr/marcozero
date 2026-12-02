"""
Script utilitário para atualizar e salvar:
1. O texto transcrito da carta em library_items (body_text).
2. O estudo comentado e guia prático em library_item_studies.
3. A sincronização no catálogo do swipe file (JSONs frontend e output).
"""
import os
import sys
import json
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv()

from database.connection import engine
from sqlalchemy.orm import sessionmaker
from database.marco_zero_models import LibraryItem, LibraryItemStudy

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATALOG_OUTPUT_PATH = os.path.join(BASE_DIR, "output", "swipefile_catalog.json")
CATALOG_FRONTEND_PATH = os.path.join(BASE_DIR, "frontend", "public", "data", "swipefile_catalog.json")


def update_letter(
    search_term: str,
    transcribed_text: str,
    commented_study: str,
    practical_implementation: str = None,
    actionable_steps: list = None,
    key_takeaways: list = None
):
    db = SessionLocal()
    try:
        # Busca por ID ou título
        item = None
        if search_term.isdigit():
            item = db.query(LibraryItem).filter(LibraryItem.id == int(search_term)).first()
        if not item:
            item = db.query(LibraryItem).filter(LibraryItem.title.ilike(f"%{search_term}%")).first()

        if not item:
            print(f"[ERRO] Carta não encontrada com o termo: '{search_term}'")
            return False

        print(f"[INFO] Atualizando carta ID {item.id}: '{item.title}'")

        # 1. Atualiza o texto da carta no banco
        item.body_text = transcribed_text.strip()
        item.updated_at = datetime.now(timezone.utc)

        # 2. Atualiza ou insere o estudo comentado na tabela dedicada
        study = db.query(LibraryItemStudy).filter(LibraryItemStudy.library_item_id == item.id).first()
        if not study:
            study = LibraryItemStudy(
                library_item_id=item.id,
                title=f"Estudo: {item.title}",
                study_text=commented_study.strip(),
                practical_implementation=practical_implementation.strip() if practical_implementation else None,
                actionable_steps=actionable_steps or [],
                key_takeaways=key_takeaways or [],
                metadata_json={}
            )
            db.add(study)
        else:
            study.study_text = commented_study.strip()
            if practical_implementation:
                study.practical_implementation = practical_implementation.strip()
            if actionable_steps:
                study.actionable_steps = actionable_steps
            if key_takeaways:
                study.key_takeaways = key_takeaways
            study.updated_at = datetime.now(timezone.utc)

        # Espelho no metadata_json da carta
        meta = dict(item.metadata_json or {})
        meta["commented_study"] = commented_study.strip()
        if practical_implementation:
            meta["practical_implementation"] = practical_implementation.strip()
        item.metadata_json = meta

        db.commit()
        print(f"[SUCESSO] Banco de Dados atualizado (library_items & library_item_studies)!")

        # 3. Sincroniza nos arquivos de catálogo do Swipe File
        for path in [CATALOG_OUTPUT_PATH, CATALOG_FRONTEND_PATH]:
            if os.path.exists(path):
                try:
                    with open(path, "r", encoding="utf-8") as f:
                        catalog = json.load(f)
                    
                    matched = False
                    for cat_item in catalog:
                        # Match por título aproximado ou source_file
                        c_title = cat_item.get("title", "").strip().lower()
                        s_term = search_term.strip().lower()
                        item_title = item.title.strip().lower()

                        if s_term in c_title or c_title in item_title or item_title in c_title:
                            cat_item["full_text"] = transcribed_text.strip()
                            cat_item["commented_study"] = commented_study.strip()
                            if practical_implementation:
                                cat_item["practical_implementation"] = practical_implementation.strip()
                            matched = True
                            break

                    if matched:
                        with open(path, "w", encoding="utf-8") as f:
                            json.dump(catalog, f, ensure_ascii=False, indent=2)
                        print(f"[SUCESSO] Catálogo atualizado: {os.path.basename(path)}")
                    else:
                        print(f"[AVISO] Item não localizado no catálogo {os.path.basename(path)} para match.")
                except Exception as e:
                    print(f"[ERRO] Falha ao atualizar catálogo {path}: {e}")

        return True
    finally:
        db.close()


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("Uso: python scripts/save_letter_transcription.py <id_ou_titulo> <arquivo_texto_carta> <arquivo_estudo_comentado>")
        sys.exit(1)
    
    term = sys.argv[1]
    with open(sys.argv[2], "r", encoding="utf-8") as f:
        text_content = f.read()
    with open(sys.argv[3], "r", encoding="utf-8") as f:
        study_content = f.read()

    update_letter(term, text_content, study_content)
