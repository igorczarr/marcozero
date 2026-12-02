import os
import sys
import json
import re
import psycopg2
from dotenv import load_dotenv

load_dotenv()

# 1. Read raw content
with open(r'scratch\dolar_agora_raw.txt', 'r', encoding='utf-8') as f:
    text = f.read()

# Clean metadata / prompt markers
text = text.replace("<USER_REQUEST>", "").replace("</USER_REQUEST>", "")
text = text.replace("<ADDITIONAL_METADATA>", "").replace("</ADDITIONAL_METADATA>", "")
text = re.sub(r'The current local time is:.*', '', text).strip()

# Find boundaries
m1_start = text.find("PARTE 1 — A OPORTUNIDADE DE COMPRA DO DÓLAR")
m2_start = text.find("MÓDULO 2 — ESTUDO E DEBRIEFING ESTRATÉGICO")
m3_start = text.find("MÓDULO 3 — EXTRAÇÃO E APLICAÇÃO PRÁTICA")

if m1_start == -1 or m2_start == -1 or m3_start == -1:
    print(f"Error finding module starts: M1={m1_start}, M2={m2_start}, M3={m3_start}")
    sys.exit(1)

m1_content = text[m1_start:m2_start].strip()
m2_content = text[m2_start:m3_start].strip()
m3_content = text[m3_start:].strip()

print(f"M1: {len(m1_content)} chars | M2: {len(m2_content)} chars | M3: {len(m3_content)} chars")

# Parse M3 sections for derivatives
def find_pos(pat, s):
    m = re.search(pat, s)
    if not m:
        raise ValueError(f"Pattern '{pat}' not found in string")
    return m.start()

pos_intro = 0
pos_s1 = find_pos(r'1\.\s+EXTRAÇÃO DA BIG IDEA', m3_content)
pos_s2 = find_pos(r'2\.\s+CINCO VARIAÇÕES DE GANCHO', m3_content)
pos_s3 = find_pos(r'3\.\s+TEMPLATE DE ANÚNCIO', m3_content)
pos_s4 = find_pos(r'4\.\s+TEMPLATE DE CARROSSEL', m3_content)
pos_s5 = find_pos(r'5\.\s+EXTRAÇÃO DAS LINHAS ARGUMENTATIVAS', m3_content)
pos_s6 = find_pos(r'6\.\s+EXTRAÇÃO DO MECANISMO DE OFERTA', m3_content)
pos_s7 = find_pos(r'7\.\s+TEMPLATE DE OFERTA', m3_content)
pos_s8 = find_pos(r'8\.\s+EXTRAÇÃO DO MECANISMO DE GARANTIA', m3_content)
pos_s9 = find_pos(r'9\.\s+COMPARAÇÃO COM AS CARTAS ANTERIORES', m3_content)
pos_s10 = find_pos(r'10\.\s+FICHA DE REFERÊNCIA', m3_content)

# Derivative 3805 (hook): M3 intro + Section 1 + Section 2
deriv_3805_text = (
    "# Ganchos & Linhas Argumentativas: A Maneira Desconhecida de Comprar Dólar\n"
    "### Empiricus — Luciana Seabra | Big Idea, 7 Ângulos e 5 Ganchos de Quebra de Hábito Convencional\n\n"
    + m3_content[pos_intro:pos_s3].strip()
)

# Derivative 3806 (carousel): M3 Section 4 (12 slides)
deriv_3806_text = (
    "# Carrossel Estratégico de 12 Slides: Você Está Fazendo da Maneira Mais Eficiente?\n"
    "### Empiricus — Luciana Seabra | Do Comportamento Convencional à Descoberta do Mecanismo Superior\n\n"
    + m3_content[pos_s4:pos_s5].strip()
)

# Derivative 3807 (ad): M3 Section 3 (Template de Anúncio)
deriv_3807_text = (
    "# Template de Anúncio de Resposta Direta: A Descoberta de Uma Maneira Melhor\n"
    "### Empiricus — Luciana Seabra | Meta Ads — Custo da Solução Tradicional e Revelação do Novo Método\n\n"
    + m3_content[pos_s3:pos_s4].strip()
)

