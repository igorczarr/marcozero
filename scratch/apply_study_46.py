import os
import sys
import json
import re
import psycopg2
from dotenv import load_dotenv

load_dotenv()

# 1. Read raw content
with open(r'scratch\vacas_leiteiras_raw.txt', 'r', encoding='utf-8') as f:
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
pos_s1 = find_pos(r'1\.\s+Big Idea aplicada', m3_content)
pos_s2 = find_pos(r'2\.\s+Cinco variações de gancho', m3_content)
pos_s3 = find_pos(r'3\.\s+Template de anúncio', m3_content)
pos_s4 = find_pos(r'4\.\s+Template de carrossel', m3_content)
pos_s5 = find_pos(r'5\.\s+Linha editorial — oito pilares', m3_content)
pos_s6 = find_pos(r'6\.\s+Arquitetura de oferta', m3_content)
pos_s7 = find_pos(r'7\.\s+Template de oferta reutilizável', m3_content)
pos_s8 = find_pos(r'8\.\s+Mecanismo de garantia', m3_content)
pos_s9 = find_pos(r'9\.\s+Aplicação em outros segmentos', m3_content)
pos_s10 = find_pos(r'10\.\s+Checklist para adaptar a estrutura a um cliente', m3_content)
pos_s11 = find_pos(r'11\.\s+Comparação com cartas anteriores', m3_content)
pos_s12 = find_pos(r'12\.\s+Ficha de referência da biblioteca', m3_content)

# Derivative 3815 (hook): M3 intro + Section 1 + Section 2
deriv_3815_text = (
    "# Ganchos & Linhas Argumentativas: Participe dos Lucros Sem Operar o Negócio\n"
    "### Empiricus — Vacas Leiteiras | Big Idea, 7 Ângulos e 5 Ganchos de Analogia, Recorrência e Maturação\n\n"
    + m3_content[pos_intro:pos_s3].strip()
)

# Derivative 3816 (carousel): M3 Section 4 (12 slides + direção visual)
deriv_3816_text = (
    "# Carrossel Estratégico de 12 Slides: Você Não Precisa Construir Tudo do Zero\n"
    "### Empiricus — Vacas Leiteiras | Do Storytelling de Victor & PC à Participação em Dividendos\n\n"
    + m3_content[pos_s4:pos_s5].strip()
)

# Derivative 3817 (ad): M3 Section 3 (Template de Anúncio)
deriv_3817_text = (
    "# Template de Anúncio de Resposta Direta: Participe dos Resultados Sem Começar do Zero\n"
    "### Empiricus — Vacas Leiteiras | Meta Ads — Storytelling de Sócio Silencioso e Critérios Analíticos\n\n"
    + m3_content[pos_s3:pos_s4].strip()
)

# Derivative 3818 (letter / offer): M3 Section 6 + 7 + 8
deriv_3818_text = (
    "# Arquitetura de Oferta com Categorias Proprietárias & Cláusula de Confiança de 20 Dias\n"
    "### Empiricus — Vacas Leiteiras | Engenharia de Oferta em Dois Níveis e Garantia de Satisfação Cartorial\n\n"
    + m3_content[pos_s6:pos_s9].strip()
)

# Derivative 3819 (script / editorial): M3 Section 5 + 9 + 10 + 11 + 12 + Conclusão
deriv_3819_text = (
    "# Linha Editorial em 8 Pilares, Aplicação Multissetorial, Checklist & Comparativo\n"
    "### Empiricus — Vacas Leiteiras | Matriz de Conteúdo, Adaptação para Branding, Checklist e Inteligência\n\n"
    + m3_content[pos_s5:pos_s6].strip() + "\n\n---\n\n"
    + m3_content[pos_s9:].strip()
)

print(f"Deriv 3815 len: {len(deriv_3815_text)}")
print(f"Deriv 3816 len: {len(deriv_3816_text)}")
print(f"Deriv 3817 len: {len(deriv_3817_text)}")
print(f"Deriv 3818 len: {len(deriv_3818_text)}")
print(f"Deriv 3819 len: {len(deriv_3819_text)}")

# Connect to DB
conn = psycopg2.connect(os.environ.get('DATABASE_URL'))
cur = conn.cursor()

