import os
import sys
import json
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv()

from database.connection import engine
from sqlalchemy import text

def main():
    print("Iniciando ingestão de The National Arbor Day Foundation Letter #33...")
    
    with open('scratch/arbor_day_raw.txt', 'r', encoding='utf-8') as f:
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

    print(f"Body text (Carta Traduzida): {len(body_text)} caracteres")
    print(f"Study text (Debriefing): {len(study_text)} caracteres")
    print(f"Practical text (Implementação): {len(practical_text)} caracteres")

    # Derivative slices
    s20_idx = raw_text.find('20. Cinco variações de gancho')
    s21_idx = raw_text.find('21. Linhas argumentativas — como sustentar a oferta')
    s22_idx = raw_text.find('22. Linha editorial — sete pilares')
    s23_idx = raw_text.find('23. Mecanismo de oferta — decomposição do pacote original')
    s26_idx = raw_text.find('26. Exemplo de aplicação — estúdio de branding')
    s27_idx = raw_text.find('27. Template completo de anúncio — estrutura Arbor Day')
    s28_idx = raw_text.find('28. Template completo de carrossel — 10 slides')
    s29_idx = raw_text.find('29. Checklist de implementação antes de publicar')

    ganchos_body = raw_text[s20_idx:s21_idx].strip()
    editorial_body = raw_text[s22_idx:s23_idx].strip()
    oferta_body = raw_text[s23_idx:s26_idx].strip()

    # Exemplo aplicado branding
    exemplo_branding = raw_text[s26_idx:s27_idx].strip()
    ex_anuncio_idx = exemplo_branding.find('Anúncio aplicado — versão demonstrativa')
    ex_carrossel_idx = exemplo_branding.find('Carrossel aplicado — versão demonstrativa')

    if ex_anuncio_idx != -1 and ex_carrossel_idx != -1:
        anuncio_exemplo = exemplo_branding[ex_anuncio_idx:ex_carrossel_idx].strip()
        carrossel_exemplo = exemplo_branding[ex_carrossel_idx:].strip()
    else:
        anuncio_exemplo = ""
        carrossel_exemplo = ""

    anuncio_template = raw_text[s27_idx:s28_idx].strip()
    anuncio_body = anuncio_template + "\n\n---\n\n### Exemplo Prático Aplicado (Estúdio de Branding B2B)\n\n" + anuncio_exemplo

    carrossel_template = raw_text[s28_idx:s29_idx].strip()
    carrossel_body = carrossel_template + "\n\n---\n\n### Exemplo Prático Aplicado (Estúdio de Branding B2B)\n\n" + carrossel_exemplo

    key_takeaways = [
        "Abertura por Eleição (Flattery & Status): Abertura com 'Parabéns, caro eleito!' eleva o destinatário de prospect comum a associado previamente selecionado por um conselho administrativo.",
        "Presente Tangível Conectado à Ação (10 Mudas Gratuitas): O bônus inicial não é um brinde passivo, mas um instrumento físico que ativa a primeira tarefa da missão coletiva (plantar).",
        "Ameaça Quantificada com Imagens Concretas: Transforma problemas abstratos de desmatamento em cenas visuais e tangíveis ('um campo de futebol por segundo', nuvens de poeira erodida).",
        "A Missão Acessível diante de um Problema Gigantesco: Em vez de paralisar o leitor com a escala planetária do problema, a carta oferece uma tarefa individual viável e imediata: plantar suas 10 mudas.",
        "Prova de Escala e Mobilização Nacional: Demonstra a vitalidade da causa listando centenas de rádios/TVs, 1.600 cidades Tree City USA e milhares de escolas mobilizadas.",
        "Liquidating Bonuses (Empilhamento Desproporcional de Benefícios): A soma de revista colorida, Tree Book, maçãs selecionadas com desconto, fins de semana de campo e descontos de 33% faz a contribuição de US$ 10 parecer insignificante.",
        "Garantia Específica de Crescimento: Substituição sem custo para qualquer muda que não vingue, blindando a experiência com o produto físico sem comprometer as finanças da organização.",
        "Fechamento Binário (Decisão SIM ou NÃO) e Apelo de Vaidade no P.S.: Exige uma resposta imediata pelo formulário destacável e inclui selos decorativos como insígnia pública de consciência cidadã."
    ]

    actionable_steps = [
        "1. Elevar o status do cliente logo no primeiro contato, tratando-o como convidado especial ou perfil selecionado para um grupo fundador ou piloto.",
        "2. Vincular qualquer presente de entrada (amostra, diagnóstico, ferramenta) a uma primeira ação prática que faça o cliente experimentar o método.",
        "3. Quantificar o problema do mercado por meio de metáforas visuais claras e fáceis de memorizar (ex: comparação de escala).",
        "4. Reduzir a distância entre a grande causa da empresa e a participação do cliente: propor uma missão inaugural simples e alcançável.",
        "5. Apresentar provas concretas de escala e movimento (parceiros, cidades atendidas, comunidades ativas) para eliminar a sensação de isolamento.",
        "6. Criar um pacote de bônus liquidantes cujos benefícios práticos de uso e economia superem dramaticamente o valor cobrado pela adesão.",
        "7. Estabelecer garantias focadas no ponto sensível da entrega que a operação pode controlar (como substituição ou revisão pontual).",
        "8. Utilizar fechamento binário claro (SIM ou NÃO) para eliminar a paralisia decisória e incentivar a resposta imediata.",
        "9. Encerrar no P.S. com um símbolo de pertencimento ou insígnia visual que o cliente possa exibir com orgulho."
    ]

    framework_breakdown = {
        "fase_1_reconhecimento_e_presente": {
            "nome": "Eleição Institucional e Presente Tangível",
            "elementos": [
                "Abertura de flattery 'Parabéns, caro eleito!'",
                "Lista detalhada de 10 espécies de mudas de árvores",
                "Urgência em colocar as mudas nas mãos do associado",
                "Lançamento do projeto nacional TREES FOR AMERICA"
            ]
        },
        "fase_2_causa_missao_e_prova": {
            "nome": "Ameaça Climática, Missão Acessível e Prova de Escala",
            "elementos": [
                "Quantificação visual (campo de futebol por segundo)",
                "Missão simples: plantar as mudas ou doar a outros",
                "Prova de escala: emissoras, Tree City USA, escolas",
                "Contraste entre futuro devastado e futuro fértil e sombreado"
            ]
        },
        "fase_3_liquidating_bonuses_e_fechamento": {
            "nome": "Empilhamento de Bônus, Preço de US$ 10 e Decisão Binária",
            "elementos": [
                "Garantia de crescimento das mudas (substituição)",
                "Liquidating bonuses (Revista, Tree Book, Maçãs, Member Weekends, Descontos)",
                "Revelação da contribuição modesta de US$ 10",
                "Formulário binário SIM/NÃO e selos de vaidade no P.S."
            ]
        }
    }

    target_niches = [
        "ONGs, Associações Civis, Causas Socioambientais e Captação de Recursos",
        "Clubes de Membros, Comunidades Exclusivas e Assinaturas Recorrentes",
        "Estúdios de Branding, Posicionamento e Comunicação Institucional com Propósito",
        "Marcas Sustentáveis, Produtos Ecológicos, Jardinagem e Paisagismo",
        "Negócios de Educação, Plataformas Culturais e Programas de Fidelidade"
    ]

    now_iso = datetime.now(timezone.utc).isoformat()

    # 1. DATABASE UPDATES
    with engine.begin() as conn:
        res = conn.execute(text("SELECT id, title, metadata_json FROM library_items WHERE id = 3415")).fetchone()
        if not res:
            print("[ERRO] Item 3415 não existe no banco!")
            sys.exit(1)

        meta_3415 = dict(res[2] or {})
        meta_3415.update({
            "author": "John Rosenow / AWAI Hall of Fame",
            "source_file": "26. smpl_HoF_cw_33.pdf",
            "letter_number": 33,
            "total_pages": 4,
            "has_transcription": True,
            "transcription_status": "completed",
            "has_commented_study": True,
            "study_summary": "Estudo analítico e prático da lendária carta da Arbor Day Foundation: flattery de entrada, presente ativador de missão, causa de impacto, bônus liquidantes que aniquilam o preço, fechamento binário e selos de identidade.",
            "last_transcribed_at": now_iso
        })

        tags_3415 = ["The National Arbor Day Foundation", "John Rosenow", "AWAI Hall of Fame", "Meio Ambiente", "Liquidating Bonuses", "Flattery", "Associação", "Mala Direta"]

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
                WHERE id = 3415
            """),
            {
                "title": "The National Arbor Day Foundation: Dez Árvores Gratuitas e a Missão Trees for America (AWAI #33)",
                "author": "John Rosenow / AWAI Hall of Fame",
                "description": "Mala direta clássica em 4 páginas: abertura por eleição, presente de 10 mudas gratuitas, mobilização nacional Trees for America, bônus liquidantes e associação por US$ 10.",
                "body": body_text,
                "tags": json.dumps(tags_3415, ensure_ascii=False),
                "meta": json.dumps(meta_3415, ensure_ascii=False)
            }
        )
        print("[DB OK] Item 3415 atualizado.")

        # Update or Insert study
        study_meta = {
            "letter_number": 33,
            "source": "AWAI Direct Mail Hall of Fame",
            "original_file": "26. smpl_HoF_cw_33.pdf",
            "author": "John Rosenow",
            "pages": 4,
            "letter_char_count": len(body_text),
            "study_char_count": len(study_text),
            "practical_char_count": len(practical_text),
            "updated_at": now_iso
        }

        study_exists = conn.execute(text("SELECT id FROM library_item_studies WHERE library_item_id = 3415")).fetchone()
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
                    WHERE library_item_id = 3415
                """),
                {
                    "title": "Estudo Estratégico & Engenharia Persuasiva: The National Arbor Day Foundation Letter #33",
                    "study_text": study_text,
                    "practical_implementation": practical_text,
                    "key_takeaways": json.dumps(key_takeaways, ensure_ascii=False),
                    "actionable_steps": json.dumps(actionable_steps, ensure_ascii=False),
                    "framework_breakdown": json.dumps(framework_breakdown, ensure_ascii=False),
                    "target_niches": json.dumps(target_niches, ensure_ascii=False),
                    "metadata_json": json.dumps(study_meta, ensure_ascii=False)
                }
            )
            print("[DB OK] Estudo existente atualizado para item 3415.")
        else:
            conn.execute(
                text("""
                    INSERT INTO library_item_studies (
                        library_item_id, title, study_text, practical_implementation,
                        key_takeaways, actionable_steps, framework_breakdown, target_niches,
                        metadata_json, created_at, updated_at
                    ) VALUES (
                        3415, :title, :study_text, :practical_implementation,
                        :key_takeaways, :actionable_steps, :framework_breakdown, :target_niches,
                        :metadata_json, NOW(), NOW()
                    )
                """),
                {
                    "title": "Estudo Estratégico & Engenharia Persuasiva: The National Arbor Day Foundation Letter #33",
                    "study_text": study_text,
                    "practical_implementation": practical_text,
                    "key_takeaways": json.dumps(key_takeaways, ensure_ascii=False),
                    "actionable_steps": json.dumps(actionable_steps, ensure_ascii=False),
                    "framework_breakdown": json.dumps(framework_breakdown, ensure_ascii=False),
                    "target_niches": json.dumps(target_niches, ensure_ascii=False),
                    "metadata_json": json.dumps(study_meta, ensure_ascii=False)
                }
            )
            print("[DB OK] Novo estudo inserido para item 3415.")

        # Derivatives definition
        derivatives = [
            {
                "id": 3685,
                "title": "Gancho: Reconhecimento, Presente Tangível & Causa Coletiva — [Arbor Day]",
                "category": "Ganchos",
                "item_type": "hook",
                "description": "5 variações de abertura de alto impacto (Você foi Selecionado, Presente em Movimento, Faça Parte de Algo Maior, Benefícios Contínuos, Gesto Simples) extraídas da Arbor Day Letter #33.",
                "tags": ["The National Arbor Day Foundation", "Ganchos", "Implementação Prática"],
                "body_text": ganchos_body,
                "metadata_json": {
                    "source_file": "26. smpl_HoF_cw_33.pdf",
                    "parent_item_id": 3415,
                    "framework": "Reconhecimento, Presente, Missão & Liquidating Bonuses",
                    "target_niches": target_niches
                }
            },
            {
                "id": 3686,
                "title": "Carrossel: O Convite para Fazer Parte de Algo Maior (10 Lâminas)",
                "category": "Carrosséis",
                "item_type": "carousel",
                "description": "Roteiro completo de carrossel em 10 lâminas (Reconhecimento, Presente, Causa, Ação Individual, Prova de Escala e Oferta) com exemplo aplicado de branding.",
                "tags": ["The National Arbor Day Foundation", "Carrosséis", "Implementação Prática"],
                "body_text": carrossel_body,
                "metadata_json": {
                    "source_file": "26. smpl_HoF_cw_33.pdf",
                    "parent_item_id": 3415,
                    "framework": "Reconhecimento, Presente, Missão & Liquidating Bonuses",
                    "target_niches": target_niches
                }
            },
            {
                "id": 3687,
                "title": "Anúncio: Reconhecimento, Presente e Missão Coletiva — Meta Ads",
                "category": "Anúncios",
                "item_type": "ad",
                "description": "Template completo de anúncio direto para Meta Ads unindo eleição/convite, presente de boas-vindas, causa urgente, prova e oferta de entrada acessível.",
                "tags": ["The National Arbor Day Foundation", "Anúncios", "Implementação Prática"],
                "body_text": anuncio_body,
                "metadata_json": {
                    "source_file": "26. smpl_HoF_cw_33.pdf",
                    "parent_item_id": 3415,
                    "framework": "Reconhecimento, Presente, Missão & Liquidating Bonuses",
                    "target_niches": target_niches
                }
            },
            {
                "id": 3688,
                "title": "Oferta: Liquidating Bonuses, Garantia de Mudas & Associação de US$ 10 (Mecanismo Arbor Day)",
                "category": "Oferta",
                "item_type": "letter",
                "description": "Arquitetura completa de oferta de associação irresistível: 10 mudas gratuitas, empilhamento de bônus liquidantes, garantia de substituição e fechamento binário SIM/NÃO.",
                "tags": ["The National Arbor Day Foundation", "Oferta", "Implementação Prática"],
                "body_text": oferta_body,
                "metadata_json": {
                    "source_file": "26. smpl_HoF_cw_33.pdf",
                    "parent_item_id": 3415,
                    "framework": "Reconhecimento, Presente, Missão & Liquidating Bonuses",
                    "target_niches": target_niches
                }
            },
            {
                "id": 3689,
                "title": "Linha Editorial: Da Causa Coletiva ao Legado em 7 Pilares (Arbor Day)",
                "category": "Linha Editorial",
                "item_type": "script",
                "description": "Estratégia editorial em 7 pilares para transformar um propósito em comunicação recorrente de alto engajamento e adesão comunitária.",
                "tags": ["The National Arbor Day Foundation", "Linha Editorial", "Implementação Prática"],
                "body_text": editorial_body,
                "metadata_json": {
                    "source_file": "26. smpl_HoF_cw_33.pdf",
                    "parent_item_id": 3415,
                    "framework": "Reconhecimento, Presente, Missão & Liquidating Bonuses",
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

        # Update primary item at index 11 or matching cw_33
        updated_primary = False
        for idx, entry in enumerate(catalog):
            source = str(entry.get("source_file", "")).lower()
            title = str(entry.get("title", "")).lower()
            eid = entry.get("id")

            if "cw_33" in source or "carta #33" in title or "arbor day" in title or eid == 3415:
                entry["id"] = 3415
                entry["title"] = "The National Arbor Day Foundation: Dez Árvores Gratuitas e a Missão Trees for America (AWAI #33)"
                entry["author"] = "John Rosenow / AWAI Hall of Fame"
                entry["description"] = "Mala direta clássica em 4 páginas: abertura por eleição, presente de 10 mudas gratuitas, mobilização nacional Trees for America, bônus liquidantes e associação por US$ 10."
                entry["full_text"] = body_text
                entry["commented_study"] = study_text
                entry["practical_implementation"] = practical_text
                entry["has_transcription"] = True
                entry["transcription_status"] = "completed"
                entry["key_takeaways"] = key_takeaways
                entry["actionable_steps"] = actionable_steps
                entry["target_niches"] = target_niches
                entry["study_metadata"] = {
                    "letter_number": 33,
                    "pages": 4,
                    "source": "AWAI Direct Mail Hall of Fame",
                    "letter_char_count": len(body_text),
                    "study_char_count": len(study_text),
                    "practical_char_count": len(practical_text),
                    "updated_at": now_iso
                }
                print(f"[CATALOG OK] Item principal 3415 atualizado no índice {idx} de {cat_path}")
                updated_primary = True
                break

        if not updated_primary:
            print(f"[ERRO] Não encontrou item principal para Arbor Day em {cat_path}")

        # Update or append derivatives
        existing_ids = {item.get("id"): idx for idx, item in enumerate(catalog) if item.get("id") is not None}

        for d in derivatives:
            entry_data = {
                "id": d["id"],
                "title": d["title"],
                "category": d["category"],
                "type": d["item_type"],
                "author": "John Rosenow",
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

    print("\n[SUCESSO COMPLETO] The National Arbor Day Foundation Letter #33 ingerida com sucesso!")

if __name__ == "__main__":
    main()
