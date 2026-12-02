import os
import re
import json
import psycopg2
from dotenv import load_dotenv

load_dotenv()

# 1. Read raw text
with open('scratch/openhouse_raw.txt', 'r', encoding='utf-8') as f:
    raw_text = f.read()

lines = raw_text.splitlines()

# Trim metadata from the end of raw_text if present
clean_lines = []
for l in lines:
    if '<ADDITIONAL_METADATA>' in l or '</USER_REQUEST>' in l:
        break
    clean_lines.append(l)

lines = clean_lines

# Find Module start lines
m1_start = None
m2_start = None
m3_start = None

for i, l in enumerate(lines):
    if 'MÓDULO 1 — TRANSCRIÇÃO' in l:
        m1_start = i
    elif 'MÓDULO 2 — DEBRIEFING' in l:
        m2_start = i
    elif 'MÓDULO 3 — EXTRAÇÃO' in l:
        m3_start = i

print(f"Indices: M1={m1_start}, M2={m2_start}, M3={m3_start}, Total Lines={len(lines)}")

m1_text = "\n".join(lines[m1_start:m2_start]).strip()
m2_text = "\n".join(lines[m2_start:m3_start]).strip()
m3_text = "\n".join(lines[m3_start:]).strip()

print(f"M1 len: {len(m1_text)}")
print(f"M2 len: {len(m2_text)}")
print(f"M3 len: {len(m3_text)}")

# Helper to slice topics in M3
def get_topic_range(start_topic_num, end_topic_num=None):
    start_pat = rf'^{start_topic_num}\.\s+'
    end_pat = rf'^{end_topic_num}\.\s+' if end_topic_num else None
    
    in_range = False
    collected = []
    
    for l in lines[m3_start:]:
        if re.match(start_pat, l.strip()):
            in_range = True
        elif end_pat and re.match(end_pat, l.strip()):
            break
        
        if in_range:
            collected.append(l)
            
    return "\n".join(collected).strip()

# Derivatives
t32 = get_topic_range(32, 33)
t33 = get_topic_range(33, 34)
d3755 = t32 + "\n\n" + t33

t43 = get_topic_range(43, 44)
t38 = get_topic_range(38, 39)
d3756 = t43 + "\n\n" + t38

t42 = get_topic_range(42, 43)
t44 = get_topic_range(44, 45)
d3757 = t42 + "\n\n" + t44

t36 = get_topic_range(36, 37)
t37 = get_topic_range(37, 38)
t39 = get_topic_range(39, 40)
t40 = get_topic_range(40, 41)
t41 = get_topic_range(41, 42)
d3758 = t36 + "\n\n" + t37 + "\n\n" + t39 + "\n\n" + t40 + "\n\n" + t41

t31 = get_topic_range(31, 32)
t34 = get_topic_range(34, 35)
t35 = get_topic_range(35, 36)
t45_47 = get_topic_range(45, 48)
t48_53 = get_topic_range(48, 54)
t55 = get_topic_range(55, 56)
d3759 = t31 + "\n\n" + t34 + "\n\n" + t35 + "\n\n" + t45_47 + "\n\n" + t48_53 + "\n\n" + t55

print(f"Derivative 3755 (hook): {len(d3755)}")
print(f"Derivative 3756 (carousel): {len(d3756)}")
print(f"Derivative 3757 (ad): {len(d3757)}")
print(f"Derivative 3758 (letter): {len(d3758)}")
print(f"Derivative 3759 (script): {len(d3759)}")

# Structured study fields
actionable_steps = [
    "Estruturar o conceito de Open House / Acesso Temporário vinculando a experimentação a uma oportunidade comemorativa ou institucional legítima.",
    "Desenvolver analogia de alto valor percebido (ex: test-drive de supercarros, resorts ou alta gastronomia) para tangibilizar o valor de uma biblioteca digital abstrata.",
    "Expor a amplitude completa do portfólio dividindo os produtos em categorias claras (Essenciais vs. Premium) para gerar curiosidade de exploração e potencializar cross-selling.",
    "Estabelecer autoridade do porta-voz/fundador demonstrando comprometimento pessoal inequívoco (Skin in the Game — todo o patrimônio alocado na estratégia).",
    "Combinar dois horizontes temporais complementares: acesso ultrarrápido ao acervo completo (48h) + período prolongado de experimentação da solução principal (20 dias).",
    "Implementar Cláusula de Confiança registrada com reversão total de risco (reembolso de 100%) e regras operacionais de cancelamento claras e automatizadas.",
    "Construir funil guiado de 5 etapas (Boas-vindas -> Portfólio -> Metodologia -> Experiência -> Continuidade) para evitar paralisia de escolha por excesso de conteúdo.",
    "Ativar lista de espera estratégica (Waitlist CTA) antes da abertura para calibrar demanda operacional, gerar urgência e antecipação."
]

