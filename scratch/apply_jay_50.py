import os
import re
import json
import psycopg2
from dotenv import load_dotenv

load_dotenv()

# 1. Read raw text
with open(r'c:\Users\igorc\OneDrive\Desktop\orion-social-suite\scratch\jay_abraham_50_raw.txt', 'r', encoding='utf-8') as f:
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
t24 = get_topic_range(24, 25)
t31 = get_topic_range(31, 32)
deriv_3745_text = t24 + "\n\n" + t31

t37 = get_topic_range(37, 38)
t38 = get_topic_range(38, 39)
t39 = get_topic_range(39, 40)
t40 = get_topic_range(40, 41)
deriv_3746_text = t37 + "\n\n" + t38 + "\n\n" + t39 + "\n\n" + t40

t34 = get_topic_range(34, 35)
t35 = get_topic_range(35, 36)
t36 = get_topic_range(36, 37)
deriv_3747_text = t34 + "\n\n" + t35 + "\n\n" + t36

t29 = get_topic_range(29, 30)
t30 = get_topic_range(30, 31)
t32 = get_topic_range(32, 33)
t33 = get_topic_range(33, 34)
deriv_3748_text = t29 + "\n\n" + t30 + "\n\n" + t32 + "\n\n" + t33

t25_28 = get_topic_range(25, 29)
t41_44 = get_topic_range(41, 45)
deriv_3749_text = t25_28 + "\n\n" + t41_44

print("Derivatives char counts:")
print("3745 (hook):", len(deriv_3745_text))
print("3746 (carousel):", len(deriv_3746_text))
print("3747 (ad):", len(deriv_3747_text))
print("3748 (letter/offer):", len(deriv_3748_text))
print("3749 (script/editorial):", len(deriv_3749_text))

# Metadata definitions
common_target_niches = [
    "Infoprodutos, Cursos Online e Plataformas de Educação Corporativa",
    "Consultorias Empresariais, Mentorias e Agências de Serviços B2B",
    "Estúdios de Design, Branding e Licenciamento de Ativos Criativos",
    "Empresas de Software, SaaS e Licenças de Uso Descontinuadas",
    "Varejo Especializado, Distribuidoras e Liquidação de Estoque Físico"
]

common_framework = "Name Your Own Price, Dutch Auction, Disarming Approach, Story-Based Selling, Problem-Agitate-Opportunity, Price Anchoring, High Perceived Value, Inventory Liquidation, Win-Win Framing, Reverse Selling, Scarcity, Deadline, Bonus Stacking, Risk Reversal, Bonus Retention, Multiple CTA"

key_takeaways_list = [
    "Name Your Own Price (Autonomia de Decisão): Dar ao comprador a liberdade de propor seu próprio preço altera a dinâmica psicológica — ele deixa de avaliar se o preço é justo e passa a calcular quanto está disposto a oferecer.",
    "Disarming Approach & Story-Based Selling: A campanha não soa como desespero comercial porque Jay apresenta uma justificativa operacional real (estoque de US$ 2,3M esquecido pela Nightingale Conant e custos de armazenagem).",
    "Ancoragem de Preço Expressiva: Os preços de referência históricos (seminários de US$ 5.000, livros de US$ 1.000) constroem um contraste brutal com as propostas mínimas permitidas.",
    "Win-Win Framing & Reverse Selling: 'Não vou tentar vender para você — convença a si mesmo'; o texto enquadra a compra como um favor mútuo que beneficia os dois lados.",
    "Proteção de Margem com Preço Mínimo: O leilão não é um vale-tudo sem controle; existe um preço mínimo calculado para cobrir custos e garantir margem mínima sustentável.",
    "Bonus Stacking Alinhado (CEO Club): Oferece um curso gravado de US$ 1.600 para propostas acima de US$ 400, multiplicando o incentivo e ancorando o ticket médio.",
    "Reversão Extrema de Risco (Bonus Retention): Garantia de 60 dias incondicional permitindo que o cliente mantenha as fitas do bônus mesmo em caso de reembolso.",
    "Múltiplos CTAs e Redução de Fricção: A oferta é solicitada repetidamente e disponibiliza quatro canais simultâneos de participação (web, fax, correio e transportadora)."
]

actionable_steps_list = [
    "Mapear estoques parados, capacidades ociosas ou infoprodutos de catálogo que geram custos ou custo de oportunidade.",
    "Calcular o preço mínimo sustentável de cada item considerando custos variáveis, taxas, impostos e margem mínima.",
    "Construir a narrativa desarmante (Disarming Story) que contextualiza e justifica a liquidação de forma autêntica.",
    "Ancorar o valor histórico e de mercado de cada solução antes de revelar o mecanismo de proposta do cliente.",
    "Adicionar um bônus complementar de alto valor percebido atrelado a uma meta mínima de ticket (ex: compras acima de X).",
    "Formular garantia incondicional de avaliação (30 a 60 dias) para eliminar qualquer barreira de compra em leilão.",
    "Criar landing page de leilão com catálogo transparente de produtos, preços de referência, mínimos e regras de disputa.",
    "Ativar sequência de 7 e-mails com prazo fatal delimitado (dia, horário e fuso) e múltiplos pontos de contato."
]

