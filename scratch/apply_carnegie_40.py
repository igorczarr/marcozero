import os
import sys
import json
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv()

from database.connection import engine
from sqlalchemy import text

def main():
    print("Iniciando ingestão de Dale Carnegie Letter #40 — AWAI Hall of Fame...")
    
    with open("scratch/carnegie_raw.txt", "r", encoding="utf-8") as f:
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

    s20 = find_sec("20. Cinco ganchos estratégicos desenvolvidos")
    s21 = find_sec("21. Dez linhas argumentativas")
    s22 = find_sec("22. Linha editorial completa")
    s23 = find_sec("23. Calendário editorial de seis semanas")
    s24 = find_sec("24. Arquitetura da oferta original")
    s25 = find_sec("25. Garantia e redução de risco")
    s26 = find_sec("26. Template completo de anúncio longo")
    s27 = find_sec("27. Anúncio curto para Meta Ads")
    s28 = find_sec("28. Roteiro de anúncio em vídeo")
    s29 = find_sec("29. Template de carrossel com 12 slides")
    s30 = find_sec("30. Aplicação completa para um estúdio de branding")
    s31 = find_sec("31. Carrossel preenchido para um estúdio de branding")
    s32 = find_sec("32. Aplicação para uma consultoria empresarial")
    s33 = find_sec("33. Aplicação por segmento")
    s34 = find_sec("34. Matriz de objeções")
    s35 = find_sec("35. Funil de aquisição")
    s40 = find_sec("40. Os mecanismos que entram na biblioteca")

    # Derivados
    ganchos_body = raw_text[s20:s21].strip()

    carrossel_body = (
        raw_text[s29:s30].strip() +
        "\n\n---\n\n### Exemplo Prático Aplicado: Estúdio de Branding B2B (Carrossel 10 Lâminas)\n\n" +
        raw_text[s31:s32].strip()
    )

    anuncio_body = (
        raw_text[s26:s29].strip() +
        "\n\n---\n\n### Exemplo Prático Aplicado: Estúdio de Branding B2B\n\n" +
        raw_text[s30:s31].strip() +
        "\n\n---\n\n### Exemplo Prático Aplicado: Consultoria Empresarial\n\n" +
        raw_text[s32:s33].strip()
    )

    oferta_body = (
        raw_text[s24:s26].strip() +
        "\n\n---\n\n### Aplicação por Segmento & Matriz de Objeções (Mecanismo Carnegie)\n\n" +
        raw_text[s33:s35].strip()
    )

    editorial_body = (
        raw_text[s22:s24].strip() +
        "\n\n---\n\n### Funil de Aquisição, Sequência de Relacionamento e Testes A/B\n\n" +
        raw_text[s35:s40].strip()
    )

    print(f"Ganchos (ID 3715): {len(ganchos_body)} chars")
    print(f"Carrosséis (ID 3716): {len(carrossel_body)} chars")
    print(f"Anúncios (ID 3717): {len(anuncio_body)} chars")
    print(f"Oferta (ID 3718): {len(oferta_body)} chars")
    print(f"Linha Editorial (ID 3719): {len(editorial_body)} chars")

    key_takeaways = [
        "Citação de Autoridade Máxima (Rockefeller): Abre o argumento provando que a habilidade de lidar com pessoas é 'a mais valorizada debaixo do sol', antes mesmo de citar Dale Carnegie.",
        "Pesquisa de Demanda Independente: A pesquisa de US$ 25.000 da Universidade de Chicago e YMCA legitima que o relacionamento interpessoal é a segunda maior necessidade dos adultos (logo após a saúde).",
        "Authority Stacking em Camadas: Constrói credibilidade irrefutável somando 25 anos de prática, 17.000 executivos treinados, auditórios lotados em hotéis de prestígio e lista de corporações de elite.",
        "Storytelling de Transformação Real (Michael O'Neil): Demonstra o Before and After de um homem comum que sofria de inferioridade e suava frio diante de clientes, tornando-se palestrante para 2.500 pessoas.",
        "Feature Stacking Curado (Quadro de Capítulos): Amostra de 17 títulos tangibiliza os 37 capítulos da obra, abrindo múltiplas portas de identificação (críticas, primeira impressão, cooperação, família).",
        "Mecanismo 'SEND NO MONEY' (Risco Zero Real): O cliente recebe o livro em casa e só paga US$ 1,96 ao carteiro após a entrega, eliminando o atrito da compra antecipada.",
        "Período de Teste Prático de 5 Dias: Estimula a aplicação imediata no cotidiano profissional e pessoal com garantia incondicional de reembolso caso o método não corresponda às promessas.",
        "Distinção Ética entre Influência e Manipulação: Ensina como extrair princípios de liderança, escuta ativa e cooperação mútua sem recorrer a truques desonestos ou promessas absolutas."
    ]

    actionable_steps = [
        "1. Iniciar a comunicação ancorando a habilidade ou solução no desejo central e no seu valor econômico/social comprovado.",
        "2. Utilizar dados de pesquisas ou levantamentos de mercado para demonstrar que a necessidade é ampla e real antes de apresentar a solução.",
        "3. Estruturar a autoridade da empresa ou especialista por meio de dados concretos (anos de atuação, volume atendido e clientes relevantes).",
        "4. Ilustrar a transformação através de uma narrativa humana (Before and After) que espelhe a dor e a hesitação exatas do público-alvo.",
        "5. Apresentar os módulos ou entregáveis através de uma lista de benefícios específicos e situacionais (Feature Stacking).",
        "6. Oferecer uma modalidade de entrada de baixo atrito (Send No Money, amostra, diagnóstico ou período de teste).",
        "7. Convidar o cliente a aplicar e testar o método na prática em um período determinado (ex: 5 dias) antes da decisão definitiva.",
        "8. Garantir que a influência seja construída sobre escuta, respeito, clareza e reciprocidade ética."
    ]

    target_niches = [
        "Escolas de Negócios, Treinamentos de Liderança, Oratória e Habilidades Humanas",
        "Estúdios de Branding, Identidade Visual e Posicionamento de Marcas B2B",
        "Consultorias Empresariais, Alinhamento de Equipes e Gestão de Conflitos",
        "Formações de Vendas Consultivas, Negociação e Atendimento Comercial",
        "Mentorias Executivas, Desenvolvimento de Carreira e Marcas Pessoais"
    ]

    framework_breakdown = {
        "core_framework": "Core Desire, Authority Stacking, Transformation Story & Send No Money",
        "stages": [
            {"stage": "Authority Quotation & Need Research", "purpose": "Citação de Rockefeller e pesquisa de $25k provam a demanda e o valor da habilidade"},
            {"stage": "Authority Stacking", "purpose": "25 anos de experiência, 17.000 profissionais e lista de clientes corporativos de prestígio"},
            {"stage": "Transformation Story (Michael O'Neil)", "purpose": "História concreta de Before and After que tangibiliza a superação da timidez e o sucesso comercial"},
            {"stage": "Feature Stacking (Quadro de Capítulos)", "purpose": "Amostra estruturada de 17 capítulos que ativam múltiplos interesses"},
            {"stage": "Send No Money & 5-Day Trial", "purpose": "Pagamento no recebimento e 5 dias de teste com garantia total de devolução"}
        ]
    }

    item_3422_tags = [
        "Dale Carnegie",
        "AWAI Hall of Fame",
        "Simon and Schuster",
        "Como Conquistar Amigos",
        "Authority Stacking",
        "Storytelling",
        "Michael ONeil",
        "Send No Money",
        "Lideranca e Relacionamento",
        "Space Ad"
    ]

    item_3422_meta = {
        "source_folder": "1. Filtro_ Hall da Fama",
        "niche": "Desenvolvimento Pessoal, Liderança e Vendas",
        "product_type": "Livro / Best-Seller Clássico",
        "offer_type": "Core Offer / Send No Money / Pagamento na Entrega",
        "awareness_level": "Problem Aware",
        "framework": "Core Desire, Authority Stacking, Transformation Story & Send No Money",
        "primary_emotion": "Aspiração / Pertencimento / Confiança",
        "big_idea": "A capacidade de lidar com pessoas e conquistar cooperação não é um dom inato — é a habilidade mais valorizada do mundo, ensinada pelo maior especialista prático da América.",
        "hook": "Citação de Autoridade de Rockefeller + Contraste com Lacuna Universitária ('A habilidade mais valorizada debaixo do sol')",
        "unique_mechanism": "Authority Stacking (17.000 treinados + grandes corporações) + Storytelling de Michael O'Neil + Send No Money",
        "unique_mechanism_type": "Engenharia Comportamental / Princípios de Relações Humanas",
        "big_idea_type": "Desenvolvimento de Habilidade Universal / Best-Seller Revolucionário",
        "key_lessons": [
            "Abertura com citação de autoridade máxima (Rockefeller) que estabelece o valor econômico incontestável da habilidade.",
            "Pesquisa institucional independente ($25.000) valida a demanda real antes mesmo de apresentar o produto.",
            "Authority Stacking por camadas: volume de alunos (17.000), salas lotadas em hotéis de prestígio e lista de corporações de elite.",
            "Storytelling de transformação de uma pessoa comum (Michael O'Neil) cria identificação profunda com quem sofre de insegurança.",
            "Quadro com amostra de 17 capítulos transforma uma promessa geral em soluções práticas para problemas cotidianos.",
            "Mecanismo 'SEND NO MONEY' com 5 dias de experimentação elimina a barreira do pagamento antecipado e transfere o risco para a editora."
        ],
        "source_file": "32. smpl_HoF_cw_40.pdf",
        "author": "Dale Carnegie / Simon and Schuster / AWAI Direct Mail Hall of Fame",
        "awai_letter_num": 40,
        "page_start": 261,
        "page_end": 261,
        "format_pages": 1,
        "product_name": "How to Win Friends and Influence People (Como Conquistar Amigos e Influenciar Pessoas)",
        "publisher": "Simon and Schuster",
        "price": "US$ 1,96 (pago ao carteiro no recebimento)",
        "guarantee": "5 dias de leitura e experimentação com reembolso integral",
        "has_expanded_study": True,
        "derivative_ids": [3715, 3716, 3717, 3718, 3719]
    }

    # 1. Update DB
    with engine.connect() as conn:
        with conn.begin():
            # Update Item 3422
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
                    WHERE id = 3422
                """),
                {
                    "title": "Dale Carnegie: Como Conquistar Amigos e Influenciar Pessoas (AWAI #40)",
                    "author": "Dale Carnegie / Simon and Schuster / AWAI Direct Mail Hall of Fame",
                    "description": "O mais célebre anúncio de resposta direta para livros de desenvolvimento pessoal da história. Combina a citação de autoridade de John D. Rockefeller Sr., pesquisa de demanda de US$ 25.000, o storytelling transformacional de Michael O'Neil (Before and After), prova social de mais de 500.000 exemplares, o mecanismo de oferta 'SEND NO MONEY' com pagamento no recebimento e 5 dias de teste prático.",
                    "body_text": body_text,
                    "tags": json.dumps(item_3422_tags, ensure_ascii=False),
                    "metadata_json": json.dumps(item_3422_meta, ensure_ascii=False)
                }
            )
            print("Atualizado library_items ID 3422 com sucesso.")

            # Upsert Study for 3422
            study_meta = {
                "letter_id": 3422,
                "awai_letter_num": 40,
                "analysis_version": "debriefing_and_implementation_v1",
                "source_file": "32. smpl_HoF_cw_40.pdf",
                "framework": "Core Desire, Authority Stacking, Transformation Story & Send No Money",
                "total_sections_module_2": 18,
                "total_sections_module_3": 26
            }

            conn.execute(
                text("""
                    INSERT INTO library_item_studies (
                        library_item_id, title, study_text, practical_implementation,
                        key_takeaways, actionable_steps, framework_breakdown,
                        target_niches, metadata_json, created_at, updated_at
                    ) VALUES (
                        3422, :title, :study_text, :practical_implementation,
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
                    "title": "Estudo Estratégico & Engenharia Persuasiva: Dale Carnegie – How to Win Friends and Influence People (Letter #40)",
                    "study_text": study_text,
                    "practical_implementation": practical_text,
                    "key_takeaways": json.dumps(key_takeaways, ensure_ascii=False),
                    "actionable_steps": json.dumps(actionable_steps, ensure_ascii=False),
                    "framework_breakdown": json.dumps(framework_breakdown, ensure_ascii=False),
                    "target_niches": json.dumps(target_niches, ensure_ascii=False),
                    "metadata_json": json.dumps(study_meta, ensure_ascii=False)
                }
            )
            print("Upsert em library_item_studies para ID 3422 realizado com sucesso.")

            # Create 5 derivatives
            derivatives_spec = [
                (
                    3715,
                    "Gancho: A Habilidade Mais Valiosa & Quebra de Crença – [Dale Carnegie]",
                    "Ganchos",
                    "hook",
                    ganchos_body,
                    "Coleção de 5 variações de ganchos persuasivos baseados nos mecanismos de Desejo Central, Quebra de Crença de Personalidade, Custo de Oportunidade, Segredo da Cooperação e Storytelling de Michael O'Neil.",
                    ["Ganchos", "Desejo Central", "Quebra de Crença", "Storytelling", "Dale Carnegie"]
                ),
                (
                    3716,
                    "Carrossel: A Maneira Como Você Lida com Pessoas (12 Slides)",
                    "Carrosséis",
                    "carousel",
                    carrossel_body,
                    "Roteiro completo de carrossel de 12 lâminas com progressão lógica + aplicação preenchida de 10 lâminas para Estúdio de Branding B2B.",
                    ["Carrossel", "Liderança", "Branding B2B", "12 Lâminas", "Dale Carnegie"]
                ),
                (
                    3717,
                    "Anúncio: Da Insegurança à Conquista de Cooperação – Meta Ads & Vídeo",
                    "Anúncios",
                    "ad",
                    anuncio_body,
                    "Templates completos de anúncios de alta conversão (carta longa clássica de vendas, anúncio curto para Meta Ads, roteiro de vídeo de 8 cenas e aplicações preenchidas para Branding e Consultoria Empresarial).",
                    ["Anúncios", "Copy Longa", "Roteiro Vídeo", "Meta Ads", "Dale Carnegie"]
                ),
                (
                    3718,
                    "Oferta: Send No Money, 5 Dias de Teste & Risk Reversal (Mecanismo Carnegie)",
                    "Oferta",
                    "letter",
                    oferta_body,
                    "Arquitetura de oferta 'Send No Money' com pagamento na entrega, 5 dias de experimentação prática, tabela de aplicação por 8 segmentos e matriz de 7 objeções.",
                    ["Oferta", "Send No Money", "Experimentação 5 Dias", "Matriz de Objeções", "Dale Carnegie"]
                ),
                (
                    3719,
                    "Linha Editorial: Relacionamento, Cooperação & Influência Ética em 8 Pilares (Dale Carnegie)",
                    "Linha Editorial",
                    "script",
                    editorial_body,
                    "Plano editorial completo de 8 pilares com matriz percentual, calendário de 6 semanas, funil de aquisição, sequência de nutrição pós-captura (6 e-mails), testes A/B e plano de 12 etapas.",
                    ["Linha Editorial", "Calendário Editorial", "Funil de Vendas", "Email Marketing", "Dale Carnegie"]
                )
            ]

            for d_id, d_title, d_cat, d_type, d_body, d_desc, d_tags in derivatives_spec:
                d_meta = {
                    "source_file": "32. smpl_HoF_cw_40.pdf",
                    "parent_item_id": 3422,
                    "framework": "Core Desire, Authority Stacking, Transformation Story & Send No Money",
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
                        "author": "Dale Carnegie / Simon and Schuster / AWAI Direct Mail Hall of Fame",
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

        # Update index 18 (id: 3422)
        item_3422 = next((x for x in catalog if x.get("id") == 3422 or x.get("title") == "AWAI Hall of Fame Carta #40"), None)
        if item_3422:
            item_3422["id"] = 3422
            item_3422["title"] = "Dale Carnegie: Como Conquistar Amigos e Influenciar Pessoas (AWAI #40)"
            item_3422["author"] = "Dale Carnegie / Simon and Schuster / AWAI Direct Mail Hall of Fame"
            item_3422["description"] = "O mais célebre anúncio de resposta direta para livros de desenvolvimento pessoal da história. Combina a citação de autoridade de John D. Rockefeller Sr., pesquisa de demanda de US$ 25.000, o storytelling transformacional de Michael O'Neil (Before and After), prova social de mais de 500.000 exemplares, o mecanismo de oferta 'SEND NO MONEY' com pagamento no recebimento e 5 dias de teste prático."
            item_3422["full_text"] = body_text
            item_3422["body_text"] = body_text
            item_3422["commented_study"] = study_text
            item_3422["practical_implementation"] = practical_text
            item_3422["tags"] = item_3422_tags
            item_3422["key_takeaways"] = key_takeaways
            item_3422["actionable_steps"] = actionable_steps
            item_3422["target_niches"] = target_niches
            item_3422["has_transcription"] = True
            item_3422["transcription_status"] = "completed"
            item_3422["study_metadata"] = {
                "letter_id": 3422,
                "awai_letter_num": 40,
                "analysis_version": "debriefing_and_implementation_v1",
                "source_file": "32. smpl_HoF_cw_40.pdf",
                "framework": "Core Desire, Authority Stacking, Transformation Story & Send No Money",
                "total_sections_module_2": 18,
                "total_sections_module_3": 26
            }
            print(f"Atualizado item 3422 em {cat_path}")
        else:
            print(f"[AVISO] Item 3422 não encontrado em {cat_path}")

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
                    "author": "Dale Carnegie / Simon and Schuster / AWAI Direct Mail Hall of Fame",
                    "description": d_desc,
                    "body_text": d_body,
                    "full_text": d_body,
                    "source_file": "32. smpl_HoF_cw_40.pdf",
                    "parent_item_id": 3422,
                    "framework": "Core Desire, Authority Stacking, Transformation Story & Send No Money",
                    "target_niches": target_niches,
                    "tags": d_tags
                }
                catalog.append(new_cat_item)
                print(f"Adicionado derivado {d_id} em {cat_path}")

        with open(cat_path, "w", encoding="utf-8") as f:
            json.dump(catalog, f, ensure_ascii=False, indent=2)
        print(f"Salvo {cat_path} com sucesso (Total itens: {len(catalog)}).")

    print("\nIngestão completa de Dale Carnegie Letter #40 finalizada!")

if __name__ == "__main__":
    main()