key_takeaways = [
    "Open House / Product Sampling como Mecanismo de Aquisição: Em vez de insistir que o cliente compre o desconhecido, a empresa abre suas portas para que o próprio valor da estrutura realize a venda.",
    "Analogia de Luxo como Ponte de Valor: A metáfora de dirigir Ferrari, Audi e Porsche em um único fim de semana traduz o benefício abstrato de um acervo financeiro para o imaginário de consumo aspiracional.",
    "Product Portfolio Exposure e Cross-Selling Orgânico: Ao listar abertamente mais de 20 relatórios essenciais e premium, o produto principal deixa de parecer isolado e ganha a robustez de um ecossistema editorial.",
    "Skin in the Game como Credibilidade Definitiva: Felipe Miranda coloca seu próprio patrimônio e o nome da empresa em risco, criando alinhamento direto de interesses ('recomendo aplicações como se fossem as minhas, pois de fato são').",
    "Arquitetura de Tempo Duplo (48h vs. 20 dias): A janela curta de 48h desperta curiosidade e urgência para exploração do acervo, enquanto os 20 dias de trial da Carteira reduzem a fricção de decisão da anuidade.",
    "Âncora de R$ 40 mil vs. Parcela de R$ 232: O contraste entre o valor anunciado do acervo completo e a anuidade parcelada em 12x R$ 232 faz o investimento parecer desproporcionalmente acessível.",
    "Cláusula de Confiança Registrada em Cartório: Eleva a garantia padrão de reembolso a um patamar formal e solene, com limites explícitos (até 3 cancelamentos em 12 meses) para proteger a sustentabilidade da oferta.",
    "Jornada Guiada contra o Excesso de Opções (Choice Overload): O sucesso do Open House exige curadoria e rotas sugeridas de navegação, transformando um mar de relatórios em uma trilha clara de degustação e conversão."
]

framework_breakdown = {
    "core_framework": "Open House Marketing + Product Sampling + Experience Marketing + Portfolio Exposure + Skin in the Game + Double Time Horizon + Cartorial Guarantee",
    "conversion_flow": "Analogia de Alto Luxo -> Acesso Irrestrito por 48h -> Rentabilidade Histórica -> Quebra de Complexidade ('Você não precisa ser expert') -> Autoridade Pessoal e Skin in the Game -> Detalhamento da Alocação -> Prova Social Distribuída -> Ancoragem de R$ 40 mil -> Oferta Carteira Anual + 48h Acervo -> Cláusula de Confiança 100% -> Waitlist CTA",
    "retention_mechanics": "Assinatura anual da Carteira Empiricus com relatórios mensais, acompanhamento semanal e vídeos de alocação, sustentada por descoberta de produtos premium que alimentam futuros upgrades",
    "psychological_drivers": "Curiosidade pelo acervo proibido/fechado, desejo de liberdade e acesso privilegiado (status de VIP), alívio pela redução de risco da garantia, confiança no comprometimento pessoal do estrategista"
}

target_niches = [
    "Casas de Análise Financeira, Research e Assinaturas de Conteúdo",
    "Estúdios de Branding, Design Estratégico e Identidade Visual",
    "Consultorias Estratégicas, Mentorias Executivas e Negócios B2B",
    "Plataformas de Educação Continuada, Escolas Online e EdTechs",
    "Comunidades de Negócios, Clubes de Membros e Softwares SaaS"
]

