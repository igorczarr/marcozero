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
    with open('scratch/international_living_raw.txt', 'r', encoding='utf-8') as f:
        raw_text = f.read()

    idx_start = raw_text.find("INTERNATIONAL LIVING LETTER #5")
    if idx_start == -1:
        idx_start = 0

    idx_m2 = raw_text.find("MÓDULO 2")
    idx_s19 = raw_text.find("19. Como transformar os Four P's")

    letter_text = raw_text[idx_start:idx_m2].strip()
    study_text = raw_text[idx_m2:idx_s19].strip()

    practical_raw = raw_text[idx_s19:]
    idx_end = practical_raw.rfind("</USER_REQUEST>")
    if idx_end != -1:
        practical_impl = practical_raw[:idx_end].strip()
    else:
        practical_impl = practical_raw.strip()

    print(f"Letter text length: {len(letter_text)} chars")
    print(f"Study text length: {len(study_text)} chars")
    print(f"Practical implementation length: {len(practical_impl)} chars")

    key_takeaways = [
        "Estrutura Clássica dos 4 P's (Picture, Promise, Proof, Push): Organização magistral da persuasão conduzindo da pintura mental sensorial à ação imediata.",
        "Venda de Estilo de Vida antes do Produto: A carta não começa vendendo uma newsletter ou assinatura, mas o café da manhã na cama servido com vista para o mar em um paraíso acessível.",
        "Técnica da Pintura Mental (Pinceladas Sensoriais): Uso de imagens táteis e visuais (jardineiro podando figueiras, brisa marítima, areia branca, pubs irlandeses) para tornar o desejo palpável.",
        "Alternância Contínua entre Picture e Promise: Uma cena de sonho seguida imediatamente de um dado econômico real (ex: $800/mês, apartamento à beira-mar por $340) remove o ceticismo.",
        "Especificidade Numérica como Âncora de Realidade: Valores precisos de custo de vida (ovos a 48¢, plano de saúde a $240/ano, refeição gourmet com vinho por $12 para dois).",
        "Prova por Demonstração Sequencial (Casos Reais): Histórias de leitores que colocaram à prova os conselhos (volta ao mundo por <$1.000 e apartamento na Espanha por $13.100 que se paga no verão).",
        "Venda de Curadoria e Economia de Tempo: Destacar que reunir aquelas informações por conta própria custaria centenas de dólares e centenas de horas de pesquisa.",
        "Push com Ancoragem de Planos e Bônus Coerentes: Plano de 2 anos com 42% de desconto e 2 relatórios complementares que ficam com o leitor mesmo em caso de cancelamento."
    ]

    actionable_steps = [
        "1. Iniciar com Picture (Visualização Sensorial): colocar o leitor no centro de uma cena vívida que represente o ápice do benefício do produto.",
        "2. Realizar a transição com Promise: desmistificar a cena ('este paraíso é real e acessível') e mostrar que a distância entre o sonho e a realidade é menor do que se imagina.",
        "3. Apresentar Proof em sequência lógica: compartilhar estudos de caso específicos com datas, locais, desafios e resultados verificáveis.",
        "4. Desdobrar a amplitude da solução: explorar os múltiplos territórios de desejo (liberdade geográfica, economia, segurança patrimonial, novas experiências).",
        "5. Enfatizar o valor da curadoria: demonstrar o esforço de pesquisa e a rede de especialistas que poupam tempo e dinheiro do cliente.",
        "6. Construir o catálogo de oportunidades: tornar os entregáveis visíveis por meio de uma lista rica de tópicos específicos e instigantes.",
        "7. Estruturar o Push (Oferta Irrecusável): apresentar opção de 1 ou 2 anos com ancoragem de desconto, bônus altamente correlacionados e múltiplos canais de pedido.",
        "8. Fechamento no P.S. com reversão de risco: garantia de reembolso proporcional sem burocracia, mantendo os bônus com o comprador."
    ]

    framework_breakdown = {
        "P1_Picture": {
            "nome": "Visualização Sensorial (Pintura Mental)",
            "elementos": ["Cena vívida no presente ('Você olha pela janela')", "Detalhes táteis, olfativos e visuais", "Despertar do desejo emocional antes de qualquer menção ao produto"]
        },
        "P2_Promise": {
            "nome": "Promessa e Expansão de Oportunidades",
            "elementos": ["Quebra da ilusão ('o paraíso é real e acessível')", "Dados concretos de custo de vida e arbitragem geográfica", "Ampliação para múltiplos territórios (morar, viajar, investir, aposentar)"]
        },
        "P3_Proof": {
            "nome": "Prova por Demonstração e Curadoria",
            "elementos": ["Estudos de caso reais com nomes e datas (David Hendrickson, Málaga)", "Especificidade de preços e cotações", "Autoridade de correspondentes de campo e especialistas de mercado"]
        },
        "P4_Push": {
            "nome": "Estímulo à Ação e Reversão de Risco",
            "elementos": ["Oferta de assinatura com desconto progressivo (1 ano vs 2 anos)", "Bônus complementares altamente desejáveis", "Chamada de ação multicanal (correio, web, telefone)", "Garantia incondicional no P.S."]
        }
    }

    target_niches = [
        "Turismo, Hospitalidade, Viagens de Alto Padrão e Intercâmbio",
        "Mercado Imobiliário Internacional e Investimentos Offshore",
        "Clubes de Assinatura, Comunidades e Newsletters de Conteúdo Especializado",
        "Escritórios de Arquitetura, Decoração e Experiências de Moradia",
        "Serviços Financeiros, Planejamento Patrimonial e Gestão de Aposentadoria"
    ]

    # 1. Update Database
    db = SessionLocal()
    try:
        item = db.query(LibraryItem).filter(LibraryItem.id == 3405).first()
        if not item:
            print("[ERRO] Item 3405 não encontrado no banco de dados!")
            return

        item.title = "International Living: Um Mundo de Oportunidades (AWAI #5)"
        item.original_author = "William Bonner / AWAI Hall of Fame"
        item.body_text = letter_text

        meta = dict(item.metadata_json or {})
        meta["has_transcription"] = True
        meta["transcription_status"] = "completed"
        meta["author"] = "William Bonner / AWAI Hall of Fame"
        meta["source_file"] = "9. International Living.pdf"
        meta["letter_number"] = 5
        meta["total_pages"] = 8
        meta["has_commented_study"] = True
        meta["study_summary"] = "Análise completa da International Living Letter #5: Estrutura Four P's (Picture, Promise, Proof, Push), pintura mental sensorial, alternância com promessas concretas, curadoria de inteligência internacional e catálogo de benefícios."
        meta["last_transcribed_at"] = datetime.now(timezone.utc).isoformat()
        item.metadata_json = meta
        item.updated_at = datetime.now(timezone.utc)

        study = db.query(LibraryItemStudy).filter(LibraryItemStudy.library_item_id == 3405).first()
        if not study:
            study = LibraryItemStudy(
                library_item_id=3405,
                title="Estudo Estratégico & Aplicação Prática: International Living Letter #5",
                study_text=study_text,
                practical_implementation=practical_impl,
                key_takeaways=key_takeaways,
                actionable_steps=actionable_steps,
                framework_breakdown=framework_breakdown,
                target_niches=target_niches,
                metadata_json={
                    "letter_number": 5,
                    "source": "AWAI Direct Mail Hall of Fame",
                    "original_file": "9. International Living.pdf",
                    "author": "William Bonner",
                    "pages": 8,
                    "letter_char_count": len(letter_text),
                    "study_char_count": len(study_text),
                    "practical_char_count": len(practical_impl),
                    "updated_at": datetime.now(timezone.utc).isoformat()
                }
            )
            db.add(study)
            print("[DB] Criando novo estudo para item 3405")
        else:
            study.title = "Estudo Estratégico & Aplicação Prática: International Living Letter #5"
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
            print("[DB] Atualizando estudo existente para item 3405")

        db.commit()
        print(f"[DB OK] Item 3405 atualizado com sucesso. Body: {len(letter_text)} chars, Study: {len(study_text)} chars, Practical: {len(practical_impl)} chars")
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
            if "international living" in source.lower() or "international living" in title.lower() or entry.get("id") == 3405 or idx == 1:
                entry["id"] = 3405
                entry["title"] = "International Living: Um Mundo de Oportunidades (AWAI #5)"
                entry["author"] = "William Bonner / AWAI Hall of Fame"
                entry["full_text"] = letter_text
                entry["commented_study"] = study_text
                entry["practical_implementation"] = practical_impl
                entry["has_transcription"] = True
                entry["transcription_status"] = "completed"
                entry["key_takeaways"] = key_takeaways
                entry["actionable_steps"] = actionable_steps
                entry["target_niches"] = target_niches
                entry["study_metadata"] = {
                    "letter_number": 5,
                    "pages": 8,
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
            print(f"[AVISO] Não foi possível encontrar International Living em {cat_path}")

    print("\n[SUCESSO] Processamento da Transcrição 8 concluído com perfeição!")

if __name__ == "__main__":
    main()
