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
    with open('scratch/rogue_trader_raw.txt', 'r', encoding='utf-8') as f:
        raw_text = f.read()

    idx_start = raw_text.find("# ROGUE TRADER LETTER #10")
    if idx_start == -1:
        idx_start = 0

    idx_m2 = raw_text.find("# MÓDULO 2")
    idx_s20 = raw_text.find("# 20. Como transformar essa carta")

    letter_text = raw_text[idx_start:idx_m2].strip()
    study_text = raw_text[idx_m2:idx_s20].strip()

    practical_raw = raw_text[idx_s20:]
    idx_end = practical_raw.rfind("</USER_REQUEST>")
    if idx_end != -1:
        practical_impl = practical_raw[:idx_end].strip()
    else:
        practical_impl = practical_raw.strip()

    print(f"Letter text length: {len(letter_text)} chars")
    print(f"Study text length: {len(study_text)} chars")
    print(f"Practical implementation length: {len(practical_impl)} chars")

    key_takeaways = [
        "Venda de Acesso: A carta não vende apenas recomendações de ações, vende acesso privilegiado aos bastidores do mercado financeiro.",
        "Técnica Less Is More: Frases curtas, ritmo ágil e impacto inicial que desarmam resistências e aceleram a leitura.",
        "Mecanismo Único Nomeado: Batizar o método analítico (Volume Spike Indicator) transforma dados públicos em tecnologia proprietária.",
        "Estudos de Caso em 6 Etapas: Situação inicial -> Evento incomum -> Investigação -> Acontecimento -> Resultado -> Conexão com a oferta.",
        "Ancoragem e Contraste de Preço: Comparar os $2.500 do serviço aos $150.000 de analistas de Wall Street e $10.000 de outros serviços.",
        "Cordão de Veludo (Velvet Cord): Limitar deliberadamente a 1.000 assinantes para gerar escassez legítima, filtro e alto status.",
        "Friendly Ultimatum: Urgência conduzida com elegância, alertando que a inação fará o leitor perder milhares de dólares em oportunidades.",
        "Deal Sweetener Inteligente: Bônus de alto valor percebido que o cliente mantém mesmo que cancele a assinatura."
    ]

    actionable_steps = [
        "1. Identificar a assimetria ou segredo do mercado (a tensão central que move o nicho).",
        "2. Desarmar a objeção ética logo na abertura (diferenciar claramente o ilícito do método analítico legal).",
        "3. Nomear e explicar o mecanismo único em termos visuais e memoráveis (ex: Volume Spike Indicator).",
        "4. Construir prova progressiva em três camadas: narrativas detalhadas, números específicos e gráficos comprobatórios.",
        "5. Estabelecer o Cordão de Veludo (limitar vagas e qualificar com firmeza o perfil do cliente aceito).",
        "6. Ancorar o valor em relação ao custo do amadorismo ou serviços institucionais caros antes de revelar o investimento.",
        "7. Adicionar Deal Sweeteners (bônus com valor utilitário real que permanecem com o comprador).",
        "8. Fechamento com ultimato amigável (Friendly Ultimatum) e reversão integral de risco por garantia."
    ]

    framework_breakdown = {
        "movimento_1": {
            "nome": "Fazer o leitor querer saber",
            "elementos": ["Gancho forte", "Tensão moral desarmada (ilícito vs lícito)", "Promessa de assimetria de ganhos", "Ritmo Less Is More"]
        },
        "movimento_2": {
            "nome": "Fazer o leitor acreditar",
            "elementos": ["Histórias e estudos de caso em 6 etapas", "Especificidade extrema de números", "Gráficos de confirmação", "Batismo do mecanismo único (Volume Spike Indicator)"]
        },
        "movimento_3": {
            "nome": "Fazer o leitor decidir",
            "elementos": ["Ancoragem de preço ($150k / $10k -> $2.5k)", "Cordão de Veludo (1.000 vagas)", "Explicação operacional transparente", "Deal Sweetener", "Garantia incondicional", "Friendly Ultimatum"]
        }
    }

    target_niches = [
        "Mercado Financeiro / Newsletters de Investimento e Trading",
        "Consultorias Estratégicas B2B e Inteligência Competitiva",
        "SaaS e Plataformas de Dados Analíticos",
        "Infoprodutos High-Ticket, Clubes de Negócios e Mentorias Fechadas",
        "Serviços Jurídicos, Tributários ou de Alta Complexidade Técnica"
    ]

    # 1. Update DB
    db = SessionLocal()
    try:
        item = db.query(LibraryItem).filter(LibraryItem.id == 3438).first()
        if not item:
            print("[ERRO] Item 3438 não encontrado no banco de dados!")
            return

        item.title = "The Rogue Trader: Lucro com os Insiders sem Infringir uma Única Lei"
        item.original_author = "Brian Hicks / AWAI Hall of Fame"
        item.body_text = letter_text

        meta = dict(item.metadata_json or {})
        meta["has_transcription"] = True
        meta["transcription_status"] = "completed"
        meta["author"] = "Brian Hicks / AWAI Hall of Fame"
        meta["source_file"] = "6. The Rogue Trader.pdf"
        meta["letter_number"] = 10
        meta["total_pages"] = 15
        meta["has_commented_study"] = True
        meta["study_summary"] = "Análise completa da engenharia de persuasão da Rogue Trader Letter #10: Venda de acesso, mecanismo único, Less Is More, prova progressiva, cordão de veludo e modelo prático contemporâneo."
        meta["last_transcribed_at"] = datetime.now(timezone.utc).isoformat()
        item.metadata_json = meta
        item.updated_at = datetime.now(timezone.utc)

        study = db.query(LibraryItemStudy).filter(LibraryItemStudy.library_item_id == 3438).first()
        if not study:
            study = LibraryItemStudy(
                library_item_id=3438,
                title="Estudo Estratégico & Aplicação Prática: The Rogue Trader (AWAI #10)",
                study_text=study_text,
                practical_implementation=practical_impl,
                key_takeaways=key_takeaways,
                actionable_steps=actionable_steps,
                framework_breakdown=framework_breakdown,
                target_niches=target_niches,
                metadata_json={
                    "letter_number": 10,
                    "source": "AWAI Direct Mail Hall of Fame",
                    "original_file": "6. The Rogue Trader.pdf",
                    "author": "Brian Hicks",
                    "pages": 15,
                    "letter_char_count": len(letter_text),
                    "study_char_count": len(study_text),
                    "practical_char_count": len(practical_impl),
                    "updated_at": datetime.now(timezone.utc).isoformat()
                }
            )
            db.add(study)
            print("[DB] Criando novo estudo para item 3438")
        else:
            study.title = "Estudo Estratégico & Aplicação Prática: The Rogue Trader (AWAI #10)"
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
            print("[DB] Atualizando estudo existente para item 3438")

        db.commit()
        print(f"[DB OK] Item 3438 atualizado com sucesso. Body: {len(letter_text)} chars, Study: {len(study_text)} chars, Practical: {len(practical_impl)} chars")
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
            if source == "6. The Rogue Trader.pdf" or "rogue trader" in title.lower() or entry.get("id") == 3438:
                entry["id"] = 3438
                entry["title"] = "The Rogue Trader: Lucro com os Insiders sem Infringir uma Única Lei"
                entry["author"] = "Brian Hicks / AWAI Hall of Fame"
                entry["full_text"] = letter_text
                entry["commented_study"] = study_text
                entry["practical_implementation"] = practical_impl
                entry["has_transcription"] = True
                entry["transcription_status"] = "completed"
                entry["key_takeaways"] = key_takeaways
                entry["actionable_steps"] = actionable_steps
                entry["target_niches"] = target_niches
                entry["study_metadata"] = {
                    "letter_number": 10,
                    "pages": 15,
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
            print(f"[AVISO] Não foi possível encontrar The Rogue Trader em {cat_path}")

    print("\n[SUCESSO] Processamento da Transcrição 5 concluído com perfeição!")

if __name__ == "__main__":
    main()
