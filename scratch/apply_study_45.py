import os
import sys
import json
import re
import psycopg2
from dotenv import load_dotenv

load_dotenv()

# 1. Read raw content
with open(r'scratch\renda_automatica_raw.txt', 'r', encoding='utf-8') as f:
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
pos_s1 = find_pos(r'1\.\s+Big Idea e linhas argumentativas extraídas', m3_content)
pos_s2 = find_pos(r'2\.\s+Cinco variações de gancho', m3_content)
pos_s3 = find_pos(r'3\.\s+Template de anúncio', m3_content)
pos_s4 = find_pos(r'4\.\s+Template de carrossel', m3_content)
pos_s5 = find_pos(r'5\.\s+Direção visual para anúncio e carrossel', m3_content)
pos_s6 = find_pos(r'6\.\s+Linha editorial — oito pilares', m3_content)
pos_s7 = find_pos(r'7\.\s+Calendário editorial', m3_content)
pos_s8 = find_pos(r'8\.\s+Arquitetura de oferta extraída', m3_content)
pos_s9 = find_pos(r'9\.\s+Template de oferta', m3_content)
pos_s10 = find_pos(r'10\.\s+Mecanismo de garantia', m3_content)
pos_s11 = find_pos(r'11\.\s+Checklist de adaptação para clientes', m3_content)
pos_s12 = find_pos(r'12\.\s+Comparação com as cartas anteriores', m3_content)
pos_s13 = find_pos(r'13\.\s+Ficha de referência da biblioteca', m3_content)

# Derivative 3810 (hook): M3 intro + Section 1 + Section 2
deriv_3810_text = (
    "# Ganchos & Linhas Argumentativas: A Estratégia da Renda Automática\n"
    "### Empiricus — Felipe Miranda | Big Idea, 8 Ângulos e 5 Ganchos de Desassociação Salarial\n\n"
    + m3_content[pos_intro:pos_s3].strip()
)

# Derivative 3811 (carousel): M3 Section 4 + Section 5 (12 slides + direção visual)
deriv_3811_text = (
    "# Carrossel Estratégico de 12 Slides: Seu Dinheiro Pode Trabalhar por Você\n"
    "### Empiricus — Felipe Miranda | Da Dependência Salarial à Construção de Ativos Geradores de Renda\n\n"
    + m3_content[pos_s4:pos_s6].strip()
)

# Derivative 3812 (ad): M3 Section 3 (Template de Anúncio)
deriv_3812_text = (
    "# Template de Anúncio de Resposta Direta: O Dinheiro Também Pode Trabalhar por Você\n"
    "### Empiricus — Felipe Miranda | Meta Ads — Da Armadilha do Salário Único à Renda Automática\n\n"
    + m3_content[pos_s3:pos_s4].strip()
)

# Derivative 3813 (letter / offer): M3 Section 8 + 9 + 10
deriv_3813_text = (
    "# Arquitetura de Oferta com Mecanismo de Entrada & Aposta Pessoal com Devolução em Dobro\n"
    "### Empiricus — Felipe Miranda | Engenharia de Oferta em 7 Camadas e Garantia de Reversão de Risco\n\n"
    + m3_content[pos_s8:pos_s11].strip()
)

# Derivative 3814 (script / editorial): M3 Section 6 + 7 + 11 + 12 + 13 + Conclusão
deriv_3814_text = (
    "# Linha Editorial em 8 Pilares, Ciclo de 24 Conteúdos, Checklist, Ficha & Comparativo\n"
    "### Empiricus — Felipe Miranda | Matriz de Conteúdo, Checklist de Adaptação e Inteligência de Campanha\n\n"
    + m3_content[pos_s6:pos_s8].strip() + "\n\n---\n\n"
    + m3_content[pos_s11:].strip()
)

print(f"Deriv 3810 len: {len(deriv_3810_text)}")
print(f"Deriv 3811 len: {len(deriv_3811_text)}")
print(f"Deriv 3812 len: {len(deriv_3812_text)}")
print(f"Deriv 3813 len: {len(deriv_3813_text)}")
print(f"Deriv 3814 len: {len(deriv_3814_text)}")

