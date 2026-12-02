import os
import re
import json
import psycopg2
from dotenv import load_dotenv

load_dotenv()

# 1. Read raw text
with open(r'c:\Users\igorc\OneDrive\Desktop\orion-social-suite\scratch\empiricus_carteira_raw.txt', 'r', encoding='utf-8') as f:
    text = f.read()

lines = text.splitlines()

m1_idx = None
m2_idx = None
m3_idx = None

for i, l in enumerate(lines):
    if l.strip().startswith("MÓDULO 1") or l.strip().startswith("MODULO 1"):
        if m1_idx is None: m1_idx = i
    elif l.strip().startswith("MÓDULO 2") or l.strip().startswith("MODULO 2"):
        if m2_idx is None: m2_idx = i
    elif l.strip().startswith("MÓDULO 3") or l.strip().startswith("MODULO 3"):
        if m3_idx is None: m3_idx = i

header_text = "\n".join(lines[:m1_idx]).strip()
m1_text = "\n".join(lines[m1_idx:m2_idx]).strip()
m2_text = "\n".join(lines[m2_idx:m3_idx]).strip()
m3_text = "\n".join(lines[m3_idx:]).strip()

body_text = header_text + "\n\n" + m1_text
study_text = m2_text
practical_implementation = m3_text

def get_topic_range(start_topic_num, end_topic_num=None):
    start_pat = rf'^{start_topic_num}\.\s+'
    end_pat = rf'^{end_topic_num}\.\s+' if end_topic_num else None
    
    in_range = False
    collected = []
    
    for l in lines[m3_idx:]:
        if re.match(start_pat, l.strip()):
            in_range = True
        elif end_pat and re.match(end_pat, l.strip()):
            break
        
        if in_range:
            collected.append(l)
            
    return "\n".join(collected).strip()

# Derivatives text slices
t33 = get_topic_range(33, 34)
t45 = get_topic_range(45, 46)
deriv_3750_text = t33 + "\n\n" + t45

t44 = get_topic_range(44, 45)
t46 = get_topic_range(46, 47)
t47 = get_topic_range(47, 48)
deriv_3751_text = t44 + "\n\n" + t46 + "\n\n" + t47

t42 = get_topic_range(42, 43)
t43 = get_topic_range(43, 44)
deriv_3752_text = t42 + "\n\n" + t43

t38 = get_topic_range(38, 39)
t39 = get_topic_range(39, 40)
t40 = get_topic_range(40, 41)
t41 = get_topic_range(41, 42)
deriv_3753_text = t38 + "\n\n" + t39 + "\n\n" + t40 + "\n\n" + t41

t34_37 = get_topic_range(34, 38)
t48_52 = get_topic_range(48, 53)
deriv_3754_text = t34_37 + "\n\n" + t48_52

print("Derivatives char counts:")
print("3750 (hook):", len(deriv_3750_text))
print("3751 (carousel):", len(deriv_3751_text))
print("3752 (ad):", len(deriv_3752_text))
print("3753 (letter/offer):", len(deriv_3753_text))
print("3754 (script/editorial):", len(deriv_3754_text))

# Metadata definitions
common_target_niches = [
    "Casas de Análise Financeira, Research e Assinaturas de Investimento",
    "Consultorias Estratégicas, Mentorias Empresariais e B2B",
    "Estúdios de Branding, Design Estratégico e Posicionamento de Marca",
    "Plataformas de Educação Continuada, Cursos Online e Certificações",
    "Comunidades Executivas, Clubes de Negócios e Associações de Líderes"
]

common_framework = "Long-Form Sales Letter, Personal Authority, Curiosity Gap, Future Pacing, Performance Proof, Comparative Selling, Social Proof, Risk Reframing, Mechanism Selling, Authority Stacking, Product Reveal, Benefit Stacking, Anniversary Offer, Guarantee Challenge, Scarcity, Trial Offer"

