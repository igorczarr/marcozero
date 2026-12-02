import os
import sys
import json
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv()

from database.connection import engine
from sqlalchemy import text

def main():
    print("Iniciando ingestão de Joe Karbo Letter #39 — The Lazy Man’s Way to Riches...")
    
    with open('scratch/joe_karbo_raw.txt', 'r', encoding='utf-8') as f:
        raw_text = f.read()

    m1_idx = raw_text.find('MÓDULO 1 — TRANSCRIÇÃO TRADUZIDA')
    m2_idx = raw_text.find('MÓDULO 2 — DEBRIEFING E ESTUDO ESTRATÉGICO')
    m3_idx = raw_text.find('MÓDULO 3 — EXTRAÇÃO E IMPLEMENTAÇÃO ESTRATÉGICA')

    if m2_idx == -1 or m3_idx == -1:
        print("[ERRO] Não foi possível localizar os marcadores dos módulos no texto!")
        sys.exit(1)

    body_text = raw_text[:m2_idx].strip()
    study_text = raw_text[m2_idx:m3_idx].strip()
    practical_text = raw_text[m3_idx:].strip()

    print(f"Body text (Anúncio Traduzido): {len(body_text)} caracteres")
    print(f"Study text (Debriefing): {len(study_text)} caracteres")
    print(f"Practical text (Implementação): {len(practical_text)} caracteres")

    # Derivative slices
    s22_idx = raw_text.find('22. Cinco variações de gancho — desenvolvimento completo')
    s23_idx = raw_text.find('23. Linhas argumentativas — da provocação à decisão')
    s24_idx = raw_text.find('24. Linha editorial — transformar a carta em um sistema contínuo de conteúdo')
    s25_idx = raw_text.find('25. Arquitetura de oferta — da promessa à resposta')
    s27_idx = raw_text.find('27. Template completo de anúncio — versão longa')
    s28_idx = raw_text.find('28. Template de anúncio — versões por canal')
    s29_idx = raw_text.find('29. Template de carrossel — 12 slides')
    s30_idx = raw_text.find('30. Exemplo aplicado a um estúdio de branding')
    s31_idx = raw_text.find('31. Outras adaptações por modelo de negócio')

    ganchos_body = raw_text[s22_idx:s23_idx].strip()
    editorial_body = raw_text[s24_idx:s25_idx].strip()
    oferta_body = raw_text[s25_idx:s27_idx].strip()

    # Exemplo aplicado branding
    exemplo_branding = raw_text[s30_idx:s31_idx].strip()
    ex_anuncio_idx = exemplo_branding.find('30.3. Anúncio preenchido')
    ex_carrossel_idx = exemplo_branding.find('30.4. Carrossel preenchido — 10 telas')
    ex_limites_idx = exemplo_branding.find('30.5. Oferta e limites')

    if ex_anuncio_idx != -1 and ex_carrossel_idx != -1:
        anuncio_exemplo = exemplo_branding[ex_anuncio_idx:ex_carrossel_idx].strip()
        carrossel_exemplo = exemplo_branding[ex_carrossel_idx:ex_limites_idx].strip()
    else:
        anuncio_exemplo = ""
        carrossel_exemplo = ""

    anuncios_templates = raw_text[s27_idx:s29_idx].strip()
    anuncio_body = anuncios_templates + "\n\n---\n\n### Exemplo Prático Aplicado (Estúdio de Branding B2B)\n\n" + anuncio_exemplo

    carrossel_template = raw_text[s29_idx:s30_idx].strip()
    carrossel_body = carrossel_template + "\n\n---\n\n### Exemplo Prático Aplicado (Estúdio de Branding B2B)\n\n" + carrossel_exemplo

    key_takeaways = [
        "Tensão Dialética na Headline ('The Lazy Man’s Way to Riches'): Une dois conceitos aparentemente incompatíveis (preguiça e riqueza) para romper o padrão mental de que renda depende puramente de horas trabalhadas.",
        "Subheadline Filosófica de Diagnóstico: 'A maioria das pessoas está ocupada demais ganhando a vida para conseguir ganhar dinheiro' — separa sobrevivência operacional de acumulação patrimonial.",
        "Demonstração Autorreferencial do Método: Afirma levar 2 horas para escrever o anúncio e prever ganhos de US$ 50k a US$ 100k, transformando a própria peça publicitária em prova viva de alavancagem.",
        "Transparência Desarmadora sobre a Margem: Revela que o material custa 50 centavos e cobra US$ 10, desarmando o cinismo do leitor ao demonstrar que o valor está na sabedoria, não no papel.",
        "Garantia Operacional Incomum (Cheque não depositado por 31 dias): Remove completamente o risco de desembolso imediato, dando tempo ao leitor para testar o método antes do dinheiro sair de sua custódia.",
        "Remoção Sistemática de Objeções: Elimina pré-requisitos convencionais (educação, capital, sorte, talento, juventude e experiência) com exemplos concretos de pessoas reais.",
        "Empilhamento de Provas com Validação Externa (Declaração do Contador): Acrescenta declaração juramentada de CPA atestando patrimônio superior a US$ 1 milhão e referência bancária nominal.",
        "Adaptação Ética Contemporânea (Alavancagem vs. Dinheiro Fácil): Traduz o conceito 'preguiçoso' de 1978 para a moderna alavancagem: eliminar esforço improdutivo, organizar sistemas e priorizar decisões de alto impacto."
    ]

    actionable_steps = [
        "1. Questionar a crença convencional do mercado de que esforço bruto e jornadas exaustivas são a única chave para o sucesso.",
        "2. Utilizar uma subheadline com tese diagnóstica profunda que ressignifique a causa da estagnação do cliente.",
        "3. Expor margens ou custos com transparência desarmadora quando o valor entregue superar desproporcionalmente o custo físico da solução.",
        "4. Criar uma política de redução de risco ousada e operacionalmente tangível (período de teste, garantia de retenção ou marcos de aprovação).",
        "5. Antecipar e responder metadados de objeções (tempo, capacitação, recursos iniciais) com contraexemplos e casos documentados.",
        "6. Fornecer provas documentais de terceiros confiáveis para fatos cruciais da narrativa (certificados, auditorias, declarações de contabilidade).",
        "7. Estruturar a linha editorial em torno de alavancagem: ensinar o público a identificar retrabalho, custos invisíveis e gargalos de decisão.",
        "8. Desenvolver uma arquitetura de oferta em 5 níveis, garantindo que o cliente possa experimentar um diagnóstico de baixo atrito antes de contratar o serviço completo.",
        "9. Encerrar anúncios com fechamentos binários de custo de oportunidade ('Daqui a 30 dias você estará apenas 30 dias mais velho...')."
    ]

    framework_breakdown = {
        "fase_1_quebra_de_crenca_e_estilo_de_vida": {
            "nome": "Contraste Dialético, Tese e Prova de Estilo de Vida",
            "elementos": [
                "Headline 'The Lazy Man’s Way to Riches'",
                "Subheadline 'Ocupado demais ganhando a vida...'",
                "Contraste entre 18 horas de esforço e enriquecer fazendo menos",
                "Inventário concreto de bens, escritório na praia e tempo com a família"
            ]
        },
        "fase_2_desconstrucao_de_objecoes_e_prova_social": {
            "nome": "Eliminação de Barreiras e Empilhamento de Provas",
            "elementos": [
                "O que o método NÃO exige (educação, capital, sorte, talento, juventude, experiência)",
                "Bloco antes/depois de transformação rápida (dívidas de 50k a 1M)",
                "Depoimentos variados de 7k a 260k",
                "Declaração juramentada do contador e referência bancária"
            ]
        },
        "fase_3_garantia_incomum_e_fechamento_binario": {
            "nome": "Garantia de 31 Dias Sem Depósito e Cupom de Microcompromisso",
            "elementos": [
                "Garantia de retenção do cheque por 31 dias",
                "Margem exposta: US$ 9,50 de lucro vs. 100x de valor para o cliente",
                "Pergunta de autoridade: 'Quantos deles são milionários?'",
                "Cupom postal na primeira pessoa com microcompromisso"
            ]
        }
    }

    target_niches = [
        "Consultorias de Gestão, Estratégia Empresarial e Otimização de Processos",
        "Estúdios de Branding, Posicionamento e Direção Criativa B2B",
        "Agências de Marketing Digital, Performance e Gestão de Mídias",
        "Mentorias Executivas, Treinamentos de Produtividade e Liderança",
        "Empresas SaaS, Ferramentas de Automação e Soluções de Eficiência Operacional"
    ]

    now_iso = datetime.now(timezone.utc).isoformat()

    # 1. DATABASE UPDATES
    with engine.begin() as conn:
        res = conn.execute(text("SELECT id, title, metadata_json FROM library_items WHERE id = 3421")).fetchone()
        if not res:
            print("[ERRO] Item 3421 não existe no banco!")
            sys.exit(1)

        meta_3421 = dict(res[2] or {})
        meta_3421.update({
            "author": "Joe Karbo / AWAI Hall of Fame",
            "source_file": "27. smpl_HoF_cw_39.pdf",
            "letter_number": 39,
            "total_pages": 1,
            "has_transcription": True,
            "transcription_status": "completed",
            "has_commented_study": True,
            "study_summary": "Estudo analítico e prático da mais famosa peça de alavancagem da história: a dialética entre esforço e resultado, a subhead diagnóstica, desmontagem de 6 objeções capitais, declaração juramentada de CPA, garantia de 31 dias sem depósito e aplicação contemporânea para consultoria e branding.",
            "last_transcribed_at": now_iso
        })

        tags_3421 = ["Joe Karbo", "AWAI Hall of Fame", "Alavancagem", "Finanças", "Quebra de Crença", "Garantia Incomum", "Space Ad", "Prova Social"]

        conn.execute(
            text("""
                UPDATE library_items
                SET title = :title,
                    original_author = :author,
                    description = :description,
                    body_text = :body,
                    tags = :tags,
                    metadata_json = :meta,
                    updated_at = NOW()
                WHERE id = 3421
            """),
            {
                "title": "Joe Karbo: The Lazy Man's Way to Riches — O Caminho do Homem Preguiçoso para a Riqueza (AWAI #39)",
                "author": "Joe Karbo / AWAI Hall of Fame",
                "description": "Anúncio clássico de página inteira de 1978: headline de tensão dialética, subheadline com tese diagnóstica, eliminação de objeções, declaração juramentada de contador e garantia de 31 dias sem depósito.",
                "body": body_text,
                "tags": json.dumps(tags_3421, ensure_ascii=False),
                "meta": json.dumps(meta_3421, ensure_ascii=False)
            }
        )
        print("[DB OK] Item 3421 atualizado.")

        # Update or Insert study
        study_meta = {
            "letter_number": 39,
            "source": "AWAI Direct Mail Hall of Fame",
            "original_file": "27. smpl_HoF_cw_39.pdf",
            "author": "Joe Karbo",
            "pages": 1,
            "letter_char_count": len(body_text),
            "study_char_count": len(study_text),
            "practical_char_count": len(practical_text),
            "updated_at": now_iso
        }

        study_exists = conn.execute(text("SELECT id FROM library_item_studies WHERE library_item_id = 3421")).fetchone()
        if study_exists:
            conn.execute(
                text("""
                    UPDATE library_item_studies
                    SET title = :title,
                        study_text = :study_text,
                        practical_implementation = :practical_implementation,
                        key_takeaways = :key_takeaways,
                        actionable_steps = :actionable_steps,
                        framework_breakdown = :framework_breakdown,
                        target_niches = :target_niches,
                        metadata_json = :metadata_json,
                        updated_at = NOW()
                    WHERE library_item_id = 3421
                """),
                {
                    "title": "Estudo Estratégico & Engenharia Persuasiva: Joe Karbo — The Lazy Man’s Way to Riches (Letter #39)",
                    "study_text": study_text,
                    "practical_implementation": practical_text,
                    "key_takeaways": json.dumps(key_takeaways, ensure_ascii=False),
                    "actionable_steps": json.dumps(actionable_steps, ensure_ascii=False),
                    "framework_breakdown": json.dumps(framework_breakdown, ensure_ascii=False),
                    "target_niches": json.dumps(target_niches, ensure_ascii=False),
                    "metadata_json": json.dumps(study_meta, ensure_ascii=False)
                }
            )
            print("[DB OK] Estudo existente atualizado para item 3421.")
        else:
            conn.execute(
                text("""
                    INSERT INTO library_item_studies (
                        library_item_id, title, study_text, practical_implementation,
                        key_takeaways, actionable_steps, framework_breakdown, target_niches,
                        metadata_json, created_at, updated_at
                    ) VALUES (
                        3421, :title, :study_text, :practical_implementation,
                        :key_takeaways, :actionable_steps, :framework_breakdown, :target_niches,
                        :metadata_json, NOW(), NOW()
                    )
                """),
                {
                    "title": "Estudo Estratégico & Engenharia Persuasiva: Joe Karbo — The Lazy Man’s Way to Riches (Letter #39)",
                    "study_text": study_text,
                    "practical_implementation": practical_text,
                    "key_takeaways": json.dumps(key_takeaways, ensure_ascii=False),
                    "actionable_steps": json.dumps(actionable_steps, ensure_ascii=False),
                    "framework_breakdown": json.dumps(framework_breakdown, ensure_ascii=False),
                    "target_niches": json.dumps(target_niches, ensure_ascii=False),
                    "metadata_json": json.dumps(study_meta, ensure_ascii=False)
                }
            )
            print("[DB OK] Novo estudo inserido para item 3421.")

        # Derivatives definition
        derivatives = [
            {
                "id": 3690,
                "title": "Gancho: Quebra de Crença, Alavancagem & Custo Invisível — [Joe Karbo]",
                "category": "Ganchos",
                "item_type": "hook",
                "description": "5 variações de abertura de alto impacto (A Quebra de Crença, O Custo da Agenda Cheia, A Alavancagem, A Prova Antes da Mudança, O Custo de Continuar Igual) extraídas da Carta #39.",
                "tags": ["Joe Karbo", "Ganchos", "Implementação Prática"],
                "body_text": ganchos_body,
                "metadata_json": {
                    "source_file": "27. smpl_HoF_cw_39.pdf",
                    "parent_item_id": 3421,
                    "framework": "Tensão Dialética, Alavancagem & Garantia Incomum",
                    "target_niches": target_niches
                }
            },
            {
                "id": 3691,
                "title": "Carrossel: Sua Agenda Está Cheia, Mas Sua Empresa Avança? (12 Lâminas)",
                "category": "Carrosséis",
                "item_type": "carousel",
                "description": "Roteiro completo de carrossel em 12 lâminas (Quebra de Crença, Sintomas de Retrabalho, Nova Explicação, Mecanismo e Oferta) com exemplo aplicado de branding.",
                "tags": ["Joe Karbo", "Carrosséis", "Implementação Prática"],
                "body_text": carrossel_body,
                "metadata_json": {
                    "source_file": "27. smpl_HoF_cw_39.pdf",
                    "parent_item_id": 3421,
                    "framework": "Tensão Dialética, Alavancagem & Garantia Incomum",
                    "target_niches": target_niches
                }
            },
            {
                "id": 3692,
                "title": "Anúncio: Da Sobrecarga Operacional à Alavancagem — Meta Ads & Redes",
                "category": "Anúncios",
                "item_type": "ad",
                "description": "Templates completos de anúncio (versão longa editorial, versão curta para redes, orientado a prova e retargeting) com exemplo aplicado de branding.",
                "tags": ["Joe Karbo", "Anúncios", "Implementação Prática"],
                "body_text": anuncio_body,
                "metadata_json": {
                    "source_file": "27. smpl_HoF_cw_39.pdf",
                    "parent_item_id": 3421,
                    "framework": "Tensão Dialética, Alavancagem & Garantia Incomum",
                    "target_niches": target_niches
                }
            },
            {
                "id": 3693,
                "title": "Oferta: Alavancagem em 5 Níveis & Garantia Incomum de 31 Dias (Mecanismo Karbo)",
                "category": "Oferta",
                "item_type": "letter",
                "description": "Arquitetura completa de oferta em 5 níveis, política de segurança e matriz de garantia operacional de 31 dias baseada na lendária oferta de Joe Karbo.",
                "tags": ["Joe Karbo", "Oferta", "Implementação Prática"],
                "body_text": oferta_body,
                "metadata_json": {
                    "source_file": "27. smpl_HoF_cw_39.pdf",
                    "parent_item_id": 3421,
                    "framework": "Tensão Dialética, Alavancagem & Garantia Incomum",
                    "target_niches": target_niches
                }
            },
            {
                "id": 3694,
                "title": "Linha Editorial: Da Atividade ao Progresso em 7 Pilares (Joe Karbo)",
                "category": "Linha Editorial",
                "item_type": "script",
                "description": "Estratégia editorial contínua em 7 pilares com calendário de 4 semanas para ensinar o mercado a diferenciar esforço de resultado real.",
                "tags": ["Joe Karbo", "Linha Editorial", "Implementação Prática"],
                "body_text": editorial_body,
                "metadata_json": {
                    "source_file": "27. smpl_HoF_cw_39.pdf",
                    "parent_item_id": 3421,
                    "framework": "Tensão Dialética, Alavancagem & Garantia Incomum",
                    "target_niches": target_niches
                }
            }
        ]

        for d in derivatives:
            d_exists = conn.execute(text("SELECT id FROM library_items WHERE id = :id"), {"id": d["id"]}).fetchone()
            if d_exists:
                conn.execute(
                    text("""
                        UPDATE library_items
                        SET title = :title,
                            category = :category,
                            item_type = :item_type,
                            description = :description,
                            body_text = :body_text,
                            tags = :tags,
                            metadata_json = :metadata_json,
                            updated_at = NOW()
                        WHERE id = :id
                    """),
                    {
                        "id": d["id"],
                        "title": d["title"],
                        "category": d["category"],
                        "item_type": d["item_type"],
                        "description": d["description"],
                        "body_text": d["body_text"],
                        "tags": json.dumps(d["tags"], ensure_ascii=False),
                        "metadata_json": json.dumps(d["metadata_json"], ensure_ascii=False)
                    }
                )
                print(f"[DB OK] Derivado {d['id']} atualizado.")
            else:
                conn.execute(
                    text("""
                        INSERT INTO library_items (
                            id, title, category, item_type, description, body_text,
                            tags, metadata_json, created_at, updated_at
                        ) VALUES (
                            :id, :title, :category, :item_type, :description, :body_text,
                            :tags, :metadata_json, NOW(), NOW()
                        )
                    """),
                    {
                        "id": d["id"],
                        "title": d["title"],
                        "category": d["category"],
                        "item_type": d["item_type"],
                        "description": d["description"],
                        "body_text": d["body_text"],
                        "tags": json.dumps(d["tags"], ensure_ascii=False),
                        "metadata_json": json.dumps(d["metadata_json"], ensure_ascii=False)
                    }
                )
                print(f"[DB OK] Derivado {d['id']} inserido com sucesso.")

    # 2. CATALOG SYNCHRONIZATION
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

        # Update primary item at index 17 or matching cw_39
        updated_primary = False
        for idx, entry in enumerate(catalog):
            source = str(entry.get("source_file", "")).lower()
            title = str(entry.get("title", "")).lower()
            eid = entry.get("id")

            if "cw_39" in source or "carta #39" in title or "karbo" in title or eid == 3421:
                entry["id"] = 3421
                entry["title"] = "Joe Karbo: The Lazy Man's Way to Riches — O Caminho do Homem Preguiçoso para a Riqueza (AWAI #39)"
                entry["author"] = "Joe Karbo / AWAI Hall of Fame"
                entry["description"] = "Anúncio clássico de página inteira de 1978: headline de tensão dialética, subheadline com tese diagnóstica, eliminação de objeções, declaração juramentada de contador e garantia de 31 dias sem depósito."
                entry["full_text"] = body_text
                entry["commented_study"] = study_text
                entry["practical_implementation"] = practical_text
                entry["has_transcription"] = True
                entry["transcription_status"] = "completed"
                entry["key_takeaways"] = key_takeaways
                entry["actionable_steps"] = actionable_steps
                entry["target_niches"] = target_niches
                entry["study_metadata"] = {
                    "letter_number": 39,
                    "pages": 1,
                    "source": "AWAI Direct Mail Hall of Fame",
                    "letter_char_count": len(body_text),
                    "study_char_count": len(study_text),
                    "practical_char_count": len(practical_text),
                    "updated_at": now_iso
                }
                print(f"[CATALOG OK] Item principal 3421 atualizado no índice {idx} de {cat_path}")
                updated_primary = True
                break

        if not updated_primary:
            print(f"[ERRO] Não encontrou item principal para Joe Karbo em {cat_path}")

        # Update or append derivatives
        existing_ids = {item.get("id"): idx for idx, item in enumerate(catalog) if item.get("id") is not None}

        for d in derivatives:
            entry_data = {
                "id": d["id"],
                "title": d["title"],
                "category": d["category"],
                "type": d["item_type"],
                "author": "Joe Karbo",
                "description": d["description"],
                "body_text": d["body_text"],
                "full_text": d["body_text"],
                "source_file": d["metadata_json"]["source_file"],
                "parent_item_id": d["metadata_json"]["parent_item_id"],
                "framework": d["metadata_json"]["framework"],
                "target_niches": d["metadata_json"]["target_niches"],
                "tags": d["tags"]
            }

            if d["id"] in existing_ids:
                catalog[existing_ids[d["id"]]] = entry_data
                print(f"[CATALOG OK] Derivado {d['id']} atualizado em {cat_path}")
            else:
                catalog.append(entry_data)
                print(f"[CATALOG OK] Derivado {d['id']} adicionado a {cat_path}")

        with open(cat_path, "w", encoding="utf-8") as f:
            json.dump(catalog, f, ensure_ascii=False, indent=2)
        print(f"[CATALOG SALVO] {cat_path} com {len(catalog)} itens no total.")

    print("\n[SUCESSO COMPLETO] Joe Karbo Letter #39 ingerida com sucesso!")

if __name__ == "__main__":
    main()
