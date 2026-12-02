import os
import sys
import json
import re
import psycopg2
from dotenv import load_dotenv

load_dotenv()

# 1. Read raw content
with open(r'scratch\passo_definitivo_raw.txt', 'r', encoding='utf-8') as f:
    text = f.read()

# Clean metadata / prompt markers
text = text.replace("<USER_REQUEST>", "").replace("</USER_REQUEST>", "")
text = text.replace("<ADDITIONAL_METADATA>", "").replace("</ADDITIONAL_METADATA>", "")
text = re.sub(r'The current local time is:.*', '', text).strip()

# Find boundaries
m1_start = text.find("MÓDULO 1 — TRANSCRIÇÃO INTEGRAL")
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
pos_s1 = find_pos(r'1\.\s+BIG IDEA APLICÁVEL', m3_content)
pos_s2 = find_pos(r'2\.\s+CINCO VARIAÇÕES DE GANCHO', m3_content)
pos_s3 = find_pos(r'3\.\s+TEMPLATE DE ANÚNCIO', m3_content)
pos_s4 = find_pos(r'4\.\s+TEMPLATE DE CARROSSEL', m3_content)
pos_s5 = find_pos(r'5\.\s+LINHA EDITORIAL — OITO PILARES', m3_content)
pos_s6 = find_pos(r'6\.\s+ARQUITETURA DE OFERTA', m3_content)
pos_s7 = find_pos(r'7\.\s+TEMPLATE DE OFERTA BUNDLED', m3_content)
pos_s8 = find_pos(r'8\.\s+TEMPLATE DE GARANTIA DE EXPERIMENTAÇÃO', m3_content)
pos_s9 = find_pos(r'9\.\s+PONTOS DE CONTROLE ANTES DE PUBLICAR UMA ADAPTAÇÃO', m3_content)
pos_s10 = find_pos(r'10\.\s+COMPARAÇÃO COM AS CARTAS ANTERIORES', m3_content)
pos_s11 = find_pos(r'11\.\s+FICHA DE REFERÊNCIA', m3_content)

# Derivative 3825 (hook): M3 intro + Section 1 + Section 2
deriv_3825_text = (
    "# Ganchos & Linhas Argumentativas: Como Dar um Passo Definitivo\n"
    "### Empiricus — Investimentos para Leigos | Big Idea, 7 Ângulos e 5 Ganchos de Continuidade e Desmistificação\n\n"
    + m3_content[pos_intro:pos_s3].strip()
)

# Derivative 3826 (carousel): M3 Section 4 (12 slides)
deriv_3826_text = (
    "# Carrossel Estratégico de 12 Slides: A Segunda Etapa do Aprendizado\n"
    "### Empiricus — Investimentos para Leigos | Da Teoria à Aplicação Prática, Dúvidas Reais e Ação\n\n"
    + m3_content[pos_s4:pos_s5].strip()
)

# Derivative 3827 (ad): M3 Section 3 (Template de Anúncio)
deriv_3827_text = (
    "# Template de Anúncio de Resposta Direta: Do Conteúdo Gratuito à Assinatura\n"
    "### Empiricus — Combo Trio Essencial | Meta Ads — Ponte Educacional e Oferta Bundled Recorrente\n\n"
    + m3_content[pos_s3:pos_s4].strip()
)

# Derivative 3828 (letter / offer): M3 Section 6 + 7 + 8
deriv_3828_text = (
    "# Arquitetura de Oferta Bundled com Curso de Entrada & Cláusula de Confiança de 20 Dias\n"
    "### Empiricus — Combo Trio Essencial | Engenharia em 6 Camadas, Modelo Bundled e Garantia Cartorial\n\n"
    + m3_content[pos_s6:pos_s9].strip()
)

# Derivative 3829 (script / editorial): M3 Section 5 + 9 + 10 + 11 + Conclusão
deriv_3829_text = (
    "# Linha Editorial em 8 Pilares, Pontos de Controle, Checklist & Comparativo\n"
    "### Empiricus — Trio Essencial | Matriz de Conteúdo sem Economês, Checklist de 10 Pontos e Inteligência\n\n"
    + m3_content[pos_s5:pos_s6].strip() + "\n\n---\n\n"
    + m3_content[pos_s9:].strip()
)

