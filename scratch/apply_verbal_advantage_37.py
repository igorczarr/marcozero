import os
import sys
import json
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv()

from database.connection import engine
from sqlalchemy import text

def main():
    print("Iniciando ingestão de Verbal Advantage Letter #37 — Leil Lowndes...")
    
    with open('scratch/verbal_advantage_raw.txt', 'r', encoding='utf-8') as f:
        raw_text = f.read()

    m1_idx = raw_text.find('MÓDULO 1 - TRANSCRIÇÃO TRADUZIDA')
    m2_idx = raw_text.find('MÓDULO 2 - DEBRIEFING E ESTUDO ESTRATÉGICO')
    m3_idx = raw_text.find('MÓDULO 3 - EXTRAÇÃO E IMPLEMENTAÇÃO ESTRATÉGICA COMPLETA')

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
    s28_idx = raw_text.find('28. Cinco variações de gancho - desenvolvimento completo')
    s29_idx = raw_text.find('29. Dez linhas argumentativas - desenvolvimento e prova necessária')
    s30_idx = raw_text.find('30. Linha editorial - sete pilares plenamente desenvolvidos')
    s32_idx = raw_text.find('32. Arquitetura da oferta original e sua interpretação correta')
    s35_idx = raw_text.find('35. Template de anúncio longo - carta de vendas adaptável')
    s36_idx = raw_text.find('36. Anúncio curto para redes sociais')
    s37_idx = raw_text.find('37. Roteiro de anúncio em vídeo')
    s38_idx = raw_text.find('38. Template de carrossel com 12 páginas')
    s39_idx = raw_text.find('39. Exemplo preenchido para um estúdio de branding')
    s40_idx = raw_text.find('40. Exemplo preenchido para uma consultoria de comunicação profissional')
    s41_idx = raw_text.find('41. Matriz de objeções e respostas')
    s42_idx = raw_text.find('42. Sequência de relacionamento após a solicitação de material')
    s44_idx = raw_text.find('44. Plano de teste e mensuração')

    ganchos_body = raw_text[s28_idx:s29_idx].strip()
    
    # Linha Editorial + Calendario + Sequencias pos-captura e comercial
    editorial_bloco1 = raw_text[s30_idx:s32_idx].strip()
    editorial_bloco2 = raw_text[s42_idx:s44_idx].strip()
    editorial_body = editorial_bloco1 + "\n\n---\n\n### Sequência de Relacionamento e Acompanhamento Comercial\n\n" + editorial_bloco2

    # Oferta + Modelos de Garantia + Bonus
    oferta_body = raw_text[s32_idx:s35_idx].strip()

    # Anuncios (Longo + Curtos + Video + Exemplos Branding e Consultoria)
    anuncios_templates = raw_text[s35_idx:s38_idx].strip()
    exemplo_branding = raw_text[s39_idx:s40_idx].strip()
    ex_anuncio_b_idx = exemplo_branding.find('39.7. Anúncio preenchido')
    ex_carrossel_b_idx = exemplo_branding.find('39.9. Carrossel preenchido')
    
    if ex_anuncio_b_idx != -1 and ex_carrossel_b_idx != -1:
        anuncio_exemplo_b = exemplo_branding[ex_anuncio_b_idx:ex_carrossel_b_idx].strip()
        carrossel_exemplo_b = exemplo_branding[ex_carrossel_b_idx:].strip()
    else:
        anuncio_exemplo_b = ""
        carrossel_exemplo_b = ""

    exemplo_consultoria = raw_text[s40_idx:s41_idx].strip()

    anuncio_body = (
        anuncios_templates + 
        "\n\n---\n\n### Exemplo Prático Aplicado: Estúdio de Branding B2B\n\n" + anuncio_exemplo_b +
        "\n\n---\n\n### Exemplo Prático Aplicado: Consultoria de Comunicação Profissional\n\n" + exemplo_consultoria
    )

    carrossel_template = raw_text[s38_idx:s39_idx].strip()
    carrossel_body = (
        carrossel_template +
        "\n\n---\n\n### Exemplo Prático Aplicado: Estúdio de Branding B2B (Carrossel 10 Lâminas)\n\n" + carrossel_exemplo_b
    )

    key_takeaways = [
        "Mapeamento Perfeito do Desejo Central (Core Desire): Apela para a necessidade universal de aceitação, conexão social e reconhecimento, transcendendo o mero treinamento de oratória.",
        "Imagem Mental Concreta e Imediata: A cena de 'entrar em uma sala cheia de desconhecidos' transforma uma ansiedade abstrata em uma situação visualizável e instantaneamente reconhecível.",
        "Normalização e Validação Social: Desestigmatiza a timidez ao revelar que executivos da Fortune 500, políticos e celebridades compartilham exatamente o mesmo medo.",
        "Mecanismo Contraintuitivo (Conversar Melhor Começando por Ouvir): Desmonta a ansiedade de ter que falar sem parar ou decorar frases, reposicionando a escuta ativa e as perguntas de continuidade como o verdadeiro motor da desenvoltura.",
        "Fascinations e Catálogo de Promessas Múltiplas: A coluna central reúne mais de uma dúzia de microganchos (small talk, pessoas difíceis, sinais de interesse, negociação), abrindo diversas portas de entrada para o mesmo produto.",
        "Endosso de Autoridade Alinhada (Larry King): Depoimento conciso e memorável da maior referência de entrevistas e conversação da TV americana.",
        "Produto Introdutório de Baixo Risco (Front-End acessível): Oferece as 2 fitas inaugurais por US$ 19,95 com 30 dias de avaliação sem risco, permitindo que o cliente prove a metodologia antes do programa completo.",
        "Bônus Complementar de Alto Valor Retido (Memory Advantage): O curso de memorização de nomes e rostos complementa a conversação e permanece com o cliente mesmo em caso de cancelamento e reembolso."
    ]

    actionable_steps = [
        "1. Iniciar a comunicação partindo do desejo emocional subjacente (pertencimento, aceitação, respeito) em vez das características técnicas da entrega.",
        "2. Construir uma cena de identificação situacional com detalhes específicos (o local, o gatilho, a dúvida mental e a hesitação).",
        "3. Normalizar as dores e hesitações do cliente mostrando que profissionais consagrados e líderes de mercado enfrentam desafios equivalentes.",
        "4. Propor um mecanismo contraintuitivo que reduza a pressão de performance do cliente (ex: focar na escuta antes da fala).",
        "5. Criar uma lista de fascinations que cubra múltiplos contextos de uso (social, corporativo, vendas, conflitos) para multiplicar as razões de compra.",
        "6. Estruturar uma oferta de entrada de baixo desembolso (amostra, módulo inicial ou diagnóstico) com período estendido de avaliação.",
        "7. Proteger o cliente com garantia incondicional e permitir a retenção de bônus estratégicos para eliminar o atrito de decisão.",
        "8. Vincular a habilidade a ganhos profissionais tangíveis (como a pesquisa de graduados em MBA de Stanford).",
        "9. Conduzir o leitor por meio do modelo clássico: Desejo Central + Imagem Mental + Promessa Concreta + Prova Alinhada + Impulso Final (The Big Push)."
    ]

    framework_breakdown = {
        "fase_1_desejo_central_e_imagem_mental": {
            "nome": "Core Desire, Identificação Situacional e Normalização",
            "elementos": [
                "Headline 'Let me give you the secrets of Fearless Conversation!'",
                "Imagem mental: a sala cheia de desconhecidos e o medo do primeiro passo",
                "Normalização: CEOs da Fortune 500 e celebridades sentem o mesmo",
                "Endosso do Rei da Conversação: Larry King"
            ]
        },
        "fase_2_mecanismo_de_escuta_e_fascinations": {
            "nome": "Mecanismo Contraintuitivo e Catálogo de Estratégias",
            "elementos": [
                "O estudo de graduados em MBA por Stanford (conforto em conversar > notas)",
                "O mecanismo: falar melhor começando por aprender a ouvir",
                "Lista de fascinations (small talk, pessoas difíceis, mentira vs. verdade, negociação)",
                "Apresentação da autoridade de Leil Lowndes"
            ]
        },
        "fase_3_oferta_introdutoria_e_the_big_push": {
            "nome": "Produto de Experimentação de 30 Dias e Bônus Retido",
            "elementos": [
                "Programa introdutório com 2 fitas por US$ 19,95",
                "Garantia incondicional de 30 dias de avaliação com reembolso total",
                "Bônus complementar retido: Memory Advantage (2 fitas de memorização)",
                "The Big Push: múltiplos canais de pedido imediato (0800, site, fax e cupom)"
            ]
        }
    }

    target_niches = [
        "Treinamentos de Comunicação, Oratória, Negociação e Habilidades Sociais",
        "Consultorias de Vendas Consultivas, Atendimento e Relacionamento Comercial B2B",
        "Estúdios de Branding, Posicionamento e Alinhamento Estratégico de Marcas",
        "Liderança Executiva, Desenvolvimento de Equipes e Gestão de Conflitos",
        "Plataformas EdTech, Cursos de Desenvolvimento Pessoal e Formações Profissionais"
    ]

    now_iso = datetime.now(timezone.utc).isoformat()

    # 1. DATABASE UPDATES
    with engine.begin() as conn:
        res = conn.execute(text("SELECT id, title, metadata_json FROM library_items WHERE id = 3419")).fetchone()
        if not res:
            print("[ERRO] Item 3419 não existe no banco!")
            sys.exit(1)

        meta_3419 = dict(res[2] or {})
        meta_3419.update({
            "author": "Leil Lowndes / Verbal Advantage / AWAI Hall of Fame",
            "source_file": "29. smpl_HoF_cw_37.pdf",
            "letter_number": 37,
            "total_pages": 1,
            "has_transcription": True,
            "transcription_status": "completed",
            "has_commented_study": True,
            "study_summary": "Estudo exaustivo do clássico anúncio da Verbal Advantage: a fórmula Desejo Central + Imagem Mental + Promessa + Prova + Impulso Final, desconstrução da ansiedade social, mecanismo de escuta ativa, endosso de Larry King, arquitetura de oferta introdutória e transposição prática para branding e consultoria.",
            "last_transcribed_at": now_iso
        })

        tags_3419 = ["Verbal Advantage", "Leil Lowndes", "AWAI Hall of Fame", "Comunicação", "Escuta Ativa", "Fascinations", "Larry King", "Space Ad", "Front-End"]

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
                WHERE id = 3419
            """),
            {
                "title": "Verbal Advantage: Deixe-me Revelar os Segredos de Uma Conversa Sem Medo — Leil Lowndes (AWAI #37)",
                "author": "Leil Lowndes / Verbal Advantage / AWAI Hall of Fame",
                "description": "Anúncio clássico de página inteira de 1999: headline de conversação destemida, a imagem mental da sala cheia de desconhecidos, mecanismo de escuta contraintuitivo, fascinations, endosso de Larry King e produto introdutório de 30 dias.",
                "body": body_text,
                "tags": json.dumps(tags_3419, ensure_ascii=False),
                "meta": json.dumps(meta_3419, ensure_ascii=False)
            }
        )
        print("[DB OK] Item 3419 atualizado.")

        # Update or Insert study
        study_meta = {
            "letter_number": 37,
            "source": "AWAI Direct Mail Hall of Fame",
            "original_file": "29. smpl_HoF_cw_37.pdf",
            "author": "Leil Lowndes",
            "pages": 1,
            "letter_char_count": len(body_text),
            "study_char_count": len(study_text),
            "practical_char_count": len(practical_text),
            "updated_at": now_iso
        }

        study_exists = conn.execute(text("SELECT id FROM library_item_studies WHERE library_item_id = 3419")).fetchone()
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
                    WHERE library_item_id = 3419
                """),
                {
                    "title": "Estudo Estratégico & Engenharia Persuasiva: Verbal Advantage — Fearless Conversation (Letter #37)",
                    "study_text": study_text,
                    "practical_implementation": practical_text,
                    "key_takeaways": json.dumps(key_takeaways, ensure_ascii=False),
                    "actionable_steps": json.dumps(actionable_steps, ensure_ascii=False),
                    "framework_breakdown": json.dumps(framework_breakdown, ensure_ascii=False),
                    "target_niches": json.dumps(target_niches, ensure_ascii=False),
                    "metadata_json": json.dumps(study_meta, ensure_ascii=False)
                }
            )
            print("[DB OK] Estudo existente atualizado para item 3419.")
        else:
            conn.execute(
                text("""
                    INSERT INTO library_item_studies (
                        library_item_id, title, study_text, practical_implementation,
                        key_takeaways, actionable_steps, framework_breakdown, target_niches,
                        metadata_json, created_at, updated_at
                    ) VALUES (
                        3419, :title, :study_text, :practical_implementation,
                        :key_takeaways, :actionable_steps, :framework_breakdown, :target_niches,
                        :metadata_json, NOW(), NOW()
                    )
                """),
                {
                    "title": "Estudo Estratégico & Engenharia Persuasiva: Verbal Advantage — Fearless Conversation (Letter #37)",
                    "study_text": study_text,
                    "practical_implementation": practical_text,
                    "key_takeaways": json.dumps(key_takeaways, ensure_ascii=False),
                    "actionable_steps": json.dumps(actionable_steps, ensure_ascii=False),
                    "framework_breakdown": json.dumps(framework_breakdown, ensure_ascii=False),
                    "target_niches": json.dumps(target_niches, ensure_ascii=False),
                    "metadata_json": json.dumps(study_meta, ensure_ascii=False)
                }
            )
            print("[DB OK] Novo estudo inserido para item 3419.")

        # Derivatives definition
        derivatives = [
            {
                "id": 3700,
                "title": "Gancho: A Sala Cheia de Desconhecidos & O Poder da Escuta — [Leil Lowndes]",
                "category": "Ganchos",
                "item_type": "hook",
                "description": "5 variações de abertura de alto impacto (A Sala Cheia de Desconhecidos, Carisma Não É Talento Nato, Oportunidades em uma Conversa, Falar Melhor Começa por Ouvir, Ser Lembrado Positivamente) extraídas da Carta #37.",
                "tags": ["Verbal Advantage", "Leil Lowndes", "Ganchos", "Implementação Prática"],
                "body_text": ganchos_body,
                "metadata_json": {
                    "source_file": "29. smpl_HoF_cw_37.pdf",
                    "parent_item_id": 3419,
                    "framework": "Desejo Central, Imagem Mental & Escuta Contraintuitiva",
                    "target_niches": target_niches
                }
            },
            {
                "id": 3701,
                "title": "Carrossel: Conversar com Segurança sem Ensaiar Cada Palavra (12 Lâminas)",
                "category": "Carrosséis",
                "item_type": "carousel",
                "description": "Roteiro completo de carrossel em 12 lâminas (Desejo, Imagem Mental, Quebra de Crença, Mecanismo de Escuta e Demonstração) com exemplos aplicados de branding e consultoria.",
                "tags": ["Verbal Advantage", "Leil Lowndes", "Carrosséis", "Implementação Prática"],
                "body_text": carrossel_body,
                "metadata_json": {
                    "source_file": "29. smpl_HoF_cw_37.pdf",
                    "parent_item_id": 3419,
                    "framework": "Desejo Central, Imagem Mental & Escuta Contraintuitiva",
                    "target_niches": target_niches
                }
            },
            {
                "id": 3702,
                "title": "Anúncio: O Segredo de Uma Conversa Sem Medo — Meta Ads, Vídeo e Longo",
                "category": "Anúncios",
                "item_type": "ad",
                "description": "Templates completos de anúncio (carta longa adaptável, 3 versões curtas para Meta Ads, roteiro de vídeo de 60s) com exemplos preenchidos para estúdio de branding e consultoria.",
                "tags": ["Verbal Advantage", "Leil Lowndes", "Anúncios", "Implementação Prática"],
                "body_text": anuncio_body,
                "metadata_json": {
                    "source_file": "29. smpl_HoF_cw_37.pdf",
                    "parent_item_id": 3419,
                    "framework": "Desejo Central, Imagem Mental & Escuta Contraintuitiva",
                    "target_niches": target_niches
                }
            },
            {
                "id": 3703,
                "title": "Oferta: Produto Introdutório, Garantia de 30 Dias & Bônus de Memória (Mecanismo Verbal Advantage)",
                "category": "Oferta",
                "item_type": "letter",
                "description": "Arquitetura completa de oferta introdutória de baixo atrito, modelos de redução de risco por modelo de negócio e criação de bônus complementares (Memory Advantage).",
                "tags": ["Verbal Advantage", "Leil Lowndes", "Oferta", "Implementação Prática"],
                "body_text": oferta_body,
                "metadata_json": {
                    "source_file": "29. smpl_HoF_cw_37.pdf",
                    "parent_item_id": 3419,
                    "framework": "Desejo Central, Imagem Mental & Escuta Contraintuitiva",
                    "target_niches": target_niches
                }
            },
            {
                "id": 3704,
                "title": "Linha Editorial: Da Insegurança Social à Influência Natural em 7 Pilares (Leil Lowndes)",
                "category": "Linha Editorial",
                "item_type": "script",
                "description": "Estratégia editorial contínua em 7 pilares com calendário de 6 semanas e sequência completa de relacionamento pós-captura (5 e-mails + acompanhamento comercial).",
                "tags": ["Verbal Advantage", "Leil Lowndes", "Linha Editorial", "Implementação Prática"],
                "body_text": editorial_body,
                "metadata_json": {
                    "source_file": "29. smpl_HoF_cw_37.pdf",
                    "parent_item_id": 3419,
                    "framework": "Desejo Central, Imagem Mental & Escuta Contraintuitiva",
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

        # Update primary item at index 15 or matching cw_37
        updated_primary = False
        for idx, entry in enumerate(catalog):
            source = str(entry.get("source_file", "")).lower()
            title = str(entry.get("title", "")).lower()
            eid = entry.get("id")

            if "cw_37" in source or "carta #37" in title or "verbal advantage" in title or eid == 3419:
                entry["id"] = 3419
                entry["title"] = "Verbal Advantage: Deixe-me Revelar os Segredos de Uma Conversa Sem Medo — Leil Lowndes (AWAI #37)"
                entry["author"] = "Leil Lowndes / Verbal Advantage / AWAI Hall of Fame"
                entry["description"] = "Anúncio clássico de página inteira de 1999: headline de conversação destemida, a imagem mental da sala cheia de desconhecidos, mecanismo de escuta contraintuitivo, fascinations, endosso de Larry King e produto introdutório de 30 dias."
                entry["full_text"] = body_text
                entry["commented_study"] = study_text
                entry["practical_implementation"] = practical_text
                entry["has_transcription"] = True
                entry["transcription_status"] = "completed"
                entry["key_takeaways"] = key_takeaways
                entry["actionable_steps"] = actionable_steps
                entry["target_niches"] = target_niches
                entry["study_metadata"] = {
                    "letter_number": 37,
                    "pages": 1,
                    "source": "AWAI Direct Mail Hall of Fame",
                    "letter_char_count": len(body_text),
                    "study_char_count": len(study_text),
                    "practical_char_count": len(practical_text),
                    "updated_at": now_iso
                }
                print(f"[CATALOG OK] Item principal 3419 atualizado no índice {idx} de {cat_path}")
                updated_primary = True
                break

        if not updated_primary:
            print(f"[ERRO] Não encontrou item principal para Verbal Advantage em {cat_path}")

        # Update or append derivatives
        existing_ids = {item.get("id"): idx for idx, item in enumerate(catalog) if item.get("id") is not None}

        for d in derivatives:
            entry_data = {
                "id": d["id"],
                "title": d["title"],
                "category": d["category"],
                "type": d["item_type"],
                "author": "Leil Lowndes",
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

    print("\n[SUCESSO COMPLETO] Verbal Advantage Letter #37 ingerida com sucesso!")

if __name__ == "__main__":
    main()