# Derivative 3808 (letter / offer): M3 Section 6 + 7 + 8
deriv_3808_text = (
    "# Arquitetura de Oferta com Mecanismo de Entrada Especial & Transparência Institucional\n"
    "### Empiricus — Luciana Seabra | Estrutura Comercial em Duas Camadas e Proteção de Oferta\n\n"
    + m3_content[pos_s6:pos_s9].strip()
)

# Derivative 3809 (script / editorial): M3 Section 5 + 9 + 10 + Conclusão
deriv_3809_text = (
    "# Linha Editorial em 8 Pilares, Ciclo de 24 Conteúdos, Ficha Técnica & Comparativo\n"
    "### Empiricus — Luciana Seabra | Matriz de Conteúdo, Inteligência de Campanha e Análise Comparativa\n\n"
    + m3_content[pos_s5:pos_s6].strip() + "\n\n---\n\n"
    + m3_content[pos_s9:].strip()
)

print(f"Deriv 3805 len: {len(deriv_3805_text)}")
print(f"Deriv 3806 len: {len(deriv_3806_text)}")
print(f"Deriv 3807 len: {len(deriv_3807_text)}")
print(f"Deriv 3808 len: {len(deriv_3808_text)}")
print(f"Deriv 3809 len: {len(deriv_3809_text)}")

# Connect to DB
conn = psycopg2.connect(os.environ.get('DATABASE_URL'))
cur = conn.cursor()

# 2. Update Primary Item 3491
title_3491 = "Empiricus: A Hora de Comprar Dólar é AGORA — Os Melhores Fundos de Investimento (Luciana Seabra)"
desc_3491 = "Carta de vendas clássica de 19 páginas de Luciana Seabra que utiliza a ameaça de inflação e elevação de juros nos EUA em 2018 para vender a assinatura de 'Os Melhores Fundos de Investimento' (12x R$ 14,90), revelando fundos cambiais como o método mais seguro, simples e barato de comprar dólar, conhecido por apenas 0,119% dos investidores."
author_3491 = "Luciana Seabra / Empiricus"
tags_3491 = ["Empiricus", "Luciana Seabra", "Dólar", "Fundos Cambiais", "Os Melhores Fundos de Investimento", "Macroeconomia", "Proteção Cambial", "Assimetria de Informação", "Copywriting", "Direct Response"]

metadata_3491 = {
    "source_folder": "14. Medo",
    "source_file": "4. A hora de comprar dólar é AGORA _ Empiricus.pdf",
    "legacy_source_file": "12. A hora de comprar dólar é AGORA _ Empiricus.pdf",
    "author": "Luciana Seabra / Empiricus",
    "niche": "Finanças / Investimentos",
    "product_type": "Newsletter / Assinatura / Pesquisa Financeira",
    "offer_type": "Core Offer / Front-end de Entrada",
    "awareness_level": "Problem Aware",
    "framework": "AIDA / Problem-Mechanism-Solution / Information Gap",
    "primary_emotion": "Medo / Urgência / Curiosidade",
    "big_idea": "A política monetária americana de elevação de juros vai encarecer o dólar; quem se antecipar pode se proteger e lucrar através de um mecanismo seguro, prático e mais barato que casas de câmbio — conhecido por apenas 0,119% dos pequenos investidores.",
    "hook": "Comando direto e temporal com exclusividade informacional: 'A hora de comprar dólar é AGORA... conhecida por apenas 0,119% dos pequenos investidores.'",
    "unique_mechanism": "Fundos cambiais selecionados com taxa baixa e aporte a partir de R$ 1.000 como veículo superior à compra de moeda física.",
    "unique_mechanism_type": "Descoberta de Mecanismo Superior / Veículo Alternativo de Acesso",
    "big_idea_type": "Oportunidade Temporal & Assimetria de Informação",
    "key_lessons": [
        "Vender uma maneira mais inteligente de adquirir algo que o público já deseja é infinitamente mais fácil do que criar uma nova necessidade.",
        "Apresentar uma estatística ultradetalhada (0,119%) ativa curiosidade irresistível de exclusividade informacional.",
        "Inverter a premissa de custo (mostrar que a comodidade pode ser mais barata que a opção tradicional) elimina a maior objeção racional.",
        "Utilizar uma oportunidade macroeconômica urgente como gancho de atração imediata para vender uma assinatura recorrente de longo prazo."
    ],
    "study_id": 47,
    "study_number": 44,
    "parent_item_id": None,
    "derivative_ids": [3805, 3806, 3807, 3808, 3809]
}