# 2. Update Primary Item 3542
title_3542 = "Empiricus: Vacas Leiteiras — A Forma Mais Sólida e Consistente de Gerar Renda Paralela"
desc_3542 = "Carta de vendas clássica de 17 páginas da Empiricus para a série 'Vacas Leiteiras' (R$ 9,90/mês), estruturada no storytelling de Victor & PC para explicar a participação nos lucros de empresas via dividendos e juros compostos, combinando categorias proprietárias (Vacas e Bezerras Leiteiras) e Cláusula de Confiança de 20 dias registrada em cartório."
author_3542 = "Equipe Empiricus / Empiricus"
tags_3542 = ["Empiricus", "Vacas Leiteiras", "Bezerras Leiteiras", "Dividendos", "Renda Passiva", "Juros Compostos", "Victor e PC", "Cláusula de Confiança", "Garantia 20 Dias", "Copywriting", "Direct Response"]

metadata_3542 = {
    "source_folder": "7. Promessa",
    "source_file": "2. Vacas Leiteiras - Empiricus _ Empiricus.pdf",
    "author": "Equipe Empiricus / Empiricus",
    "niche": "Finanças / Investimentos",
    "product_type": "Newsletter / Assinatura / Carteira Recomendada",
    "offer_type": "Core Offer / Front-end de Entrada",
    "awareness_level": "Problem Aware",
    "framework": "Story-Lesson-Pitch / Analogical Framing",
    "primary_emotion": "Esperança / Ambição de Tranquilidade",
    "big_idea": "Você não precisa abrir e administrar uma empresa para participar dos seus lucros: pode adquirir ações de empresas sólidas com alta distribuição de dividendos e deixar a matemática dos juros compostos multiplicar seu patrimônio e gerar renda paralela ininterrupta.",
    "hook": "Storytelling de reencontro e transformação: 'Em meio a um almoço de férias, fui surpreendido por uma voz conhecida... Era Victor... Ele juntava economias, mas sua vida mudou ao virar sócio silencioso de um negócio lucrativo...'",
    "unique_mechanism": "Vacas Leiteiras & Bezerras Leiteiras: seleção contínua de ações de alta qualidade baseada em 5 critérios rigorosos (caixa, dívida baixa, margens, previsibilidade e barreiras competitivas) com acompanhamento quinzenal.",
    "unique_mechanism_type": "Categorias Proprietárias / Curadoria Contínua & Proventos",
    "big_idea_type": "Participação em Lucros sem Operação & Storytelling Analógico",
    "key_lessons": [
        "Uma história analógica e acessível (como um restaurante) desarma o medo de complexidade financeira antes de introduzir conceitos como ações e dividendos.",
        "Criar nomes proprietários para diferentes classes de produtos (Vacas e Bezerras) estabelece diferenciação imediata frente à concorrência.",
        "Apresentar critérios claros de seleção dá tangibilidade à curadoria de especialistas e justifica a assinatura recorrente.",
        "Conectar a matemática dos juros compostos a quantias monetárias reais e planos de vida antecipa a recompensa emocional da decisão."
    ],
    "study_id": 49,
    "study_number": 46,
    "parent_item_id": None,
    "derivative_ids": [3815, 3816, 3817, 3818, 3819]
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
    WHERE id = 3542;
""", (title_3542, desc_3542, author_3542, m1_content, json.dumps(tags_3542, ensure_ascii=False), json.dumps(metadata_3542, ensure_ascii=False)))
print(f"Updated library_items id 3542: {cur.rowcount} row(s)")

# 3. Insert or Update Study 49
study_title_49 = "Estudo 46 — Empiricus: Vacas Leiteiras — Storytelling por Analogia, Categorias Proprietárias e Curadoria de Dividendos"
key_takeaways_49 = [
    "Storytelling por Analogia (Victor e PC): O conceito técnico de ações e dividendos é introduzido de forma humana e palpável através da história de um profissional assalariado que se torna sócio silencioso de um restaurante rentável.",
    "Categorias Proprietárias Memoráveis: A criação dos conceitos 'Vacas Leiteiras' (empresas consolidadas geradoras de caixa) e 'Bezerras Leiteiras' (empresas em maturação com potencial futuro) estabelece um vocabulário exclusivo e eleva o posicionamento da série.",
    "Os 5 Critérios de Seleção: A tese é fundamentada em métricas objetivas de negócios (geração de caixa, baixo endividamento, margens elevadas, previsibilidade de fluxo de caixa e barreiras à entrada), demonstrando metodologia e afastando a ideia de especulação.",
    "Visualização Concreta de Juros Compostos: Em vez de exibir fórmulas teóricas, a carta projeta a transformação em valores monetários e horizontes temporais palpáveis (R$ 100 mil em R$ 1,75 milhão e renda paralela de R$ 30 mil a R$ 60 mil/ano).",
    "Reversão de Risco com Cláusula de Confiança: Garantia incondicional formalizada de 20 dias com reembolso de 100% da assinatura, permitindo que o leitor teste os relatórios e guias sem risco financeiro."
]
actionable_steps_49 = [
    "Utilizar uma história cotidiana ou analogia de negócio para explicar uma oportunidade complexa antes de introduzir conceitos técnicos.",
    "Criar categorias conceituais proprietárias para os diferentes estágios de entrega do seu produto (ex: ofertas consolidadas vs. oportunidades em maturação).",
    "Apresentar de 3 a 5 critérios objetivos de filtragem e seleção para demonstrar método analítico e construir autoridade profissional.",
    "Traduzir benefícios futuros em quantias monetárias, prazos e impactos no estilo de vida do cliente (renda paralela, folga financeira, tranquilidade).",
    "Empilhar a oferta combinando carteira principal + carteira complementar + guias de início rápido + acompanhamento contínuo de especialistas.",
    "Implementar garantia formal de satisfação com prazo definido (ex: 20 dias) e procedimento desburocratizado de reembolso para zerar a fricção de adesão."
]
framework_breakdown_49 = {
    "1. Storytelling de Abertura": "A narrativa de Victor e PC: como um profissional assalariado obteve renda paralela tornando-se sócio silencioso de um restaurante lucrativo sem operá-lo.",
    "2. Ponte para a Bolsa": "Transposição da sociedade de restaurante para ações listadas em Bolsa: governança robusta, redução de risco individual e distribuição de lucros.",
    "3. O Mecanismo dos Dividendos": "Explicação didática de como empresas dividem lucros aos acionistas sem exigir a venda das ações (pinga-pinga isento de IR).",
    "4. Matemática dos Juros Compostos": "Demonstração exponencial do reinvestimento de proventos ao longo do tempo (projeção de R$ 100 mil em R$ 1,75 milhão).",
    "5. Os 5 Critérios das Vacas Leiteiras": "Filtros de qualidade: geração de caixa, baixo endividamento, margens elevadas, previsibilidade e barreiras à entrada.",
    "6. A Categoria Bezerras Leiteiras": "A oportunidade de comprar mais ações a preços baixos antes da maturação da distribuição de dividendos.",
    "7. Empilhamento e Redução de Fricção": "Combo completo: relatórios quinzenais, Guia para Iniciantes na Bolsa em 3 capítulos, Guia de Dividendos e análise setorial.",
    "8. Fechamento Circular e Garantia": "Retomada do personagem ('Faça como o Victor, mas sem os riscos'), oferta com 50% de desconto (R$ 9,90/mês) e Cláusula de Confiança de 20 dias."
}
target_niches_49 = [
    "Finanças, Renda Variável e Dividendos",
    "Estúdios de Branding e Design de Marcas",
    "Consultorias de Gestão e Eficiência Empresarial",
    "Serviços B2B de Curadoria e Seleção de Oportunidades",
    "Assinaturas e Newsletters de Pesquisa Especializada"
]
metadata_study_49 = {
    "source_study": "Estudo 46 / Carta 18",
    "author": "Equipe Empiricus / Empiricus",
    "pages_analyzed": 17,
    "campaign_year": 2019,
    "primary_item_id": 3542,
    "study_sections_count": 18,
    "implementation_sections_count": 12,
    "derivative_ids": [3815, 3816, 3817, 3818, 3819]
}

cur.execute("""
    INSERT INTO library_item_studies (
        id, library_item_id, title, study_text, practical_implementation,
        key_takeaways, actionable_steps, framework_breakdown, target_niches, metadata_json,
        created_at, updated_at
    ) VALUES (
        49, 3542, %s, %s, %s,
        %s, %s, %s, %s, %s,
        NOW(), NOW()
    )
    ON CONFLICT (id) DO UPDATE SET
        library_item_id = 3542,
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
    study_title_49, m2_content, m3_content,
    json.dumps(key_takeaways_49, ensure_ascii=False),
    json.dumps(actionable_steps_49, ensure_ascii=False),
    json.dumps(framework_breakdown_49, ensure_ascii=False),
    json.dumps(target_niches_49, ensure_ascii=False),
    json.dumps(metadata_study_49, ensure_ascii=False)
))
print("Inserted/Updated study id 49")

