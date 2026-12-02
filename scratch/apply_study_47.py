import os
import sys
import json
import re
import psycopg2
from dotenv import load_dotenv

load_dotenv()

# 1. Read raw content
with open(r'scratch\projeto_1mr_raw.txt', 'r', encoding='utf-8') as f:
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
pos_s1 = find_pos(r'1\.\s+Big Idea extraída e ângulos argumentativos', m3_content)
pos_s2 = find_pos(r'2\.\s+Cinco variações de gancho', m3_content)
pos_s3 = find_pos(r'3\.\s+Template de anúncio', m3_content)
pos_s4 = find_pos(r'4\.\s+Template de carrossel', m3_content)
pos_s5 = find_pos(r'5\.\s+Linha editorial — oito pilares', m3_content)
pos_s6 = find_pos(r'6\.\s+Mecanismo de oferta', m3_content)
pos_s7 = find_pos(r'7\.\s+Template de oferta', m3_content)
pos_s8 = find_pos(r'8\.\s+Mecanismo de garantia', m3_content)
pos_s9 = find_pos(r'9\.\s+Storytelling final', m3_content)
pos_s10 = find_pos(r'10\.\s+Comparação com as cartas anteriores', m3_content)
pos_s11 = find_pos(r'11\.\s+Checklist de adaptação responsável', m3_content)
pos_s12 = find_pos(r'12\.\s+Ficha de referência', m3_content)

# Derivative 3820 (hook): M3 intro + Section 1 + Section 2
deriv_3820_text = (
    "# Ganchos & Linhas Argumentativas: 1 Milhão de Reais Rápido\n"
    "### Empiricus — Projeto 1MR | Big Idea, 8 Ângulos e 5 Ganchos de Oportunidade Contextual e Método\n\n"
    + m3_content[pos_intro:pos_s3].strip()
)

# Derivative 3821 (carousel): M3 Section 4 (12 slides + direção visual)
deriv_3821_text = (
    "# Carrossel Estratégico de 12 Slides: O Método por Trás da Transformação\n"
    "### Empiricus — Projeto 1MR | Da Oportunidade Contextual ao Método Multidisciplinar e Ação\n\n"
    + m3_content[pos_s4:pos_s5].strip()
)

# Derivative 3822 (ad): M3 Section 3 (Template de Anúncio)
deriv_3822_text = (
    "# Template de Anúncio de Resposta Direta: Uma Grande Transformação Exige um Método\n"
    "### Empiricus — Projeto 1MR | Meta Ads — Da Incerteza do Mercado ao Método de Construção Patrimonial\n\n"
    + m3_content[pos_s3:pos_s4].strip()
)

# Derivative 3823 (letter / offer): M3 Section 6 + 7 + 8
deriv_3823_text = (
    "# Arquitetura de Oferta com Ecossistema Multimódulo & Garantia de 110%\n"
    "### Empiricus — Projeto 1MR | Engenharia de Oferta em 5 Camadas e Garantia com Compensação Adicional\n\n"
    + m3_content[pos_s6:pos_s9].strip()
)

# Derivative 3824 (script / editorial): M3 Section 5 + 9 + 10 + 11 + 12 + Conclusão
deriv_3824_text = (
    "# Linha Editorial em 8 Pilares, Parábola do Construtor, Checklist & Comparativo\n"
    "### Empiricus — Projeto 1MR | Matriz de Conteúdo, Parábola de Fechamento Emocional e Inteligência de Campanha\n\n"
    + m3_content[pos_s5:pos_s6].strip() + "\n\n---\n\n"
    + m3_content[pos_s9:].strip()
)

print(f"Deriv 3820 len: {len(deriv_3820_text)}")
print(f"Deriv 3821 len: {len(deriv_3821_text)}")
print(f"Deriv 3822 len: {len(deriv_3822_text)}")
print(f"Deriv 3823 len: {len(deriv_3823_text)}")
print(f"Deriv 3824 len: {len(deriv_3824_text)}")

# Connect to DB
conn = psycopg2.connect(os.environ.get('DATABASE_URL'))
cur = conn.cursor()

