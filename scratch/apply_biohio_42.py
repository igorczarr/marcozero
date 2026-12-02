import os
import sys
import json
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv()

from database.connection import engine
from sqlalchemy import text

def main():
    print("Iniciando ingestão de Biohio Research Letter #42 — AWAI Hall of Fame...")
    
    with open("scratch/biohio_raw.txt", "r", encoding="utf-8") as f:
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

    s12 = find_sec("12. Garantia de 365 dias")
    s13 = find_sec("13. Oferta composta e ancoragem de preço")
    s14 = find_sec("14. CTA e mecanismos de resposta")
    s18 = find_sec("18. Cinco variações de gancho")
    s19 = find_sec("19. Nove linhas argumentativas")
    s20 = find_sec("20. Linha editorial")
    s21 = find_sec("21. Calendário editorial")
    s23 = find_sec("23. Arquitetura de oferta inspirada na Biohio")
    s24 = find_sec("24. Template de anúncio longo")
    s25 = find_sec("25. Template de anúncio curto")
    s26 = find_sec("26. Template de carrossel de 12 páginas")
    s27 = find_sec("27. Exemplo aplicado a um estúdio de branding")
    s28 = find_sec("28. Exemplo aplicado a uma consultoria de organização financeira")
    s29 = find_sec("29. Matriz de objeções")
    s30 = find_sec("30. Sequência de relacionamento após a captura")
    s34 = find_sec("34. Comparação com outras cartas")

    # Derivados
    ganchos_body = raw_text[s18:s19].strip()

    carrossel_b_idx = raw_text.find("Carrossel preenchido", s27)
    ex_branding_carrossel = raw_text[carrossel_b_idx:s28].strip() if carrossel_b_idx != -1 else ""
    carrossel_body = (
        raw_text[s26:s27].strip() +
        "\n\n---\n\n### Exemplo Prático Aplicado: Estúdio de Branding B2B (Carrossel 12 Lâminas)\n\n" +
        ex_branding_carrossel
    )

    anuncio_b_idx = raw_text.find("Anúncio preenchido", s27)
    ex_branding_anuncio = raw_text[anuncio_b_idx:carrossel_b_idx].strip() if anuncio_b_idx != -1 else ""
    anuncio_body = (
        raw_text[s24:s26].strip() +
        "\n\n---\n\n### Exemplo Prático Aplicado: Estúdio de Branding B2B (Anúncio Longo)\n\n" +
        ex_branding_anuncio
    )

    oferta_body = (
        "### Mecanismo Histórico de Oferta e Garantia (AWAI #42)\n\n" +
        raw_text[s12:s14].strip() +
        "\n\n---\n\n" +
        raw_text[s23:s24].strip() +
        "\n\n---\n\n" +
        raw_text[s28:s30].strip()
    )

    editorial_body = (
        raw_text[s20:s23].strip() +
        "\n\n---\n\n### Sequência de Relacionamento, Testes A/B e Implementação\n\n" +
        raw_text[s30:s34].strip()
    )

    print(f"Ganchos (ID 3705): {len(ganchos_body)} chars")
    print(f"Carrosséis (ID 3706): {len(carrossel_body)} chars")
    print(f"Anúncios (ID 3707): {len(anuncio_body)} chars")
    print(f"Oferta (ID 3708): {len(oferta_body)} chars")
    print(f"Linha Editorial (ID 3709): {len(editorial_body)} chars")

    key_takeaways = [
        "Inimigo Comum como Alavanca de Aliança Comercial (Common Enemy): A polarização deliberada ('Dentistas e médicos gananciosos estão furiosos!') cria uma divisão clara entre o consumidor explorado e quem detém a informação, posicionando o produto como o grande aliado libertador.",
        "O Poder do 'GRÁTIS' em Camadas (Stacked Freebies): A repetição estratégica de múltiplos itens gratuitos (segundo livro grátis, relatório de pesquisas de $99 grátis, presente surpresa) dilui a resistência ao preço de front-end ($19,95).",
        "A Força da Promessa 'Quick and Easy': A analogia com as 'Páginas Amarelas' desmistifica um tema complexo e promete consulta instantânea em apenas 5 minutos por estado e cidade.",
        "Presente Misterioso (Mystery Gift) com Mecanismo de Ação Imediata: A exigência de mencionar a palavra-código 'Doctor Blue' cria exclusividade, engajamento lúdico e incentiva a resposta imediata.",
        "Garantia Incondicional de 365 Dias com Retenção dos Bônus: Reduz o atrito de conversão a zero ao permitir que o comprador fique com todos os manuais gratuitos e bônus mesmo em caso de reembolso total.",
        "Fascinations e Catálogo de Curiosidade Extrema: A extensa lista de procedimentos gratuitos (obturações, próteses, exames, internações) atua como um ímã multifacetado para diferentes dores e interesses.",
        "Ancoragem de Preço e Valor Percebido: Contrastar US$ 19,95 com tratamentos de milhares de dólares e bônus supostamente vendidos a US$ 99 constrói uma percepção de barganha irrecusável.",
        "Separação Ética entre Copywriting e Validade Factual: O estudo de caso demonstra como aplicar a arquitetura de oferta composta sem herdar a retórica conspiratória ou promessas médicas irresponsáveis."
    ]

    actionable_steps = [
        "1. Identificar o obstáculo real e verificável do cliente (opacidade de preços, taxas ocultas, burocracia) e posicionar a solução como sua aliada transparente.",
        "2. Estruturar uma oferta composta com produto de entrada acessível e bônus complementares de alto valor perceptível.",
        "3. Utilizar a analogia 'Quick and Easy' demonstrando a facilidade de navegação, índice ou filtros práticos da solução.",
        "4. Incluir um bônus ou condição surpresa ativada por código promocional para testar canais de tráfego e acelerar a conversão.",
        "5. Formular uma política de garantia sólida e sem atrito, permitindo a retenção de materiais complementares em caso de desistência.",
        "6. Desenvolver uma lista ampla de benefícios e aplicações para que diferentes perfis de público se identifiquem com a proposta.",
        "7. Implementar canais de resposta múltiplos e diretos para eliminar barreiras no momento do checkout ou contratação.",
        "8. Auditar rigorosamente todas as afirmações comerciais, assegurando que promessas agressivas possuam sustentação factual comprovada."
    ]

    target_niches = [
        "Consultorias Financeiras, Tributárias, Planejamento Patrimonial e Gestão de Custos",
        "Estúdios de Branding, Identidade Visual e Posicionamento Estratégico B2B",
        "Softwares SaaS, Plataformas de Comparação de Preços e Diretórios Especializados",
        "Associações Profissionais, Clubes de Vantagens e Programas de Benefícios Corporativos",
        "Serviços Médicos, Clínicas Odontológicas e Planos de Saúde com Propostas Transparentes"
    ]

    framework_breakdown = {
        "core_framework": "Common Enemy, Stacked Freebies & Mystery Gift",
        "stages": [
            {"stage": "Common Enemy", "purpose": "Criar conflito inicial com custos abusivos e opacidade de mercado ('Dentistas e médicos gananciosos')"},
            {"stage": "Stacked Freebies", "purpose": "Multiplicar a percepção de valor com itens gratuitos em sequência (2º livro grátis, relatório clínico, bônus)"},
            {"stage": "Quick & Easy Proof", "purpose": "Analogia com páginas amarelas para provar que a consulta é rápida e sem esforço (5 minutos por região)"},
            {"stage": "Mystery Gift", "purpose": "Incentivo imediato de resposta via palavra-código secreta ('Doctor Blue')"},
            {"stage": "Risk Reversal (365 Days)", "purpose": "Garantia de 1 ano completo com retenção definitiva de todos os bônus gratuitos"}
        ]
    }

    item_3424_tags = [
        "Biohio Research",
        "AWAI Hall of Fame",
        "Inimigo Comum",
        "Common Enemy",
        "Oferta Composta",
        "Presente Misterioso",
        "Doctor Blue",
        "Garantia de 365 Dias",
        "Saúde e Economia",
        "Space Ad"
    ]

    item_3424_meta = {
        "source_folder": "1. Filtro_ Hall da Fama",
        "niche": "Saúde e Economia",
        "product_type": "Diretório / Manuais Informativos",
        "offer_type": "Oferta Composta / Bônus Misterioso / Desconto em Camadas",
        "awareness_level": "Problem Aware",
        "framework": "Common Enemy, Stacked Freebies & Mystery Gift",
        "primary_emotion": "Indignação / Curiosidade / Economia",
        "big_idea": "Dentistas e médicos escondem como conseguir atendimento gratuito ou com 80% de desconto — um diretório prático revela todos os segredos.",
        "hook": "Inimigo Comum ('Dentistas e médicos gananciosos estão furiosos!')",
        "unique_mechanism": "Diretório Rápido e Fácil tipo Páginas Amarelas + Gratuidade em Camadas + Código 'Doctor Blue'",
        "unique_mechanism_type": "Desmistificação Tática / Acesso Privilegiado",
        "big_idea_type": "Oportunidade Oculta / Segredo de Insider",
        "key_lessons": [
            "Inimigo Comum legítimo canaliza frustração e une o público ao produto",
            "O apelo de 'GRÁTIS' em camadas multiplica o valor percebido de um front-end acessível",
            "A analogia 'Quick and Easy' (tipo páginas amarelas) remove o atrito percebido de busca",
            "O Presente Misterioso via código secreto ('Doctor Blue') potencializa o impulso imediato de resposta",
            "Garantia de 365 dias com retenção definitiva de todos os bônus elimina o risco do comprador"
        ],
        "source_file": "30. smpl_HoF_cw_42.pdf",
        "author": "Biohio Research / AWAI Direct Mail Hall of Fame",
        "awai_letter_num": 42,
        "page_start": 263,
        "page_end": 263,
        "format_pages": 1,
        "product_name": "How To Get Free and Deep Discounted Dental Care! + Health Care!",
        "price": "US$ 19,95 + US$ 4,00 envio (Total US$ 23,95)",
        "guarantee": "365 dias com retenção de todos os bônus",
        "has_expanded_study": True,
        "derivative_ids": [3705, 3706, 3707, 3708, 3709]
    }

    # 1. Update DB
    with engine.connect() as conn:
        with conn.begin():
            # Update Item 3424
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
                    WHERE id = 3424
                """),
                {
                    "title": "Biohio Research: Dentistas e Médicos Gananciosos Estão Furiosos! (AWAI #42)",
                    "author": "Biohio Research / AWAI Direct Mail Hall of Fame",
                    "description": "Anúncio clássico de página inteira que combina a estratégia de Inimigo Comum (Common Enemy) contra a opacidade de custos de saúde com uma oferta composta irresistível: 2 manuais pelo preço de 1, bônus de pesquisa clínica, presente-surpresa misterioso via palavra-código 'Doctor Blue' e garantia incondicional de 365 dias.",
                    "body_text": body_text,
                    "tags": json.dumps(item_3424_tags, ensure_ascii=False),
                    "metadata_json": json.dumps(item_3424_meta, ensure_ascii=False)
                }
            )
            print("Atualizado library_items ID 3424 com sucesso.")

            # Upsert Study for 3424
            study_meta = {
                "letter_id": 3424,
                "awai_letter_num": 42,
                "analysis_version": "debriefing_and_implementation_v1",
                "source_file": "30. smpl_HoF_cw_42.pdf",
                "framework": "Common Enemy, Stacked Freebies & Mystery Gift",
                "total_sections_module_2": 16,
                "total_sections_module_3": 18
            }

            conn.execute(
                text("""
                    INSERT INTO library_item_studies (
                        library_item_id, title, study_text, practical_implementation,
                        key_takeaways, actionable_steps, framework_breakdown,
                        target_niches, metadata_json, created_at, updated_at
                    ) VALUES (
                        3424, :title, :study_text, :practical_implementation,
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
                    "title": "Estudo Estratégico & Engenharia de Oferta Composta: Biohio Research – Greedy Dentists & Doctors (Letter #42)",
                    "study_text": study_text,
                    "practical_implementation": practical_text,
                    "key_takeaways": json.dumps(key_takeaways, ensure_ascii=False),
                    "actionable_steps": json.dumps(actionable_steps, ensure_ascii=False),
                    "framework_breakdown": json.dumps(framework_breakdown, ensure_ascii=False),
                    "target_niches": json.dumps(target_niches, ensure_ascii=False),
                    "metadata_json": json.dumps(study_meta, ensure_ascii=False)
                }
            )
            print("Upsert em library_item_studies para ID 3424 realizado com sucesso.")

            # Create 5 derivatives
            derivatives_spec = [
                (
                    3705,
                    "Gancho: Custos Ocultos, Informação Dispersa & Inimigo Comum – [Biohio Research]",
                    "Ganchos",
                    "hook",
                    ganchos_body,
                    "Coleção de 5 variações de ganchos de alta conversão baseados nos mecanismos de Inimigo Comum, Custo Oculto, Informação Dispersa, 'Quick & Easy' e Pacote de Bônus da Biohio Research.",
                    ["Ganchos", "Inimigo Comum", "Custos Ocultos", "Quick & Easy", "Biohio Research"]
                ),
                (
                    3706,
                    "Carrossel: Você Sabe Exatamente o Que Está Pagando? (12 Lâminas)",
                    "Carrosséis",
                    "carousel",
                    carrossel_body,
                    "Roteiro completo de carrossel de 12 lâminas com direção visual e de conteúdo + aplicação preenchida para Estúdio de Branding B2B.",
                    ["Carrossel", "Desmistificação de Custos", "Branding B2B", "12 Lâminas", "Biohio Research"]
                ),
                (
                    3707,
                    "Anúncio: Da Opacidade de Preços à Decisão Transparente – Meta Ads & Long-Form",
                    "Anúncios",
                    "ad",
                    anuncio_body,
                    "Templates completos de anúncios de alta conversão (carta longa, anúncio curto para feed e aplicação completa para Estúdio de Branding B2B).",
                    ["Anúncios", "Copy Longa", "Meta Ads", "Transparência", "Biohio Research"]
                ),
                (
                    3708,
                    "Oferta: Oferta Composta em Camadas, Presente-Surpresa & Garantia de 365 Dias (Mecanismo Biohio)",
                    "Oferta",
                    "letter",
                    oferta_body,
                    "Arquitetura persuasiva de oferta composta com produto de entrada, itens gratuitos em camadas, ancoragem de preço, bônus surpresa 'Doctor Blue', garantia de 1 ano e matriz de 6 objeções.",
                    ["Oferta", "Garantia 365 Dias", "Oferta Composta", "Presente Misterioso", "Matriz de Objeções"]
                ),
                (
                    3709,
                    "Linha Editorial: Desmistificação de Custos & Clareza de Decisão em 7 Pilares (Biohio Research)",
                    "Linha Editorial",
                    "script",
                    editorial_body,
                    "Plano editorial completo de 7 pilares com matriz de distribuição percentual, calendário de 4 semanas, sequência de nutrição pós-captura (5 mensagens), matriz de testes A/B e checklist de 10 etapas.",
                    ["Linha Editorial", "Calendário Editorial", "Email Marketing", "Testes AB", "Biohio Research"]
                )
            ]

            for d_id, d_title, d_cat, d_type, d_body, d_desc, d_tags in derivatives_spec:
                d_meta = {
                    "source_file": "30. smpl_HoF_cw_42.pdf",
                    "parent_item_id": 3424,
                    "framework": "Common Enemy, Stacked Freebies & Mystery Gift",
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
                        "author": "Biohio Research / AWAI Direct Mail Hall of Fame",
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

        # Update index 20 (id: 3424)
        item_3424 = next((x for x in catalog if x.get("id") == 3424 or x.get("title") == "AWAI Hall of Fame Carta #42"), None)
        if item_3424:
            item_3424["id"] = 3424
            item_3424["title"] = "Biohio Research: Dentistas e Médicos Gananciosos Estão Furiosos! (AWAI #42)"
            item_3424["author"] = "Biohio Research / AWAI Direct Mail Hall of Fame"
            item_3424["description"] = "Anúncio clássico de página inteira que combina a estratégia de Inimigo Comum (Common Enemy) contra a opacidade de custos de saúde com uma oferta composta irresistível: 2 manuais pelo preço de 1, bônus de pesquisa clínica, presente-surpresa misterioso via palavra-código 'Doctor Blue' e garantia incondicional de 365 dias."
            item_3424["full_text"] = body_text
            item_3424["body_text"] = body_text
            item_3424["commented_study"] = study_text
            item_3424["practical_implementation"] = practical_text
            item_3424["tags"] = item_3424_tags
            item_3424["key_takeaways"] = key_takeaways
            item_3424["actionable_steps"] = actionable_steps
            item_3424["target_niches"] = target_niches
            item_3424["has_transcription"] = True
            item_3424["transcription_status"] = "completed"
            item_3424["study_metadata"] = {
                "letter_id": 3424,
                "awai_letter_num": 42,
                "analysis_version": "debriefing_and_implementation_v1",
                "source_file": "30. smpl_HoF_cw_42.pdf",
                "framework": "Common Enemy, Stacked Freebies & Mystery Gift",
                "total_sections_module_2": 16,
                "total_sections_module_3": 18
            }
            print(f"Atualizado item 3424 em {cat_path}")
        else:
            print(f"[AVISO] Item 3424 não encontrado em {cat_path}")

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
                    "author": "Biohio Research / AWAI Direct Mail Hall of Fame",
                    "description": d_desc,
                    "body_text": d_body,
                    "full_text": d_body,
                    "source_file": "30. smpl_HoF_cw_42.pdf",
                    "parent_item_id": 3424,
                    "framework": "Common Enemy, Stacked Freebies & Mystery Gift",
                    "target_niches": target_niches,
                    "tags": d_tags
                }
                catalog.append(new_cat_item)
                print(f"Adicionado derivado {d_id} em {cat_path}")

        with open(cat_path, "w", encoding="utf-8") as f:
            json.dump(catalog, f, ensure_ascii=False, indent=2)
        print(f"Salvo {cat_path} com sucesso (Total itens: {len(catalog)}).")

    print("\nIngestão completa de Biohio Research Letter #42 finalizada!")

if __name__ == "__main__":
    main()