cur.execute("""
    UPDATE library_items
    SET title = %s,
        description = %s,
        original_author = %s,
        body_text = %s,
        tags = %s,
        metadata_json = %s,
        is_active = TRUE,
        updated_at = NOW()
    WHERE id = 3491;
""", (title_3491, desc_3491, author_3491, m1_content, json.dumps(tags_3491, ensure_ascii=False), json.dumps(metadata_3491, ensure_ascii=False)))
print(f"Updated library_items id 3491: {cur.rowcount} row(s)")

# 3. Insert or Update Study 47
study_title_47 = "Estudo 44 — Empiricus: A Hora de Comprar Dólar é Agora — Descoberta de Mecanismo Superior e Aquisição Front-End"
key_takeaways_47 = [
    "Descoberta de Mecanismo Superior: A oferta não tenta convencer o leitor a comprar algo estranho, mas revela uma forma mais inteligente, cômoda e barata de adquirir algo que ele já sabe que precisa (dólar).",
    "Duas Camadas de Aquisição: A oportunidade macroeconômica (alta de juros nos EUA e inflação) gera urgência e curiosidade de topo de funil, enquanto a assinatura anual de 'Os Melhores Fundos de Investimento' assegura a retenção e LTV.",
    "Exclusividade Baseada em Assimetria de Informação: O uso do dado específico de '0,119% dos investidores' cria um efeito 'velvet cord' informacional imediato sem exigir barreiras de entrada de capital.",
    "Inversão da Expectativa de Custo: Ao provar que a conveniência dos fundos cambiais pode ser mais barata do que as taxas e spreads de casas de câmbio, anula-se a principal objeção racional de compra.",
    "Transparência Institucional como Delimitação de Risco: Ao esclarecer que não é corretora, banco nem casa de câmbio, a publicadora preserva independência editorial e delimita claramente a responsabilidade de execução do cliente."
]
actionable_steps_47 = [
    "Identificar uma necessidade ou hábito convencional que o público já possui e mapear suas fricções, custos e complexidades.",
    "Descobrir ou selecionar um mecanismo alternativo pouco difundido que resolva a mesma necessidade com mais praticidade, menor atrito ou melhor custo-benefício.",
    "Construir uma narrativa em duas etapas: primeiro provar a urgência de agir no cenário atual, depois revelar o novo mecanismo antes que ele aja da forma errada.",
    "Quebrar a objeção central antecipadamente, demonstrando comparativos diretos entre a solução convencional e o método proposto.",
    "Empacotar o mecanismo inicial como uma entrega especial ou relatório de boas-vindas acoplado a uma assinatura contínua ou programa de acompanhamento.",
    "Adotar transparência e limites claros de responsabilidade para proteger a integridade jurídica e a reputação da operação sem falsas promessas de garantia."
]
framework_breakdown_47 = {
    "1. Abertura e Promessa Temporal": "Comando direto de ação ('A hora de comprar dólar é AGORA') associado a uma janela de oportunidade geopolítica.",
    "2. Assimetria de Informação": "Uso da estatística de 0,119% para gerar curiosidade voraz sobre um caminho reservado a iniciados.",
    "3. Contextualização Macroeconômica": "Construção didática da metáfora da torneira do Fed, inflação americana e consequente valorização do dólar.",
    "4. Prova Histórica e Analogia": "Exemplificação da assimetria cambial com a queda do S&P 500 e o episódio Joesley Batista.",
    "5. A Virada do Mecanismo": "Transição de 'por que comprar dólar' para 'qual a forma mais vantajosa de comprar'.",
    "6. Autoridade Especializada": "Posicionamento de Luciana Seabra (UnB, Unicamp, prêmio CVM) como pesquisadora, especialista e guia confiável.",
    "7. Comparação Racional de Métodos": "Quatro pilares de superioridade dos fundos cambiais: praticidade, segurança, acessibilidade (a partir de R$ 1.000) e economia.",
    "8. Ancoragem de Preço e Fechamento": "Comparação do valor de 12x R$ 14,90 com despesas cotidianas triviais (fraldas, lanche na padaria, Netflix) e chamada binária para ação."
}
target_niches_47 = [
    "Finanças, Câmbio e Investimentos",
    "Serviços Especializados e Consultorias de Eficiência",
    "Produtos B2B e Soluções Tecnológicas de Otimização",
    "Assinaturas e Newsletters de Pesquisa",
    "Empresas com Modelos de Intermediação Intelectual ou Curadoria"
]
metadata_study_47 = {
    "source_study": "Estudo 44 / Carta 16",
    "author": "Luciana Seabra / Empiricus",
    "pages_analyzed": 19,
    "campaign_year": 2018,
    "primary_item_id": 3491,
    "study_sections_count": 20,
    "implementation_sections_count": 10,
    "derivative_ids": [3805, 3806, 3807, 3808, 3809]
}

