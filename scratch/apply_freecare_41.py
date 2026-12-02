import os
import sys
import json
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv()

from database.connection import engine
from sqlalchemy import text

def main():
    print("Iniciando ingestão de American Freecare Systems Letter #41 — AWAI Hall of Fame...")
    
    with open("scratch/freecare_raw.txt", "r", encoding="utf-8") as f:
        raw_text = f.read()

    m1_idx = raw_text.find("MÓDULO 1")
    m2_idx = raw_text.find("MÓDULO 2")
    m3_idx = raw_text.find("MÓDULO 3")

    if m1_idx == -1 or m2_idx == -1 or m3_idx == -1:
        print("[ERRO] Não foi possível localizar os marcadores dos módulos!")
        sys.exit(1)

    body_text = raw_text[:m2_idx].strip()
    study_text = raw_text[m2_idx:m3_idx].strip()
    practical_text = raw_text[m3_idx:].strip()

    print(f"Body text (Anúncio Traduzido + Contexto): {len(body_text)} caracteres")
    print(f"Study text (Debriefing): {len(study_text)} caracteres")
    print(f"Practical text (Implementação): {len(practical_text)} caracteres")

    def find_sec(s):
        pos = raw_text.find(s)
        if pos == -1:
            raise ValueError(f"Não foi possível encontrar a seção '{s}'")
        return pos

    s10 = find_sec("10. Garantia incondicional")
    s13 = find_sec("13. Fotografia e legenda")
    s22 = find_sec("22. Cinco ganchos desenvolvidos")
    s23 = find_sec("23. Nove linhas argumentativas")
    s24 = find_sec("24. Linha editorial")
    s25 = find_sec("25. Calendário editorial de quatro semanas")
    s26 = find_sec("26. Arquitetura de oferta")
    s27 = find_sec("27. Mecanismo de garantia")
    s28 = find_sec("28. Template de anúncio longo")
    s29 = find_sec("29. Template de anúncio curto")
    s30 = find_sec("30. Template de carrossel")
    s31 = find_sec("31. Direção de arte para o carrossel")
    s32 = find_sec("32. Exemplo preenchido — aplicação para um estúdio de branding")
    s33 = find_sec("33. Aplicação para uma clínica")
    s34 = find_sec("34. Matriz de objeções")
    s35 = find_sec("35. Funil de aquisição")
    s40 = find_sec("40. Ficha de estudo")

    # Derivados
    ganchos_body = raw_text[s22:s23].strip()

    carrossel_b_idx = raw_text.find("Carrossel preenchido", s32)
    ex_branding_carrossel = raw_text[carrossel_b_idx:s33].strip() if carrossel_b_idx != -1 else ""
    carrossel_body = (
        raw_text[s30:s32].strip() +
        "\n\n---\n\n### Exemplo Prático Aplicado: Estúdio de Branding B2B (Carrossel 12 Lâminas)\n\n" +
        ex_branding_carrossel
    )

    anuncio_b_idx = raw_text.find("Anúncio", s32)
    ex_branding_anuncio = raw_text[anuncio_b_idx:carrossel_b_idx].strip() if anuncio_b_idx != -1 else ""
    anuncio_body = (
        raw_text[s28:s30].strip() +
        "\n\n---\n\n### Exemplo Prático Aplicado: Estúdio de Branding B2B (Anúncio Longo)\n\n" +
        ex_branding_anuncio
    )

    oferta_body = (
        "### Mecanismo Histórico de Oferta, Garantia e Ancoragem (AWAI #41)\n\n" +
        raw_text[s10:s13].strip() +
        "\n\n---\n\n" +
        raw_text[s26:s28].strip() +
        "\n\n---\n\n" +
        raw_text[s33:s35].strip()
    )

    editorial_body = (
        raw_text[s24:s26].strip() +
        "\n\n---\n\n### Funil de Aquisição, Sequência de Relacionamento e Testes A/B\n\n" +
        raw_text[s35:s40].strip()
    )

    print(f"Ganchos (ID 3710): {len(ganchos_body)} chars")
    print(f"Carrosséis (ID 3711): {len(carrossel_body)} chars")
    print(f"Anúncios (ID 3712): {len(anuncio_body)} chars")
    print(f"Oferta (ID 3713): {len(oferta_body)} chars")
    print(f"Linha Editorial (ID 3714): {len(editorial_body)} chars")

    key_takeaways = [
        "Gancho Político Oportuno (Newsjacking): A menção a Hillary Clinton ancora a peça em um debate de cobertura nacional, tornando o anúncio imediatamente relevante e atual sem custo adicional.",
        "Metáfora de Alto Impacto ('Apólice sem Mensalidades'): Reenquadra um livro de US$ 12,95 de simples material de leitura para um ativo indispensável de segurança familiar que merece ser guardado em cofre.",
        "Curiosidade Comprimida ('Três Palavras Secretas'): Transforma uma promessa vasta e burocrática em um gatilho de mistério irresistível, incentivando a compra para descobrir a chave imediata de acesso.",
        "Inimigo Comum Estrutural: Conecta a frustração popular com os custos da saúde à suposta relutância das instalações em divulgar seus programas, posicionando a empresa como porta-voz do consumidor.",
        "Feature Stacking com Bônus Cruzados: A inclusão de um guia de 50% em remédios de marca e uma assinatura de newsletter bancária de $100/ano cria uma ancoragem em que o valor percebido supera em muito o preço inicial.",
        "Garantia Incondicional de Retenção (Keep the Bonuses): Permite ao comprador testar o livro por 30 dias com reembolso integral mantendo ambos os bônus, removendo o atrito financeiro da resposta.",
        "Simplicidade de Resposta via Cupom com Total Explícito: O formulário fecha todas as pontas da oferta em um único bloco, informando claramente o total de US$ 14,95 (preço + frete).",
        "Ressalva Crítica e Ética em Saúde: Demonstra como adaptar os mecanismos de curadoria e organização de informação sem herdar promessas médicas ou jurídicas impossíveis de comprovar."
    ]

    actionable_steps = [
        "1. Identificar debates e temas que já estão na mente do público (newsjacking) para emprestar atualidade e relevância imediata ao gancho principal.",
        "2. Construir uma metáfora de proteção ou seguro que transforme um produto informativo em uma ferramenta de prevenção e segurança contínua.",
        "3. Comprimir um processo complexo em um conceito memorável e instigante (como as 'três palavras secretas') para atiçar a curiosidade.",
        "4. Definir um inimigo comum legítimo (opacidade de preços, contratos complexos, falta de critérios) e posicionar a solução como sua aliada transparente.",
        "5. Criar bônus complementares específicos que resolvam objeções adjacentes imediatas (ex: como economizar em insumos ou custos operacionais).",
        "6. Formular uma política de garantia sólida com devolução sem perguntas e retenção dos materiais de bônus.",
        "7. Estruturar a página ou formulário de checkout repetindo todas as condições essenciais e explicitando o custo total do pedido.",
        "8. Garantir que todas as afirmações sobre economia ou direitos sejam documentadas com fontes, datas e critérios claros de aplicação."
    ]

    target_niches = [
        "Consultorias Financeiras, Tributárias, Planejamento Patrimonial e Gestão de Custos",
        "Estúdios de Branding, Posicionamento B2B e Identidade Visual Sistêmica",
        "Plataformas SaaS, Ferramentas de Comparação de Preços e Diretórios de Fornecedores",
        "Serviços Profissionais Especializados, Consultorias Jurídicas e BPO",
        "Clínicas, Serviços de Saúde Transparentes e Planos Odontológicos com Escopo Claro"
    ]

    framework_breakdown = {
        "core_framework": "Common Enemy, Timely Political Hook & Feature Stacking",
        "stages": [
            {"stage": "Timely Hook & Common Enemy", "purpose": "Engajar via debate público atual ('What Hillary Isn't Telling You!') e custos abusivos"},
            {"stage": "Curiosity Compressor", "purpose": "A promessa das 'três palavras secretas' que liberam o acesso ao plano no primeiro dia"},
            {"stage": "Protection Metaphor", "purpose": "Posicionar o livro como uma apólice de seguro-saúde sem mensalidades"},
            {"stage": "Feature Stacking & Cross-Bonuses", "purpose": "Adicionar bônus de medicamentos de marca e newsletter financeira de alto valor percebido"},
            {"stage": "Risk-Free Retention Guarantee", "purpose": "Garantia de 30 dias com reembolso total e permanência dos bônus"}
        ]
    }

    item_3423_tags = [
        "American Freecare Systems",
        "AWAI Hall of Fame",
        "Inimigo Comum",
        "Hillary Clinton",
        "Seguro Sem Mensalidades",
        "Oferta Composta",
        "Feature Stacking",
        "Garantia 30 Dias",
        "Space Ad",
        "Saúde e Economia"
    ]

    item_3423_meta = {
        "source_folder": "1. Filtro_ Hall da Fama",
        "niche": "Saúde e Economia",
        "product_type": "Diretório / Manual Informativo",
        "offer_type": "Core Offer / Livro com 2 Bônus Gratuitos",
        "awareness_level": "Problem Aware",
        "framework": "Common Enemy, Timely Political Hook & Feature Stacking",
        "primary_emotion": "Esperança / Indignação / Proteção",
        "big_idea": "Existe um plano secreto de assistência médica com mais de 4.000 instalações que cobrem qualquer tratamento de graça — e você pode ter acesso por apenas $12,95.",
        "hook": "Inimigo Comum & Gancho Político Oportuno ('O que Hillary não está contando a você!')",
        "unique_mechanism": "Diretório Secreto de 4.000 Instalações DHHS + 3 Palavras Secretas + Apólice sem Mensalidades",
        "unique_mechanism_type": "Desmistificação Tática / Informação Privilegiada",
        "big_idea_type": "Oportunidade Oculta / Segredo de Insider",
        "key_lessons": [
            "Gancho político oportuno (Hillary Clinton) atrela o anúncio a uma conversa que já domina a atenção pública.",
            "A metáfora de proteção ('apólice de seguro sem mensalidades') eleva o manual a item indispensável de segurança familiar.",
            "A curiosidade comprimida ('três palavras secretas') transforma uma promessa complexa em um atalho irresistível.",
            "Bônus complementares específicos (50% em medicamentos de marca + newsletter financeira) aumentam a percepção de barganha irrecusável.",
            "Garantia incondicional de 30 dias com permanência dos dois bônus transfere todo o risco para o vendedor."
        ],
        "source_file": "31. smpl_HoF_cw_41.pdf",
        "author": "American Freecare Systems / AWAI Direct Mail Hall of Fame",
        "awai_letter_num": 41,
        "page_start": 262,
        "page_end": 262,
        "format_pages": 1,
        "product_name": "How to Get Free Health Care Anywhere in America!",
        "price": "US$ 12,95 + US$ 2,00 envio (Total US$ 14,95)",
        "guarantee": "30 dias incondicional com retenção de ambos os bônus",
        "has_expanded_study": True,
        "derivative_ids": [3710, 3711, 3712, 3713, 3714]
    }

    # 1. Update DB
    with engine.connect() as conn:
        with conn.begin():
            # Update Item 3423
            conn.execute(
                text("""
                    UPDATE library_items
                    SET title = :title,
                        original_author = :author,
                        description = :description,
                        body_text = :body_text,
                        tags = :tags,
                        metadata_json = :metadata_json,
                        updated_at = NOW()
                    WHERE id = 3423
                """),
                {
                    "title": "American Freecare Systems: Como Conseguir Assistência Médica Gratuita na América! (AWAI #41)",
                    "author": "American Freecare Systems / AWAI Direct Mail Hall of Fame",
                    "description": "Anúncio clássico de página inteira que combina apelo político oportuno ('What Hillary Isn't Telling You!'), o mecanismo de Inimigo Comum contra custos hospitalares abusivos, a promessa de seguro-saúde sem mensalidades, Feature Stacking com 2 bônus de alto valor percebido e garantia incondicional de 30 dias com retenção dos bônus.",
                    "body_text": body_text,
                    "tags": json.dumps(item_3423_tags, ensure_ascii=False),
                    "metadata_json": json.dumps(item_3423_meta, ensure_ascii=False)
                }
            )
            print("Atualizado library_items ID 3423 com sucesso.")

            # Upsert Study for 3423
            study_meta = {
                "letter_id": 3423,
                "awai_letter_num": 41,
                "analysis_version": "debriefing_and_implementation_v1",
                "source_file": "31. smpl_HoF_cw_41.pdf",
                "framework": "Common Enemy, Timely Political Hook & Feature Stacking",
                "total_sections_module_2": 20,
                "total_sections_module_3": 22
            }

            conn.execute(
                text("""
                    INSERT INTO library_item_studies (
                        library_item_id, title, study_text, practical_implementation,
                        key_takeaways, actionable_steps, framework_breakdown,
                        target_niches, metadata_json, created_at, updated_at
                    ) VALUES (
                        3423, :title, :study_text, :practical_implementation,
                        :key_takeaways, :actionable_steps, :framework_breakdown,
                        :target_niches, :metadata_json, NOW(), NOW()
                    )
                    ON CONFLICT (library_item_id) DO UPDATE SET
                        title = EXCLUDED.title,
                        study_text = EXCLUDED.study_text,
                        practical_implementation = EXCLUDED.practical_implementation,
                        key_takeaways = EXCLUDED.key_takeaways,
                        actionable_steps = EXCLUDED.actionable_steps,
                        framework_breakdown = EXCLUDED.framework_breakdown,
                        target_niches = EXCLUDED.target_niches,
                        metadata_json = EXCLUDED.metadata_json,
                        updated_at = NOW()
                """),
                {
                    "title": "Estudo Estratégico & Engenharia de Oferta: American Freecare Systems – Free Health Care Anywhere in America (Letter #41)",
                    "study_text": study_text,
                    "practical_implementation": practical_text,
                    "key_takeaways": json.dumps(key_takeaways, ensure_ascii=False),
                    "actionable_steps": json.dumps(actionable_steps, ensure_ascii=False),
                    "framework_breakdown": json.dumps(framework_breakdown, ensure_ascii=False),
                    "target_niches": json.dumps(target_niches, ensure_ascii=False),
                    "metadata_json": json.dumps(study_meta, ensure_ascii=False)
                }
            )
            print("Upsert em library_item_studies para ID 3423 realizado com sucesso.")

            # Create 5 derivatives
            derivatives_spec = [
                (
                    3710,
                    "Gancho: Você Conhece Todas as Alternativas? & Custo Oculto – [American Freecare Systems]",
                    "Ganchos",
                    "hook",
                    ganchos_body,
                    "Coleção de 5 variações de ganchos persuasivos baseados nos mecanismos de Assimetria de Informação, Custo Invisível, Informação Espalhada, Conhecimento Especializado e Oferta Composta de American Freecare Systems.",
                    ["Ganchos", "Inimigo Comum", "Assimetria de Informação", "Custo Oculto", "American Freecare Systems"]
                ),
                (
                    3711,
                    "Carrossel: Você Conhece Todas as Condições Antes de Decidir? (12 Lâminas)",
                    "Carrosséis",
                    "carousel",
                    carrossel_body,
                    "Roteiro completo de carrossel de 12 lâminas com direção visual e de conteúdo + aplicação preenchida para Estúdio de Branding B2B.",
                    ["Carrossel", "Clareza de Decisão", "Branding B2B", "12 Lâminas", "American Freecare Systems"]
                ),
                (
                    3712,
                    "Anúncio: Da Pesquisa Desorganizada à Decisão Consciente – Meta Ads & Long-Form",
                    "Anúncios",
                    "ad",
                    anuncio_body,
                    "Templates completos de anúncios de alta conversão (carta longa de vendas, anúncio curto para feed e aplicação preenchida para Estúdio de Branding B2B).",
                    ["Anúncios", "Copy Longa", "Meta Ads", "Tomada de Decisão", "American Freecare Systems"]
                ),
                (
                    3713,
                    "Oferta: Oferta Composta, Bônus Cruzados & Garantia de Retenção (Mecanismo Freecare)",
                    "Oferta",
                    "letter",
                    oferta_body,
                    "Arquitetura persuasiva de oferta composta com produto principal, bônus complementares cruzados, ancoragem de valor, 6 modelos de garantia, limites regulatórios em saúde e matriz de 7 objeções.",
                    ["Oferta", "Garantia 30 Dias", "Oferta Composta", "Feature Stacking", "Matriz de Objeções"]
                ),
                (
                    3714,
                    "Linha Editorial: Informação Organizada & Decisão Transparente em 8 Pilares (Freecare Systems)",
                    "Linha Editorial",
                    "script",
                    editorial_body,
                    "Plano editorial completo de 8 pilares com matriz percentual, calendário de 4 semanas, funil de aquisição, sequência de nutrição pós-captura (5 e-mails), matriz de testes A/B e checklist de 5 blocos.",
                    ["Linha Editorial", "Calendário Editorial", "Funil de Vendas", "Email Marketing", "American Freecare Systems"]
                )
            ]

            for d_id, d_title, d_cat, d_type, d_body, d_desc, d_tags in derivatives_spec:
                d_meta = {
                    "source_file": "31. smpl_HoF_cw_41.pdf",
                    "parent_item_id": 3423,
                    "framework": "Common Enemy, Timely Political Hook & Feature Stacking",
                    "target_niches": target_niches,
                    "tags": d_tags
                }

                conn.execute(
                    text("""
                        INSERT INTO library_items (
                            id, title, category, item_type, original_author,
                            description, body_text, tags, metadata_json,
                            created_at, updated_at
                        ) VALUES (
                            :id, :title, :category, :item_type, :author,
                            :description, :body_text, :tags, :metadata_json,
                            NOW(), NOW()
                        )
                        ON CONFLICT (id) DO UPDATE SET
                            title = EXCLUDED.title,
                            category = EXCLUDED.category,
                            item_type = EXCLUDED.item_type,
                            original_author = EXCLUDED.original_author,
                            description = EXCLUDED.description,
                            body_text = EXCLUDED.body_text,
                            tags = EXCLUDED.tags,
                            metadata_json = EXCLUDED.metadata_json,
                            updated_at = NOW()
                    """),
                    {
                        "id": d_id,
                        "title": d_title,
                        "category": d_cat,
                        "item_type": d_type,
                        "author": "American Freecare Systems / AWAI Direct Mail Hall of Fame",
                        "description": d_desc,
                        "body_text": d_body,
                        "tags": json.dumps(d_tags, ensure_ascii=False),
                        "metadata_json": json.dumps(d_meta, ensure_ascii=False)
                    }
                )
                print(f"Inserido/Atualizado derivado ID {d_id}: {d_title} ({len(d_body)} chars)")

    # 2. Update JSON Catalogs
    cat_paths = [
        "output/swipefile_catalog.json",
        "frontend/public/data/swipefile_catalog.json"
    ]

    for cat_path in cat_paths:
        with open(cat_path, "r", encoding="utf-8") as f:
            catalog = json.load(f)

        # Update index 19 (id: 3423)
        item_3423 = next((x for x in catalog if x.get("id") == 3423 or x.get("title") == "AWAI Hall of Fame Carta #41"), None)
        if item_3423:
            item_3423["id"] = 3423
            item_3423["title"] = "American Freecare Systems: Como Conseguir Assistência Médica Gratuita na América! (AWAI #41)"
            item_3423["author"] = "American Freecare Systems / AWAI Direct Mail Hall of Fame"
            item_3423["description"] = "Anúncio clássico de página inteira que combina apelo político oportuno ('What Hillary Isn't Telling You!'), o mecanismo de Inimigo Comum contra custos hospitalares abusivos, a promessa de seguro-saúde sem mensalidades, Feature Stacking com 2 bônus de alto valor percebido e garantia incondicional de 30 dias com retenção dos bônus."
            item_3423["full_text"] = body_text
            item_3423["body_text"] = body_text
            item_3423["commented_study"] = study_text
            item_3423["practical_implementation"] = practical_text
            item_3423["tags"] = item_3423_tags
            item_3423["key_takeaways"] = key_takeaways
            item_3423["actionable_steps"] = actionable_steps
            item_3423["target_niches"] = target_niches
            item_3423["has_transcription"] = True
            item_3423["transcription_status"] = "completed"
            item_3423["study_metadata"] = {
                "letter_id": 3423,
                "awai_letter_num": 41,
                "analysis_version": "debriefing_and_implementation_v1",
                "source_file": "31. smpl_HoF_cw_41.pdf",
                "framework": "Common Enemy, Timely Political Hook & Feature Stacking",
                "total_sections_module_2": 20,
                "total_sections_module_3": 22
            }
            print(f"Atualizado item 3423 em {cat_path}")
        else:
            print(f"[AVISO] Item 3423 não encontrado em {cat_path}")

        # Append derivatives if not already present
        for d_id, d_title, d_cat, d_type, d_body, d_desc, d_tags in derivatives_spec:
            existing = next((x for x in catalog if x.get("id") == d_id), None)
            if existing:
                existing["title"] = d_title
                existing["category"] = d_cat
                existing["item_type"] = d_type
                existing["type"] = d_type
                existing["body_text"] = d_body
                existing["full_text"] = d_body
                existing["description"] = d_desc
                existing["tags"] = d_tags
                print(f"Atualizado derivado {d_id} em {cat_path}")
            else:
                new_cat_item = {
                    "id": d_id,
                    "title": d_title,
                    "category": d_cat,
                    "type": d_type,
                    "item_type": d_type,
                    "author": "American Freecare Systems / AWAI Direct Mail Hall of Fame",
                    "description": d_desc,
                    "body_text": d_body,
                    "full_text": d_body,
                    "source_file": "31. smpl_HoF_cw_41.pdf",
                    "parent_item_id": 3423,
                    "framework": "Common Enemy, Timely Political Hook & Feature Stacking",
                    "target_niches": target_niches,
                    "tags": d_tags
                }
                catalog.append(new_cat_item)
                print(f"Adicionado derivado {d_id} em {cat_path}")

        with open(cat_path, "w", encoding="utf-8") as f:
            json.dump(catalog, f, ensure_ascii=False, indent=2)
        print(f"Salvo {cat_path} com sucesso (Total itens: {len(catalog)}).")

    print("\nIngestão completa de American Freecare Systems Letter #41 finalizada!")

if __name__ == "__main__":
    main()