study_metadata = {
    "source_file": "4. OPEN HOUSE Tenha a Empiricus a sua disposição por 48 horas.pdf",
    "author": "Felipe Miranda / Empiricus Research",
    "library_item_id": 3522,
    "big_idea": "Antes de decidir qual solução contratar, você pode conhecer a estrutura completa da empresa, explorar diferentes produtos e descobrir aquilo que realmente corresponde às suas necessidades.",
    "hook": "Imagine que você tivesse um passaporte para andar, de graça, em qualquer carro que desejasse por dois dias. Ferrari de manhã, Audi no almoço, Porsche à noite... Hoje temos algo tão bom quanto para lhe oferecer.",
    "unique_mechanism": "Open House de 48 Horas (Degustação de Acervo de R$ 40 mil) + Cláusula de Confiança Registrada em Cartório (20 dias)",
    "framework": "Open House Marketing, Product Sampling, Experience Marketing, Curiosity Gap, Product Portfolio Exposure, Anniversary Marketing, Performance Proof, Competitive Contrast, Voice of Customer, Simplification, Founder Authority, Transparency Selling, Cross-Selling, Risk Reversal, Waitlist CTA",
    "key_takeaways": key_takeaways,
    "actionable_steps": actionable_steps,
    "target_niches": target_niches,
    "framework_breakdown": framework_breakdown
}

# Connect to DB
conn = psycopg2.connect(os.environ.get('DATABASE_URL'))
cur = conn.cursor()

# 1. Update library_items for 3522
primary_title = "Empiricus: Open House — Tenha a Empiricus à sua Disposição por 48 Horas (Felipe Miranda)"
primary_author = "Felipe Miranda / Empiricus Research"
primary_description = "Carta de vendas e campanha de aniversário de 3 anos da Carteira Empiricus utilizando a mecânica de Open House: acesso temporário por 48 horas ao acervo completo de relatórios da publicadora, Cláusula de Confiança de 20 dias e assinatura anual promocional."
primary_tags = [
    "copywriting", "empiricus", "open-house", "felipe-miranda", 
    "carteira-empiricus", "degustacao", "product-sampling", 
    "clausula-de-confianca", "estudo-34", "biblioteca-copywriting"
]

# Fetch existing metadata of 3522
cur.execute("SELECT metadata_json FROM library_items WHERE id = 3522")
existing_meta = cur.fetchone()[0] or {}
existing_meta.update({
    "source_file": "4. OPEN HOUSE Tenha a Empiricus a sua disposição por 48 horas.pdf",
    "author": primary_author,
    "big_idea": study_metadata["big_idea"],
    "hook": study_metadata["hook"],
    "unique_mechanism": study_metadata["unique_mechanism"],
    "unique_mechanism_type": "Product Sampling & Experience Marketing",
    "big_idea_type": "Acesso Privilegiado e Transparência Radical",
    "awareness_level": "Problem Aware to Most Aware",
    "framework": framework_breakdown["core_framework"],
    "primary_emotion": "Curiosidade, Ambição e Segurança",
    "niche": "Finanças, Investimentos e Educação Financeira",
    "product_type": "Assinatura de Conteúdo Financeiro (Carteira Empiricus)",
    "offer_type": "Degustação / Open House com Anuidade Promocional",
    "key_lessons": key_takeaways
})

cur.execute("""
    UPDATE library_items
    SET title = %s,
        description = %s,
        original_author = %s,
        body_text = %s,
        tags = %s,
        metadata_json = %s,
        updated_at = NOW()
    WHERE id = 3522
""", (
    primary_title,
    primary_description,
    primary_author,
    m1_text,
    json.dumps(primary_tags, ensure_ascii=False),
    json.dumps(existing_meta, ensure_ascii=False)
))
print("Updated library_items id 3522.")

