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

def main():
    with open('scratch/fly_fisherman_raw.txt', 'r', encoding='utf-8') as f:
        raw_text = f.read()

    idx_start = raw_text.find("# FLY FISHERMAN LETTER #4")
    if idx_start == -1:
        idx_start = 0

    idx_m2 = raw_text.find("# MÓDULO 2")
    idx_s15 = raw_text.find("# 15. Como implementar essa estrutura")

    letter_text = raw_text[idx_start:idx_m2].strip()
    study_text = raw_text[idx_m2:idx_s15].strip()

    practical_raw = raw_text[idx_s15:]
    idx_end = practical_raw.rfind("</USER_REQUEST>")
    if idx_end != -1:
        practical_impl = practical_raw[:idx_end].strip()
    else:
        practical_impl = practical_raw.strip()

    print(f"Letter text length: {len(letter_text)} chars")
    print(f"Study text length: {len(study_text)} chars")
    print(f"Practical implementation length: {len(practical_impl)} chars")

    key_takeaways = [
        "Venda de Pertencimento: A carta não começa vendendo a revista ou seus artigos, mas a identidade e a paixão compartilhada pelo esporte.",
        "Linguagem como Senha (Jargão Especializado): Usar vocabulário nativo de forma contextualizada faz o cliente se sentir inteligente e reconhecido.",
        "Ice Breaker (Pergunta Quebra-Gelo): Fazer uma pergunta afirmativa ('É louco por pesca com mosca?') força um 'sim' mental imediato.",
        "Afinidade Emocional do Autor: O editor não fala de currículo; cita Robert Traver e assume a mesma 'loucura agradável' que o leitor.",
        "Recurso da Repetição Rítmica: O refrão 'Quando não estamos... estamos escrevendo sobre isso' une o cotidiano do leitor à publicação.",
        "Produto Após Identificação: As seções editoriais só aparecem na 2ª página, traduzidas em benefícios tangíveis para o pescador.",
        "Mecânica da Soft Offer: Edição gratuita sem risco; se não gostar, basta escrever 'cancelar' na fatura sem pagar nada.",
        "Deal Sweetener com Escassez: A carretilha grátis adicionada de surpresa no P.S. com aviso de estoque limitado estimula resposta imediata."
    ]

    actionable_steps = [
        "1. Identificar a identidade ou paixão central do público antes de falar sobre qualquer dor ou problema.",
        "2. Abrir com headline sinalizadora e uma pergunta Ice Breaker cuja resposta natural do cliente ideal seja 'Sim!'.",
        "3. Apresentar o fundador/especialista como membro legítimo da mesma tribo (compartilhando valores e filosofia).",
        "4. Empregar o jargão do segmento com maestria para criar o código de pertencimento ('aqui se fala a sua língua').",
        "5. Conectar a rotina do cliente ao produto usando repetição rítmica antes de listar características.",
        "6. Traduzir cada componente técnico da oferta em utilidade prática para o dia a dia do usuário.",
        "7. Estruturar uma Soft Offer de experimentação com reversão total de risco (amostra/diagnóstico sem compromisso).",
        "8. Inserir um Deal Sweetener complementar no fechamento/P.S. atrelado a um critério de escassez real."
    ]

    framework_breakdown = {
        "etapa_1_identificacao": {
            "nome": "Identificação e Conexão Imediata",
            "elementos": ["Headline com código de nicho (Trout Spoken Here)", "Ice Breaker afirmativo", "Confissão de paixão compartilhada"]
        },
        "etapa_2_pertencimento": {
            "nome": "Imersão e Construção de Tribo",
            "elementos": ["Citação filosófica (Robert Traver)", "Jargão técnico contextualizado", "Estrutura rítmica ('Quando não estamos...')"]
        },
        "etapa_3_oferta_reversao": {
            "nome": "Soft Offer e Ação de Baixo Risco",
            "elementos": ["Apresentação do produto traduzido em benefícios", "Edição gratuita sem compromisso", "Cancelamento sem atrito", "Carretilha grátis (Deal Sweetener)", "P.S. com escassez de estoque"]
        }
    }

    target_niches = [
        "Mercados de Hobbies, Esportes e Paixões (Pesca, Corrida, Ciclismo, Golfe, Fotografia)",
        "Marcas e Escritórios de Arquitetura, Design de Interiores e Construção de Alto Padrão",
        "Comunidades Exclusivas, Clubes de Assinatura e Newsletters Especializadas",
        "Estúdios de Branding, Posicionamento e Comunicação Estratégica",
        "Serviços Especializados B2B onde a identificação técnica gera confiança imediata"
    ]

    # 1. Update Database
    db = SessionLocal()
    try:
        item = db.query(LibraryItem).filter(LibraryItem.id == 3404).first()
        if not item:
            print("[ERRO] Item 3404 não encontrado no banco de dados!")
            return

        item.title = "Fly Fisherman: Aqui se Fala a Língua das Trutas (AWAI #4)"
        item.original_author = "John Randolph / AWAI Hall of Fame"
        item.body_text = letter_text

        meta = dict(item.metadata_json or {})
        meta["has_transcription"] = True
        meta["transcription_status"] = "completed"
        meta["author"] = "John Randolph / AWAI Hall of Fame"
        meta["source_file"] = "7. Fly Fisherman.pdf"
        meta["letter_number"] = 4
        meta["total_pages"] = 2
        meta["has_commented_study"] = True
        meta["study_summary"] = "Análise completa da Fly Fisherman Letter #4: Venda de pertencimento, código de tribo, Ice Breaker, jargão contextualizado, Soft Offer de experimentação e Deal Sweetener."
        meta["last_transcribed_at"] = datetime.now(timezone.utc).isoformat()
        item.metadata_json = meta
        item.updated_at = datetime.now(timezone.utc)

        study = db.query(LibraryItemStudy).filter(LibraryItemStudy.library_item_id == 3404).first()
        if not study:
            study = LibraryItemStudy(
                library_item_id=3404,
                title="Estudo Estratégico & Aplicação Prática: Fly Fisherman Letter #4 (AWAI)",
                study_text=study_text,
                practical_implementation=practical_impl,
                key_takeaways=key_takeaways,
                actionable_steps=actionable_steps,
                framework_breakdown=framework_breakdown,
                target_niches=target_niches,
                metadata_json={
                    "letter_number": 4,
                    "source": "AWAI Direct Mail Hall of Fame",
                    "original_file": "7. Fly Fisherman.pdf",
                    "author": "John Randolph",
                    "pages": 2,
                    "letter_char_count": len(letter_text),
                    "study_char_count": len(study_text),
                    "practical_char_count": len(practical_impl),
                    "updated_at": datetime.now(timezone.utc).isoformat()
                }
            )
            db.add(study)
            print("[DB] Criando novo estudo para item 3404")
        else:
            study.title = "Estudo Estratégico & Aplicação Prática: Fly Fisherman Letter #4 (AWAI)"
            study.study_text = study_text
            study.practical_implementation = practical_impl
            study.key_takeaways = key_takeaways
            study.actionable_steps = actionable_steps
            study.framework_breakdown = framework_breakdown
            study.target_niches = target_niches
            study_meta = dict(study.metadata_json or {})
            study_meta.update({
                "letter_char_count": len(letter_text),
                "study_char_count": len(study_text),
                "practical_char_count": len(practical_impl),
                "updated_at": datetime.now(timezone.utc).isoformat()
            })
            study.metadata_json = study_meta
            print("[DB] Atualizando estudo existente para item 3404")

        db.commit()
        print(f"[DB OK] Item 3404 atualizado com sucesso. Body: {len(letter_text)} chars, Study: {len(study_text)} chars, Practical: {len(practical_impl)} chars")
    except Exception as e:
        db.rollback()
        print(f"[ERRO DB] {e}")
        return
    finally:
        db.close()

    # 2. Update Swipe File Catalogs
    catalog_files = [
        "output/swipefile_catalog.json",
        "frontend/public/data/swipefile_catalog.json"
    ]

    for cat_path in catalog_files:
        if not os.path.exists(cat_path):
            print(f"[AVISO] Arquivo {cat_path} não encontrado.")
            continue
        
        with open(cat_path, "r", encoding="utf-8") as f:
            catalog = json.load(f)

        updated_cat = False
        for idx, entry in enumerate(catalog):
            source = entry.get("source_file", "")
            title = entry.get("title", "")
            if "fly fisherman" in source.lower() or "fly fisherman" in title.lower() or entry.get("id") == 3404 or idx == 0:
                entry["id"] = 3404
                entry["title"] = "Fly Fisherman: Aqui se Fala a Língua das Trutas (AWAI #4)"
                entry["author"] = "John Randolph / AWAI Hall of Fame"
                entry["full_text"] = letter_text
                entry["commented_study"] = study_text
                entry["practical_implementation"] = practical_impl
                entry["has_transcription"] = True
                entry["transcription_status"] = "completed"
                entry["key_takeaways"] = key_takeaways
                entry["actionable_steps"] = actionable_steps
                entry["target_niches"] = target_niches
                entry["study_metadata"] = {
                    "letter_number": 4,
                    "pages": 2,
                    "source": "AWAI Direct Mail Hall of Fame",
                    "letter_char_count": len(letter_text),
                    "study_char_count": len(study_text),
                    "practical_char_count": len(practical_impl),
                    "updated_at": datetime.now(timezone.utc).isoformat()
                }
                print(f"[CATALOG OK] Atualizado item no índice {idx} de {cat_path}")
                updated_cat = True
                break

        if updated_cat:
            with open(cat_path, "w", encoding="utf-8") as f:
                json.dump(catalog, f, ensure_ascii=False, indent=2)
            print(f"[CATALOG SALVO] {cat_path}")
        else:
            print(f"[AVISO] Não foi possível encontrar Fly Fisherman em {cat_path}")

    print("\n[SUCESSO] Processamento da Transcrição 6 concluído com perfeição!")

if __name__ == "__main__":
    main()
