import os
import sys
import json
import re
import psycopg2
from dotenv import load_dotenv

load_dotenv()

# 1. Read raw content
with open(r'scratch\convite_sociedade_raw.txt', 'r', encoding='utf-8') as f:
    text = f.read()

# Clean metadata / prompt markers
text = text.replace("<USER_REQUEST>", "").replace("</USER_REQUEST>", "")
text = text.replace("<ADDITIONAL_METADATA>", "").replace("</ADDITIONAL_METADATA>", "")
text = re.sub(r'The current local time is:.*', '', text).strip()

# Find boundaries
m1_start = text.find("PARTE 1 — O CONVITE E A TRANSFORMAÇÃO DO INVESTIDOR")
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
pos_s6 = find_pos(r'6\.\s+COMO TRANSFORMAR A LINHA EDITORIAL', m3_content)
pos_s7 = find_pos(r'7\.\s+EXTRAÇÃO DO MECANISMO DE OFERTA', m3_content)
pos_s8 = find_pos(r'8\.\s+APLICAÇÃO DO MECANISMO', m3_content)
pos_s9 = find_pos(r'9\.\s+TEMPLATE DE CONSTRUÇÃO DA OFERTA', m3_content)
pos_s10 = find_pos(r'10\.\s+EXTRAÇÃO DO MECANISMO DE GARANTIA', m3_content)
pos_s11 = find_pos(r'11\.\s+COMPARAÇÃO COM AS CARTAS ANTERIORES', m3_content)
pos_s12 = find_pos(r'12\.\s+FICHA DE REFERÊNCIA', m3_content)

# Derivative 3800 (hook): M3 intro + Section 1 + Section 2
deriv_3800_text = (
    "# Ganchos & Ângulos Argumentativos: O Medo de Começar e a Força do Pertencimento\n"
    "### Empiricus — Sociedade dos Investidores | Big Idea, 5 Ganchos e Ângulos de Superação da Inércia\n\n"
    + m3_content[pos_intro:pos_s3].strip()
)

# Derivative 3801 (carousel): M3 Section 4 (12 slides)
deriv_3801_text = (
    "# Carrossel Estratégico de 12 Slides: Você Não Precisa Fazer Essa Jornada Sozinho\n"
    "### Empiricus — Sociedade dos Investidores | Da Inércia e Ansiedade ao Alívio da Comunidade Guiada\n\n"
    + m3_content[pos_s4:pos_s5].strip()
)

# Derivative 3802 (ad): M3 Section 3 (Template de Anúncio)
deriv_3802_text = (
    "# Template de Anúncio de Resposta Direta: Do Medo à Pertença\n"
    "### Empiricus — Sociedade dos Investidores | Meta Ads — Superação da Inércia Financeira e Entrada no Grupo Fechado\n\n"
    + m3_content[pos_s3:pos_s4].strip()
)

# Derivative 3803 (letter / offer): M3 Section 7 + 8 + 9 + 10
deriv_3803_text = (
    "# Arquitetura de Oferta Baseada em Comunidade & Cláusula de Confiança de 20 Dias\n"
    "### Empiricus — Sociedade dos Investidores | Engenharia de Oferta em 12 Blocos, Pertencimento e Garantia Cartorial\n\n"
    + m3_content[pos_s7:pos_s11].strip()
)

# Derivative 3804 (script / editorial): M3 Section 5 + 6 + 11 + 12 + conclusão
deriv_3804_text = (
    "# Linha Editorial em 8 Pilares, Ciclo de 24 Conteúdos, Ficha Técnica & Comparativo\n"
    "### Empiricus — Sociedade dos Investidores | Matriz Estratégica de Conteúdo e Inteligência de Campanha\n\n"
    + m3_content[pos_s5:pos_s7].strip() + "\n\n---\n\n"
    + m3_content[pos_s11:].strip()
)

print(f"Deriv 3800 len: {len(deriv_3800_text)}")
print(f"Deriv 3801 len: {len(deriv_3801_text)}")
print(f"Deriv 3802 len: {len(deriv_3802_text)}")
print(f"Deriv 3803 len: {len(deriv_3803_text)}")
print(f"Deriv 3804 len: {len(deriv_3804_text)}")