cur.execute("""
    INSERT INTO library_item_studies (
        id, library_item_id, title, study_text, practical_implementation,
        key_takeaways, actionable_steps, framework_breakdown, target_niches, metadata_json,
        created_at, updated_at
    ) VALUES (
        47, 3491, %s, %s, %s,
        %s, %s, %s, %s, %s,
        NOW(), NOW()
    )
    ON CONFLICT (id) DO UPDATE SET
        library_item_id = 3491,
        title = EXCLUDED.title,
        study_text = EXCLUDED.study_text,
        practical_implementation = EXCLUDED.practical_implementation,
        key_takeaways = EXCLUDED.key_takeaways,
        actionable_steps = EXCLUDED.actionable_steps,
        framework_breakdown = EXCLUDED.framework_breakdown,
        target_niches = EXCLUDED.target_niches,
        metadata_json = EXCLUDED.metadata_json,
        updated_at = NOW();
""", (
    study_title_47, m2_content, m3_content,
    json.dumps(key_takeaways_47, ensure_ascii=False),
    json.dumps(actionable_steps_47, ensure_ascii=False),
    json.dumps(framework_breakdown_47, ensure_ascii=False),
    json.dumps(target_niches_47, ensure_ascii=False),
    json.dumps(metadata_study_47, ensure_ascii=False)
))
print("Inserted/Updated study id 47")