# Connect to DB
conn = psycopg2.connect(os.environ.get('DATABASE_URL'))
cur = conn.cursor()

# 2. Update Primary Item 3529
title_3529 = "Empiricus: A Estratégia da Renda Automática — Double Income (Felipe Miranda)"
desc_3529 = "Carta de vendas emblemática de 36 páginas de Felipe Miranda para a série 'Double Income: Aumente a Sua Renda' (R$ 7 mensais), que desconstrói a dependência salarial demonstrando a multiplicação exponencial de Ativos Geradores de Renda e oferece uma aposta pessoal com devolução em dobro do valor da assinatura em 30 dias úteis."
author_3529 = "Felipe Miranda / Empiricus"
tags_3529 = ["Empiricus", "Felipe Miranda", "Double Income", "Renda Automática", "Ativos Geradores de Renda", "Renda Passiva", "Aposta Pessoal", "Garantia em Dobro", "Copywriting", "Direct Response"]

metadata_3529 = {
    "source_folder": "6. Filtro_ Sistema",
    "source_file": "1. A estratégia de renda automática.pdf",
    "author": "Felipe Miranda / Empiricus",
    "niche": "Finanças / Investimentos",
    "product_type": "Newsletter / Assinatura / Carteira Recomendada",
    "offer_type": "Core Offer / Front-end de Entrada",
    "awareness_level": "Solution Aware",
    "framework": "AIDA / Problem-Mechanism-Solution / Risk-Reversal Bet",
    "primary_emotion": "Esperança / Ambição de Autonomia",
    "big_idea": "Seu salário não precisa ser a sua única fonte de renda: ao injetar parte da receita em Ativos Geradores de Renda, seu patrimônio passa a produzir fluxos automáticos periódicos, acelerando sua independência financeira em tempo recorde sob aposta de devolução em dobro.",
    "hook": "Desafio direto e aposta pessoal: 'Eu vou te propor a melhor APOSTA da minha vida: A Estratégia da Renda Automática... Se você ganha R$ 2.000, poderia ganhar R$ 4.000...'",
    "unique_mechanism": "Ativos Geradores de Renda: classe de investimentos selecionados por analistas que pagam proventos regulares reinvestidos exponencialmente.",
    "unique_mechanism_type": "Mecanismo de Geração Periódica & Juros Compostos",
    "big_idea_type": "Desassociação de Renda do Trabalho & Aposta Pessoal",
    "key_lessons": [
        "Vender a desassociação entre esforço físico e geração de receita toca o mais profundo desejo de liberdade do leitor.",
        "Criar uma categoria proprietária e funcional ('Ativos Geradores de Renda') é muito mais persuasivo do que vender tickers de ações ou cotas de fundos.",
        "Apresentar uma aposta com devolução em dobro (2x o valor da assinatura) transforma o ceticismo em uma relação de 'ganhar ou ganhar'.",
        "Qualificar o leitor com perguntas fáceis e demonstrar que se pode começar com zero reais elimina totalmente as barreiras psicológicas de entrada."
    ],
    "study_id": 48,
    "study_number": 45,
    "parent_item_id": None,
    "derivative_ids": [3810, 3811, 3812, 3813, 3814]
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
    WHERE id = 3529;
""", (title_3529, desc_3529, author_3529, m1_content, json.dumps(tags_3529, ensure_ascii=False), json.dumps(metadata_3529, ensure_ascii=False)))
print(f"Updated library_items id 3529: {cur.rowcount} row(s)")

# 3. Insert or Update Study 48
study_title_48 = "Estudo 45 — Empiricus: A Estratégia da Renda Automática — Desconstrução da Dependência Salarial e Aposta de Reversão de Risco"
key_takeaways_48 = [
    "Desassociação entre Trabalho e Renda: O centro persuasivo é a tese de que o salário não precisa ser a única fonte de sustento, transformando parte da renda em patrimônio gerador de novos fluxos automáticos.",
    "Conceituação Funcional do Produto: A expressão 'Ativos Geradores de Renda' embala o investimento pela sua função prática ('como se fossem outros salários'), tornando o conceito acessível sem jargões técnicos.",
    "Simulações Comparativas Escalonadas: O contraste entre o prazo na poupança (475 meses / 39 anos) versus ativos geradores de renda (29 a 56 meses) e imóveis (361 meses) ancora a velocidade como principal diferencial.",
    "Aposta Pessoal com Devolução em Dobro: A garantia de 30 dias úteis com reembolso de 2x o valor pago pela assinatura (assumida nominalmente pelo CEO Felipe Miranda) zera o risco percebido de teste.",
    "Qualificação e Redução Drástica de Barreiras: O filtro de entrada em 4 perguntas simples (CPF, internet, 40 min/mês e vontade) associado ao início com zero reais faz o leitor se sentir 100% apto a participar."
]
actionable_steps_48 = [
    "Questionar a dependência de uma única fonte de receita do cliente e posicionar seu produto como um gerador de autonomia.",
    "Criar uma categoria conceitual simples baseada na função do produto (ex: 'Ativos Geradores de Renda') em vez de listar especificações técnicas.",
    "Construir uma tabela comparativa com o método convencional mais comum (ex: poupança ou imóveis), demonstrando a assimetria de tempo e esforço.",
    "Qualificar o público por meio de critérios deliberadamente acessíveis para reduzir o medo do 'não é para mim'.",
    "Empilhar valor com entregas complementares organizadas em trilhas: metodologia central + formação educacional + acompanhamento ao vivo + ferramentas de execução.",
    "Estruturar uma política de garantia arrojada e formalizada (ex: aposta/termo de compromisso) atrelada a uma condição objetiva de execução sob controle da empresa."
]
framework_breakdown_48 = {
    "1. Aposta e Quebra de Paradigma": "Proposta direta de aposta pessoal ('A melhor aposta da minha vida') e visualização de renda adicional caindo automaticamente.",
    "2. Desassociação do Esforço Físico": "Afirmação categórica de que não exige trabalhar mais horas, segundo emprego nem corte de padrão de vida.",
    "3. Prova Didática Escalonada": "Comparação entre poupança (475 meses) e 3 ativos recomendados (34, 56 e 29 meses), média histórica (36 meses) e cenário conservador de metade da média (70 meses).",
    "4. Inimigo Comum": "Crítica aberta ao sistema financeiro oligopolizado e bancos que lucram mantendo o investidor desinformado na poupança.",
    "5. Comparação com Imóveis": "Demonstração das desvantagens da renda imobiliária tradicional (impostos, vacância, reformas e 361 meses para dobrar a renda).",
    "6. Empilhamento e Bônus": "Apresentação da série Double Income acompanhada do Mapa do Superinvestidor, Day One Pro e dois livros digitais (100 Ensaios).",
    "7. Escassez e Filtro Simbólico": "Limite anunciado de 590 vagas e preço de R$ 7 mensais posicionado como filtro de comprometimento, e não remuneração.",
    "8. Aposta de Risco Reverso": "Compromisso de devolução do dobro do valor da assinatura se nenhum pagamento de renda extra cair em 30 dias úteis."
}
target_niches_48 = [
    "Finanças Pessoais, Planejamento e Investimentos",
    "Mentorias e Educação para Empreendedores",
    "Produtos de Renda Recorrente e Assinaturas",
    "Serviços de Otimização Operacional e Produtividade",
    "Consultorias de Gestão de Ativos e Planejamento Tributário/Patrimonial"
]
metadata_study_48 = {
    "source_study": "Estudo 45 / Carta 17",
    "author": "Felipe Miranda / Empiricus",
    "pages_analyzed": 36,
    "campaign_year": 2019,
    "primary_item_id": 3529,
    "study_sections_count": 17,
    "implementation_sections_count": 13,
    "derivative_ids": [3810, 3811, 3812, 3813, 3814]
}

cur.execute("""
    INSERT INTO library_item_studies (
        id, library_item_id, title, study_text, practical_implementation,
        key_takeaways, actionable_steps, framework_breakdown, target_niches, metadata_json,
        created_at, updated_at
    ) VALUES (
        48, 3529, %s, %s, %s,
        %s, %s, %s, %s, %s,
        NOW(), NOW()
    )
    ON CONFLICT (id) DO UPDATE SET
        library_item_id = 3529,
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
    study_title_48, m2_content, m3_content,
    json.dumps(key_takeaways_48, ensure_ascii=False),
    json.dumps(actionable_steps_48, ensure_ascii=False),
    json.dumps(framework_breakdown_48, ensure_ascii=False),
    json.dumps(target_niches_48, ensure_ascii=False),
    json.dumps(metadata_study_48, ensure_ascii=False)
))
print("Inserted/Updated study id 48")