# Connect to DB
conn = psycopg2.connect(os.environ.get('DATABASE_URL'))
cur = conn.cursor()

# 2. Update Primary Item 3527
title_3527 = "Empiricus: Sociedade dos Investidores — Convite Faça Parte do Meu Grupo Privado"
desc_3527 = "Carta de vendas de 22 páginas da Empiricus que utiliza o mecanismo de pertencimento e comunidade privada ('Sociedade dos Investidores') para superar a paralisia do investidor iniciante, combinando empilhamento educacional de 6 meses de Você Investidor, cursos e cláusula de confiança de 20 dias registrada em cartório por 12x R$ 14,90."
author_3527 = "Equipe Empiricus / Felipe Miranda / Empiricus"
tags_3527 = ["Empiricus", "Felipe Miranda", "Sociedade dos Investidores", "Grupo Privado", "Medo de Enriquecer", "Comunidade", "Cláusula de Confiança", "Garantia 20 Dias", "Educacional", "Copywriting", "Direct Response"]

metadata_3527 = {
    "source_folder": "4. Filtro_ Medo",
    "source_file": "3. Convite Faça parte do meu grupo privado de investidores _ Empiricus.pdf",
    "author": "Equipe Empiricus / Felipe Miranda / Empiricus",
    "niche": "Finanças / Investimentos",
    "product_type": "Comunidade / Assinatura / Educação Financeira",
    "offer_type": "Core Offer / Front-end de Entrada",
    "awareness_level": "Problem Aware",
    "framework": "PAS / Velvet Cord / Identity-Based Belonging",
    "primary_emotion": "Medo / Insegurança / Desejo de Pertença",
    "big_idea": "O maior obstáculo entre você e sua independência financeira não é a falta de dinheiro, mas o 'medo de enriquecer' e a solidão da tomada de decisão — superados pelo pertencimento a um grupo privado guiado lado a lado.",
    "hook": "Pergunta de identificação profunda: 'Veja se isto é familiar para você... O medo de errar é mais forte que o desejo de enriquecer?'",
    "unique_mechanism": "Sociedade dos Investidores da Empiricus: ambiente fechado que substitui a insegurança individual pelo acompanhamento semanal de analistas profissionais, jornada educacional passo a passo e garantia formalizada em cartório.",
    "unique_mechanism_type": "Comunidade Guiada / Velvet Cord / Reversão de Risco Cartorial",
    "big_idea_type": "Desconstrução Psicológica & Identidade Coletiva",
    "key_lessons": [
        "Transformar a aquisição de um serviço em pertencimento a uma irmandade ou grupo exclusivo eleva drasticamente o LTV e reduz o atrito de decisão.",
        "Nomear e validar o medo oculto do cliente ('medo de enriquecer', medo de ser enganado) cria empatia instantânea antes de propor qualquer solução.",
        "Apresentar uma jornada estruturada em 4 passos reduz a fricção de implementação para o público iniciante.",
        "A formalização jurídica da garantia ('Cláusula de Confiança registrada em cartório de 20 dias') gera um poderoso choque de credibilidade para um público cético."
    ],
    "study_id": 46,
    "study_number": 43,
    "parent_item_id": None,
    "derivative_ids": [3800, 3801, 3802, 3803, 3804]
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
    WHERE id = 3527;
""", (title_3527, desc_3527, author_3527, m1_content, json.dumps(tags_3527, ensure_ascii=False), json.dumps(metadata_3527, ensure_ascii=False)))
print(f"Updated library_items id 3527: {cur.rowcount} row(s)")

# 3. Insert or Update Study 46
study_title_46 = "Estudo 43 — Empiricus: Sociedade dos Investidores — Análise Estratégica e Engenharia de Pertencimento"
key_takeaways_46 = [
    "Transformação da Transação em Pertencimento: A oferta não vende acesso passivo a relatórios, mas entrada em uma comunidade fechada com identidade e rituais próprios.",
    "Validação do 'Medo de Enriquecer': Nomear a culpa e a insegurança financeira do investidor comum desarma o ceticismo antes de apresentar qualquer tese de investimento.",
    "Redução Drástica de Fricção Operacional: Apresentar o processo de execução em 4 passos simples (30 minutos por semana, sem mínimo inicial) torna a decisão viável para leigos.",
    "Empilhamento Educacional e Suporte Contínuo: Combinar carteira de ações com 6 meses de Você Investidor, cursos de mentalidade e monitorias ao vivo constrói percepção de valor 10x superior ao preço.",
    "Cláusula de Confiança Registrada em Cartório: Garantia incondicional de 20 dias formalizada juridicamente como o mais poderoso redutor de risco da campanha."
]
actionable_steps_46 = [
    "Diagnosticar o medo central que paralisa o cliente e transformá-lo no verdadeiro antagonista da campanha.",
    "Reestruturar a embalagem do produto: substituir o formato de 'conteúdo/curso' por 'associação/sociedade guiada'.",
    "Definir os 3 critérios de elegibilidade ou compromisso prévio (ex: 30 minutos semanais, seguir os passos) para gerar valorização mútua.",
    "Construir a jornada de embarque em 4 passos mastigados para anular o medo da complexidade técnica.",
    "Estruturar o empilhamento de valor combinando recomendação prática + formação educacional + suporte/monitoria ao vivo.",
    "Implementar garantia incondicional formalizada (ex: 20 dias) com ancoragem de confiança para anular o risco percebido."
]
framework_breakdown_46 = {
    "1. Identificação Emocional": "Validação das noites sem sono, ansiedade com o futuro e medo de tomar decisões financeiras erradas.",
    "2. Redefinição do Problema": "O problema não é sua falta de capacidade, mas o 'medo de enriquecer' alimentado pelo sistema tradicional que lucra com sua desinformação.",
    "3. Apresentação da Sociedade": "Convite formal para fazer parte de um grupo fechado de investidores que caminham juntos.",
    "4. Acompanhamento Contínuo": "Compromisso de monitoria semanal de analistas profissionais para o leitor nunca investir sozinho.",
    "5. Metodologia e Filtros": "Três critérios claros de seleção de ativos (ROE alto com baixa dívida, preços descontados, assimetria de baixa volatilidade).",
    "6. Redução da Fricção": "Quatro etapas descomplicadas de adesão que exigem apenas 30 minutos por semana.",
    "7. Empilhamento Irresistível": "Sociedade + 6 meses Você Investidor + Cursos FinanceiraMENTE + Manual + Monitorias + Visita à Sede.",
    "8. Cláusula de Confiança": "20 dias de teste incondicional com 100% de reembolso registrado em cartório."
}
target_niches_46 = [
    "Finanças e Investimentos",
    "Comunidades Fechadas e Clubes de Assinatura",
    "Mentorias e Educação Continuada",
    "Serviços Profissionais e Consultoria Especializada",
    "Infoprodutores e Negócios Digitais de Alta Retenção"
]
metadata_study_46 = {
    "source_study": "Estudo 43 / Carta 15",
    "author": "Equipe Empiricus / Felipe Miranda / Empiricus",
    "pages_analyzed": 22,
    "campaign_year": 2019,
    "primary_item_id": 3527,
    "study_sections_count": 22,
    "implementation_sections_count": 12,
    "derivative_ids": [3800, 3801, 3802, 3803, 3804]
}

cur.execute("""
    INSERT INTO library_item_studies (
        id, library_item_id, title, study_text, practical_implementation,
        key_takeaways, actionable_steps, framework_breakdown, target_niches, metadata_json,
        created_at, updated_at
    ) VALUES (
        46, 3527, %s, %s, %s,
        %s, %s, %s, %s, %s,
        NOW(), NOW()
    )
    ON CONFLICT (id) DO UPDATE SET
        library_item_id = 3527,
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
    study_title_46, m2_content, m3_content,
    json.dumps(key_takeaways_46, ensure_ascii=False),
    json.dumps(actionable_steps_46, ensure_ascii=False),
    json.dumps(framework_breakdown_46, ensure_ascii=False),
    json.dumps(target_niches_46, ensure_ascii=False),
    json.dumps(metadata_study_46, ensure_ascii=False)
))
print("Inserted/Updated study id 46")

