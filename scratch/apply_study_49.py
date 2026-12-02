import os
import sys
import json
import re
import psycopg2
from dotenv import load_dotenv

load_dotenv()

# 1. Read raw content
with open(r'scratch\consultoria_personalizada_raw.txt', 'r', encoding='utf-8') as f:
    text = f.read()

# Clean metadata / prompt markers
text = text.replace("<USER_REQUEST>", "").replace("</USER_REQUEST>", "")
text = text.replace("<ADDITIONAL_METADATA>", "").replace("</ADDITIONAL_METADATA>", "")
text = re.sub(r'The current local time is:.*', '', text).strip()

# Find boundaries
m1_start = text.find("MÓDULO 1 — TRANSCRIÇÃO INTEGRAL")
m2_start = text.find("MÓDULO 2 — DEBRIEFING ESTRATÉGICO")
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
pos_s1 = find_pos(r'1\.\s+BIG IDEA PARA APLICAÇÃO EM OUTROS MERCADOS', m3_content)
pos_s2 = find_pos(r'2\.\s+CINCO VARIAÇÕES DE GANCHO', m3_content)
pos_s3 = find_pos(r'3\.\s+TEMPLATE DE ANÚNCIO', m3_content)
pos_s4 = find_pos(r'4\.\s+TEMPLATE DE CARROSSEL', m3_content)
pos_s5 = find_pos(r'5\.\s+DIREÇÃO VISUAL PARA O CARROSSEL', m3_content)
pos_s6 = find_pos(r'6\.\s+LINHA EDITORIAL — O TERRITÓRIO DO DIAGNÓSTICO E DA DECISÃO', m3_content)
pos_s7 = find_pos(r'7\.\s+CALENDÁRIO EDITORIAL SUGERIDO', m3_content)
pos_s8 = find_pos(r'8\.\s+MECANISMO DE OFERTA — A CONSULTORIA COMO PRODUTO PREMIUM', m3_content)
pos_s9 = find_pos(r'9\.\s+EXEMPLO DE APLICAÇÃO — DIAGNÓSTICO ESTRATÉGICO DE MARCA', m3_content)
pos_s10 = find_pos(r'10\.\s+TEMPLATE COMPLETO DE OFERTA', m3_content)
pos_s11 = find_pos(r'11\.\s+MECANISMO DE GARANTIA — SATISFAÇÃO, NÃO RENTABILIDADE', m3_content)
pos_s12 = find_pos(r'12\.\s+ESCASSEZ OPERACIONAL — LIMITAR PELA CAPACIDADE REAL', m3_content)
pos_s13 = find_pos(r'13\.\s+POSICIONAMENTO — O ESPECIALISTA QUE OUVE ANTES DE RECOMENDAR', m3_content)
pos_s14 = find_pos(r'14\.\s+COMPARAÇÃO COM AS CARTAS ANTERIORES', m3_content)
pos_s15 = find_pos(r'15\.\s+FICHA DE REFERÊNCIA', m3_content)
pos_s16 = find_pos(r'16\.\s+CONCLUSÃO — O QUE A CARTA 21 ENSINA', m3_content)

# Derivative 3830 (hook): M3 intro + Section 1 + Section 2
deriv_3830_text = (
    "# Ganchos & Linhas Argumentativas: Consultoria Personalizada\n"
    "### Empiricus — Walter Poladian | Big Idea, 7 Ângulos e 5 Ganchos de Problemas Ocultos e Personalização\n\n"
    + m3_content[pos_intro:pos_s3].strip()
)

# Derivative 3831 (carousel): M3 Section 4 + Section 5 (12 slides + direção visual)
deriv_3831_text = (
    "# Carrossel Estratégico de 12 Slides: Uma Análise Pode Revelar o Que Você Não Está Vendo\n"
    "### Empiricus — Walter Poladian | Do Ponto Cego da Operação ao Método dos 4 Passos e Agendamento\n\n"
    + m3_content[pos_s4:pos_s6].strip()
)

# Derivative 3832 (ad): M3 Section 3 (Template de Anúncio)
deriv_3832_text = (
    "# Template de Anúncio de Resposta Direta: O Que Você Ainda Não Conseguiu Enxergar\n"
    "### Empiricus — Walter Poladian | Meta Ads — Diagnóstico de Inadequações e Oferta de Consultoria Individual\n\n"
    + m3_content[pos_s3:pos_s4].strip()
)