key_takeaways_list = [
    "Venda a Metodologia Antes do Produto (Product Reveal): A carta vende primeiro o desejo por uma estratégia comprovada e só na página 14 revela que a 'carteira pessoal' é a série comercial Carteira Empiricus.",
    "Personal Authority como Ponto de Entrada: Caio Mesquita humaniza a tese colocando seu próprio patrimônio e reputação como âncora antes de apresentar a equipe de analistas.",
    "Performance Proof Acumulada: Apresenta resultados em camadas lógicas — retorno de 2018 (226% CDI), acumulado de 5 anos (126,87% nominal) e simulações patrimoniais em reais (R$ 10k, R$ 50k, R$ 100k).",
    "Comparative Selling sem Vilão Único: Compara a carteira com alternativas reais do leitor (Poupança, Renda Fixa, Multimercados de grandes bancos) para destacar o custo de oportunidade de ficar inerte.",
    "Risk Reframing (Analogia da Turbulência): Reenquadra a volatilidade do mercado usando a metáfora da turbulência no avião versus o risco real de acidentes de carro nas estradas.",
    "Oferta Comemorativa '10 Anos por 1': Transforma o marco de aniversário da empresa em justificativa legítima para oferecer 10 anos de acesso pelo valor de uma anuidade.",
    "Desafio dos 10 Anos (Guarantee Challenge): Transforma a convicção técnica em um compromisso comercial ousado — se a carteira não bater o CDI em qualquer ano até 2029, o cliente recebe R$ 8.640 em créditos.",
    "Trial de 7 Dias e Escassez Justificada: Oferece experimentação de 7 dias com reversão de risco total e limita a 100 vagas com a justificativa de limitar a exposição financeira do desafio a R$ 864 mil."
]

actionable_steps_list = [
    "Definir a promessa central quantitativa com premissas claras de cálculo e horizontes de longo prazo.",
    "Estruturar a narrativa de autoridade pessoal do fundador ou especialista principal antes de introduzir o produto.",
    "Organizar dados históricos de desempenho em camadas (anual, ciclo completo e simulações em reais).",
    "Construir tabela comparativa direta contra as alternativas tradicionais e concorrentes do mercado.",
    "Formular a metodologia da entrega em 3 a 5 pilares claros (ex: diversificação, balanceamento, proteção).",
    "Empilhar os benefícios da assinatura em múltiplos formatos de consumo (relatórios, vídeos, podcasts, plantões e planilhas).",
    "Estruturar oferta comemorativa ou marco institucional com condição de longo prazo (ex: anuidade estendida).",
    "Estabelecer garantia de entrega ou compromisso verificável com período de experimentação (trial) de 7 dias."
]

framework_breakdown_obj = {
    "core_framework": "Personal Authority + Performance Proof + Mechanism Selling + Anniversary Offer + Guarantee Challenge",
    "conversion_flow": "Promessa Numérica -> Rentabilidade Histórica -> Comparação Competitiva -> Explicação da Metodologia -> Apresentação dos Especialistas -> Revelação da Carteira Empiricus -> Oferta 10 Anos por 1 -> Desafio dos 10 Anos -> Trial 7 Dias",
    "retention_mechanics": "Assinatura decenal com acompanhamento contínuo em múltiplos formatos (relatórios, podcasts, vídeos e plantões ao vivo) e compromisso anual de superação do benchmark",
    "psychological_drivers": "Curiosidade sobre a carteira do fundador, desejo de segurança e diversificação, ambição de ganhos acima dos bancos e medo de perder a condição de aniversário de 10 anos"
}

# 2. Database Connection and Updates
db_url = os.environ.get('DATABASE_URL')
conn = psycopg2.connect(db_url)
cur = conn.cursor()

# Update Letter 3524 in library_items
letter_id = 3524
letter_title = "Empiricus: Revelada Minha Carteira Pessoal — 10 Anos Superando o CDI (Caio Mesquita)"
letter_desc = "Campanha comemorativa histórica de 10 anos da Empiricus (2019) apresentada pelo fundador Caio Mesquita, revelando a Carteira Empiricus com histórico de 226% do CDI, metodologia de diversificação/balanceamento e o Desafio dos 10 Anos."
letter_author = "Caio Mesquita / Felipe Miranda / Empiricus Research"
letter_tags = [
    "Empiricus",
    "Caio Mesquita",
    "Felipe Miranda",
    "Carteira Empiricus",
    "Personal Authority",
    "Performance Proof",
    "Product Reveal",
    "Anniversary Offer",
    "Guarantee Challenge",
    "Long-Form Copywriting"
]