# 2. Update Primary Item 3540
title_3540 = "Empiricus: Projeto 1MR — 1 Milhão de Reais Rápido na Sua Conta"
desc_3540 = "Carta de vendas marcante de 13 páginas da Empiricus lançada no segundo turno das eleições de 2018 para o 'Projeto 1MR' (12x R$ 157), estruturada em 8 módulos semanais com especialistas multidisciplinares, janela eleitoral de oportunidade, anomalia de mercado (+152% a +994%), parábola do construtor e garantia arrojada de 110% (reembolso integral acrescido de 10%)."
author_3540 = "Equipe Empiricus / Guilherme Ebaid / Walter Poladian"
tags_3540 = ["Empiricus", "Projeto 1MR", "1 Milhão de Reais", "Guilherme Ebaid", "Walter Poladian", "Contexto Eleitoral", "Anomalia de Mercado", "Garantia 110%", "Educação Financeira", "Copywriting", "Direct Response"]

metadata_3540 = {
    "source_folder": "7. Promessa",
    "source_file": "3. Projeto 1MR _ Empiricus.pdf",
    "author": "Equipe Empiricus / Guilherme Ebaid / Walter Poladian",
    "niche": "Finanças / Investimentos",
    "product_type": "Programa Educacional / Mentoria / Curso Multimódulo",
    "offer_type": "Core Offer / Front-end de Entrada",
    "awareness_level": "Problem Aware",
    "framework": "AIDA / Event-Driven Urgent Opportunity / Risk-Reversal",
    "primary_emotion": "Urgência / Ambição de Transformação",
    "big_idea": "O segundo turno eleitoral abre uma janela de anomalia nos mercados que permite acelerar a construção de R$ 1 milhão através de uma estratégia multidisciplinar em 8 módulos com os principais especialistas do país e garantia de 110%.",
    "hook": "Janela eleitoral urgente e escassez imediata: 'VAGAS ABERTAS – 1 MILHÃO DE REAIS RÁPIDO NA SUA CONTA. Segundo turno confirmado, janela de ganhos aberta...'",
    "unique_mechanism": "Projeto 1MR: trilha de 8 semanas com 8 especialistas setoriais aproveitando anomalias de volatilidade eleitoral com suporte e garantia formalizada.",
    "unique_mechanism_type": "Programa Multimódulo Especializado / Janela Contextual",
    "big_idea_type": "Oportunidade Contextual & Meta Numérica Concreta",
    "key_lessons": [
        "Vincular a urgência de uma oferta a um evento factual inadiável do mundo real (como uma eleição) torna a data limite orgânica e crível.",
        "Apresentar uma equipe de especialistas por nicho confere robustez institucional incomparável a um programa de formação.",
        "Empilhar degustação de outros produtos do catálogo transforma um curso pontual em uma máquina de aquisição de assinantes recorrentes.",
        "Encerrar com uma parábola reflexiva e humana (o construtor) eleva o apelo emocional da decisão antes da chamada final de ação."
    ],
    "study_id": 50,
    "study_number": 47,
    "parent_item_id": None,
    "derivative_ids": [3820, 3821, 3822, 3823, 3824]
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
    WHERE id = 3540;
""", (title_3540, desc_3540, author_3540, m1_content, json.dumps(tags_3540, ensure_ascii=False), json.dumps(metadata_3540, ensure_ascii=False)))
print(f"Updated library_items id 3540: {cur.rowcount} row(s)")

# 3. Insert or Update Study 50
study_title_50 = "Estudo 47 — Empiricus: Projeto 1MR — Janela de Oportunidade Contextual, Programa Multimódulo e Garantia de 110%"
key_takeaways_50 = [
    "Urgência Contextual Ancorada em Evento Externo: A confirmação do segundo turno das eleições presidenciais de 2018 é utilizada como catalisador inadiável de posicionamento de mercado.",
    "Estrutura Multimódulo com Especialistas Dedicados: A jornada de 8 semanas do Projeto 1MR integra 8 especialistas cobrindo classes de ativos distintas (Tesouro Direto, Ações, Fundos, FIIs, Long & Short, Opções, Exterior/Cripto e Carteira de Alocação), conferindo peso e amplitude incomuns.",
    "Anomalia de Mercado e Provas de Ganho: O mecanismo persuasivo apoia-se em percentuais extraordinários (+152% a +994%) associados a movimentos atípicos de volatilidade eleitoral.",
    "Ecossistema como Alavanca de LTV: O participante recebe 3 meses de acesso integral a todas as séries consagradas da casa e escolhe uma para os 9 meses seguintes, criando retenção natural pós-programa.",
    "Garantia com Reembolso de 110%: Reversão de risco em duas etapas: reembolso integral até o terceiro módulo e devolução de 100% + 10% de bônus caso o assinante siga o método até o fim sem resultado satisfatório."
]
actionable_steps_50 = [
    "Conectar a urgência de uma campanha a um marco factual real do mercado ou da sociedade (ex: janela eleitoral, reforma tributária, mudança de ciclo).",
    "Organizar o produto como um programa passo a passo estruturado em semanas e módulos para facilitar o consumo e o aprendizado progressivo.",
    "Distribuir a autoridade da entrega entre diferentes especialistas por tema para aumentar a percepção de completude e profundidade.",
    "Incluir plantões de dúvidas semanais e suporte de execução para diminuir a distância entre a teoria e a implementação prática pelo aluno.",
    "Utilizar produtos e assinaturas complementares do catálogo como degustação para habituar o cliente ao ecossistema da empresa.",
    "Adotar uma garantia de compromisso arrojada (com compensação pelo tempo dedicado) condicionada à comprovação de aplicação do método."
]
framework_breakdown_50 = {
    "1. Abertura e Alerta de Janela": "Confirmação do segundo turno eleitoral como janela crítica de oportunidade e anúncio de limite rígido de 420 vagas.",
    "2. A Promessa de 1 Milhão": "Especificidade e força magnética de '1 Milhão de Reais Rápido na Sua Conta', desarmando o medo do investimento inicial com aportes flexíveis.",
    "3. O Mecanismo da Anomalia": "Narrativa de monitoramento desde o alerta de janeiro de 2018, identificando ganhos de +152% a +994% em volatilidade.",
    "4. O Programa em 8 Módulos": "Apresentação da trilha de 8 semanas com Guilherme Ebaid, Max Bohm, Luciana Seabra, Daniel Malheiros, Ruy Hungria, João Piccioni, André Franco e Walter Poladian.",
    "5. Acompanhamento e Suporte": "Plantões semanais ao vivo pós-módulo e sugestões práticas de entrada e saída de posições.",
    "6. Empilhamento e Ecossistema": "Acesso a todas as séries essenciais da casa por 3 meses + 9 meses da série escolhida.",
    "7. Preço e Ancoragem": "12 parcelas de R$ 157 (~R$ 5/dia) com 10% de desconto à vista no cartão.",
    "8. Dupla Garantia e Parábola Final": "Reembolso até o 3º módulo e 110% de devolução no encerramento, arrematados pela parábola reflexiva do construtor e a casa própria."
}
target_niches_50 = [
    "Finanças, Renda Variável e Criptoativos",
    "Programas Multidisciplinares e Formações Avançadas",
    "Consultorias de Implementação Estratégica",
    "Mentorias Empresariais e Gestão de Portfólio",
    "Infoprodutores de Grande Escala com Ecossistema de Produtos"
]
metadata_study_50 = {
    "source_study": "Estudo 47 / Carta 19",
    "author": "Equipe Empiricus / Guilherme Ebaid / Walter Poladian",
    "pages_analyzed": 13,
    "campaign_year": 2018,
    "primary_item_id": 3540,
    "study_sections_count": 17,
    "implementation_sections_count": 12,
    "derivative_ids": [3820, 3821, 3822, 3823, 3824]
}

cur.execute("""
    INSERT INTO library_item_studies (
        id, library_item_id, title, study_text, practical_implementation,
        key_takeaways, actionable_steps, framework_breakdown, target_niches, metadata_json,
        created_at, updated_at
    ) VALUES (
        50, 3540, %s, %s, %s,
        %s, %s, %s, %s, %s,
        NOW(), NOW()
    )
    ON CONFLICT (id) DO UPDATE SET
        library_item_id = 3540,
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
    study_title_50, m2_content, m3_content,
    json.dumps(key_takeaways_50, ensure_ascii=False),
    json.dumps(actionable_steps_50, ensure_ascii=False),
    json.dumps(framework_breakdown_50, ensure_ascii=False),
    json.dumps(target_niches_50, ensure_ascii=False),
    json.dumps(metadata_study_50, ensure_ascii=False)
))
print("Inserted/Updated study id 50")