# Derivative 3833 (letter / offer): M3 Section 8 + 9 + 10 + 11 + 12
deriv_3833_text = (
    "# Arquitetura de Oferta de Serviço Premium, Escassez Operacional & Garantia de 7 Dias\n"
    "### Empiricus — Walter Poladian | Engenharia de Oferta Individualizada, Aplicação e Garantia Pós-Visita\n\n"
    + m3_content[pos_s8:pos_s13].strip()
)

# Derivative 3834 (script / editorial): M3 Section 6 + 7 + 13 + 14 + 15 + 16 + Nota Final
deriv_3834_text = (
    "# Linha Editorial em 8 Pilares, Calendário de 24 Pautas, Posicionamento & Comparativo\n"
    "### Empiricus — Walter Poladian | Matriz Editorial, Manifesto do Especialista que Ouve, Comparativo e Ficha Técnica\n\n"
    + m3_content[pos_s6:pos_s8].strip() + "\n\n---\n\n"
    + m3_content[pos_s13:].strip()
)

print(f"Deriv 3830 len: {len(deriv_3830_text)}")
print(f"Deriv 3831 len: {len(deriv_3831_text)}")
print(f"Deriv 3832 len: {len(deriv_3832_text)}")
print(f"Deriv 3833 len: {len(deriv_3833_text)}")
print(f"Deriv 3834 len: {len(deriv_3834_text)}")

# Connect to DB
conn = psycopg2.connect(os.environ.get('DATABASE_URL'))
cur = conn.cursor()

# 2. Update Primary Item 3532
title_3532 = "Empiricus: Consultoria Personalizada — Restam Apenas 11 Inscrições Disponíveis (Walter Poladian)"
desc_3532 = "Carta de vendas clássica de 12 páginas da Empiricus para o serviço premium 'Consultoria Personalizada' com Walter Poladian (12x R$ 290), estruturada no método dos 4 Passos (Diagnóstico, Análise, Recomendações e Execução), storytelling do Dr. Henrique (R$ 950 mil), escassez operacional de 11 vagas, bônus para o evento de 7 anos no Hotel Unique e garantia de satisfação de 7 dias pós-visita."
author_3532 = "Walter Poladian / Empiricus"
tags_3532 = ["Empiricus", "Walter Poladian", "Consultoria Personalizada", "Planejamento Financeiro", "Serviço Premium", "Dr Henrique", "Método 4 Passos", "Escassez Real", "Garantia 7 Dias", "Copywriting", "Direct Response"]