letter_meta = {
    "source_file": "2. Revelada minha carteira pessoal _ Empiricus(1).pdf",
    "category": "Oferta & Assinaturas",
    "source_category": "2. Filtro_ Oferta",
    "item_type": "letter",
    "niche": "Finanças, Investimentos e Assinaturas de Conteúdo",
    "product_type": "Assinatura de Recomendações Financeiras & Portfólio de Alocação de Ativos",
    "offer_type": "Core Offer / Campanha Comemorativa de 10 Anos (10 Anos por 1)",
    "awareness_level": "Solution Aware / Most Aware",
    "framework": common_framework,
    "primary_emotion": "Ambição de Crescimento Patrimonial, Confiança e Desejo de Segurança Financeira",
    "big_idea": "Você não precisa tomar todas as decisões de investimento sozinho nem depender de escolhas isoladas. O acesso a uma estratégia estruturada, diversificada e balanceada por especialistas permite buscar retornos consistentes com gestão ativa de risco.",
    "hook": "Veja como você pode buscar 205.830 reais a mais em 10 anos seguindo essa Carteira. Vou te explicar exatamente de onde vem esse dinheiro.",
    "unique_mechanism": "Alocação Dinâmica de Capital (Renda Fixa + Ações + FIIs + Ouro/Dólar/Opções) + Desafio dos 10 Anos Superando o CDI",
    "key_lessons": key_takeaways_list,
    "target_niches": common_target_niches,
    "tags": letter_tags
}

cur.execute("""
    UPDATE library_items
    SET title = %s,
        description = %s,
        original_author = %s,
        body_text = %s,
        tags = %s,
        metadata_json = %s,
        updated_at = NOW()
    WHERE id = %s
""", (
    letter_title,
    letter_desc,
    letter_author,
    body_text,
    json.dumps(letter_tags, ensure_ascii=False),
    json.dumps(letter_meta, ensure_ascii=False),
    letter_id
))
print("Updated library_items row 3524.")

# Upsert Study 36 in library_item_studies
study_id = 36
study_title = "Estudo Estratégico & Engenharia de Assinaturas: Empiricus — Revelada Minha Carteira Pessoal (Caio Mesquita)"
study_meta = {
    "source_file": "2. Revelada minha carteira pessoal _ Empiricus(1).pdf",
    "library_item_id": letter_id,
    "framework": common_framework,
    "big_idea": letter_meta["big_idea"],
    "hook": letter_meta["hook"],
    "unique_mechanism": letter_meta["unique_mechanism"],
    "target_niches": common_target_niches,
    "key_takeaways": key_takeaways_list,
    "actionable_steps": actionable_steps_list,
    "framework_breakdown": framework_breakdown_obj
}

cur.execute("""
    INSERT INTO library_item_studies (
        id, library_item_id, title, study_text, practical_implementation,
        key_takeaways, actionable_steps, framework_breakdown, target_niches,
        metadata_json, created_at, updated_at
    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW(), NOW())
    ON CONFLICT (id) DO UPDATE SET
        library_item_id = EXCLUDED.library_item_id,
        title = EXCLUDED.title,
        study_text = EXCLUDED.study_text,
        practical_implementation = EXCLUDED.practical_implementation,
        key_takeaways = EXCLUDED.key_takeaways,
        actionable_steps = EXCLUDED.actionable_steps,
        framework_breakdown = EXCLUDED.framework_breakdown,
        target_niches = EXCLUDED.target_niches,
        metadata_json = EXCLUDED.metadata_json,
        updated_at = NOW()
""", (
    study_id,
    letter_id,
    study_title,
    study_text,
    practical_implementation,
    json.dumps(key_takeaways_list, ensure_ascii=False),
    json.dumps(actionable_steps_list, ensure_ascii=False),
    json.dumps(framework_breakdown_obj, ensure_ascii=False),
    json.dumps(common_target_niches, ensure_ascii=False),
    json.dumps(study_meta, ensure_ascii=False)
))
print("Upserted library_item_studies row 36.")

