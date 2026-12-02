import os
import json
import psycopg2
from dotenv import load_dotenv

load_dotenv()
conn = psycopg2.connect(os.environ.get('DATABASE_URL'))
cur = conn.cursor()

cur.execute("SELECT id, title, description, original_author, category, tags, metadata_json FROM library_items WHERE id = 3478;")
row_3478 = cur.fetchone()
print("DB 3478:", row_3478)

# Check git diff of output/swipefile_catalog.json for item 74
catalog_paths = [
    r'output\swipefile_catalog.json',
    r'frontend\public\data\swipefile_catalog.json'
]

# We want to restore index 74 for 3478 and apply 3532 to index 128!
for p in catalog_paths:
    with open(p, 'r', encoding='utf-8') as f:
        cat = json.load(f)
    
    # Restore index 74
    cat[74] = {
        "id": None,
        "title": "Consultoria Personalizada - restam apenas 11 inscrições disponíveis",
        "category": "Geral",
        "source_category": "2. Filtro_ Curadoria",
        "item_type": "letter",
        "niche": "Finanças",
        "product_type": "Consultoria",
        "offer_type": "Core Offer",
        "awareness_level": "Problem Aware",
        "framework": "AIDA",
        "primary_emotion": "Urgência",
        "big_idea": "Acesso exclusivo a uma consultoria financeira personalizada com vagas limitadas.",
        "hook": "Escassez",
        "unique_mechanism": "Consultoria exclusiva com especialista em planejamento financeiro.",
        "key_lessons": [
            "A escassez pode aumentar a urgência de compra.",
            "A personalização do serviço agrega alto valor percebido.",
            "O foco no resultado financeiro atrai clientes em potencial."
        ],
        "tags": [
            "Consultoria",
            "Planejamento Financeiro",
            "Exclusividade",
            "Investimentos",
            "Escassez"
        ],
        "author": "Copywriting Master / Acervo Lendário",
        "source_file": "12. Consultoria Personalizada - restam apenas 11 inscrições disponíveis.pdf",
        "full_text": cat[74].get('full_text', ''),
        "unique_mechanism_type": "Alavanca de Eficiência",
        "big_idea_type": "Oportunidade Oculta"
    }
    
    # Now update index 128 properly for 3532!
    with open(r'scratch\consultoria_personalizada_raw.txt', 'r', encoding='utf-8') as raw_f:
        raw_text = raw_f.read()
    m1_start = raw_text.find("MÓDULO 1 — TRANSCRIÇÃO INTEGRAL")
    m2_start = raw_text.find("MÓDULO 2 — DEBRIEFING ESTRATÉGICO")
    m1_content = raw_text[m1_start:m2_start].strip()

    title_3532 = "Empiricus: Consultoria Personalizada — Restam Apenas 11 Inscrições Disponíveis (Walter Poladian)"
    desc_3532 = "Carta de vendas clássica de 12 páginas da Empiricus para o serviço premium 'Consultoria Personalizada' com Walter Poladian (12x R$ 290), estruturada no método dos 4 Passos (Diagnóstico, Análise, Recomendações e Execução), storytelling do Dr. Henrique (R$ 950 mil), escassez operacional de 11 vagas, bônus para o evento de 7 anos no Hotel Unique e garantia de satisfação de 7 dias pós-visita."
    author_3532 = "Walter Poladian / Empiricus"
    tags_3532 = ["Empiricus", "Walter Poladian", "Consultoria Personalizada", "Planejamento Financeiro", "Serviço Premium", "Dr Henrique", "Método 4 Passos", "Escassez Real", "Garantia 7 Dias", "Copywriting", "Direct Response"]

    cat[128]['id'] = 3532
    cat[128]['title'] = title_3532
    cat[128]['description'] = desc_3532
    cat[128]['author'] = author_3532
    cat[128]['niche'] = "Finanças"
    cat[128]['full_text'] = m1_content
    cat[128]['tags'] = tags_3532
    cat[128]['study_id'] = 52
    cat[128]['study_number'] = 49
    cat[128]['derivative_ids'] = [3830, 3831, 3832, 3833, 3834]
    cat[128]['big_idea'] = "O problema de uma carteira de investimentos nem sempre está nos ativos individuais, mas na falta de alocação estratégica integrada: uma consultoria individual identifica pontos cegos, reduz custos e constrói um plano exclusivo sob medida."
    cat[128]['hook'] = "Escassez imediata e exclusividade de atendimento: 'Consultoria Personalizada: restam apenas 11 inscrições disponíveis... Aberto hoje o serviço mais concorrido da maior Consultoria Financeira do Brasil...'"
    cat[128]['unique_mechanism'] = "Método dos 4 Passos (Diagnóstico, Análise, Recomendações e Execução) conduzido por Walter Poladian em reunião individual de 1h30 com relatório personalizado e apoio contínuo."
    cat[128]['unique_mechanism_type'] = "Metodologia Diagnóstica Proprietária / Serviço Individual High-Ticket"
    cat[128]['big_idea_type'] = "Diagnóstico de Problemas Invisíveis & Solução Sob Medida"
    cat[128]['key_lessons'] = [
        "Vender uma consultoria não é vender horas de reunião, mas uma intervenção metódica que diagnostica e resolve problemas invisíveis.",
        "O storytelling de um cliente qualificado e com patrimônio relevante (Dr. Henrique) quebra a objeção de que a consultoria é apenas para iniciantes.",
        "Estruturar o serviço em etapas claras (Diagnóstico, Análise, Recomendação e Execução) tangibiliza o trabalho intelectual do especialista.",
        "Vincular a escassez à agenda real do consultor cria uma justificativa natural e incontestável para limitar as vagas."
    ]

    print(f"Catalog {p} length: {len(cat)}")
    with open(p, 'w', encoding='utf-8') as out_f:
        json.dump(cat, out_f, ensure_ascii=False, indent=2)

print("Fixed index 74 and index 128 in both catalogs.")
conn.close()