metadata_3532 = {
    "source_folder": "7. Promessa",
    "source_file": "6. Consultoria Personalizada_ restam apenas 17 inscrições disponíveis _ Empiricus.pdf",
    "author": "Walter Poladian / Empiricus",
    "niche": "Finanças / Investimentos",
    "product_type": "Consultoria Premium / Serviço Individual",
    "offer_type": "High-Ticket / Core Service",
    "awareness_level": "Problem Aware",
    "framework": "AIDA / Diagnostic-Analysis-Prescription / Operational Scarcity",
    "primary_emotion": "Urgência / Desejo de Otimização e Exclusividade",
    "big_idea": "O problema de uma carteira de investimentos nem sempre está nos ativos individuais, mas na falta de alocação estratégica integrada: uma consultoria individual identifica pontos cegos, reduz custos e constrói um plano exclusivo sob medida.",
    "hook": "Escassez imediata e exclusividade de atendimento: 'Consultoria Personalizada: restam apenas 11 inscrições disponíveis... Aberto hoje o serviço mais concorrido da maior Consultoria Financeira do Brasil...'",
    "unique_mechanism": "Método dos 4 Passos (Diagnóstico, Análise, Recomendações e Execução) conduzido por Walter Poladian em reunião individual de 1h30 com relatório personalizado e apoio contínuo.",
    "unique_mechanism_type": "Metodologia Diagnóstica Proprietária / Serviço Individual High-Ticket",
    "big_idea_type": "Diagnóstico de Problemas Invisíveis & Solução Sob Medida",
    "key_lessons": [
        "Vender uma consultoria não é vender horas de reunião, mas uma intervenção metódica que diagnostica e resolve problemas invisíveis.",
        "O storytelling de um cliente qualificado e com patrimônio relevante (Dr. Henrique) quebra a objeção de que a consultoria é apenas para iniciantes.",
        "Estruturar o serviço em etapas claras (Diagnóstico, Análise, Recomendação e Execução) tangibiliza o trabalho intelectual do especialista.",
        "Vincular a escassez à agenda real do consultor cria uma justificativa natural e incontestável para limitar as vagas."
    ],
    "study_id": 52,
    "study_number": 49,
    "parent_item_id": None,
    "derivative_ids": [3830, 3831, 3832, 3833, 3834]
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
    WHERE id = 3532;
""", (title_3532, desc_3532, author_3532, m1_content, json.dumps(tags_3532, ensure_ascii=False), json.dumps(metadata_3532, ensure_ascii=False)))
print(f"Updated library_items id 3532: {cur.rowcount} row(s)")

# 3. Insert or Update Study 52
study_title_52 = "Estudo 49 — Empiricus: Consultoria Personalizada — Serviço Premium, Metodologia de 4 Passos e Escassez Operacional"
key_takeaways_52 = [
    "Diagnóstico de Problemas Invisíveis na Carteira: A proposta parte do princípio de que até investidores experientes e com patrimônio relevante (caso do Dr. Henrique com R$ 950 mil) possuem alocações inadequadas, taxas excessivas e produtos ineficientes sem perceber.",
    "Metodologia Estruturada em 4 Passos: A transformação de uma consulta abstrata em processo tangível: 1. Diagnóstico preciso, 2. Análise integrada de ativos, 3. Recomendações justificadas e 4. Orientação para execução contra custos e burocracia de bancos.",
    "Posicionamento pelo Saber Ouvir: Walter Poladian é posicionado não como o analista massificado que distribui relatórios genéricos, mas como o especialista dedicado que ouve as metas pessoais do cliente antes de prescrever qualquer alocação.",
    "Escassez Operacional Genuína: O limite de 11 vagas decorre diretamente do tempo necessário para preparar, analisar e realizar atendimentos individuais aprofundados de até 1h30.",
    "Garantia de Satisfação com a Experiência: Cláusula de devolução integral em até 7 dias após a realização da visita/reunião, blindando o compromisso de entrega e atendimento sem prometer retornos inalcançáveis de mercado."
]
actionable_steps_52 = [
    "Vender o diagnóstico antes de propor a solução: demonstrar que o cliente pode estar perdendo valor ou eficiência sem se dar conta.",
    "Estruturar o serviço em etapas visíveis e ordenadas (ex: 4 passos) para que o cliente compreenda o método e a profundidade da entrega.",
    "Contrastar o produto premium personalizado com soluções massificadas ou de mercado tradicional para justificar o preço mais elevado.",
    "Empacotar entregáveis tangíveis que sobrevivam à reunião (relatório personalizado, plano de ação documentado e canal de dúvidas).",
    "Incluir um produto ou assinatura de continuidade para que o cliente continue acompanhado após a entrega da consultoria pontual.",
    "Adotar uma política de garantia de satisfação de 7 dias pós-atendimento para eliminar a insegurança do comprador e atestar a qualidade técnica do serviço."
]
framework_breakdown_52 = {
    "1. Capa e Escassez Radical": "Abertura com destaque para apenas 11 vagas restantes do serviço mais concorrido da casa.",
    "2. Diferenciação de Papel": "Apresentação de Walter Poladian: consultor e planejador individual vs. analistas que escrevem relatórios massificados.",
    "3. Storytelling do Dr. Henrique": "Médico com R$ 950 mil investidos que descobre alocações inadequadas, pouca diversificação e taxas altas.",
    "4. Antagonismo do Canal Bancário": "Crítica ao gerente de banco motivado por metas e produtos de alta taxa vs. consultoria independente sem conflitos.",
    "5. O Método em 4 Passos": "Detalhamento operacional: Diagnóstico, Análise, Recomendações e Execução.",
    "6. Empilhamento da Oferta": "Reunião de até 1h30 + Relatório individual + Esclarecimento de dúvidas + 1 ano de série Essencial + Convite ao evento dos 7 anos no Hotel Unique.",
    "7. Preço Fixo e Transparência": "12 parcelas de R$ 290 (R$ 3.480) ou 15% de desconto à vista no boleto (R$ 2.958), sem cobrança de percentual sobre patrimônio.",
    "8. Cláusula de Satisfação em 7 Dias": "Reembolso integral em até 7 dias após a visita/reunião e fechamento com canal telefônico de agendamento."
}
target_niches_52 = [
    "Consultorias Financeiras e Planejamento Patrimonial",
    "Estúdios de Branding e Consultorias de Posicionamento",
    "Consultorias de Gestão, Processos e Operações Empresariais",
    "Serviços Jurídicos, Tributários e Contábeis Especializados",
    "Mentorias Executivas e Assessorias Estratégicas High-Ticket"
]
metadata_study_52 = {
    "source_study": "Estudo 49 / Carta 21",
    "author": "Walter Poladian / Empiricus",
    "pages_analyzed": 12,
    "campaign_year": 2016,
    "primary_item_id": 3532,
    "study_sections_count": 14,
    "implementation_sections_count": 16,
    "derivative_ids": [3830, 3831, 3832, 3833, 3834]
}

cur.execute("""
    INSERT INTO library_item_studies (
        id, library_item_id, title, study_text, practical_implementation,
        key_takeaways, actionable_steps, framework_breakdown, target_niches, metadata_json,
        created_at, updated_at
    ) VALUES (
        52, 3532, %s, %s, %s,
        %s, %s, %s, %s, %s,
        NOW(), NOW()
    )
    ON CONFLICT (id) DO UPDATE SET
        library_item_id = 3532,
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
    study_title_52, m2_content, m3_content,
    json.dumps(key_takeaways_52, ensure_ascii=False),
    json.dumps(actionable_steps_52, ensure_ascii=False),
    json.dumps(framework_breakdown_52, ensure_ascii=False),
    json.dumps(target_niches_52, ensure_ascii=False),
    json.dumps(metadata_study_52, ensure_ascii=False)
))
print("Inserted/Updated study id 52")