# Insert 5 Derivatives into library_items
derivatives = [
    {
        "id": 3750,
        "title": "Ganchos: Autoridade Pessoal, Quebra de Paradigma & Curiosity Gap — [Empiricus / Caio Mesquita]",
        "item_type": "hook",
        "description": "Cinco variações de ganchos de alta conversão (estratégia pessoal, redução de barreira, quebra de paradigma de decisões isoladas, acompanhamento continuado e legado/aniversário) e 3 variações curtas de anúncios.",
        "body_text": deriv_3750_text,
        "tags": ["Ganchos", "Curiosity Gap", "Personal Authority", "Quebra de Paradigma", "Empiricus", "Caio Mesquita"]
    },
    {
        "id": 3751,
        "title": "Carrossel: A Metodologia por Trás dos Resultados (12 Slides) & Casos B2B — [Empiricus / Caio Mesquita]",
        "item_type": "carousel",
        "description": "Roteiro de carrossel de 12 slides demonstrando a metodologia por trás dos resultados, acompanhado de duas aplicações práticas completas para Estúdio de Branding e Consultoria Estratégica B2B.",
        "body_text": deriv_3751_text,
        "tags": ["Carrossel", "12 Slides", "Mechanism Selling", "Branding B2B", "Consultoria Estratégica", "Empiricus"]
    },
    {
        "id": 3752,
        "title": "Anúncios: Template Completo Long-Form & Landing Page de Alta Conversão — [Empiricus / Caio Mesquita]",
        "item_type": "ad",
        "description": "Template completo de anúncio long-form com 13 seções na estrutura Empiricus e arquitetura digital de página de vendas com diagramação visual e blocos de demonstração.",
        "body_text": deriv_3752_text,
        "tags": ["Anúncios", "Long-Form", "Landing Page", "Performance Proof", "Product Reveal", "Empiricus"]
    },
    {
        "id": 3753,
        "title": "Oferta: Assinatura Comemorativa 10 Anos, Desafio de Performance & Offer Stacking — [Empiricus / Caio Mesquita]",
        "item_type": "letter",
        "description": "Arquitetura comercial completa da assinatura de 10 anos: empilhamento de produtos, guia para ofertas comemorativas, mecanismos de garantia responsável e estrutura de compromisso contratual de entrega.",
        "body_text": deriv_3753_text,
        "tags": ["Oferta", "Offer Stacking", "Anniversary Offer", "Guarantee Challenge", "Trial Offer", "Empiricus"]
    },
    {
        "id": 3754,
        "title": "Linha Editorial: 8 Pilares de Metodologia, Calendário de 6 Semanas & Sequência de 6 E-mails — [Empiricus / Caio Mesquita]",
        "item_type": "script",
        "description": "Plano editorial e de relacionamento: 12 linhas argumentativas, 8 pilares de conteúdo educativo e autoridade, diretriz editorial, calendário de 6 semanas, régua de 6 e-mails, 10 testes A/B, funil de 8 etapas e checklist completo.",
        "body_text": deriv_3754_text,
        "tags": ["Linha Editorial", "Calendário Editorial", "Email Marketing", "Testes AB", "Funil de Vendas", "Empiricus"]
    }
]

for d in derivatives:
    d_meta = {
        "source_file": "2. Revelada minha carteira pessoal _ Empiricus(1).pdf",
        "parent_item_id": letter_id,
        "framework": common_framework,
        "target_niches": common_target_niches,
        "tags": d["tags"]
    }
    cur.execute("""
        INSERT INTO library_items (
            id, title, item_type, description, original_author, body_text,
            tags, metadata_json, created_at, updated_at
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, NOW(), NOW())
        ON CONFLICT (id) DO UPDATE SET
            title = EXCLUDED.title,
            item_type = EXCLUDED.item_type,
            description = EXCLUDED.description,
            original_author = EXCLUDED.original_author,
            body_text = EXCLUDED.body_text,
            tags = EXCLUDED.tags,
            metadata_json = EXCLUDED.metadata_json,
            updated_at = NOW()
    """, (
        d["id"],
        d["title"],
        d["item_type"],
        d["description"],
        letter_author,
        d["body_text"],
        json.dumps(d["tags"], ensure_ascii=False),
        json.dumps(d_meta, ensure_ascii=False)
    ))
    print(f"Upserted derivative {d['id']} ({d['item_type']}).")

