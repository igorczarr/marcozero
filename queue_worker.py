import sys
sys.stdout.reconfigure(encoding='utf-8')
import time
import os
import shutil
from datetime import datetime, timezone

# Garantir que importações locais funcionem
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.connection import SessionLocal
from database.models import ClientBriefing

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def _split(value):
    return [x.strip() for x in str(value or "").split(",") if x.strip()]


def process_queue():
    db = SessionLocal()

    print("[QUEUE WORKER] Procurando projetos na fila...")

    # Pega o mais antigo que está na fila (FIFO)
    briefing = db.query(ClientBriefing).filter(
        ClientBriefing.generation_status == "QUEUED"
    ).order_by(ClientBriefing.id.asc()).first()

    if not briefing:
        print("[QUEUE WORKER] Fila vazia. Dormindo...")
        db.close()
        return False

    form_data = dict(briefing.raw_form_data or {})
    project_name = briefing.project_name or form_data.get("project_name") or "Projeto Vrtice"
    niche = briefing.niche or form_data.get("niche") or project_name

    print(f"[QUEUE WORKER] Projeto encontrado! ID: {briefing.id} - Nicho: {niche}")

    # Marca como PROCESSING
    briefing.generation_status = "PROCESSING"
    briefing.generation_started_at = datetime.now(timezone.utc)
    db.commit()

    try:
        print(f"[QUEUE WORKER] Inicializando Motor V8 para o Tenant {briefing.tenant_id}...")

        from modules.persona_engine.universal_data_collector import UniversalDataCollector
        from modules.persona_engine.deep_persona_pipeline import DeepPersonaPipeline

        output_dir = os.path.join(BASE_DIR, "output", str(briefing.tenant_id))
        pdf_dir = os.path.join(output_dir, "pdfs")
        os.makedirs(pdf_dir, exist_ok=True)

        # 1. Extração de dados
        collector = UniversalDataCollector(output_dir)

        all_keywords = _split(form_data.get("kw_buy")) + _split(form_data.get("kw_pain")) or [niche]
        gmb_urls = _split(form_data.get("gmb_competitors"))

        config = {
            "youtube": {"keywords": all_keywords, "max_videos_per_keyword": 10, "max_comments_per_video": 30},
            "google_business": {"urls": gmb_urls, "max_reviews_per_business": 20},
            "reclame_aqui": {"companies": [], "max_complaints": 0}
        }

        print(f"[QUEUE WORKER] Fase 1: Coleta de dados para '{project_name}'...")
        dataset_path = collector.collect(project_name, config)

        # 2. Pipeline de raciocínio + geração dos PDFs
        print("[QUEUE WORKER] Fase 2: Motor de raciocínio e geração dos documentos...")
        form_data.setdefault("owner_name", form_data.get("expert_name", ""))
        pipeline = DeepPersonaPipeline(output_dir)
        result = pipeline.run(dataset_path, project_name, form_data) or {}

        # 3. Registra somente os documentos que existem de fato.
        # Hoje o pipeline gera o estudo executivo (Vol 1). Os demais volumes
        # entram aqui quando forem automatizados.
        pdf_results = result.get("pdf_results") or {}
        generated = {}
        source = pdf_results.get("pdf_dossier")
        if source and os.path.isfile(source):
            shutil.copyfile(source, os.path.join(pdf_dir, "vol1_persona.pdf"))
            generated["vol1"] = f"/api/client-portal/download/{briefing.tenant_id}/vol1_persona.pdf"
        else:
            raise RuntimeError("O pipeline terminou sem gerar o PDF do estudo.")

        briefing.generated_pdfs = generated
        briefing.generation_status = "COMPLETED"
        briefing.generation_completed_at = datetime.now(timezone.utc)
        db.commit()

        print("[QUEUE WORKER] Geração concluída. Documentos registrados:", ", ".join(generated))

    except Exception as e:
        print(f"[QUEUE WORKER] Erro durante a geração: {e}")
        db.rollback()
        briefing = db.query(ClientBriefing).filter(ClientBriefing.id == briefing.id).one()
        briefing.generation_status = "ERROR"
        db.commit()

    db.close()
    return True


if __name__ == "__main__":
    print("=" * 50)
    print("ORION V8 - BACKGROUND QUEUE WORKER INICIADO")
    print("=" * 50)

    while True:
        try:
            processed_something = process_queue()
        except Exception as exc:  # o worker nunca deve morrer
            print(f"[QUEUE WORKER] Falha inesperada: {exc}")
            processed_something = False
        if not processed_something:
            time.sleep(10)  # Verifica a fila a cada 10 segundos