# 4. Insert Derivatives 3810 - 3814
derivatives_data = [
    (
        3810, "hook",
        "Ganchos & Linhas Argumentativas: A Estratégia da Renda Automática — [Empiricus: Felipe Miranda]",
        "Extração da Big Idea de desassociação entre trabalho e renda, 8 ângulos argumentativos e 5 variações completas de ganchos de quebra de dependência financeira.",
        deriv_3810_text,
        ["ganchos", "copywriting", "empiricus", "felipe-miranda", "renda-automatica", "double-income", "big-idea", "estudo-45"],
        {
            "parent_item_id": 3529,
            "study_id": 48,
            "study_number": 45,
            "original_study_title": "A Estratégia da Renda Automática — Empiricus / Felipe Miranda",
            "author": "Felipe Miranda / Empiricus",
            "source_folder": "6. Filtro_ Sistema",
            "source_file": "1. A estratégia de renda automática.pdf"
        }
    ),
    (
        3811, "carousel",
        "Carrossel Estratégico de 12 Slides: Seu Dinheiro Pode Trabalhar por Você — [Empiricus: Felipe Miranda]",
        "Roteiro completo de carrossel de 12 lâminas para redes sociais: da armadilha do salário único à construção de ativos geradores de renda e conversão.",
        deriv_3811_text,
        ["carrossel", "redes-sociais", "empiricus", "felipe-miranda", "copywriting", "instagram", "estudo-45"],
        {
            "parent_item_id": 3529,
            "study_id": 48,
            "study_number": 45,
            "original_study_title": "A Estratégia da Renda Automática — Empiricus / Felipe Miranda",
            "author": "Felipe Miranda / Empiricus",
            "source_folder": "6. Filtro_ Sistema",
            "source_file": "1. A estratégia de renda automática.pdf"
        }
    ),
    (
        3812, "ad",
        "Template de Anúncio de Resposta Direta: O Dinheiro Também Pode Trabalhar por Você — Meta Ads — [Empiricus: Felipe Miranda]",
        "Modelo prático de anúncio long-form de resposta direta em 12 blocos estruturados: gancho de libertação, amplificação da dependência salarial, mecanismo de ativos e oferta.",
        deriv_3812_text,
        ["anuncios", "resposta-direta", "copywriting", "empiricus", "felipe-miranda", "meta-ads", "estudo-45"],
        {
            "parent_item_id": 3529,
            "study_id": 48,
            "study_number": 45,
            "original_study_title": "A Estratégia da Renda Automática — Empiricus / Felipe Miranda",
            "author": "Felipe Miranda / Empiricus",
            "source_folder": "6. Filtro_ Sistema",
            "source_file": "1. A estratégia de renda automática.pdf"
        }
    ),
    (
        3813, "letter",
        "Arquitetura de Oferta com Mecanismo de Entrada & Aposta Pessoal com Devolução em Dobro — [Empiricus: Felipe Miranda]",
        "Engenharia de oferta em 7 camadas com empilhamento de valor, template de oferta em 10 blocos e mecanismo de aposta pessoal formalizada com devolução de 2x o valor da assinatura.",
        deriv_3813_text,
        ["oferta-irresistivel", "aposta-pessoal", "devolucao-em-dobro", "front-end", "copywriting", "estudo-45"],
        {
            "parent_item_id": 3529,
            "study_id": 48,
            "study_number": 45,
            "original_study_title": "A Estratégia da Renda Automática — Empiricus / Felipe Miranda",
            "author": "Felipe Miranda / Empiricus",
            "source_folder": "6. Filtro_ Sistema",
            "source_file": "1. A estratégia de renda automática.pdf"
        }
    ),
    (
        3814, "script",
        "Linha Editorial em 8 Pilares, Ciclo de 24 Conteúdos, Checklist, Ficha & Comparativo — [Empiricus: Felipe Miranda]",
        "Matriz editorial de conteúdo com 8 pilares estratégicos, cronograma de publicação de 24 peças, checklist de adaptação em 11 dimensões, quadro comparativo e ficha técnica da campanha.",
        deriv_3814_text,
        ["linha-editorial", "pilares-de-conteudo", "calendario-editorial", "checklist", "ficha-de-inteligencia", "comparativo-estrategico", "empiricus", "estudo-45"],
        {
            "parent_item_id": 3529,
            "study_id": 48,
            "study_number": 45,
            "original_study_title": "A Estratégia da Renda Automática — Empiricus / Felipe Miranda",
            "author": "Felipe Miranda / Empiricus",
            "source_folder": "6. Filtro_ Sistema",
            "source_file": "1. A estratégia de renda automática.pdf"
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
        author_3529,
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
        if item_id == 3529 or '1. A estratégia de renda automática.pdf' in src or 'A estratégia de renda automática' in title or 'A Estratégia da Renda Automática' in title:
            found_idx = idx
            break
            
    if found_idx is None:
        print(f"Warning: Primary item not found in {cat_path}!")
    else:
        print(f"Updating item at index {found_idx} in {cat_path}")
        catalog[found_idx]['id'] = 3529
        catalog[found_idx]['title'] = title_3529
        catalog[found_idx]['description'] = desc_3529
        catalog[found_idx]['author'] = author_3529
        catalog[found_idx]['niche'] = "Finanças"
        catalog[found_idx]['full_text'] = m1_content
        catalog[found_idx]['tags'] = tags_3529
        catalog[found_idx]['study_id'] = 48
        catalog[found_idx]['study_number'] = 45
        catalog[found_idx]['derivative_ids'] = [3810, 3811, 3812, 3813, 3814]
        catalog[found_idx]['big_idea'] = metadata_3529['big_idea']
        catalog[found_idx]['hook'] = metadata_3529['hook']
        catalog[found_idx]['unique_mechanism'] = metadata_3529['unique_mechanism']
        catalog[found_idx]['unique_mechanism_type'] = metadata_3529['unique_mechanism_type']
        catalog[found_idx]['big_idea_type'] = metadata_3529['big_idea_type']
        catalog[found_idx]['key_lessons'] = metadata_3529['key_lessons']

    # Remove any existing derivative items 3810..3814 if previously added
    catalog = [it for it in catalog if it.get('id') not in [3810, 3811, 3812, 3813, 3814]]

    # Append 5 derivatives
    for d_id, d_type, d_title, d_desc, d_body, d_tags, d_meta in derivatives_data:
        catalog_entry = {
            "id": d_id,
            "title": d_title,
            "item_type": d_type,
            "description": d_desc,
            "author": author_3529,
            "category": "Geral",
            "source_category": "6. Filtro_ Sistema",
            "niche": "Finanças",
            "product_type": "Newsletter / Assinatura",
            "offer_type": "Front-end de Entrada",
            "awareness_level": "Solution Aware",
            "framework": "AIDA / Problem-Mechanism-Solution",
            "primary_emotion": "Esperança",
            "tags": d_tags,
            "source_file": "1. A estratégia de renda automática.pdf",
            "full_text": d_body,
            "parent_item_id": 3529,
            "study_id": 48,
            "study_number": 45
        }
        catalog.append(catalog_entry)

    print(f"Catalog {cat_path} final length: {len(catalog)}")
    with open(cat_path, 'w', encoding='utf-8') as f:
        json.dump(catalog, f, ensure_ascii=False, indent=2)

print("All catalog files synchronized.")