print(f"Deriv 3825 len: {len(deriv_3825_text)}")
print(f"Deriv 3826 len: {len(deriv_3826_text)}")
print(f"Deriv 3827 len: {len(deriv_3827_text)}")
print(f"Deriv 3828 len: {len(deriv_3828_text)}")
print(f"Deriv 3829 len: {len(deriv_3829_text)}")

# Connect to DB
conn = psycopg2.connect(os.environ.get('DATABASE_URL'))
cur = conn.cursor()

# 2. Update Primary Item 3531
title_3531 = "Empiricus: Como Dar um Passo Definitivo para Garantir Seu Futuro Financeiro — Investimentos para Leigos / Trio Essencial"
desc_3531 = "Carta de vendas clássica de 16 páginas da Empiricus de 2015 para o 'Combo Trio Essencial' (12x R$ 29,90), que utiliza a segunda edição do curso gratuito 'Investimentos para Leigos — Tópicos Especiais' (5 aulas e 5 monitorias) como incentivo de aquisição de assinaturas recorrentes, com prova social de 11 mil alunos anteriores e Cláusula de Confiança de 20 dias registrada em cartório."
author_3531 = "Equipe Criando Riqueza / Felipe Miranda / Empiricus"
tags_3531 = ["Empiricus", "Investimentos para Leigos", "Trio Essencial", "Criando Riqueza PRO", "Aposentadoria Milionária", "Valor Imobiliário", "Educação Financeira", "Cláusula de Confiança", "Garantia 20 Dias", "Copywriting", "Direct Response"]