# 4. Insert Derivatives 3800 - 3804
derivatives_data = [
    (
        3800, "hook",
        "Ganchos & Ângulos: O Medo de Começar e a Força do Pertencimento — [Empiricus: Sociedade dos Investidores]",
        "Extração da Big Idea, 5 variações completas de ganchos (Identificação, Provocação, Contraste, Autoridade Inversa e Convite Velvet Cord) e ângulos argumentativos baseados na psicologia do pertencimento e superação da inércia.",
        deriv_3800_text,
        ["ganchos", "copywriting", "empiricus", "sociedade-dos-investidores", "medo-de-enriquecer", "pertencimento", "big-idea", "estudo-43"],
        {
            "parent_item_id": 3527,
            "study_id": 46,
            "study_number": 43,
            "original_study_title": "Sociedade dos Investidores — Empiricus",
            "author": "Equipe Empiricus / Felipe Miranda / Empiricus",
            "source_folder": "4. Filtro_ Medo",
            "source_file": "3. Convite Faça parte do meu grupo privado de investidores _ Empiricus.pdf"
        }
    ),
    (
        3801, "carousel",
        "Carrossel Estratégico de 12 Slides: Você Não Precisa Fazer Essa Jornada Sozinho — [Empiricus: Sociedade dos Investidores]",
        "Estrutura completa de carrossel de 12 lâminas para redes sociais, guiando o leitor do medo paralisante da inércia ao alívio do pertencimento e da comunidade guiada.",
        deriv_3801_text,
        ["carrossel", "redes-sociais", "empiricus", "sociedade-dos-investidores", "copywriting", "instagram", "estudo-43"],
        {
            "parent_item_id": 3527,
            "study_id": 46,
            "study_number": 43,
            "original_study_title": "Sociedade dos Investidores — Empiricus",
            "author": "Equipe Empiricus / Felipe Miranda / Empiricus",
            "source_folder": "4. Filtro_ Medo",
            "source_file": "3. Convite Faça parte do meu grupo privado de investidores _ Empiricus.pdf"
        }
    ),
    (
        3802, "ad",
        "Template de Anúncio de Resposta Direta: Do Medo à Pertença — Meta Ads — [Empiricus: Sociedade dos Investidores]",
        "Template de anúncio de resposta direta para tráfego pago focado na quebra da inércia financeira pelo mecanismo de suporte comunitário e redução de fricção.",
        deriv_3802_text,
        ["anuncios", "resposta-direta", "copywriting", "empiricus", "sociedade-dos-investidores", "meta-ads", "estudo-43"],
        {
            "parent_item_id": 3527,
            "study_id": 46,
            "study_number": 43,
            "original_study_title": "Sociedade dos Investidores — Empiricus",
            "author": "Equipe Empiricus / Felipe Miranda / Empiricus",
            "source_folder": "4. Filtro_ Medo",
            "source_file": "3. Convite Faça parte do meu grupo privado de investidores _ Empiricus.pdf"
        }
    ),
    (
        3803, "letter",
        "Arquitetura de Oferta Baseada em Comunidade & Cláusula de Confiança de 20 Dias — [Empiricus: Sociedade dos Investidores]",
        "Engenharia de oferta irresistível em 12 blocos, transição de serviço transacional para comunidade de pertencimento e mecanismo de reversão total de risco com garantia de 20 dias registrada em cartório.",
        deriv_3803_text,
        ["oferta-irresistivel", "comunidade", "pertencimento", "garantia-cartorial", "clausula-de-confianca", "copywriting", "estudo-43"],
        {
            "parent_item_id": 3527,
            "study_id": 46,
            "study_number": 43,
            "original_study_title": "Sociedade dos Investidores — Empiricus",
            "author": "Equipe Empiricus / Felipe Miranda / Empiricus",
            "source_folder": "4. Filtro_ Medo",
            "source_file": "3. Convite Faça parte do meu grupo privado de investidores _ Empiricus.pdf"
        }
    ),
    (
        3804, "script",
        "Linha Editorial em 8 Pilares, Ciclo de 24 Conteúdos & Ficha Técnica — [Empiricus: Sociedade dos Investidores]",
        "Matriz editorial de conteúdo com 8 pilares estratégicos, cronograma de publicação de 24 peças para 4 semanas, quadro comparativo de cartas históricas e ficha de inteligência da campanha.",
        deriv_3804_text,
        ["linha-editorial", "pilares-de-conteudo", "calendario-editorial", "ficha-de-inteligencia", "comparativo-estrategico", "empiricus", "estudo-43"],
        {
            "parent_item_id": 3527,
            "study_id": 46,
            "study_number": 43,
            "original_study_title": "Sociedade dos Investidores — Empiricus",
            "author": "Equipe Empiricus / Felipe Miranda / Empiricus",
            "source_folder": "4. Filtro_ Medo",
            "source_file": "3. Convite Faça parte do meu grupo privado de investidores _ Empiricus.pdf"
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
        author_3527,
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
    
    # Locate index 123 or matching item
    found_idx = None
    for idx, item in enumerate(catalog):
        src = str(item.get('source_file', ''))
        title = str(item.get('title', ''))
        item_id = item.get('id')
        if item_id == 3527 or '3. Convite Faça parte do meu grupo privado de investidores _ Empiricus' in src or 'Convite Faça parte do meu grupo privado de investidores' in title:
            found_idx = idx
            break
            
    if found_idx is None:
        print(f"Warning: Primary item not found in {cat_path}!")
    else:
        print(f"Updating item at index {found_idx} in {cat_path}")
        catalog[found_idx]['id'] = 3527
        catalog[found_idx]['title'] = title_3527
        catalog[found_idx]['description'] = desc_3527
        catalog[found_idx]['author'] = author_3527
        catalog[found_idx]['niche'] = "Finanças"
        catalog[found_idx]['full_text'] = m1_content
        catalog[found_idx]['tags'] = tags_3527
        catalog[found_idx]['study_id'] = 46
        catalog[found_idx]['study_number'] = 43
        catalog[found_idx]['derivative_ids'] = [3800, 3801, 3802, 3803, 3804]
        catalog[found_idx]['big_idea'] = metadata_3527['big_idea']
        catalog[found_idx]['hook'] = metadata_3527['hook']
        catalog[found_idx]['unique_mechanism'] = metadata_3527['unique_mechanism']
        catalog[found_idx]['unique_mechanism_type'] = metadata_3527['unique_mechanism_type']
        catalog[found_idx]['big_idea_type'] = metadata_3527['big_idea_type']
        catalog[found_idx]['key_lessons'] = metadata_3527['key_lessons']

    # Remove any existing derivative items 3800..3804 if previously added
    catalog = [it for it in catalog if it.get('id') not in [3800, 3801, 3802, 3803, 3804]]

    # Append 5 derivatives
    for d_id, d_type, d_title, d_desc, d_body, d_tags, d_meta in derivatives_data:
        catalog_entry = {
            "id": d_id,
            "title": d_title,
            "item_type": d_type,
            "description": d_desc,
            "author": author_3527,
            "category": "Geral",
            "source_category": "4. Filtro_ Medo",
            "niche": "Finanças",
            "product_type": "Comunidade / Assinatura",
            "offer_type": "Front-end de Entrada",
            "awareness_level": "Problem Aware",
            "framework": "PAS / Velvet Cord",
            "primary_emotion": "Medo / Insegurança",
            "tags": d_tags,
            "source_file": "3. Convite Faça parte do meu grupo privado de investidores _ Empiricus.pdf",
            "full_text": d_body,
            "parent_item_id": 3527,
            "study_id": 46,
            "study_number": 43
        }
        catalog.append(catalog_entry)

    print(f"Catalog {cat_path} final length: {len(catalog)}")
    with open(cat_path, 'w', encoding='utf-8') as f:
        json.dump(catalog, f, ensure_ascii=False, indent=2)

print("All catalog files synchronized.")