# 4. Insert Derivatives 3815 - 3819
derivatives_data = [
    (
        3815, "hook",
        "Ganchos & Linhas Argumentativas: Participe dos Lucros Sem Operar o Negócio — [Empiricus: Vacas Leiteiras]",
        "Extração da Big Idea de participação econômica sem esforço operacional, 7 ângulos estratégicos e 5 variações completas de ganchos de analogia, recorrência e maturação.",
        deriv_3815_text,
        ["ganchos", "copywriting", "empiricus", "vacas-leiteiras", "dividendos", "storytelling", "big-idea", "estudo-46"],
        {
            "parent_item_id": 3542,
            "study_id": 49,
            "study_number": 46,
            "original_study_title": "Vacas Leiteiras — Empiricus",
            "author": "Equipe Empiricus / Empiricus",
            "source_folder": "7. Promessa",
            "source_file": "2. Vacas Leiteiras - Empiricus _ Empiricus.pdf"
        }
    ),
    (
        3816, "carousel",
        "Carrossel Estratégico de 12 Slides: Você Não Precisa Construir Tudo do Zero — [Empiricus: Vacas Leiteiras]",
        "Roteiro completo de carrossel de 12 slides para redes sociais baseado no storytelling de Victor & PC: do dilema operacional à participação em lucros via dividendos e conversão.",
        deriv_3816_text,
        ["carrossel", "redes-sociais", "empiricus", "vacas-leiteiras", "copywriting", "instagram", "estudo-46"],
        {
            "parent_item_id": 3542,
            "study_id": 49,
            "study_number": 46,
            "original_study_title": "Vacas Leiteiras — Empiricus",
            "author": "Equipe Empiricus / Empiricus",
            "source_folder": "7. Promessa",
            "source_file": "2. Vacas Leiteiras - Empiricus _ Empiricus.pdf"
        }
    ),
    (
        3817, "ad",
        "Template de Anúncio de Resposta Direta: Participe dos Resultados Sem Começar do Zero — Meta Ads — [Empiricus: Vacas Leiteiras]",
        "Modelo prático de anúncio long-form de resposta direta em 12 blocos estruturados: storytelling de personagem, conflito operacional, mecanismo de sócio silencioso, critérios e oferta.",
        deriv_3817_text,
        ["anuncios", "resposta-direta", "copywriting", "empiricus", "vacas-leiteiras", "meta-ads", "estudo-46"],
        {
            "parent_item_id": 3542,
            "study_id": 49,
            "study_number": 46,
            "original_study_title": "Vacas Leiteiras — Empiricus",
            "author": "Equipe Empiricus / Empiricus",
            "source_folder": "7. Promessa",
            "source_file": "2. Vacas Leiteiras - Empiricus _ Empiricus.pdf"
        }
    ),
    (
        3818, "letter",
        "Arquitetura de Oferta com Categorias Proprietárias & Cláusula de Confiança de 20 Dias — [Empiricus: Vacas Leiteiras]",
        "Engenharia de oferta em dois níveis (Vacas Leiteiras + Bezerras Leiteiras), template em 10 blocos de entrega e protocolo de garantia de satisfação formalizada de 20 dias.",
        deriv_3818_text,
        ["oferta-irresistivel", "categorias-proprietarias", "clausula-de-confianca", "garantia-cartorial", "copywriting", "estudo-46"],
        {
            "parent_item_id": 3542,
            "study_id": 49,
            "study_number": 46,
            "original_study_title": "Vacas Leiteiras — Empiricus",
            "author": "Equipe Empiricus / Empiricus",
            "source_folder": "7. Promessa",
            "source_file": "2. Vacas Leiteiras - Empiricus _ Empiricus.pdf"
        }
    ),
    (
        3819, "script",
        "Linha Editorial em 8 Pilares, Aplicação Multissetorial, Checklist & Comparativo — [Empiricus: Vacas Leiteiras]",
        "Matriz editorial de conteúdo em 8 pilares, cronograma de distribuição de 24 pautas, guia de adaptação para estúdios de branding e outros segmentos, checklist em 10 perguntas e ficha técnica.",
        deriv_3819_text,
        ["linha-editorial", "pilares-de-conteudo", "calendario-editorial", "branding", "checklist", "ficha-de-inteligencia", "comparativo-estrategico", "empiricus", "estudo-46"],
        {
            "parent_item_id": 3542,
            "study_id": 49,
            "study_number": 46,
            "original_study_title": "Vacas Leiteiras — Empiricus",
            "author": "Equipe Empiricus / Empiricus",
            "source_folder": "7. Promessa",
            "source_file": "2. Vacas Leiteiras - Empiricus _ Empiricus.pdf"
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
        author_3542,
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
        if item_id == 3542 or '2. Vacas Leiteiras - Empiricus _ Empiricus.pdf' in src or 'Vacas Leiteiras' in title:
            found_idx = idx
            break
            
    if found_idx is None:
        print(f"Warning: Primary item not found in {cat_path}!")
    else:
        print(f"Updating item at index {found_idx} in {cat_path}")
        catalog[found_idx]['id'] = 3542
        catalog[found_idx]['title'] = title_3542
        catalog[found_idx]['description'] = desc_3542
        catalog[found_idx]['author'] = author_3542
        catalog[found_idx]['niche'] = "Finanças"
        catalog[found_idx]['full_text'] = m1_content
        catalog[found_idx]['tags'] = tags_3542
        catalog[found_idx]['study_id'] = 49
        catalog[found_idx]['study_number'] = 46
        catalog[found_idx]['derivative_ids'] = [3815, 3816, 3817, 3818, 3819]
        catalog[found_idx]['big_idea'] = metadata_3542['big_idea']
        catalog[found_idx]['hook'] = metadata_3542['hook']
        catalog[found_idx]['unique_mechanism'] = metadata_3542['unique_mechanism']
        catalog[found_idx]['unique_mechanism_type'] = metadata_3542['unique_mechanism_type']
        catalog[found_idx]['big_idea_type'] = metadata_3542['big_idea_type']
        catalog[found_idx]['key_lessons'] = metadata_3542['key_lessons']

    # Remove any existing derivative items 3815..3819 if previously added
    catalog = [it for it in catalog if it.get('id') not in [3815, 3816, 3817, 3818, 3819]]

    # Append 5 derivatives
    for d_id, d_type, d_title, d_desc, d_body, d_tags, d_meta in derivatives_data:
        catalog_entry = {
            "id": d_id,
            "title": d_title,
            "item_type": d_type,
            "description": d_desc,
            "author": author_3542,
            "category": "Geral",
            "source_category": "7. Promessa",
            "niche": "Finanças",
            "product_type": "Newsletter / Assinatura",
            "offer_type": "Front-end de Entrada",
            "awareness_level": "Problem Aware",
            "framework": "Story-Lesson-Pitch / Analogical Framing",
            "primary_emotion": "Esperança",
            "tags": d_tags,
            "source_file": "2. Vacas Leiteiras - Empiricus _ Empiricus.pdf",
            "full_text": d_body,
            "parent_item_id": 3542,
            "study_id": 49,
            "study_number": 46
        }
        catalog.append(catalog_entry)

    print(f"Catalog {cat_path} final length: {len(catalog)}")
    with open(cat_path, 'w', encoding='utf-8') as f:
        json.dump(catalog, f, ensure_ascii=False, indent=2)

print("All catalog files synchronized.")