metadata_3531 = {
    "source_folder": "7. Promessa",
    "source_file": "5. Como dar um passo definitivo para garantir seu futuro financeiro — Empiricus.pdf",
    "legacy_source_file": "5. Como dar um passo definitivo para garantir seu futuro financeiro _ Empiricus.pdf",
    "author": "Equipe Criando Riqueza / Felipe Miranda / Empiricus",
    "niche": "Finanças / Investimentos",
    "product_type": "Curso Educacional / Bundle de Assinaturas",
    "offer_type": "Core Offer / Front-end de Entrada",
    "awareness_level": "Problem Aware",
    "framework": "AIDA / Freepay Bundle / Risk-Reversal",
    "primary_emotion": "Esperança / Desejo de Autonomia",
    "big_idea": "Você não precisa ser especialista em finanças para tomar decisões conscientes: com um programa prático passo a passo sem economês e acompanhamento de especialistas, você desenvolve autonomia para organizar suas contas e investir com segurança.",
    "hook": "Promessa de progressão definitiva: 'Agora você está apto para dar o passo definitivo para garantir seu futuro financeiro… e esse salto será muito maior...'",
    "unique_mechanism": "Investimentos para Leigos (Tópicos Especiais) como bônus gratuito atrelado ao Combo Trio Essencial: 5 aulas práticas, 5 monitorias ao vivo e 3 newsletters especializadas com 50% de desconto.",
    "unique_mechanism_type": "Aquisição por Educação Gratuita Condicionada / Bundle Recorrente",
    "big_idea_type": "Autonomia Financeira & Educação Prática",
    "key_lessons": [
        "Oferecer um produto educacional completo como bônus gratuito dentro de um plano pago eleva a percepção de valor e destrava a decisão de compra.",
        "Apoiar o lançamento na demanda comprovada de uma primeira edição (11 mil alunos) cria autoridade instantânea e prova social inquestionável.",
        "Apresentar uma grade de aulas que responde diretamente às maiores dores e dúvidas de iniciantes (Tesouro, corretoras, aportes) torna o conteúdo irresistível.",
        "Eliminar o atrito operacional com um FAQ transparente sobre login, acesso, cancelamento e estorno reforça a confiança na empresa."
    ],
    "study_id": 51,
    "study_number": 48,
    "parent_item_id": None,
    "derivative_ids": [3825, 3826, 3827, 3828, 3829]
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
    WHERE id = 3531;
""", (title_3531, desc_3531, author_3531, m1_content, json.dumps(tags_3531, ensure_ascii=False), json.dumps(metadata_3531, ensure_ascii=False)))
print(f"Updated library_items id 3531: {cur.rowcount} row(s)")

# 3. Insert or Update Study 51
study_title_51 = "Estudo 48 — Empiricus: Investimentos para Leigos (Tópicos Especiais) — Aquisição por Conteúdo Educacional e Venda em Bundle"
key_takeaways_51 = [
    "Educação Gratuita Condicionada à Assinatura Paga: O curso avançado 'Investimentos para Leigos — Tópicos Especiais' é oferecido como benefício/bônus de alto valor percebido para destravar a contratação do 'Combo Trio Essencial'.",
    "Validação Prévia por Demanda Histórica: A campanha apoia-se no sucesso da primeira edição do curso (11 mil participantes e centenas de e-mails/áudios) para justificar a criação dos Tópicos Especiais como uma resposta a pedidos dos próprios alunos.",
    "Desenho Pedagógico Orientado à Redução de Fricção: Estrutura em 5 aulas em vídeo assíncronas + 5 monitorias ao vivo às segundas-feiras, cobrindo Tesouro Direto, escolha de corretora/Home Broker, aportes mínimos e conceitos macroeconômicos sem economês.",
    "Monetização via Bundle Temático (Trio Essencial): Em vez de tentar vender uma única newsletter, agrupa Criando Riqueza PRO, Aposentadoria Milionária e Valor Imobiliário com 50% de desconto (12x R$ 29,90 vs. R$ 59,70/mês).",
    "Reversão de Risco com Cláusula de Confiança: Garantia incondicional formalizada de 20 dias com reembolso integral de 100% (limite de 3 cancelamentos em 12 meses), com procedimentos detalhados no FAQ para reduzir o atrito pós-venda."
]
actionable_steps_51 = [
    "Utilizar um curso, workshop ou treinamento prático de alto valor percebido como isca de conversão para um plano de assinatura recorrente.",
    "Fundamentar novos lançamentos no feedback e nas dúvidas reais dos clientes de edições anteriores para demonstrar escuta ativa e demanda comprovada.",
    "Equilibrar a entrega combinando conteúdo gravado (flexibilidade de tempo) com encontros ao vivo (segurança de acompanhamento).",
    "Empacotar múltiplos produtos complementares em um bundle temático com âncora de preço vantajosa (ex: 50% de desconto) para elevar o ticket e o LTV.",
    "Descrever no rodapé/FAQ o passo a passo exato de acesso, cancelamento e forma de estorno para neutralizar a desconfiança operacional do leitor.",
    "Adotar uma política de garantia de experimentação formalizada de 20 dias para viabilizar o teste do conteúdo sem atrito."
]
framework_breakdown_51 = {
    "1. Abertura e Promessa do Próximo Passo": "Convite para 'dar o passo definitivo para garantir seu futuro financeiro' e diagnóstico da carência de educação financeira no Brasil.",
    "2. Prova de Aceitação Histórica": "Apresentação da primeira edição com 11 mil participantes, depoimentos em áudio e pedidos de continuidade.",
    "3. Estrutura do Programa em 5 Aulas": "Grade pedagógica concreta: Tesouro Direto, Corretoras e Home Broker, Aportes Mínimos, Conceitos Econômicos e 30 Dúvidas Mais Comuns.",
    "4. Monitorias ao Vivo e Suporte": "Sessões semanais ao vivo pós-aulas para tirar dúvidas e assegurar que o iniciante nunca fique sozinho.",
    "5. A Virada Comercial do Curso Gratuito": "Apresentação do curso como bônus gratuito para todos os novos assinantes do Combo Trio Essencial.",
    "6. O Bundle das 3 Newsletters": "Apresentação do Criando Riqueza PRO, Aposentadoria Milionária, Valor Imobiliário e Daily Pro.",
    "7. Ancoragem e Desconto de 50%": "Contraste do preço regular de R$ 59,70/mês com a oferta de 12 parcelas de R$ 29,90 (total nominal R$ 358,80).",
    "8. Cláusula de Confiança e FAQ": "Reembolso incondicional de 100% em 20 dias registrado em cartório e detalhamento operacional de acesso."
}
target_niches_51 = [
    "Educação Financeira e Cursos de Formação de Investidores",
    "Clubes de Assinatura e Newsletters Temáticas",
    "EdTechs e Plataformas de Aprendizagem Online",
    "Consultorias Pessoais e Planejamento Patrimonial",
    "Empresas com Modelo de Conteúdo Freemium e Bundles de Informação"
]
metadata_study_51 = {
    "source_study": "Estudo 48 / Carta 20",
    "author": "Equipe Criando Riqueza / Felipe Miranda / Empiricus",
    "pages_analyzed": 16,
    "campaign_year": 2015,
    "primary_item_id": 3531,
    "study_sections_count": 18,
    "implementation_sections_count": 11,
    "derivative_ids": [3825, 3826, 3827, 3828, 3829]
}

cur.execute("""
    INSERT INTO library_item_studies (
        id, library_item_id, title, study_text, practical_implementation,
        key_takeaways, actionable_steps, framework_breakdown, target_niches, metadata_json,
        created_at, updated_at
    ) VALUES (
        51, 3531, %s, %s, %s,
        %s, %s, %s, %s, %s,
        NOW(), NOW()
    )
    ON CONFLICT (id) DO UPDATE SET
        library_item_id = 3531,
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
    study_title_51, m2_content, m3_content,
    json.dumps(key_takeaways_51, ensure_ascii=False),
    json.dumps(actionable_steps_51, ensure_ascii=False),
    json.dumps(framework_breakdown_51, ensure_ascii=False),
    json.dumps(target_niches_51, ensure_ascii=False),
    json.dumps(metadata_study_51, ensure_ascii=False)
))
print("Inserted/Updated study id 51")

