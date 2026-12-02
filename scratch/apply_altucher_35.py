import os
import re
import json
import psycopg2
from dotenv import load_dotenv

load_dotenv()

# 1. Read raw text
with open('scratch/altucher_raw.txt', 'r', encoding='utf-8') as f:
    raw_text = f.read()

lines = raw_text.splitlines()

# Trim metadata at end
clean_lines = []
for l in lines:
    if '<ADDITIONAL_METADATA>' in l or '</USER_REQUEST>' in l:
        break
    clean_lines.append(l)

lines = clean_lines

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
def get_topic_range(start_num, end_num=None):
    start_pat = rf'^{start_num}\.\s+'
    end_pat = rf'^{end_num}\.\s+' if end_num else None
    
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
d3760 = get_topic_range(33, 35)

d3761 = get_topic_range(44, 45) + "\n\n" + get_topic_range(39, 40)

d3762 = get_topic_range(43, 44) + "\n\n" + get_topic_range(45, 46) + "\n\n" + get_topic_range(53, 54)

d3763 = get_topic_range(37, 39) + "\n\n" + get_topic_range(40, 43)

d3764 = (
    get_topic_range(32, 33) + "\n\n" +
    get_topic_range(35, 37) + "\n\n" +
    get_topic_range(46, 53) + "\n\n" +
    get_topic_range(54, 55) + "\n\n" +
    get_topic_range(56, 61)
)

print(f"Derivative 3760 (hook): {len(d3760)}")
print(f"Derivative 3761 (carousel): {len(d3761)}")
print(f"Derivative 3762 (ad): {len(d3762)}")
print(f"Derivative 3763 (letter): {len(d3763)}")
print(f"Derivative 3764 (script): {len(d3764)}")

# Structured study fields
actionable_steps = [
    "Estruturar um produto de entrada físico ou tangível (Tripwire Offer) com alta percepção de valor e baixo custo inicial de acesso (ex: modelo Free + Shipping & Handling).",
    "Desenvolver a narrativa pessoal do fundador conectando vulnerabilidade autêntica (falências, depressão, recomeços) a um acervo de métodos proprietários de superação.",
    "Empilhar autoridade por associação (Authority Stacking) ancorando lições práticas e conexões reais com personalidades de alto prestígio do mercado.",
    "Transformar capítulos e ideias do livro em dezenas de fascinadoras (Fascination Bullets) com nomes proprietários memoráveis para abrir lacunas de curiosidade irresistíveis.",
    "Construir pacote de bônus complementares (Bonus Stacking) que expandam a utilidade do tema central em áreas adjacentes essenciais (renda rápida, autonomia, riqueza e inovação).",
    "Acoplar oferta de continuidade com experimentação (Continuity Offer) de 30 dias a uma publicação recorrente (The Altucher Report) com regras de faturamento transparentes.",
    "Implementar funil de 8 etapas (Atração -> Página -> Compra -> Entrega -> Ativação -> Valor -> Continuidade -> Retenção) com régua de onboarding dedicada a reduzir cancelamentos.",
    "Projetar a viabilidade econômica modelando CAC vs. LTV, garantindo que a margem da receita recorrente compense o investimento inicial de aquisição do cliente."
]

key_takeaways = [
    "Tripwire como Máquina de Aquisição: O objetivo de um livro de US$ 4,95 não é o lucro imediato, mas transformar um visitante frio em um comprador qualificado para ofertas de maior valor.",
    "Free + Shipping & Handling Recontextualizado: Cobrar apenas o envio e processamento reduz o atrito psicológico da transação ao reenquadrar a compra como o recebimento de um presente exclusivo.",
    "Fascination Bullets com Mecanismos Nomeados: Batizar conceitos com termos proprietários ('Regra dos Sete', 'Técnica Bruce Lee', 'Equação da Abundância') gera tangibilidade e urgência de leitura.",
    "Bonus Stacking Temático: Bônus eficazes não competem com o produto principal; funcionam como ramificações temáticas diretas que resolvem o 'como aplicar' em diferentes cenários de vida.",
    "Negative Option Billing & Transparência: A continuidade automática (US$ 99/ano após 30 dias de trial) exige comunicação ostensiva para construir um relacionamento de longo prazo sustentável e ético.",
    "Produto-Led Acquisition (O Produto Vende o Próximo): A qualidade do livro e dos bônus é o maior argumento de retenção; um onboarding engajador é fundamental para evitar cancelamentos precoces.",
    "Vulnerabilidade como Ponto de Contato Humano: O contraste entre perdas dramáticas e conquistas multimilionárias humaniza o especialista e torna seus conselhos mais acessíveis e críveis.",
    "Dualidade de Escassez (Estoque Físico vs. Vagas de Bônus): Limitar 412 exemplares e bônus às primeiras 400 pessoas adiciona pressão legítima de ação imediata em campanhas de resposta direta."
]