# 2. Upsert study id 37 for 3522
study_title = "Estudo Estratégico & Engenharia de Product Sampling: Empiricus — Open House (Tenha a Empiricus à sua Disposição por 48 Horas)"
cur.execute("""
    INSERT INTO library_item_studies (
        id, library_item_id, title, study_text, practical_implementation,
        actionable_steps, key_takeaways, framework_breakdown, target_niches,
        metadata_json, created_at, updated_at
    ) VALUES (
        37, 3522, %s, %s, %s,
        %s, %s, %s, %s,
        %s, NOW(), NOW()
    )
    ON CONFLICT (id) DO UPDATE SET
        library_item_id = EXCLUDED.library_item_id,
        title = EXCLUDED.title,
        study_text = EXCLUDED.study_text,
        practical_implementation = EXCLUDED.practical_implementation,
        actionable_steps = EXCLUDED.actionable_steps,
        key_takeaways = EXCLUDED.key_takeaways,
        framework_breakdown = EXCLUDED.framework_breakdown,
        target_niches = EXCLUDED.target_niches,
        metadata_json = EXCLUDED.metadata_json,
        updated_at = NOW();
""", (
    study_title, m2_text, m3_text,
    json.dumps(actionable_steps, ensure_ascii=False),
    json.dumps(key_takeaways, ensure_ascii=False),
    json.dumps(framework_breakdown, ensure_ascii=False),
    json.dumps(target_niches, ensure_ascii=False),
    json.dumps(study_metadata, ensure_ascii=False)
))
print("Upserted study id 37 for library_item_id 3522.")

# 3. Insert 5 derivative items (3755..3759)
derivatives = [
    {
        "id": 3755,
        "title": "Ganchos: Cinco Variações de Acesso, Curiosidade e Degustação (Open House) & 12 Linhas Argumentativas — [Empiricus / Felipe Miranda]",
        "item_type": "hook",
        "description": "Cinco variações estratégicas de ganchos (Open House + Transparência, Acesso + Curiosidade, Trial + Reversão de Risco, Portfólio Amplo, Acesso aos Bastidores) e a sequência de 12 argumentos de sustentação comercial.",
        "body_text": d3755,
        "tags": ["Ganchos", "Curiosity Gap", "Open House", "Product Sampling", "Empiricus", "Felipe Miranda"]
    },
    {
        "id": 3756,
        "title": "Carrossel: Abrimos as Portas para Você Conhecer Nossa Estrutura (12 Slides) & Arquitetura de Experiência — [Empiricus / Felipe Miranda]",
        "item_type": "carousel",
        "description": "Roteiro completo de carrossel institucional em 12 slides com direção de arte e layout visual, acompanhado da jornada estruturada de experiência de um Open House de Marca.",
        "body_text": d3756,
        "tags": ["Carrossel", "12 Slides", "Open House", "Branding B2B", "Brand Experience", "Empiricus"]
    },
    {
        "id": 3757,
        "title": "Anúncios & E-mails: Três Ângulos de Aquisição e Régua de 6 E-mails para Condução do Open House — [Empiricus / Felipe Miranda]",
        "item_type": "ad",
        "description": "Três variações de copy de anúncio (Acesso Privilegiado, Transparência & Descoberta, Portfólio Completo) integradas à sequência completa de 6 e-mails de aquisição, engajamento e conversão de Open House.",
        "body_text": d3757,
        "tags": ["Anúncios", "Email Marketing", "Open House", "Experience Marketing", "Direct Response", "Empiricus"]
    },
    {
        "id": 3758,
        "title": "Oferta: Mecanismo de Oferta, Três Modalidades de Open House, Cláusula de Confiança & Landing Page — [Empiricus / Felipe Miranda]",
        "item_type": "letter",
        "description": "Engenharia de oferta comercial: sete componentes de um Open House, três modalidades (Gratuito, Vinculado, Guiado), template de Cláusula de Confiança, campanha completa e arquitetura de landing page guiada.",
        "body_text": d3758,
        "tags": ["Oferta", "Offer Stacking", "Garantia", "Landing Page", "Cláusula de Confiança", "Empiricus"]
    },
    {
        "id": 3759,
        "title": "Linha Editorial: 8 Pilares de Descoberta, Calendário de 6 Semanas, 3 Aplicações B2B, 10 Testes A/B & Checklist — [Empiricus / Felipe Miranda]",
        "item_type": "script",
        "description": "Playbook estratégico de aquisição: 8 pilares editoriais, calendário de 6 semanas, 3 casos aplicados (Estúdio de Branding, Consultoria Estratégica, Plataforma de Educação), matriz de 10 objeções, funil de 8 etapas, 10 testes A/B, plano em 12 passos e os 15 mecanismos da biblioteca.",
        "body_text": d3759,
        "tags": ["Linha Editorial", "Calendário Editorial", "Playbook", "Testes AB", "Funil de Aquisição", "Empiricus"]
    }
]

