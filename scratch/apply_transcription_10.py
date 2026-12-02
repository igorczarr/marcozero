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
    with open('scratch/wsu_raw.txt', 'r', encoding='utf-8') as f:
        raw_text = f.read()

    idx_start = raw_text.find("# WALL STREET UNDERGROUND LETTER #11")
    if idx_start == -1:
        idx_start = 0

    idx_m2 = raw_text.find("# MÓDULO 2")
    idx_s28 = raw_text.find("# 28. Como aplicar essa estrutura")

    letter_text = raw_text[idx_start:idx_m2].strip()
    study_text = raw_text[idx_m2:idx_s28].strip()

    practical_raw = raw_text[idx_s28:]
    idx_end = practical_raw.rfind("</USER_REQUEST>")
    if idx_end != -1:
        practical_impl = practical_raw[:idx_end].strip()
    else:
        practical_impl = practical_raw.strip()

    print(f"Letter text length: {len(letter_text)} chars")
    print(f"Study text length: {len(study_text)} chars")
    print(f"Practical implementation length: {len(practical_impl)} chars")

    key_takeaways = [
        "Inimigo em Comum (Common Enemy) & O Papel do Crusader: Posicionar a oferta não como produto comum, mas como uma causa que combate um sistema desleal (Wall Street e a grande mídia financeira) em defesa do investidor comum.",
        "Lift Letter & Pacote Promocional Integrado: A carta inicial (Págs 1-2) atua como elevador de leitura, vendendo a urgência de consumir o relatório especial censurado (Págs 3-24) antes da conversão (Págs 25-33).",
        "Regra dos Três Dedos (3-Fingers Rule): Posicionar a grande promessa e o benefício central logo abaixo da manchete principal na página de abertura.",
        "Secret of Secrets & Efeito Pote de Biscoitos (Cookie Jar Effect): Explorar o apetite humano por informações proibidas e censuradas para multiplicar o valor percebido da mensagem.",
        "Estrutura dos 6 Segredos Proibidos: Divisão do argumento em 6 capítulos concatenados (insiders vendendo, inflação disparando, falha do buy and hold, recessão por juros, bolha pontocom e estratégia de queda).",
        "Talk the Talk com Tradução Acessível: Alternar termos técnicos sofisticados do mercado com simplificações contundentes ('traduzindo: o Fed não está brincando').",
        "Arquitetura de Oferta em Múltiplas Camadas: A assinatura de 36 edições vem ancorada com 3 relatórios privados, fita de áudio exclusiva, e-mail com 5 dias de antecedência e software do site.",
        "Fronteira Ética entre Persuasão e Manipulação: Distinguir a força da causa e da narrativa legítima do uso de medo paranoico, promessas financeiras desmedidas ($2.500 em $100k) ou conspirações sem comprovação independente."
    ]

    actionable_steps = [
        "1. Utilizar o lead de Prior Contact ('já escrevi para você antes') para retomar uma conversa ou diagnóstico prévio, conferindo continuidade narrativa.",
        "2. Estabelecer o High Hurdle: comunicar a gravidade e o ineditismo da mensagem assumindo custos e dedicação pessoal do autor/especialista.",
        "3. Identificar o inimigo em comum legítimo (a ineficiência do mercado, a falta de transparência ou a superficialidade de serviços concorrentes).",
        "4. Posicionar o porta-voz como Crusader: alguém com experiência de bastidores que decidiu lutar pela causa e autonomia do cliente.",
        "5. Aplicar a Regra dos Três Dedos: certificar-se de que a promessa e o benefício apareçam imediatamente após o título nas páginas de entrada.",
        "6. Construir capítulos de argumentação (como os 6 Segredos Proibidos) que se retroalimentam e sustentam uma única grande ideia (One Big Idea).",
        "7. Empilhar múltiplos formatos de prova (Proof Stacking): tabelas, dados históricos, gráficos de índices e depoimentos com contexto e especificidade.",
        "8. Inserir canais de contato e conversão (telefone gratuito/links) em todas as páginas para eliminar atrito de compra.",
        "9. Desenvolver uma Reply Page (Página de Resposta) que resuma todo o valor, as opções comerciais e as garantias na hora da decisão final."
    ]

    framework_breakdown = {
        "fase_1_carta_apresentacao_lift_letter": {
            "nome": "Contato Anterior, High Hurdle e Denúncia",
            "elementos": ["Prior Contact lead ('Já escrevi para você')", "Denúncia de censura pelo establishment", "Posicionamento do Crusader que arrisca tudo", "Condução para o relatório especial"]
        },
        "fase_2_relatorio_especial_6_segredos": {
            "nome": "O Relatório Especial e os 6 Segredos Proibidos",
            "elementos": ["Manchete 3-Fingers Rule", "A grande ideia central (lucro na queda)", "Sequência dos 6 Segredos Proibidos", "Provas matemáticas, gráficas e lista de vendas de insiders", "Subtítulos que contam a história sozinhos"]
        },
        "fase_3_oferta_composta_e_reply_page": {
            "nome": "Arquitetura da Oferta, Garantia e Fechamento",
            "elementos": ["Planos de 12, 24 e 36 edições", "Três relatórios bônus (ouro, banda larga, quebra) + Fita de áudio", "Acesso por e-mail com 5 dias de vantagem", "Garantia incondicional estendida", "Página de resposta (Reply Page) autosuficiente"]
        }
    }

    target_niches = [
        "Newsletters Financeiras, Relatórios de Macroeconomia e Casas de Análise Independente",
        "Consultorias Estratégicas B2B com Posicionamento Forte contra Práticas Obsoletas",
        "Estúdios de Branding, Posicionamento e Comunicação de Alto Valor",
        "Campanhas de Lançamento de Infoprodutos e Mentorias de Alta Complexidade",
        "Plataformas de Tecnologia e Inteligência com Modelos de Assinatura Recorrente"
    ]

    # 1. Update Database
    db = SessionLocal()
    try:
        item = db.query(LibraryItem).filter(LibraryItem.id == 3439).first()
        if not item:
            print("[ERRO] Item 3439 não encontrado no banco de dados!")
            return

        item.title = "Wall Street Underground: Os Segredos Proibidos de Wall Street (AWAI #11)"
        item.original_author = "Nick Guarino / AWAI Hall of Fame"
        item.body_text = letter_text

        meta = dict(item.metadata_json or {})
        meta["has_transcription"] = True
        meta["transcription_status"] = "completed"
        meta["author"] = "Nick Guarino / AWAI Hall of Fame"
        meta["source_file"] = "11. Wall Street Underground.pdf"
        meta["letter_number"] = 11
        meta["total_pages"] = 33
        meta["has_commented_study"] = True
        meta["study_summary"] = "Análise completa da campanha de 33 páginas da Wall Street Underground: Inimigo comum, arquétipo do Crusader, Lift Letter de entrada, os 6 Segredos Proibidos, empilhamento de provas, psicologia dos subtítulos, arquitetura de oferta em camadas e distinção ética entre persuasão e manipulação."
        meta["last_transcribed_at"] = datetime.now(timezone.utc).isoformat()
        item.metadata_json = meta
        item.updated_at = datetime.now(timezone.utc)

        study = db.query(LibraryItemStudy).filter(LibraryItemStudy.library_item_id == 3439).first()
        if not study:
            study = LibraryItemStudy(
                library_item_id=3439,
                title="Estudo Estratégico & Aplicação Prática: Wall Street Underground Letter #11",
                study_text=study_text,
                practical_implementation=practical_impl,
                key_takeaways=key_takeaways,
                actionable_steps=actionable_steps,
                framework_breakdown=framework_breakdown,
                target_niches=target_niches,
                metadata_json={
                    "letter_number": 11,
                    "source": "AWAI Direct Mail Hall of Fame",
                    "original_file": "11. Wall Street Underground.pdf",
                    "author": "Nick Guarino",
                    "pages": 33,
                    "letter_char_count": len(letter_text),
                    "study_char_count": len(study_text),
                    "practical_char_count": len(practical_impl),
                    "updated_at": datetime.now(timezone.utc).isoformat()
                }
            )
            db.add(study)
            print("[DB] Criando novo estudo para item 3439")
        else:
            study.title = "Estudo Estratégico & Aplicação Prática: Wall Street Underground Letter #11"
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
            print("[DB] Atualizando estudo existente para item 3439")

        db.commit()
        print(f"[DB OK] Item 3439 atualizado com sucesso. Body: {len(letter_text)} chars, Study: {len(study_text)} chars, Practical: {len(practical_impl)} chars")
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
            if "wall street underground" in source.lower() or "wall street underground" in title.lower() or entry.get("id") == 3439 or idx == 35:
                entry["id"] = 3439
                entry["title"] = "Wall Street Underground: Os Segredos Proibidos de Wall Street (AWAI #11)"
                entry["author"] = "Nick Guarino / AWAI Hall of Fame"
                entry["full_text"] = letter_text
                entry["commented_study"] = study_text
                entry["practical_implementation"] = practical_impl
                entry["has_transcription"] = True
                entry["transcription_status"] = "completed"
                entry["key_takeaways"] = key_takeaways
                entry["actionable_steps"] = actionable_steps
                entry["target_niches"] = target_niches
                entry["study_metadata"] = {
                    "letter_number": 11,
                    "pages": 33,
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
            print(f"[AVISO] Não foi possível encontrar Wall Street Underground em {cat_path}")

    print("\n[SUCESSO] Processamento da Transcrição 10 concluído com perfeição!")

if __name__ == "__main__":
    main()