# 4. Insert Derivatives 3805 - 3809
derivatives_data = [
    (
        3805, "hook",
        "Ganchos & Linhas Argumentativas: A Maneira Desconhecida de Comprar Dólar — [Empiricus: Luciana Seabra]",
        "Extração da Big Idea de assimetria de informação, 7 ângulos estratégicos e 5 variações completas de ganchos de quebra de comportamento convencional e eficiência.",
        deriv_3805_text,
        ["ganchos", "copywriting", "empiricus", "luciana-seabra", "dolar", "fundos-cambiais", "big-idea", "estudo-44"],
        {
            "parent_item_id": 3491,
            "study_id": 47,
            "study_number": 44,
            "original_study_title": "A Hora de Comprar Dólar é Agora — Empiricus / Luciana Seabra",
            "author": "Luciana Seabra / Empiricus",
            "source_folder": "14. Medo",
            "source_file": "4. A hora de comprar dólar é AGORA _ Empiricus.pdf"
        }
    ),
    (
        3806, "carousel",
        "Carrossel Estratégico de 12 Slides: Você Está Fazendo da Maneira Mais Eficiente? — [Empiricus: Luciana Seabra]",
        "Roteiro completo de carrossel de 12 slides para redes sociais guiando o leitor do hábito convencional à descoberta de uma alternativa superior, comparação de custos e conversão.",
        deriv_3806_text,
        ["carrossel", "redes-sociais", "empiricus", "luciana-seabra", "copywriting", "instagram", "estudo-44"],
        {
            "parent_item_id": 3491,
            "study_id": 47,
            "study_number": 44,
            "original_study_title": "A Hora de Comprar Dólar é Agora — Empiricus / Luciana Seabra",
            "author": "Luciana Seabra / Empiricus",
            "source_folder": "14. Medo",
            "source_file": "4. A hora de comprar dólar é AGORA _ Empiricus.pdf"
        }
    ),
    (
        3807, "ad",
        "Template de Anúncio de Resposta Direta: A Descoberta de Uma Maneira Melhor — Meta Ads — [Empiricus: Luciana Seabra]",
        "Modelo prático de anúncio long-form de resposta direta em 12 blocos estruturados: promessa de descoberta, custo do método convencional, revelação do mecanismo, autoridade e oferta.",
        deriv_3807_text,
        ["anuncios", "resposta-direta", "copywriting", "empiricus", "luciana-seabra", "meta-ads", "estudo-44"],
        {
            "parent_item_id": 3491,
            "study_id": 47,
            "study_number": 44,
            "original_study_title": "A Hora de Comprar Dólar é Agora — Empiricus / Luciana Seabra",
            "author": "Luciana Seabra / Empiricus",
            "source_folder": "14. Medo",
            "source_file": "4. A hora de comprar dólar é AGORA _ Empiricus.pdf"
        }
    ),
    (
        3808, "letter",
        "Arquitetura de Oferta com Mecanismo de Entrada Especial & Transparência Institucional — [Empiricus: Luciana Seabra]",
        "Engenharia de oferta em duas camadas (mecanismo pontual de atração + assinatura anual de continuidade), template reutilizável em 10 blocos e protocolo de proteção de oferta sem garantia artificial.",
        deriv_3808_text,
        ["oferta-irresistivel", "front-end", "mecanismo-de-entrada", "transparencia-institucional", "copywriting", "estudo-44"],
        {
            "parent_item_id": 3491,
            "study_id": 47,
            "study_number": 44,
            "original_study_title": "A Hora de Comprar Dólar é Agora — Empiricus / Luciana Seabra",
            "author": "Luciana Seabra / Empiricus",
            "source_folder": "14. Medo",
            "source_file": "4. A hora de comprar dólar é AGORA _ Empiricus.pdf"
        }
    ),
    (
        3809, "script",
        "Linha Editorial em 8 Pilares, Ciclo de 24 Conteúdos, Ficha Técnica & Comparativo — [Empiricus: Luciana Seabra]",
        "Matriz editorial em 8 pilares estratégicos de educação de mercado, cronograma de distribuição de 24 pautas, quadro comparativo estrutural das Cartas 12 a 16 e ficha de inteligência de copywriting.",
        deriv_3809_text,
        ["linha-editorial", "pilares-de-conteudo", "calendario-editorial", "ficha-de-inteligencia", "comparativo-estrategico", "empiricus", "estudo-44"],
        {
            "parent_item_id": 3491,
            "study_id": 47,
            "study_number": 44,
            "original_study_title": "A Hora de Comprar Dólar é Agora — Empiricus / Luciana Seabra",
            "author": "Luciana Seabra / Empiricus",
            "source_folder": "14. Medo",
            "source_file": "4. A hora de comprar dólar é AGORA _ Empiricus.pdf"
        }
    )
]