for d in derivatives:
    d_meta = {
        "source_file": "4. OPEN HOUSE Tenha a Empiricus a sua disposição por 48 horas.pdf",
        "parent_item_id": 3522,
        "framework": framework_breakdown["core_framework"],
        "target_niches": target_niches,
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
            updated_at = NOW();
    """, (
        d["id"],
        d["title"],
        d["item_type"],
        d["description"],
        primary_author,
        d["body_text"],
        json.dumps(d["tags"], ensure_ascii=False),
        json.dumps(d_meta, ensure_ascii=False)
    ))
    print(f"Upserted derivative {d['id']} ({d['item_type']}).")

conn.commit()
cur.close()
conn.close()
print("PostgreSQL operations completed successfully.")

# 4. Update JSON Catalogs
catalog_paths = [
    'output/swipefile_catalog.json',
    'frontend/public/data/swipefile_catalog.json'
]

# Build catalog item for Letter 3522
letter_catalog_item = {
    "id": 3522,
    "title": primary_title,
    "category": "Oferta & Assinaturas",
    "source_category": "2. Filtro_ Oferta",
    "item_type": "letter",
    "niche": "Finanças, Investimentos e Educação Financeira",
    "product_type": "Assinatura de Conteúdo Financeiro (Carteira Empiricus)",
    "offer_type": "Degustação / Open House com Anuidade Promocional",
    "awareness_level": "Problem Aware to Most Aware",
    "framework": framework_breakdown["core_framework"],
    "primary_emotion": "Curiosidade, Ambição e Segurança",
    "big_idea": study_metadata["big_idea"],
    "hook": study_metadata["hook"],
    "unique_mechanism": study_metadata["unique_mechanism"],
    "key_lessons": key_takeaways,
    "tags": primary_tags,
    "author": primary_author,
    "source_file": "4. OPEN HOUSE Tenha a Empiricus a sua disposição por 48 horas.pdf",
    "full_text": f"{primary_title}\n\n{raw_text}",
    "target_niches": target_niches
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
        "niche": "Finanças, Investimentos e Educação Financeira",
        "product_type": "Framework Prático & Ativo de Conversão",
        "offer_type": "Ativo Derivado / Swipefile de Implementação",
        "awareness_level": "Problem Aware to Most Aware",
        "framework": framework_breakdown["core_framework"],
        "primary_emotion": "Curiosidade, Ambição e Segurança",
        "big_idea": study_metadata["big_idea"],
        "hook": study_metadata["hook"],
        "unique_mechanism": study_metadata["unique_mechanism"],
        "key_lessons": key_takeaways,
        "tags": d["tags"],
        "author": primary_author,
        "source_file": "4. OPEN HOUSE Tenha a Empiricus a sua disposição por 48 horas.pdf",
        "full_text": d["body_text"],
        "target_niches": target_niches
    })

for cp in catalog_paths:
    with open(cp, 'r', encoding='utf-8') as f:
        cat = json.load(f)
    
    # Replace placeholder at index 118 (or search by title / id / source_file)
    replaced = False
    for i, item in enumerate(cat):
        if item.get('id') == 3522 or item.get('source_file') == '4. OPEN HOUSE Tenha a Empiricus a sua disposição por 48 horas.pdf' or (item.get('id') is None and 'Open House' in item.get('title', '')):
            cat[i] = letter_catalog_item
            replaced = True
            print(f"Replaced entry at index {i} in {cp}")
            break
    
    if not replaced:
        cat.append(letter_catalog_item)
        print(f"Appended letter 3522 to {cp}")
    
    # Remove any pre-existing derivatives with IDs 3755-3759
    cat = [item for item in cat if item.get('id') not in [3755, 3756, 3757, 3758, 3759]]
    # Append derivatives
    cat.extend(derivative_catalog_items)
    
    with open(cp, 'w', encoding='utf-8') as f:
        json.dump(cat, f, indent=2, ensure_ascii=False)
    
    print(f"Successfully updated {cp}. Total items: {len(cat)}")

print("All tasks for Open House #34 completed successfully!")