framework_breakdown_obj = {
    "core_framework": "Name Your Own Price + Disarming Operational Story + Dutch Auction Bidding Engine",
    "conversion_flow": "Problema Operacional Real -> História de Parceria -> Ancoragem de Preço -> Mecanismo de Proposta -> Bônus CEO Club -> Garantia 60 Dias -> Prazo Fatal",
    "retention_mechanics": "Reversão de risco com retenção do bônus para compras qualificadas, gerando lealdade e percepção de ganho absoluto",
    "psychological_drivers": "Autonomia de escolha, senso de oportunidade imperdível (barganha inteligente), reciprocidade pelo favor mútuo e aversão a perder o lote"
}

# 2. Database Connection and Updates
db_url = os.environ.get('DATABASE_URL')
conn = psycopg2.connect(db_url)
cur = conn.cursor()

# Update Letter 3430 in library_items
letter_id = 3430
letter_title = "Jay Abraham's Dutch Auction: Name Your Own Price — A Liquidação de Estoque de US$ 2,3 Milhões (AWAI #50)"
letter_desc = "Campanha histórica da AWAI Direct Mail Hall of Fame por Jay Abraham (páginas 315–321), transformando um problema de estoque milionário da Nightingale Conant em uma oportunidade irresistível de compra por propostas com Name Your Own Price, bônus de US$ 1.600 e garantia com retenção de brinde."
letter_author = "Jay Abraham / Abraham Publishing Group / AWAI Direct Mail Hall of Fame"
letter_tags = [
    "Jay Abraham",
    "AWAI Hall of Fame",
    "Dutch Auction",
    "Name Your Own Price",
    "Disarming Approach",
    "Story-Based Selling",
    "Inventory Liquidation",
    "Price Anchoring",
    "Risk Reversal",
    "Bonus Stacking"
]