# 4. Insert Derivatives 3830 - 3834
derivatives_data = [
    (
        3830, "hook",
        "Ganchos & Linhas Argumentativas: Consultoria Personalizada — [Empiricus: Walter Poladian]",
        "Extração da Big Idea de diagnóstico de problemas invisíveis, 7 ângulos estratégicos e 5 variações completas de ganchos de contraste genérico vs. personalizado e custos ocultos.",
        deriv_3830_text,
        ["ganchos", "copywriting", "empiricus", "walter-poladian", "consultoria-personalizada", "servico-premium", "big-idea", "estudo-49"],
        {
            "parent_item_id": 3532,
            "study_id": 52,
            "study_number": 49,
            "original_study_title": "Consultoria Personalizada — Empiricus",
            "author": "Walter Poladian / Empiricus",
            "source_folder": "7. Promessa",
            "source_file": "6. Consultoria Personalizada_ restam apenas 17 inscrições disponíveis _ Empiricus.pdf"
        }
    ),
    (
        3831, "carousel",
        "Carrossel Estratégico de 12 Slides: Uma Análise Pode Revelar o Que Você Não Está Vendo — [Empiricus: Walter Poladian]",
        "Roteiro completo de carrossel de 12 lâminas para redes sociais + direção visual: do ponto cego operacional ao método de 4 passos, escassez real e agendamento.",
        deriv_3831_text,
        ["carrossel", "redes-sociais", "empiricus", "walter-poladian", "consultoria", "instagram", "estudo-49"],
        {
            "parent_item_id": 3532,
            "study_id": 52,
            "study_number": 49,
            "original_study_title": "Consultoria Personalizada — Empiricus",
            "author": "Walter Poladian / Empiricus",
            "source_folder": "7. Promessa",
            "source_file": "6. Consultoria Personalizada_ restam apenas 17 inscrições disponíveis _ Empiricus.pdf"
        }
    ),
    (
        3832, "ad",
        "Template de Anúncio de Resposta Direta: O Que Você Ainda Não Conseguiu Enxergar — Meta Ads — [Empiricus: Walter Poladian]",
        "Modelo prático de anúncio long-form de resposta direta em 12 blocos estruturados: amplificação de decisões isoladas, metodologia em 4 passos, autoridade do consultor e oferta premium.",
        deriv_3832_text,
        ["anuncios", "resposta-direta", "copywriting", "empiricus", "walter-poladian", "meta-ads", "estudo-49"],
        {
            "parent_item_id": 3532,
            "study_id": 52,
            "study_number": 49,
            "original_study_title": "Consultoria Personalizada — Empiricus",
            "author": "Walter Poladian / Empiricus",
            "source_folder": "7. Promessa",
            "source_file": "6. Consultoria Personalizada_ restam apenas 17 inscrições disponíveis _ Empiricus.pdf"
        }
    ),
    (
        3833, "letter",
        "Arquitetura de Oferta de Serviço Premium, Escassez Operacional & Garantia de 7 Dias — [Empiricus: Walter Poladian]",
        "Engenharia de oferta em 6 entregáveis, template de consultoria personalizada em 12 blocos, política de garantia de satisfação pós-visita e escassez real de 11 vagas.",
        deriv_3833_text,
        ["oferta-irresistivel", "servico-premium", "consultoria-individual", "escassez-real", "garantia-7-dias", "copywriting", "estudo-49"],
        {
            "parent_item_id": 3532,
            "study_id": 52,
            "study_number": 49,
            "original_study_title": "Consultoria Personalizada — Empiricus",
            "author": "Walter Poladian / Empiricus",
            "source_folder": "7. Promessa",
            "source_file": "6. Consultoria Personalizada_ restam apenas 17 inscrições disponíveis _ Empiricus.pdf"
        }
    ),
    (
        3834, "script",
        "Linha Editorial em 8 Pilares, Calendário de 24 Pautas, Posicionamento & Comparativo — [Empiricus: Walter Poladian]",
        "Matriz editorial de conteúdo em 8 pilares, cronograma de distribuição de 24 peças, manifesto do especialista que ouve antes de recomendar, quadro comparativo e ficha técnica.",
        deriv_3834_text,
        ["linha-editorial", "pilares-de-conteudo", "calendario-editorial", "posicionamento", "ficha-de-inteligencia", "comparativo-estrategico", "empiricus", "estudo-49"],
        {
            "parent_item_id": 3532,
            "study_id": 52,
            "study_number": 49,
            "original_study_title": "Consultoria Personalizada — Empiricus",
            "author": "Walter Poladian / Empiricus",
            "source_folder": "7. Promessa",
            "source_file": "6. Consultoria Personalizada_ restam apenas 17 inscrições disponíveis _ Empiricus.pdf"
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
        author_3532,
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
        if item_id == 3532 or '6. Consultoria Personalizada_ restam apenas 17 inscrições disponíveis _ Empiricus.pdf' in src or 'Consultoria Personalizada_ restam apenas 17' in title or 'Consultoria Personalizada' in title:
            found_idx = idx
            break
            
    if found_idx is None:
        print(f"Warning: Primary item not found in {cat_path}!")
    else:
        print(f"Updating item at index {found_idx} in {cat_path}")
        catalog[found_idx]['id'] = 3532
        catalog[found_idx]['title'] = title_3532
        catalog[found_idx]['description'] = desc_3532
        catalog[found_idx]['author'] = author_3532
        catalog[found_idx]['niche'] = "Finanças"
        catalog[found_idx]['full_text'] = m1_content
        catalog[found_idx]['tags'] = tags_3532
        catalog[found_idx]['study_id'] = 52
        catalog[found_idx]['study_number'] = 49
        catalog[found_idx]['derivative_ids'] = [3830, 3831, 3832, 3833, 3834]
        catalog[found_idx]['big_idea'] = metadata_3532['big_idea']
        catalog[found_idx]['hook'] = metadata_3532['hook']
        catalog[found_idx]['unique_mechanism'] = metadata_3532['unique_mechanism']
        catalog[found_idx]['unique_mechanism_type'] = metadata_3532['unique_mechanism_type']
        catalog[found_idx]['big_idea_type'] = metadata_3532['big_idea_type']
        catalog[found_idx]['key_lessons'] = metadata_3532['key_lessons']

    # Remove any existing derivative items 3830..3834 if previously added
    catalog = [it for it in catalog if it.get('id') not in [3830, 3831, 3832, 3833, 3834]]

    # Append 5 derivatives
    for d_id, d_type, d_title, d_desc, d_body, d_tags, d_meta in derivatives_data:
        catalog_entry = {
            "id": d_id,
            "title": d_title,
            "item_type": d_type,
            "description": d_desc,
            "author": author_3532,
            "category": "Geral",
            "source_category": "7. Promessa",
            "niche": "Finanças",
            "product_type": "Consultoria Premium",
            "offer_type": "High-Ticket / Core Service",
            "awareness_level": "Problem Aware",
            "framework": "AIDA / Diagnostic-Analysis-Prescription",
            "primary_emotion": "Urgência",
            "tags": d_tags,
            "source_file": "6. Consultoria Personalizada_ restam apenas 17 inscrições disponíveis _ Empiricus.pdf",
            "full_text": d_body,
            "parent_item_id": 3532,
            "study_id": 52,
            "study_number": 49
        }
        catalog.append(catalog_entry)

    print(f"Catalog {cat_path} final length: {len(catalog)}")
    with open(cat_path, 'w', encoding='utf-8') as f:
        json.dump(catalog, f, ensure_ascii=False, indent=2)

print("All catalog files synchronized.")