# 4. Insert Derivatives 3820 - 3824
derivatives_data = [
    (
        3820, "hook",
        "Ganchos & Linhas Argumentativas: 1 Milhão de Reais Rápido — [Empiricus: Projeto 1MR]",
        "Extração da Big Idea de janela de oportunidade contextual, 8 ângulos argumentativos e 5 variações completas de ganchos de antecipação, método e urgência.",
        deriv_3820_text,
        ["ganchos", "copywriting", "empiricus", "projeto-1mr", "1-milhao", "janela-eleitoral", "big-idea", "estudo-47"],
        {
            "parent_item_id": 3540,
            "study_id": 50,
            "study_number": 47,
            "original_study_title": "Projeto 1MR — Empiricus",
            "author": "Equipe Empiricus / Guilherme Ebaid / Walter Poladian",
            "source_folder": "7. Promessa",
            "source_file": "3. Projeto 1MR _ Empiricus.pdf"
        }
    ),
    (
        3821, "carousel",
        "Carrossel Estratégico de 12 Slides: O Método por Trás da Transformação — [Empiricus: Projeto 1MR]",
        "Roteiro completo de carrossel de 12 lâminas para redes sociais: da oportunidade contextual ao método multidisciplinar, acompanhamento e chamada de ação.",
        deriv_3821_text,
        ["carrossel", "redes-sociais", "empiricus", "projeto-1mr", "copywriting", "instagram", "estudo-47"],
        {
            "parent_item_id": 3540,
            "study_id": 50,
            "study_number": 47,
            "original_study_title": "Projeto 1MR — Empiricus",
            "author": "Equipe Empiricus / Guilherme Ebaid / Walter Poladian",
            "source_folder": "7. Promessa",
            "source_file": "3. Projeto 1MR _ Empiricus.pdf"
        }
    ),
    (
        3822, "ad",
        "Template de Anúncio de Resposta Direta: Uma Grande Transformação Exige um Método — Meta Ads — [Empiricus: Projeto 1MR]",
        "Modelo prático de anúncio long-form de resposta direta em 12 blocos estruturados: promessa de resultado, janela contextual, método estruturado, autoridade de especialistas e oferta.",
        deriv_3822_text,
        ["anuncios", "resposta-direta", "copywriting", "empiricus", "projeto-1mr", "meta-ads", "estudo-47"],
        {
            "parent_item_id": 3540,
            "study_id": 50,
            "study_number": 47,
            "original_study_title": "Projeto 1MR — Empiricus",
            "author": "Equipe Empiricus / Guilherme Ebaid / Walter Poladian",
            "source_folder": "7. Promessa",
            "source_file": "3. Projeto 1MR _ Empiricus.pdf"
        }
    ),
    (
        3823, "letter",
        "Arquitetura de Oferta com Ecossistema Multimódulo & Garantia de 110% — [Empiricus: Projeto 1MR]",
        "Engenharia de oferta em 5 camadas com acesso ao ecossistema de séries, template de programa de transformação em 12 blocos e garantia de reembolso acrescido de 10% (110%).",
        deriv_3823_text,
        ["oferta-irresistivel", "programa-multimodulo", "garantia-110", "ecossistema", "copywriting", "estudo-47"],
        {
            "parent_item_id": 3540,
            "study_id": 50,
            "study_number": 47,
            "original_study_title": "Projeto 1MR — Empiricus",
            "author": "Equipe Empiricus / Guilherme Ebaid / Walter Poladian",
            "source_folder": "7. Promessa",
            "source_file": "3. Projeto 1MR _ Empiricus.pdf"
        }
    ),
    (
        3824, "script",
        "Linha Editorial em 8 Pilares, Parábola do Construtor, Checklist & Comparativo — [Empiricus: Projeto 1MR]",
        "Matriz editorial em 8 pilares, calendário de 24 pautas, roteiro da parábola do construtor para fechamento emocional, checklist de adaptação responsável e ficha de inteligência.",
        deriv_3824_text,
        ["linha-editorial", "pilares-de-conteudo", "calendario-editorial", "parabola-do-construtor", "checklist", "ficha-de-inteligencia", "comparativo-estrategico", "empiricus", "estudo-47"],
        {
            "parent_item_id": 3540,
            "study_id": 50,
            "study_number": 47,
            "original_study_title": "Projeto 1MR — Empiricus",
            "author": "Equipe Empiricus / Guilherme Ebaid / Walter Poladian",
            "source_folder": "7. Promessa",
            "source_file": "3. Projeto 1MR _ Empiricus.pdf"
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
        author_3540,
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
        if item_id == 3540 or '3. Projeto 1MR _ Empiricus.pdf' in src or 'Projeto 1MR _ Empiricus' in title or 'Projeto 1MR' in title:
            found_idx = idx
            break
            
    if found_idx is None:
        print(f"Warning: Primary item not found in {cat_path}!")
    else:
        print(f"Updating item at index {found_idx} in {cat_path}")
        catalog[found_idx]['id'] = 3540
        catalog[found_idx]['title'] = title_3540
        catalog[found_idx]['description'] = desc_3540
        catalog[found_idx]['author'] = author_3540
        catalog[found_idx]['niche'] = "Finanças"
        catalog[found_idx]['full_text'] = m1_content
        catalog[found_idx]['tags'] = tags_3540
        catalog[found_idx]['study_id'] = 50
        catalog[found_idx]['study_number'] = 47
        catalog[found_idx]['derivative_ids'] = [3820, 3821, 3822, 3823, 3824]
        catalog[found_idx]['big_idea'] = metadata_3540['big_idea']
        catalog[found_idx]['hook'] = metadata_3540['hook']
        catalog[found_idx]['unique_mechanism'] = metadata_3540['unique_mechanism']
        catalog[found_idx]['unique_mechanism_type'] = metadata_3540['unique_mechanism_type']
        catalog[found_idx]['big_idea_type'] = metadata_3540['big_idea_type']
        catalog[found_idx]['key_lessons'] = metadata_3540['key_lessons']

    # Remove any existing derivative items 3820..3824 if previously added
    catalog = [it for it in catalog if it.get('id') not in [3820, 3821, 3822, 3823, 3824]]

    # Append 5 derivatives
    for d_id, d_type, d_title, d_desc, d_body, d_tags, d_meta in derivatives_data:
        catalog_entry = {
            "id": d_id,
            "title": d_title,
            "item_type": d_type,
            "description": d_desc,
            "author": author_3540,
            "category": "Geral",
            "source_category": "7. Promessa",
            "niche": "Finanças",
            "product_type": "Programa Educacional / Mentoria",
            "offer_type": "Front-end de Entrada",
            "awareness_level": "Problem Aware",
            "framework": "AIDA / Event-Driven Urgent Opportunity",
            "primary_emotion": "Urgência",
            "tags": d_tags,
            "source_file": "3. Projeto 1MR _ Empiricus.pdf",
            "full_text": d_body,
            "parent_item_id": 3540,
            "study_id": 50,
            "study_number": 47
        }
        catalog.append(catalog_entry)

    print(f"Catalog {cat_path} final length: {len(catalog)}")
    with open(cat_path, 'w', encoding='utf-8') as f:
        json.dump(catalog, f, ensure_ascii=False, indent=2)

print("All catalog files synchronized.")