conn.commit()
cur.close()
conn.close()
print("PostgreSQL operations completed successfully.")

# 3. Update JSON Catalogs
catalog_paths = [
    'output/swipefile_catalog.json',
    'frontend/public/data/swipefile_catalog.json'
]

# Build catalog item for Letter 3524
letter_catalog_item = {
    "id": 3524,
    "title": letter_title,
    "category": "Oferta & Assinaturas",
    "source_category": "2. Filtro_ Oferta",
    "item_type": "letter",
    "niche": "Finanças, Investimentos e Assinaturas de Conteúdo",
    "product_type": "Assinatura de Recomendações Financeiras & Portfólio de Alocação de Ativos",
    "offer_type": "Core Offer / Campanha Comemorativa de 10 Anos (10 Anos por 1)",
    "awareness_level": "Solution Aware / Most Aware",
    "framework": common_framework,
    "primary_emotion": "Ambição de Crescimento Patrimonial, Confiança e Desejo de Segurança Financeira",
    "big_idea": letter_meta["big_idea"],
    "hook": letter_meta["hook"],
    "unique_mechanism": letter_meta["unique_mechanism"],
    "key_lessons": key_takeaways_list,
    "tags": letter_tags,
    "author": letter_author,
    "source_file": "2. Revelada minha carteira pessoal _ Empiricus(1).pdf",
    "full_text": f"{letter_title}\n\n{text}",
    "target_niches": common_target_niches
}

# Build derivative catalog items
derivative_catalog_items = []
for d in derivatives:
    derivative_catalog_items.append({
        "id": d["id"],
        "title": d["title"],
        "category": "Derivados & Aplicações",
        "source_category": "2. Filtro_ Oferta",
        "item_type": d["item_type"],
        "niche": "Finanças, Investimentos e Assinaturas de Conteúdo",
        "product_type": "Framework Prático & Ativo de Conversão",
        "offer_type": "Ativo Derivado / Swipefile de Implementação",
        "awareness_level": "Solution Aware / Most Aware",
        "framework": common_framework,
        "primary_emotion": "Ambição de Crescimento Patrimonial, Confiança e Desejo de Segurança Financeira",
        "big_idea": letter_meta["big_idea"],
        "hook": letter_meta["hook"],
        "unique_mechanism": letter_meta["unique_mechanism"],
        "key_lessons": key_takeaways_list,
        "tags": d["tags"],
        "author": letter_author,
        "source_file": "2. Revelada minha carteira pessoal _ Empiricus(1).pdf",
        "full_text": d["body_text"],
        "target_niches": common_target_niches
    })

for cp in catalog_paths:
    with open(cp, 'r', encoding='utf-8') as f:
        cat = json.load(f)
    
    # Replace placeholder at index 120 (or search by title / id / source_file)
    replaced = False
    for i, item in enumerate(cat):
        if item.get('id') == 3524 or item.get('source_file') == '2. Revelada minha carteira pessoal _ Empiricus(1).pdf':
            cat[i] = letter_catalog_item
            replaced = True
            print(f"Replaced entry at index {i} in {cp}")
            break
    
    if not replaced:
        cat.append(letter_catalog_item)
        print(f"Appended letter 3524 to {cp}")
    
    # Remove any pre-existing derivatives with IDs 3750-3754
    cat = [item for item in cat if item.get('id') not in [3750, 3751, 3752, 3753, 3754]]
    # Append derivatives
    cat.extend(derivative_catalog_items)
    
    with open(cp, 'w', encoding='utf-8') as f:
        json.dump(cat, f, indent=2, ensure_ascii=False)
    
    print(f"Successfully updated {cp}. Total items: {len(cat)}")

print("All tasks for Empiricus Carteira completed successfully!")