for d_id, d_type, d_title, d_desc, d_body, d_tags, d_meta in derivatives_data:
    cur.execute("""
        INSERT INTO library_items (
            id, item_type, title, description, body_text, category, tags,
            original_author, is_active, metadata_json, created_at, updated_at
        ) VALUES (
            %s, %s, %s, %s, %s, 'Geral', %s,
            %s, TRUE, %s, NOW(), NOW()
        )
        ON CONFLICT (id) DO UPDATE SET
            item_type = EXCLUDED.item_type,
            title = EXCLUDED.title,
            description = EXCLUDED.description,
            body_text = EXCLUDED.body_text,
            category = EXCLUDED.category,
            tags = EXCLUDED.tags,
            original_author = EXCLUDED.original_author,
            is_active = TRUE,
            metadata_json = EXCLUDED.metadata_json,
            updated_at = NOW();
    """, (
        d_id, d_type, d_title, d_desc, d_body,
        json.dumps(d_tags, ensure_ascii=False),
        author_3491,
        json.dumps(d_meta, ensure_ascii=False)
    ))
    print(f"Inserted/Updated derivative {d_id}: {d_title[:60]}")

conn.commit()
conn.close()
print("Database operations committed successfully.")

# 5. Synchronize Catalog files
catalog_paths = [
    r'output\swipefile_catalog.json',
    r'frontend\public\data\swipefile_catalog.json'
]

for cat_path in catalog_paths:
    with open(cat_path, 'r', encoding='utf-8') as f:
        catalog = json.load(f)
    
    # Locate index or matching item
    found_idx = None
    for idx, item in enumerate(catalog):
        src = str(item.get('source_file', ''))
        title = str(item.get('title', ''))
        item_id = item.get('id')
        if item_id == 3491 or 'A hora de comprar dólar é AGORA' in title or 'A hora de comprar dólar é AGORA' in src:
            found_idx = idx
            break
            
    if found_idx is None:
        print(f"Warning: Primary item not found in {cat_path}!")
    else:
        print(f"Updating item at index {found_idx} in {cat_path}")
        catalog[found_idx]['id'] = 3491
        catalog[found_idx]['title'] = title_3491
        catalog[found_idx]['description'] = desc_3491
        catalog[found_idx]['author'] = author_3491
        catalog[found_idx]['niche'] = "Finanças"
        catalog[found_idx]['full_text'] = m1_content
        catalog[found_idx]['tags'] = tags_3491
        catalog[found_idx]['study_id'] = 47
        catalog[found_idx]['study_number'] = 44
        catalog[found_idx]['derivative_ids'] = [3805, 3806, 3807, 3808, 3809]
        catalog[found_idx]['big_idea'] = metadata_3491['big_idea']
        catalog[found_idx]['hook'] = metadata_3491['hook']
        catalog[found_idx]['unique_mechanism'] = metadata_3491['unique_mechanism']
        catalog[found_idx]['unique_mechanism_type'] = metadata_3491['unique_mechanism_type']
        catalog[found_idx]['big_idea_type'] = metadata_3491['big_idea_type']
        catalog[found_idx]['key_lessons'] = metadata_3491['key_lessons']

    # Remove any existing derivative items 3805..3809 if previously added
    catalog = [it for it in catalog if it.get('id') not in [3805, 3806, 3807, 3808, 3809]]

    # Append 5 derivatives
    for d_id, d_type, d_title, d_desc, d_body, d_tags, d_meta in derivatives_data:
        catalog_entry = {
            "id": d_id,
            "title": d_title,
            "item_type": d_type,
            "description": d_desc,
            "author": author_3491,
            "category": "Geral",
            "source_category": "14. Medo",
            "niche": "Finanças",
            "product_type": "Newsletter / Assinatura",
            "offer_type": "Front-end de Entrada",
            "awareness_level": "Problem Aware",
            "framework": "AIDA / Problem-Mechanism-Solution",
            "primary_emotion": "Medo / Urgência",
            "tags": d_tags,
            "source_file": "4. A hora de comprar dólar é AGORA _ Empiricus.pdf",
            "full_text": d_body,
            "parent_item_id": 3491,
            "study_id": 47,
            "study_number": 44
        }
        catalog.append(catalog_entry)

    print(f"Catalog {cat_path} final length: {len(catalog)}")
    with open(cat_path, 'w', encoding='utf-8') as f:
        json.dump(catalog, f, ensure_ascii=False, indent=2)

print("All catalog files synchronized.")