framework_breakdown = {
    "core_framework": "Tripwire Offer (Free + Shipping) + Authority Stacking + Fascination Bullets + Bonus Stacking + Continuity Ascension Funnel",
    "conversion_flow": "Grande Promessa (Livro Reservado) -> Agitação do Problema (Economia em Mudança) -> Trajetória do Autor (Altos e Baixos) -> Fascinações por Capítulos -> Autoridade Externa (Forbes/Celebridades) -> 4 Bônus Exclusivos -> Trial de 30 Dias (Altucher Report) -> Ancoragem de Valor -> Taxa de Envio US$ 4,95 -> P.S. com Bônus Extra",
    "retention_mechanics": "Assinatura anual de US$ 99 do The Altucher Report acionada após 30 dias de degustação gratuita, sustentada por relatórios mensais de oportunidades de renda e negócios",
    "psychological_drivers": "Desejo de independência financeira, medo de obsolescência profissional, curiosidade sobre os segredos dos ultrarricos, alívio por uma oferta de baixíssimo risco financeiro inicial"
}

target_niches = [
    "Autores, Especialistas e Produtores de Conteúdo Intelectual",
    "Casas de Análise, Newsletters Financeiras e Clubes de Assinatura",
    "Estúdios de Branding, Design Estratégico e Comunicação Visual",
    "Consultorias Empresariais, Treinamentos B2B e Mentorias Executivas",
    "EdTechs, Plataformas de Educação Continuada e Escolas Digitais"
]

study_metadata = {
    "source_file": "5. Best-Selling Author and Multimillionaire James Altucher(1).pdf",
    "author": "James Altucher",
    "library_item_id": 3521,
    "big_idea": "As antigas estruturas de trabalho e geração de renda estão mudando. Para construir uma vida com mais autonomia, você precisa desenvolver novas habilidades, aprender a transformar ideias em oportunidades e assumir o controle do próprio processo de reinvenção.",
    "hook": "Reservei uma cópia do livro mais importante da América em SEU nome... Envie-me seu endereço e enviarei imediatamente seu exemplar GRATUITO de capa dura, em edição limitada, diretamente à sua porta.",
    "unique_mechanism": "Tripwire de Entrada Físico (Reinvent Yourself por US$ 4,95 S&H) + Bonus Stacking (4 relatórios) + Assinatura de Continuidade (The Altucher Report US$ 99/ano)",
    "framework": "Tripwire Offer, Free Book Offer, Shipping and Handling, Authority Stacking, Founder Story, Curiosity Gap, Wealth Promise, Problem Agitation, Specificity, Social Proof, Expert Endorsements, Bonus Stacking, Value Anchoring, Scarcity, Continuity Offer, Negative Option Billing, Risk Reversal, Ascension Funnel",
    "key_takeaways": key_takeaways,
    "actionable_steps": actionable_steps,
    "target_niches": target_niches,
    "framework_breakdown": framework_breakdown
}

# Connect to DB
conn = psycopg2.connect(os.environ.get('DATABASE_URL'))
cur = conn.cursor()

# 1. Update library_items for 3521
primary_title = "James Altucher: Reinvent Yourself — Uma Cópia do Livro Mais Importante da América Foi Reservada em Seu Nome"
primary_author = "James Altucher"
primary_description = "Carta de vendas clássica de resposta direta no formato Free + Shipping: oferta do livro físico de capa dura Reinvent Yourself por US$ 4,95 de frete e processamento, empilhamento de quatro bônus digitais exclusivos e assinatura experimental do The Altucher Report com continuidade anual de US$ 99."
primary_tags = [
    "copywriting", "james-altucher", "reinvent-yourself", "tripwire", 
    "free-plus-shipping", "livro-gratis", "bonus-stacking", 
    "continuity-offer", "estudo-35", "biblioteca-copywriting"
]

