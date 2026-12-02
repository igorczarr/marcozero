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
    with open('scratch/ken_roberts_raw.txt', 'r', encoding='utf-8') as f:
        raw_text = f.read()

    idx_start = raw_text.find("# THE KEN ROBERTS COMPANY LETTER #15")
    if idx_start == -1:
        idx_start = 0

    idx_m2 = raw_text.find("# MÓDULO 2")
    idx_s20 = raw_text.find("# 20. Como transformar essa arquitetura")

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
        "Cordão de Veludo Implacável (Velvet Cord): Inverter a dinâmica da venda ao rejeitar a postura de vendedor necessitado ('não preciso do seu dinheiro; quero pessoas que façam acontecer').",
        "Indireção Narrativa (Indirection): Vender a oportunidade de participar de um projeto/novo livro com histórias de sucesso antes de apresentar o programa de treinamento.",
        "Mecanismo do Mistério & Open Loops: Sustentar a curiosidade ao longo de 14 páginas alimentando lacunas mentais sucessivas sobre a técnica de transformação.",
        "Transparência de Custos como Prova: Abrir detalhadamente os custos de postagem, listas, triagem e produção para justificar o preço de $180 como 'preço de custo'.",
        "Antecipação Sistemática de Objeções: Dialogar diretamente com o leitor cético, desmontando dúvidas sobre tempo, dinheiro, confiança, tom direto e capacidade.",
        "O Desafio Psicológico (The Gauntlet): Comparar a decisão de compra ao enfrentamento de medos mentais clássicos (andar de bicicleta, High Noon de Gary Cooper).",
        "Custo da Inércia: Confrontar gastos supérfluos cotidianos (TV a cabo, cinema, consultas médicas de 2 minutos) com o investimento na própria evolução.",
        "P.S. com Filtro de Compradores (Anti-Lookey-Loos): Desestimular curiosos e proibir propostas de MLM ou esquemas fiscais, blindando a exclusividade."
    ]

    actionable_steps = [
        "1. Estabelecer o Cordão de Veludo: delimitar logo na abertura quem é e quem não é o cliente ideal, comunicando que a oferta exige preparo e postura ativa.",
        "2. Desenvolver a narrativa Rags to Riches: relatar com franqueza a fase de tentativas frustradas para gerar conexão antes de apresentar a vitória.",
        "3. Apresentar autoridade por fatos e métricas reais: faturamento, alunos, impostos pagos e reconhecimento de mercado comprovável.",
        "4. Introduzir a grande descoberta de forma gradual (Open Loops dosados), despertando o desejo de conhecer a solução.",
        "5. Retirar a culpa do leitor: explicar que seus fracassos anteriores decorreram de métodos ineficientes, não de incapacidade pessoal.",
        "6. Traduzir benefícios abstratos em cenas visuais e metáforas cotidianas (ex: o carro novo, o vestido na festa, o turista vs o morador local).",
        "7. Estruturar a justificativa de preço abrindo a lógica dos custos operacionais ou ancorando em alternativas institucionais de alto valor.",
        "8. Mapear e rebater diretamente todas as objeções do prospect dentro do próprio texto da carta.",
        "9. Finalizar com qualificação rigorosa, garantia com termos inequívocos e um chamado que desafie a inércia do leitor."
    ]

    framework_breakdown = {
        "etapa_1_posicionamento_e_historia": {
            "nome": "Entrada Seletiva, Cordão de Veludo e Origem",
            "elementos": ["Abertura não-carente (Não preciso do seu dinheiro)", "Cordão de Veludo inicial", "História pessoal Rags to Riches", "Autoridade por resultados e credibilidade"]
        },
        "etapa_2_misterio_e_transformacao": {
            "nome": "Mistério, Indireção e Nova Percepção",
            "elementos": ["Open loops da descoberta", "Convite indireto para compor o novo livro", "Remoção de culpa do leitor", "Metáforas de percepção (Carro novo, Vestido, Turista vs Morador)", "Visualização do futuro"]
        },
        "etapa_3_oferta_objecoes_e_desafio": {
            "nome": "Abertura de Custos, Objeções e Desafio Final",
            "elementos": ["Abertura da planilha de custos da campanha", "Ancoragem ($1.000 / $1.295 / $10k)", "Bateria sistemática de 8 objeções", "Custo da inércia vs gastos rotineiros", "The Gauntlet (Superação do medo mental)", "P.S. com filtro para curiosos"]
        }
    }

    target_niches = [
        "Estúdios de Branding, Posicionamento e Estratégia Corporativa",
        "Consultorias de Alto Valor (Management, Financeira e Tributária)",
        "Programas de Mentoria, Masterminds e Educação Executiva Fechada",
        "Serviços B2B Especializados com Processos Seletivos de Clientes",
        "Treinamentos de Desenvolvimento Pessoal e Alta Performance"
    ]

    # 1. Update Database
    db = SessionLocal()
    try:
        item = db.query(LibraryItem).filter(LibraryItem.id == 3437).first()
        if not item:
            print("[ERRO] Item 3437 não encontrado no banco de dados!")
            return

        item.title = "The Ken Roberts Company Letter #15: A Técnica Incrível para o Sucesso"
        item.original_author = "Ken Roberts / AWAI Hall of Fame"
        item.body_text = letter_text

        meta = dict(item.metadata_json or {})
        meta["has_transcription"] = True
        meta["transcription_status"] = "completed"
        meta["author"] = "Ken Roberts / AWAI Hall of Fame"
        meta["source_file"] = "8. The Ken Roberts Company Letter.pdf"
        meta["letter_number"] = 15
        meta["total_pages"] = 14
        meta["has_commented_study"] = True
        meta["study_summary"] = "Análise completa da Ken Roberts Letter #15: Cordão de Veludo radical, mecanismo do mistério, indireção, Open Loops, abertura transparente de custos, desmantelamento de objeções e avaliação crítica contemporânea."
        meta["last_transcribed_at"] = datetime.now(timezone.utc).isoformat()
        item.metadata_json = meta
        item.updated_at = datetime.now(timezone.utc)

        study = db.query(LibraryItemStudy).filter(LibraryItemStudy.library_item_id == 3437).first()
        if not study:
            study = LibraryItemStudy(
                library_item_id=3437,
                title="Estudo Estratégico & Aplicação Prática: The Ken Roberts Company Letter #15",
                study_text=study_text,
                practical_implementation=practical_impl,
                key_takeaways=key_takeaways,
                actionable_steps=actionable_steps,
                framework_breakdown=framework_breakdown,
                target_niches=target_niches,
                metadata_json={
                    "letter_number": 15,
                    "source": "AWAI Direct Mail Hall of Fame",
                    "original_file": "8. The Ken Roberts Company Letter.pdf",
                    "author": "Ken Roberts",
                    "pages": 14,
                    "letter_char_count": len(letter_text),
                    "study_char_count": len(study_text),
                    "practical_char_count": len(practical_impl),
                    "updated_at": datetime.now(timezone.utc).isoformat()
                }
            )
            db.add(study)
            print("[DB] Criando novo estudo para item 3437")
        else:
            study.title = "Estudo Estratégico & Aplicação Prática: The Ken Roberts Company Letter #15"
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
            print("[DB] Atualizando estudo existente para item 3437")

        db.commit()
        print(f"[DB OK] Item 3437 atualizado com sucesso. Body: {len(letter_text)} chars, Study: {len(study_text)} chars, Practical: {len(practical_impl)} chars")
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
            if source == "8. The Ken Roberts Company Letter.pdf" or "ken roberts" in title.lower() or entry.get("id") == 3437 or idx == 33:
                entry["id"] = 3437
                entry["title"] = "The Ken Roberts Company Letter #15: A Técnica Incrível para o Sucesso"
                entry["author"] = "Ken Roberts / AWAI Hall of Fame"
                entry["full_text"] = letter_text
                entry["commented_study"] = study_text
                entry["practical_implementation"] = practical_impl
                entry["has_transcription"] = True
                entry["transcription_status"] = "completed"
                entry["key_takeaways"] = key_takeaways
                entry["actionable_steps"] = actionable_steps
                entry["target_niches"] = target_niches
                entry["study_metadata"] = {
                    "letter_number": 15,
                    "pages": 14,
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
            print(f"[AVISO] Não foi possível encontrar Ken Roberts em {cat_path}")

    print("\n[SUCESSO] Processamento da Transcrição 7 concluído com perfeição!")

if __name__ == "__main__":
    main()