letter_meta = {
    "source_file": "38. smpl_HoF_cw_50.pdf",
    "category": "Hall da Fama",
    "source_category": "1. Filtro_ Hall da Fama",
    "item_type": "letter",
    "niche": "Marketing, Vendas, Estratégia Empresarial e Infoprodutos",
    "product_type": "Campanha Digital & Liquidação de Estoque por Leilão / Name Your Own Price",
    "offer_type": "Core Offer / Leilão de Propostas com Preço Mínimo e Reversão de Risco",
    "awareness_level": "Most Aware (Base de Clientes e Seguidores de Jay Abraham)",
    "framework": common_framework,
    "primary_emotion": "Oportunidade Única, Autonomia de Preço e Desejo de Crescimento Empresarial",
    "big_idea": "Uma circunstância inesperada criou a oportunidade de adquirir programas lendários de negócios por um preço definido pelo próprio comprador. O vendedor resolve um problema de armazenagem, enquanto o cliente acessa treinamentos de milhares de dólares por centavos de dólar.",
    "hook": "Um inédito sistema de preço definido por você... um 'Leilão Holandês' de um verdadeiro tesouro dos meus programas de treinamento mais valiosos.",
    "unique_mechanism": "Name Your Own Price + Disarming Story (Problema de Estoque da Nightingale Conant) + Bônus CEO Club de US$ 1.600 + Reversão de Risco com Retenção do Bônus",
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
print("Updated library_items row 3430.")

# Upsert Study 35 in library_item_studies
study_id = 35
study_title = "Estudo Estratégico & Engenharia de Ofertas: Jay Abraham — Dutch Auction & Name Your Own Price (Letter #50)"
study_meta = {
    "source_file": "38. smpl_HoF_cw_50.pdf",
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
print("Upserted library_item_studies row 35.")

# Insert 5 Derivatives into library_items
derivatives = [
    {
        "id": 3745,
        "title": "Ganchos: Name Your Own Price, Abordagem Desarmante & Psicologia de Oferta — [Jay Abraham / Dutch Auction]",
        "item_type": "hook",
        "description": "Cinco variações de gancho para campanhas de precificação participativa (autonomia, problema operacional, ancoragem de preço, bônus e escassez de lote) e 3 modalidades de oferta flexível (preço próprio com mínimo, leilão de propostas e faixas de investimento).",
        "body_text": deriv_3745_text,
        "tags": ["Ganchos", "Name Your Own Price", "Disarming Approach", "Price Anchoring", "Jay Abraham", "Dutch Auction"]
    },
    {
        "id": 3746,
        "title": "Carrossel: Você Escolhe Quanto Deseja Oferecer (12 Slides) & Aplicações — [Jay Abraham / Dutch Auction]",
        "item_type": "carousel",
        "description": "Roteiro completo de carrossel de 12 slides com direção de arte editorial, acompanhado de três aplicações completas para Estúdio de Branding, Plataforma de Cursos/Treinamentos e Consultoria Empresarial.",
        "body_text": deriv_3746_text,
        "tags": ["Carrossel", "12 Slides", "Dutch Auction", "Branding B2B", "Cursos", "Consultoria", "Jay Abraham"]
    },
    {
        "id": 3747,
        "title": "Anúncios: Template Completo, 3 Ângulos de Entrada & Página de Leilão — [Jay Abraham / Dutch Auction]",
        "item_type": "ad",
        "description": "Template completo de anúncio na estrutura Jay Abraham, arquitetura de landing page para leilão com catálogo transparente de produtos e 3 anúncios complementares para teste de tráfego pago.",
        "body_text": deriv_3747_text,
        "tags": ["Anúncios", "Copywriting", "Landing Page", "Leilão", "Oferta Irresistível", "Jay Abraham"]
    },
    {
        "id": 3748,
        "title": "Oferta: Engenharia Dutch Auction, Cálculo de Preço Mínimo & Reversão Extrema — [Jay Abraham / Dutch Auction]",
        "item_type": "letter",
        "description": "Arquitetura da oferta irresistível: fórmula matemática para cálculo de preço mínimo e sustentabilidade, engenharia de bônus complementar de alto valor percebido e template de garantia de 60 dias com retenção de brinde.",
        "body_text": deriv_3748_text,
        "tags": ["Oferta", "Dutch Auction", "Preço Mínimo", "Bonus Stacking", "Reversão de Risco", "Jay Abraham"]
    },
    {
        "id": 3749,
        "title": "Linha Editorial: 8 Pilares de Ofertas, Calendário de 6 Semanas & Sequência de 7 E-mails — [Jay Abraham / Dutch Auction]",
        "item_type": "script",
        "description": "Estratégia editorial contínua: 11 linhas argumentativas, 8 pilares de conteúdo, diretriz editorial, calendário de 6 semanas, régua de automação de 7 e-mails, matriz de testes A/B, plano de 12 etapas e checklist completo.",
        "body_text": deriv_3749_text,
        "tags": ["Linha Editorial", "Calendário Editorial", "Email Marketing", "Testes AB", "Jay Abraham", "Dutch Auction"]
    }
]

for d in derivatives:
    d_meta = {
        "source_file": "38. smpl_HoF_cw_50.pdf",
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

# Build catalog item for Letter 3430
letter_catalog_item = {
    "id": 3430,
    "title": letter_title,
    "category": "Hall da Fama",
    "source_category": "1. Filtro_ Hall da Fama",
    "item_type": "letter",
    "niche": "Marketing, Vendas, Estratégia Empresarial e Infoprodutos",
    "product_type": "Campanha Digital & Liquidação de Estoque por Leilão / Name Your Own Price",
    "offer_type": "Core Offer / Leilão de Propostas com Preço Mínimo e Reversão de Risco",
    "awareness_level": "Most Aware (Base de Clientes e Seguidores de Jay Abraham)",
    "framework": common_framework,
    "primary_emotion": "Oportunidade Única, Autonomia de Preço e Desejo de Crescimento Empresarial",
    "big_idea": letter_meta["big_idea"],
    "hook": letter_meta["hook"],
    "unique_mechanism": letter_meta["unique_mechanism"],
    "key_lessons": key_takeaways_list,
    "tags": letter_tags,
    "author": letter_author,
    "source_file": "38. smpl_HoF_cw_50.pdf",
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
        "source_category": "1. Filtro_ Hall da Fama",
        "item_type": d["item_type"],
        "niche": "Marketing, Vendas, Estratégia Empresarial e Infoprodutos",
        "product_type": "Framework Prático & Ativo de Conversão",
        "offer_type": "Ativo Derivado / Swipefile de Implementação",
        "awareness_level": "Most Aware (Base de Clientes e Seguidores de Jay Abraham)",
        "framework": common_framework,
        "primary_emotion": "Oportunidade Única, Autonomia de Preço e Desejo de Crescimento Empresarial",
        "big_idea": letter_meta["big_idea"],
        "hook": letter_meta["hook"],
        "unique_mechanism": letter_meta["unique_mechanism"],
        "key_lessons": key_takeaways_list,
        "tags": d["tags"],
        "author": letter_author,
        "source_file": "38. smpl_HoF_cw_50.pdf",
        "full_text": d["body_text"],
        "target_niches": common_target_niches
    })

for cp in catalog_paths:
    with open(cp, 'r', encoding='utf-8') as f:
        cat = json.load(f)
    
    # Replace placeholder at index 26 (or search by title / id)
    replaced = False
    for i, item in enumerate(cat):
        if item.get('id') == 3430 or "Carta #50" in item.get('title', ''):
            cat[i] = letter_catalog_item
            replaced = True
            print(f"Replaced placeholder at index {i} in {cp}")
            break
    
    if not replaced:
        cat.append(letter_catalog_item)
        print(f"Appended letter 3430 to {cp}")
    
    # Remove any pre-existing derivatives with IDs 3745-3749
    cat = [item for item in cat if item.get('id') not in [3745, 3746, 3747, 3748, 3749]]
    # Append derivatives
    cat.extend(derivative_catalog_items)
    
    with open(cp, 'w', encoding='utf-8') as f:
        json.dump(cat, f, indent=2, ensure_ascii=False)
    
    print(f"Successfully updated {cp}. Total items: {len(cat)}")

print("All tasks for Jay Abraham 50 completed successfully!")