# Fetch existing metadata of 3521
cur.execute("SELECT metadata_json FROM library_items WHERE id = 3521")
existing_meta = cur.fetchone()[0] or {}
existing_meta.update({
    "source_file": "5. Best-Selling Author and Multimillionaire James Altucher(1).pdf",
    "author": primary_author,
    "big_idea": study_metadata["big_idea"],
    "hook": study_metadata["hook"],
    "unique_mechanism": study_metadata["unique_mechanism"],
    "unique_mechanism_type": "Tripwire & Continuity Ascension Funnel",
    "big_idea_type": "Reinvenção Pessoal e Nova Economia",
    "awareness_level": "Problem Aware to Solution Aware",
    "framework": framework_breakdown["core_framework"],
    "primary_emotion": "Esperança, Ambição e Desejo de Autonomia",
    "niche": "Negócios, Desenvolvimento Pessoal e Finanças",
    "product_type": "Livro Físico + Pacote de Conteúdo + Assinatura de Newsletter",
    "offer_type": "Free + Shipping (US$ 4,95) com Continuidade Anual (US$ 99)",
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
    WHERE id = 3521
""", (
    primary_title,
    primary_description,
    primary_author,
    m1_text,
    json.dumps(primary_tags, ensure_ascii=False),
    json.dumps(existing_meta, ensure_ascii=False)
))
print("Updated library_items id 3521.")

# 2. Upsert study id 38 for 3521
study_title = "Estudo Estratégico & Engenharia de Aquisição: James Altucher — Reinvent Yourself (Tripwire & Continuity Offer)"
cur.execute("""
    INSERT INTO library_item_studies (
        id, library_item_id, title, study_text, practical_implementation,
        actionable_steps, key_takeaways, framework_breakdown, target_niches,
        metadata_json, created_at, updated_at
    ) VALUES (
        38, 3521, %s, %s, %s,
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
print("Upserted study id 38 for library_item_id 3521.")

# 3. Insert 5 derivative items (3760..3764)
derivatives = [
    {
        "id": 3760,
        "title": "Ganchos: Cinco Variações de Entrada, Reserva Pessoal e Curiosidade & 13 Linhas Argumentativas — [James Altucher]",
        "item_type": "hook",
        "description": "Cinco variações persuasivas de ganchos (Reserva Pessoal, Acúmulo de Valor, Custo da Inação, Trajetória Pessoal, Acesso Inicial) integradas à sequência de 13 argumentos para sustentação de ofertas de entrada.",
        "body_text": d3760,
        "tags": ["Ganchos", "Curiosity Gap", "Tripwire", "Personal Reservation", "James Altucher"]
    },
    {
        "id": 3761,
        "title": "Carrossel: Um Livro Pode Abrir Novas Perspectivas sobre Reinvenção (12 Slides) & Valor Percebido — [James Altucher]",
        "item_type": "carousel",
        "description": "Roteiro completo de carrossel editorial em 12 slides com direção de arte e fotografia, acompanhado do framework das 3 dimensões de construção de valor percebido de um pacote de conhecimento.",
        "body_text": d3761,
        "tags": ["Carrossel", "12 Slides", "Tripwire", "Valor Percebido", "James Altucher"]
    },
    {
        "id": 3762,
        "title": "Anúncios, E-mails & Onboarding: Três Ângulos de Aquisição, Régua de 8 E-mails e Jornada Pós-Venda — [James Altucher]",
        "item_type": "ad",
        "description": "Três modelos de anúncio (História do Autor, Fascination Bullets, Pacote de Entrada), régua completa de 8 e-mails de conversão e a jornada de onboarding de 9 pontos para retenção de assinantes.",
        "body_text": d3762,
        "tags": ["Anúncios", "Email Marketing", "Onboarding", "Tripwire", "Ascension Funnel", "James Altucher"]
    },
    {
        "id": 3763,
        "title": "Oferta: Mecanismo de Entrada Tripwire, Bonus Stacking, Continuidade, Carta de Vendas & Landing Page — [James Altucher]",
        "item_type": "letter",
        "description": "Engenharia comercial de ofertas compostas: estrutura do Tripwire (livro físico + 4 bônus digitais), lógica de complementaridade de bônus, transição para recorrência, template completo de carta longa e landing page.",
        "body_text": d3763,
        "tags": ["Oferta", "Tripwire", "Bonus Stacking", "Continuity Offer", "Landing Page", "James Altucher"]
    },
    {
        "id": 3764,
        "title": "Linha Editorial: 8 Pilares de Reinvenção, Calendário de 6 Semanas, 3 Casos B2B, Modelagem Financeira & 10 Testes — [James Altucher]",
        "item_type": "script",
        "description": "Playbook estratégico de monetização: 8 pilares editoriais, calendário de 6 semanas, 3 aplicações práticas (Estúdio de Branding, Consultoria, EdTech), modelagem financeira CAC vs. LTV, 10 testes A/B, métricas do funil, 15 etapas de implementação e checklist.",
        "body_text": d3764,
        "tags": ["Linha Editorial", "Calendário Editorial", "Modelagem Financeira", "Testes AB", "Playbook", "James Altucher"]
    }
]

for d in derivatives:
    d_meta = {
        "source_file": "5. Best-Selling Author and Multimillionaire James Altucher(1).pdf",
        "parent_item_id": 3521,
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

# Build catalog item for Letter 3521
letter_catalog_item = {
    "id": 3521,
    "title": primary_title,
    "category": "Oferta & Assinaturas",
    "source_category": "2. Filtro_ Oferta",
    "item_type": "letter",
    "niche": "Negócios, Desenvolvimento Pessoal e Finanças",
    "product_type": "Livro Físico + Pacote de Conteúdo + Assinatura de Newsletter",
    "offer_type": "Free + Shipping (US$ 4,95) com Continuidade Anual (US$ 99)",
    "awareness_level": "Problem Aware to Solution Aware",
    "framework": framework_breakdown["core_framework"],
    "primary_emotion": "Esperança, Ambição e Desejo de Autonomia",
    "big_idea": study_metadata["big_idea"],
    "hook": study_metadata["hook"],
    "unique_mechanism": study_metadata["unique_mechanism"],
    "key_lessons": key_takeaways,
    "tags": primary_tags,
    "author": primary_author,
    "source_file": "5. Best-Selling Author and Multimillionaire James Altucher(1).pdf",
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
        "niche": "Negócios, Desenvolvimento Pessoal e Finanças",
        "product_type": "Framework Prático & Ativo de Conversão",
        "offer_type": "Ativo Derivado / Swipefile de Implementação",
        "awareness_level": "Problem Aware to Solution Aware",
        "framework": framework_breakdown["core_framework"],
        "primary_emotion": "Esperança, Ambição e Desejo de Autonomia",
        "big_idea": study_metadata["big_idea"],
        "hook": study_metadata["hook"],
        "unique_mechanism": study_metadata["unique_mechanism"],
        "key_lessons": key_takeaways,
        "tags": d["tags"],
        "author": primary_author,
        "source_file": "5. Best-Selling Author and Multimillionaire James Altucher(1).pdf",
        "full_text": d["body_text"],
        "target_niches": target_niches
    })

for cp in catalog_paths:
    with open(cp, 'r', encoding='utf-8') as f:
        cat = json.load(f)
    
    # Replace placeholder at index 117 (or search by title / id / source_file)
    replaced = False
    for i, item in enumerate(cat):
        if item.get('id') == 3521 or item.get('source_file') == '5. Best-Selling Author and Multimillionaire James Altucher(1).pdf' or (item.get('id') is None and 'Altucher' in item.get('title', '')):
            cat[i] = letter_catalog_item
            replaced = True
            print(f"Replaced entry at index {i} in {cp}")
            break
    
    if not replaced:
        cat.append(letter_catalog_item)
        print(f"Appended letter 3521 to {cp}")
    
    # Remove any pre-existing derivatives with IDs 3760-3764
    cat = [item for item in cat if item.get('id') not in [3760, 3761, 3762, 3763, 3764]]
    # Append derivatives
    cat.extend(derivative_catalog_items)
    
    with open(cp, 'w', encoding='utf-8') as f:
        json.dump(cat, f, indent=2, ensure_ascii=False)
    
    print(f"Successfully updated {cp}. Total items: {len(cat)}")

print("All tasks for James Altucher #35 completed successfully!")