# 4. Insert Derivatives 3825 - 3829
derivatives_data = [
    (
        3825, "hook",
        "Ganchos & Linhas Argumentativas: Como Dar um Passo Definitivo — [Empiricus: Investimentos para Leigos]",
        "Extração da Big Idea de simplificação prática sem economês, 7 ângulos estratégicos e 5 variações completas de ganchos de continuidade, autonomia e redução de barreiras.",
        deriv_3825_text,
        ["ganchos", "copywriting", "empiricus", "investimentos-para-leigos", "trio-essencial", "educacao-financeira", "big-idea", "estudo-48"],
        {
            "parent_item_id": 3531,
            "study_id": 51,
            "study_number": 48,
            "original_study_title": "Investimentos para Leigos — Empiricus",
            "author": "Equipe Criando Riqueza / Felipe Miranda / Empiricus",
            "source_folder": "7. Promessa",
            "source_file": "5. Como dar um passo definitivo para garantir seu futuro financeiro — Empiricus.pdf"
        }
    ),
    (
        3826, "carousel",
        "Carrossel Estratégico de 12 Slides: A Segunda Etapa do Aprendizado — [Empiricus: Investimentos para Leigos]",
        "Roteiro completo de carrossel de 12 lâminas para redes sociais: da teoria à aplicação prática, dúvidas reais de iniciantes, suporte ao vivo e chamada de conversão.",
        deriv_3826_text,
        ["carrossel", "redes-sociais", "empiricus", "investimentos-para-leigos", "copywriting", "instagram", "estudo-48"],
        {
            "parent_item_id": 3531,
            "study_id": 51,
            "study_number": 48,
            "original_study_title": "Investimentos para Leigos — Empiricus",
            "author": "Equipe Criando Riqueza / Felipe Miranda / Empiricus",
            "source_folder": "7. Promessa",
            "source_file": "5. Como dar um passo definitivo para garantir seu futuro financeiro — Empiricus.pdf"
        }
    ),
    (
        3827, "ad",
        "Template de Anúncio de Resposta Direta: Do Conteúdo Gratuito à Assinatura — Meta Ads — [Empiricus: Trio Essencial]",
        "Modelo prático de anúncio long-form de resposta direta em 12 blocos estruturados: ponte do curso gratuito anterior para a assinatura do bundle recorrente com garantia.",
        deriv_3827_text,
        ["anuncios", "resposta-direta", "copywriting", "empiricus", "trio-essencial", "meta-ads", "estudo-48"],
        {
            "parent_item_id": 3531,
            "study_id": 51,
            "study_number": 48,
            "original_study_title": "Investimentos para Leigos — Empiricus",
            "author": "Equipe Criando Riqueza / Felipe Miranda / Empiricus",
            "source_folder": "7. Promessa",
            "source_file": "5. Como dar um passo definitivo para garantir seu futuro financeiro — Empiricus.pdf"
        }
    ),
    (
        3828, "letter",
        "Arquitetura de Oferta Bundled com Curso de Entrada & Cláusula de Confiança de 20 Dias — [Empiricus: Trio Essencial]",
        "Engenharia de oferta em 6 camadas utilizando curso de alto valor percebido como incentivo de conversão para pacote de assinaturas, template bundled em 10 blocos e garantia de 20 dias.",
        deriv_3828_text,
        ["oferta-irresistivel", "bundle", "curso-gratuito", "clausula-de-confianca", "copywriting", "estudo-48"],
        {
            "parent_item_id": 3531,
            "study_id": 51,
            "study_number": 48,
            "original_study_title": "Investimentos para Leigos — Empiricus",
            "author": "Equipe Criando Riqueza / Felipe Miranda / Empiricus",
            "source_folder": "7. Promessa",
            "source_file": "5. Como dar um passo definitivo para garantir seu futuro financeiro — Empiricus.pdf"
        }
    ),
    (
        3829, "script",
        "Linha Editorial em 8 Pilares, Pontos de Controle, Checklist & Comparativo — [Empiricus: Trio Essencial]",
        "Matriz editorial de conteúdo em 8 pilares, checklist com 10 pontos de controle pré-publicação, quadro comparativo das Cartas 17 a 20 e ficha de inteligência de copywriting.",
        deriv_3829_text,
        ["linha-editorial", "pilares-de-conteudo", "calendario-editorial", "pontos-de-controle", "checklist", "ficha-de-inteligencia", "comparativo-estrategico", "empiricus", "estudo-48"],
        {
            "parent_item_id": 3531,
            "study_id": 51,
            "study_number": 48,
            "original_study_title": "Investimentos para Leigos — Empiricus",
            "author": "Equipe Criando Riqueza / Felipe Miranda / Empiricus",
            "source_folder": "7. Promessa",
            "source_file": "5. Como dar um passo definitivo para garantir seu futuro financeiro — Empiricus.pdf"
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
        author_3531,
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
        if item_id == 3531 or '5. Como dar um passo definitivo para garantir seu futuro financeiro' in src or 'Como dar um passo definitivo' in title:
            found_idx = idx
            break
            
    if found_idx is None:
        print(f"Warning: Primary item not found in {cat_path}!")
    else:
        print(f"Updating item at index {found_idx} in {cat_path}")
        catalog[found_idx]['id'] = 3531
        catalog[found_idx]['title'] = title_3531
        catalog[found_idx]['description'] = desc_3531
        catalog[found_idx]['author'] = author_3531
        catalog[found_idx]['niche'] = "Finanças"
        catalog[found_idx]['full_text'] = m1_content
        catalog[found_idx]['tags'] = tags_3531
        catalog[found_idx]['study_id'] = 51
        catalog[found_idx]['study_number'] = 48
        catalog[found_idx]['derivative_ids'] = [3825, 3826, 3827, 3828, 3829]
        catalog[found_idx]['big_idea'] = metadata_3531['big_idea']
        catalog[found_idx]['hook'] = metadata_3531['hook']
        catalog[found_idx]['unique_mechanism'] = metadata_3531['unique_mechanism']
        catalog[found_idx]['unique_mechanism_type'] = metadata_3531['unique_mechanism_type']
        catalog[found_idx]['big_idea_type'] = metadata_3531['big_idea_type']
        catalog[found_idx]['key_lessons'] = metadata_3531['key_lessons']

    # Remove any existing derivative items 3825..3829 if previously added
    catalog = [it for it in catalog if it.get('id') not in [3825, 3826, 3827, 3828, 3829]]

    # Append 5 derivatives
    for d_id, d_type, d_title, d_desc, d_body, d_tags, d_meta in derivatives_data:
        catalog_entry = {
            "id": d_id,
            "title": d_title,
            "item_type": d_type,
            "description": d_desc,
            "author": author_3531,
            "category": "Geral",
            "source_category": "7. Promessa",
            "niche": "Finanças",
            "product_type": "Curso Educacional / Bundle",
            "offer_type": "Front-end de Entrada",
            "awareness_level": "Problem Aware",
            "framework": "AIDA / Freepay Bundle",
            "primary_emotion": "Esperança",
            "tags": d_tags,
            "source_file": "5. Como dar um passo definitivo para garantir seu futuro financeiro — Empiricus.pdf",
            "full_text": d_body,
            "parent_item_id": 3531,
            "study_id": 51,
            "study_number": 48
        }
        catalog.append(catalog_entry)

    print(f"Catalog {cat_path} final length: {len(catalog)}")
    with open(cat_path, 'w', encoding='utf-8') as f:
        json.dump(catalog, f, ensure_ascii=False, indent=2)

print("All catalog files synchronized.")
