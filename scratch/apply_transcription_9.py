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
    with open('scratch/popular_mechanics_raw.txt', 'r', encoding='utf-8') as f:
        raw_text = f.read()

    idx_start = raw_text.find("# POPULAR MECHANICS LETTER #12")
    if idx_start == -1:
        idx_start = 0

    idx_m2 = raw_text.find("# MÓDULO 2")
    idx_s20 = raw_text.find("# 20. Como transformar essa estrutura")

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
        "Johnson Box como Qualificador Pré-Lead: Bloco superior em destaque antes da saudação que define os valores do leitor (quer viver melhor, trabalha duro, paga as contas) e entrega o Volume I grátis.",
        "Lead 'I'm Like You' & Identidade do Homem Comum: Conectar-se com a dignidade do trabalhador prático que não tem medo de sujar as mãos para economizar dinheiro contra 'parasitas e aproveitadores'.",
        "Anotações Manuscritas (One-on-One Voice): Margens com caligrafia pessoal que criam uma segunda camada de conversa íntima ('Because you're my kind of guy', 'You be the judge!').",
        "Fascinations com Especificidade de Páginas: Despertar micro-desejos imediatos citando projetos exatos com números de páginas (hóquei de mesa na pág. 50, estufa nas págs. 30-32, manutenção de carro na pág. 178).",
        "Antecipação Desarmadora da Desconfiança: Confrontar a dúvida natural do leitor ('Tem que haver alguma pegadinha? Talvez haja. Você é quem decide!').",
        "Soft Offer com Continuidade (Continuity Offer): O Volume I é 100% grátis e definitivo; o Volume II vem para teste de 14 dias ($5,95) e abre a coleção completa de 20 volumes.",
        "Demonstração de Economia como Retorno (ROI Prático): Reparos de funilaria em casa e manutenção automotiva economizando $150 de uma conta anual de $200.",
        "Utilidade Permanente ('Como Fazer'): Posicionar o produto não como leitura descartável, mas como enciclopédia de consulta duradoura na bancada da oficina."
    ]

    actionable_steps = [
        "1. Implementar a Johnson Box no topo da peça para qualificar os valores do leitor e antecipar o grande benefício antes do lead formal.",
        "2. Utilizar o lead 'I'm Like You': validar o esforço prático, a honestidade e a ética de trabalho do público com um agradecimento sincero ('Muito Obrigado').",
        "3. Definir o inimigo em comum legítimo: a ineficiência, o desperdício de dinheiro com serviços triviais ou a dependência desnecessária.",
        "4. Traduzir especificações físicas do produto em utilidade prática (páginas abertas na bancada, capas resistentes a graxa, diagramas ilustrados passo a passo).",
        "5. Redigir Fascinations direcionadas: usar perguntas situacionais ligadas a dores e hobbies cotidianos com soluções práticas imediatas.",
        "6. Reconhecer e desarmar o ceticismo: admitir abertamente a intenção comercial e dar ao leitor a autonomia total de julgamento.",
        "7. Estruturar a Soft Offer de entrada (amostra sem compromisso) que se converte organicamente em um modelo de continuidade/assinatura recorrente.",
        "8. Incorporar anotações marginais manuscritas para quebrar a frieza do layout e estabelecer proximidade humana.",
        "9. Finalizar com garantias categóricas (Nossa Promessa) e P.S. abrangente que reafirma a identidade do leitor e o senso de urgência."
    ]

    framework_breakdown = {
        "etapa_1_johnson_box_identificacao": {
            "nome": "Johnson Box e Qualificação I'm Like You",
            "elementos": ["Filtro de valores (Trabalho duro, independência financeira)", "Presente anunciado (Volume I Grátis)", "Inimigo em comum (Parasitas e aproveitadores)", "Gratidão sincera ao homem prático"]
        },
        "etapa_2_fascinations_demonstracao": {
            "nome": "Fascinations e Demonstração Concreta",
            "elementos": ["Fascinations com direcionamento de páginas", "Especificidade física da enciclopédia", "Casos reais de economia (Funilaria e oficina)", "Desarme de desconfiança ('Talvez haja pegadinha')"]
        },
        "etapa_3_continuidade_garantia": {
            "nome": "Soft Offer, Continuidade e Nossa Promessa",
            "elementos": ["Volume I mantido gratuitamente pelo leitor", "Volume II sob aprovação de 14 dias ($5,95)", "Continuidade dos 20 volumes com cancelamento a qualquer momento", "Garantia 'Nossa Promessa' (Não é clube do livro)"]
        }
    }

    target_niches = [
        "Cursos Profissionalizantes, Oficinas e Capacitação Faça-Você-Mesmo (Marcenaria, Mecânica, Eletrônica)",
        "Empresas de Ferramentas, Equipamentos, Jardinagem e Manutenção Residencial",
        "Consultorias de Gestão e Finanças para Pequenas e Médias Empresas (Autonomia Operacional)",
        "Plataformas de Cursos Técnicos, Guias Práticos e Bibliotecas de Templates",
        "Clubes de Assinatura e Programas de Continuidade Baseados em Módulos Práticos"
    ]

    # 1. Update Database
    db = SessionLocal()
    try:
        item = db.query(LibraryItem).filter(LibraryItem.id == 3434).first()
        if not item:
            print("[ERRO] Item 3434 não encontrado no banco de dados!")
            return

        item.title = "Popular Mechanics: A Enciclopédia Faça-Você-Mesmo (AWAI #12)"
        item.original_author = "J. Michael Walters / AWAI Hall of Fame"
        item.body_text = letter_text

        meta = dict(item.metadata_json or {})
        meta["has_transcription"] = True
        meta["transcription_status"] = "completed"
        meta["author"] = "J. Michael Walters / AWAI Hall of Fame"
        meta["source_file"] = "10. Popular Mechanics.pdf"
        meta["letter_number"] = 12
        meta["total_pages"] = 4
        meta["has_commented_study"] = True
        meta["study_summary"] = "Análise completa da Popular Mechanics Letter #12: Johnson Box qualificadora, lead I'm Like You, anotações manuscritas conversacionais, Fascinations com páginas específicas, engenharia de Soft Offer com continuidade (20 volumes) e avaliação crítica com aplicações em cursos e consultoria."
        meta["last_transcribed_at"] = datetime.now(timezone.utc).isoformat()
        item.metadata_json = meta
        item.updated_at = datetime.now(timezone.utc)

        study = db.query(LibraryItemStudy).filter(LibraryItemStudy.library_item_id == 3434).first()
        if not study:
            study = LibraryItemStudy(
                library_item_id=3434,
                title="Estudo Estratégico & Aplicação Prática: Popular Mechanics Letter #12",
                study_text=study_text,
                practical_implementation=practical_impl,
                key_takeaways=key_takeaways,
                actionable_steps=actionable_steps,
                framework_breakdown=framework_breakdown,
                target_niches=target_niches,
                metadata_json={
                    "letter_number": 12,
                    "source": "AWAI Direct Mail Hall of Fame",
                    "original_file": "10. Popular Mechanics.pdf",
                    "author": "J. Michael Walters",
                    "pages": 4,
                    "letter_char_count": len(letter_text),
                    "study_char_count": len(study_text),
                    "practical_char_count": len(practical_impl),
                    "updated_at": datetime.now(timezone.utc).isoformat()
                }
            )
            db.add(study)
            print("[DB] Criando novo estudo para item 3434")
        else:
            study.title = "Estudo Estratégico & Aplicação Prática: Popular Mechanics Letter #12"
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
            print("[DB] Atualizando estudo existente para item 3434")

        db.commit()
        print(f"[DB OK] Item 3434 atualizado com sucesso. Body: {len(letter_text)} chars, Study: {len(study_text)} chars, Practical: {len(practical_impl)} chars")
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
            if "popular mechanics" in source.lower() or "popular mechanics" in title.lower() or entry.get("id") == 3434 or idx == 30:
                entry["id"] = 3434
                entry["title"] = "Popular Mechanics: A Enciclopédia Faça-Você-Mesmo (AWAI #12)"
                entry["author"] = "J. Michael Walters / AWAI Hall of Fame"
                entry["full_text"] = letter_text
                entry["commented_study"] = study_text
                entry["practical_implementation"] = practical_impl
                entry["has_transcription"] = True
                entry["transcription_status"] = "completed"
                entry["key_takeaways"] = key_takeaways
                entry["actionable_steps"] = actionable_steps
                entry["target_niches"] = target_niches
                entry["study_metadata"] = {
                    "letter_number": 12,
                    "pages": 4,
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
            print(f"[AVISO] Não foi possível encontrar Popular Mechanics em {cat_path}")

    print("\n[SUCESSO] Processamento da Transcrição 9 concluído com perfeição!")

if __name__ == "__main__":
    main()
