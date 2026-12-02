import json
import sys
import psycopg2
from dotenv import load_dotenv
import os

load_dotenv()

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

# 1. Read Raw Text
with open('scratch/rollsroyce_43_raw.txt', 'r', encoding='utf-8') as f:
    raw_text = f.read()

# Strip any wrapper
if "</USER_REQUEST>" in raw_text:
    raw_text = raw_text.replace("</USER_REQUEST>", "").strip()
if "<USER_REQUEST>" in raw_text:
    pos_req = raw_text.find("ROLLS-ROYCE LETTER #43")
    if pos_req != -1:
        raw_text = raw_text[pos_req:].strip()

pos_mod1 = raw_text.find("MÓDULO 1 — TRANSCRIÇÃO INTEGRAL TRADUZIDA")
pos_mod2 = raw_text.find("MÓDULO 2 — DEBRIEFING E ANÁLISE ESTRATÉGICA")
pos_mod3 = raw_text.find("MÓDULO 3 — EXTRAÇÃO E IMPLEMENTAÇÃO ESTRATÉGICA")

assert pos_mod1 != -1 and pos_mod2 != -1 and pos_mod3 != -1, "Module headers not found!"

intro_text = raw_text[:pos_mod1].strip()
mod1_text = raw_text[pos_mod1:pos_mod2].strip()
if mod1_text.endswith("35. smpl_HoF_cw_43.pdf"):
    mod1_text = mod1_text[:-len("35. smpl_HoF_cw_43.pdf")].strip()

mod2_text = raw_text[pos_mod2:pos_mod3].strip()
mod3_text = raw_text[pos_mod3:].strip()

print(f"Intro length: {len(intro_text)} chars")
print(f"Módulo 1 length: {len(mod1_text)} chars")
print(f"Módulo 2 length: {len(mod2_text)} chars")
print(f"Módulo 3 length: {len(mod3_text)} chars")

letter_full_body = f"{intro_text}\n\n{mod1_text}"

# Section helper for Modulo 3
def extract_section(start_kw, end_kw=None):
    p1 = mod3_text.find(start_kw)
    if p1 == -1:
        raise ValueError(f"Section start not found: {start_kw}")
    if end_kw:
        p2 = mod3_text.find(end_kw, p1)
        if p2 == -1:
            raise ValueError(f"Section end not found: {end_kw}")
        return mod3_text[p1:p2].strip()
    return mod3_text[p1:].strip()

# Derivatives text assembly
# 1. Ganchos: Tópico 25 + Tópico 39 (Biblioteca de Evidências)
deriv_hook_t25 = extract_section("25. Cinco variações de gancho", "26. Linhas argumentativas")
deriv_hook_t39 = extract_section("39. Biblioteca de evidências — como encontrar os detalhes que merecem ser anunciados", "40. Testes A/B")

deriv_hook_body = (
    "# Ganchos Estratégicos: O Benefício Implícito & O Trabalho Invisível\n"
    "**Inspiração Histórica:** David Ogilvy – Rolls-Royce Silver Cloud (AWAI Direct Mail Hall of Fame, pág. 264)\n"
    "**Mecanismo Persuasivo:** Implied Benefit (Benefício Implícito), TLC Payoff & Fact-Based Hook\n\n"
    f"{deriv_hook_t25}\n\n"
    "## Biblioteca de Evidências: Os 10 Campos de Pesquisa de Produto\n\n"
    f"{deriv_hook_t39}"
)

# 2. Carrosséis: Tópico 34 (Template 12 slides) + Tópico 35 (Branding) + Tópico 36 (Arquitetura)
deriv_car_t34 = extract_section("34. Template de carrossel completo — 12 slides", "35. Aplicação completa")
deriv_car_t35_sub = extract_section("35.5. Os dezenove argumentos adaptados ao branding", "35.6. Anúncio completo para o estúdio")
deriv_car_t36_sub = extract_section("36.2. Os pequenos argumentos", "36.3. Anúncio completo")

deriv_carousel_body = (
    "# Estruturas de Carrossel de Alta Retenção: A Qualidade Está nos Detalhes (12 Slides)\n"
    "**Inspiração Histórica:** David Ogilvy – Rolls-Royce Letter #43\n\n"
    f"{deriv_car_t34}\n\n"
    "## Desdobramento de Evidências para Carrossel de Branding B2B\n\n"
    f"{deriv_car_t35_sub}\n\n"
    "## Desdobramento de Evidências para Carrossel de Arquitetura & Interiores\n\n"
    f"{deriv_car_t36_sub}"
)

# 3. Anúncios: Tópicos 32, 33 + Anúncios preenchidos de Branding (35.6) e Arquitetura (36.3)
deriv_ad_t32_33 = extract_section("32. Template completo de anúncio — estrutura Rolls-Royce", "34. Template de carrossel completo")
deriv_ad_t35_6 = extract_section("35.6. Anúncio completo para o estúdio", "35.7. Por que esse anúncio segue a lógica de Ogilvy?")
deriv_ad_t36_3 = extract_section("36.3. Anúncio completo", "37. Como adaptar a estrutura")

deriv_ad_body = (
    "# Conjunto de Anúncios de Resposta Direta & Space Ad Factual\n"
    "**Inspiração Histórica:** David Ogilvy – Rolls-Royce Letter #43\n\n"
    f"{deriv_ad_t32_33}\n\n"
    "## Anúncio Aplicado: Estúdio de Branding Estratégico\n\n"
    f"{deriv_ad_t35_6}\n\n"
    "## Anúncio Aplicado: Escritório de Arquitetura e Design de Interiores\n\n"
    f"{deriv_ad_t36_3}"
)

# 4. Oferta: Tópicos 30, 31 + Tópicos 37 e 38 (Matriz de Objeções)
deriv_off_t30_31 = extract_section("30. Mecanismo de oferta — como a Rolls-Royce estrutura a decisão de compra", "32. Template completo de anúncio")
deriv_off_t37_38 = extract_section("37. Como adaptar a estrutura a outros segmentos", "39. Biblioteca de evidências")

deriv_offer_body = (
    "# Arquitetura de Oferta: Justificativa de Preço Premium, Garantia & Matriz de Objeções Factuais\n"
    "**Inspiração Histórica:** David Ogilvy – Rolls-Royce Letter #43\n\n"
    f"{deriv_off_t30_31}\n\n"
    f"{deriv_off_t37_38}"
)

# 5. Linha Editorial: Tópicos 26 a 29 + Tópicos 40 a 42
deriv_ed_t26_29 = extract_section("26. Linhas argumentativas — os dez argumentos que estruturam a venda", "30. Mecanismo de oferta")
deriv_ed_t40_42 = extract_section("40. Testes A/B — como descobrir qual prova aumenta a percepção de valor", "43. O que devemos extrair")

deriv_script_body = (
    "# Linha Editorial Estratégica em 8 Pilares, Calendário de 6 Semanas & Processo TLC\n"
    "**Inspiração Histórica:** David Ogilvy – Rolls-Royce Letter #43\n\n"
    f"{deriv_ed_t26_29}\n\n"
    f"{deriv_ed_t40_42}"
)

print(f"Derivative Hook length: {len(deriv_hook_body)} chars")
print(f"Derivative Carousel length: {len(deriv_carousel_body)} chars")
print(f"Derivative Ad length: {len(deriv_ad_body)} chars")
print(f"Derivative Offer length: {len(deriv_offer_body)} chars")
print(f"Derivative Script length: {len(deriv_script_body)} chars")

target_niches = [
    "Estúdios de Branding, Design Estratégico e Identidade Visual B2B",
    "Escritórios de Arquitetura, Urbanismo e Design de Interiores",
    "Marcas de Luxo, Produtos Premium, Artesanais e Alta Joalheria",
    "Consultorias Empresariais, Gestão e Serviços Profissionais Especializados",
    "Hotelaria de Experiência, Gastronomia e Empreendimentos Exclusivos"
]

common_framework = "Product Research, Implied Benefit, Fact Stacking, TLC Payoff, Feature-to-Benefit Translation & Premium Value Justification"

# Database Operations
conn = psycopg2.connect(os.getenv("DATABASE_URL"))
cur = conn.cursor()

# 1. Update library_items row for Letter #43 (ID: 3425)
letter_title = "Rolls-Royce Letter #43: O Anúncio de David Ogilvy (At 60 Miles an Hour...)"
letter_author = "David Ogilvy / Ogilvy & Mather / Rolls-Royce / AWAI Direct Mail Hall of Fame"
letter_desc = (
    "Anúncio clássico de página inteira (Space Ad) de David Ogilvy para o Rolls-Royce Silver Cloud (AWAI Direct Mail Hall of Fame, página 264). "
    "Uma obra-prima de benefício implícito (Implied Benefit), pesquisa profunda de produto e valorização do cuidado extremo (TLC Payoff) através de 19 argumentos factuais e técnicos."
)
letter_tags = [
    "Rolls-Royce",
    "David Ogilvy",
    "AWAI Hall of Fame",
    "Space Ad",
    "Benefício Implícito",
    "Product Research",
    "TLC Payoff",
    "Fact Stacking",
    "Engenharia e Luxo",
    "Posicionamento Premium"
]
letter_metadata = {
    "source_file": "35. smpl_HoF_cw_43.pdf",
    "format": "Space Ad (Anúncio Impresso de Página Inteira)",
    "pages": "264",
    "product_type": "Automóvel de Luxo (Rolls-Royce Silver Cloud)",
    "framework": common_framework,
    "target_niches": target_niches,
    "word_count": len(letter_full_body.split()),
    "unique_mechanism": "Implied Benefit (Benefício Implícito) & TLC Payoff (Tender Loving Care)",
    "primary_emotion": "Admiração, Desejo de Excelência e Confiança Racional"
}

cur.execute("""
    UPDATE library_items
    SET title = %s,
        original_author = %s,
        description = %s,
        body_text = %s,
        tags = %s,
        metadata_json = %s,
        updated_at = NOW()
    WHERE id = 3425;
""", (
    letter_title,
    letter_author,
    letter_desc,
    letter_full_body,
    json.dumps(letter_tags, ensure_ascii=False),
    json.dumps(letter_metadata, ensure_ascii=False)
))
print("Updated library_items row 3425.")

# 2. Upsert study in library_item_studies
key_takeaways = [
    "Product Research como Fonte de Criatividade: Ogilvy passou 3 semanas estudando o veículo antes de redigir; a Big Idea nasceu da investigação de dados reais de engenharia, não de brainstorming vazio.",
    "Implied Benefit (Benefício Implícito): A 60 mph, o relógio elétrico é o som mais alto. O texto não diz que o carro é silencioso ou luxuoso; apresenta um fato concreto para que o leitor deduza a superioridade por conta própria.",
    "TLC Payoff (Tender Loving Care): O trabalho invisível de fabricação (7 horas de teste de motor, 1 semana de inspeção com estetoscópio, 14 camadas de acabamento) justifica racionalmente o alto investimento.",
    "No Hot Air & Fact-Based Copywriting: Substituição de adjetivos vagos ('maravilhoso', 'extraordinário') por fatos técnicos, medidas, números e testes que transmitem credibilidade inatacável.",
    "Sensory Imagery: A headline transporta o leitor para o interior do carro em velocidade, permitindo-lhe experimentar mentalmente o silêncio, a paz e a suavidade da condução.",
    "Feature-to-Benefit Translation: Cada característica mecânica (três silenciadores, 1.360 fios no desembaçador, amortecedores ajustáveis) é convertida em benefício funcional e conforto percebido.",
    "Alternative Offer (A Opção Bentley): Item 19 oferece o Bentley por US$ 500 a menos para compradores que desejam a mesma engenharia mas preferem discrição e menos ostentação social.",
    "Pricing & Contextualização: Preço explícito (US$ 13.550 FOB) apresentado somente após o valor ter sido amplamente demonstrado, associado a convite para test-drive presencial na concessionária."
]

actionable_steps = [
    "Mapear o inventário completo de evidências do produto (10 campos de pesquisa: produto, materiais, preparação, precisão, verificações, continuidade).",
    "Identificar o fato mais surpreendente e contra-intuitivo para construir a headline de benefício implícito.",
    "Elaborar a subheadline que sintetiza a filosofia de processo e engenharia por trás do resultado final.",
    "Estruturar o corpo do texto em Fact Stacking agrupando argumentos por categorias de valor (qualidade, controle, conforto, segurança).",
    "Tornar o trabalho invisível (TLC Payoff) visível ao público com números auditáveis e processos detalhados.",
    "Antecipar objeções complexas através de soluções de projeto e opções alternativas (efeito Bentley).",
    "Ativar linha editorial em 8 pilares demonstrando bastidores técnicos, materiais, testes e critérios de revisão.",
    "Executar testes A/B comparando abordagens factuais vs adjetivadas e medir impacto no valor percebido e na taxa de fechamento."
]

framework_breakdown = {
    "core_framework": "Product Research + Implied Benefit + Fact Stacking + TLC Payoff",
    "rhetorical_strategy": "Substituição de adjetivos promocionais por fatos verificáveis que induzem a conclusão de excelência",
    "evidence_matrix": [
        "19 Technical & Process Arguments",
        "Jet Engine Corporate Proof",
        "3-Year Warranty & Periodic Inspection"
    ],
    "objection_handling": "Inclusão de facilidade de condução sem chofer, garantia estendida e opção Bentley para compradores discretos"
}

study_title = "Estudo Estratégico & Engenharia Persuasiva: David Ogilvy – Rolls-Royce Silver Cloud (Letter #43)"
study_metadata = {
    "source_file": "35. smpl_HoF_cw_43.pdf",
    "pages": "264",
    "study_number": 29,
    "framework": common_framework,
    "topics_covered": "1 a 48 completos",
    "target_niches": target_niches
}

cur.execute("SELECT id FROM library_item_studies WHERE library_item_id = 3425;")
study_exist = cur.fetchone()
if study_exist:
    cur.execute("""
        UPDATE library_item_studies
        SET title = %s,
            study_text = %s,
            practical_implementation = %s,
            key_takeaways = %s,
            actionable_steps = %s,
            framework_breakdown = %s,
            target_niches = %s,
            metadata_json = %s,
            updated_at = NOW()
        WHERE library_item_id = 3425;
    """, (
        study_title,
        mod2_text,
        mod3_text,
        json.dumps(key_takeaways, ensure_ascii=False),
        json.dumps(actionable_steps, ensure_ascii=False),
        json.dumps(framework_breakdown, ensure_ascii=False),
        json.dumps(target_niches, ensure_ascii=False),
        json.dumps(study_metadata, ensure_ascii=False)
    ))
    print(f"Updated existing study {study_exist[0]} for library item 3425.")
else:
    cur.execute("""
        INSERT INTO library_item_studies (
            library_item_id, title, study_text, practical_implementation,
            key_takeaways, actionable_steps, framework_breakdown, target_niches,
            metadata_json, created_at, updated_at
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, NOW(), NOW())
        RETURNING id;
    """, (
        3425,
        study_title,
        mod2_text,
        mod3_text,
        json.dumps(key_takeaways, ensure_ascii=False),
        json.dumps(actionable_steps, ensure_ascii=False),
        json.dumps(framework_breakdown, ensure_ascii=False),
        json.dumps(target_niches, ensure_ascii=False),
        json.dumps(study_metadata, ensure_ascii=False)
    ))
    new_study_id = cur.fetchone()[0]
    print(f"Inserted new study {new_study_id} for library item 3425.")

# 3. Insert or update 5 Derivatives: IDs 3730 to 3734
derivatives_data = [
    {
        "id": 3730,
        "title": "Ganchos: O Benefício Implícito & O Trabalho Invisível – [David Ogilvy / Rolls-Royce]",
        "item_type": "hook",
        "description": "Cinco variações de gancho fundamentadas em benefício implícito, valorização do trabalho invisível e questionamento sobre o que torna um produto verdadeiramente premium, com os 10 campos de pesquisa.",
        "body_text": deriv_hook_body,
        "tags": ["Ganchos", "Benefício Implícito", "Product Research", "Trabalho Invisível", "Rolls-Royce", "David Ogilvy"]
    },
    {
        "id": 3731,
        "title": "Carrossel: A Qualidade Está nos Detalhes (12 Slides) – [David Ogilvy / Rolls-Royce]",
        "item_type": "carousel",
        "description": "Template completo de carrossel de 12 slides demonstrando o processo e os detalhes invisíveis de fabricação, com desdobramentos práticos para Branding B2B e Arquitetura.",
        "body_text": deriv_carousel_body,
        "tags": ["Carrossel", "12 Slides", "TLC Payoff", "Branding B2B", "Arquitetura", "Rolls-Royce"]
    },
    {
        "id": 3732,
        "title": "Anúncios: Template Completo, 3 Ângulos de Entrada & Aplicações B2B – [David Ogilvy / Rolls-Royce]",
        "item_type": "ad",
        "description": "Conjunto de anúncios no formato clássico de Space Ad de Ogilvy, com 3 ângulos de entrada (Sensorial, Processo/TLC, Factual) e anúncios preenchidos para Branding e Arquitetura.",
        "body_text": deriv_ad_body,
        "tags": ["Anúncios", "Space Ad", "Copy Factual", "David Ogilvy", "Branding", "Arquitetura", "Rolls-Royce"]
    },
    {
        "id": 3733,
        "title": "Oferta: Justificativa de Preço Premium, Garantia de 3 Anos & Matriz de Objeções – [David Ogilvy / Rolls-Royce]",
        "item_type": "letter",
        "description": "Mecanismo de oferta premium baseado em evidência acumulada, garantia estendida, suporte contínuo, a alternativa Bentley e matriz completa de objeções factuais.",
        "body_text": deriv_offer_body,
        "tags": ["Oferta", "Preço Premium", "Garantia 3 Anos", "Efeito Bentley", "Matriz de Objeções", "Rolls-Royce"]
    },
    {
        "id": 3734,
        "title": "Linha Editorial: 8 Pilares de Conteúdo, Calendário de 6 Semanas & Processo TLC – [David Ogilvy / Rolls-Royce]",
        "item_type": "script",
        "description": "Estratégia editorial em 8 pilares demonstrando bastidores e precisão técnica, diretriz de tom, calendário de 6 semanas, testes A/B de evidência e checklist completo.",
        "body_text": deriv_script_body,
        "tags": ["Linha Editorial", "Calendário Editorial", "TLC Payoff", "Testes AB", "David Ogilvy", "Rolls-Royce"]
    }
]

for d in derivatives_data:
    d_meta = {
        "source_file": "35. smpl_HoF_cw_43.pdf",
        "parent_item_id": 3425,
        "framework": common_framework,
        "target_niches": target_niches,
        "tags": d["tags"]
    }
    cur.execute("""
        INSERT INTO library_items (
            id, title, item_type, original_author, description, body_text,
            tags, metadata_json, created_at, updated_at
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, NOW(), NOW())
        ON CONFLICT (id) DO UPDATE SET
            title = EXCLUDED.title,
            item_type = EXCLUDED.item_type,
            original_author = EXCLUDED.original_author,
            description = EXCLUDED.description,
            body_text = EXCLUDED.body_text,
            tags = EXCLUDED.tags,
            metadata_json = EXCLUDED.metadata_json,
            updated_at = NOW();
    """, (
        d["id"],
        d["title"],
        d["item_type"],
        letter_author,
        d["description"],
        d["body_text"],
        json.dumps(d["tags"], ensure_ascii=False),
        json.dumps(d_meta, ensure_ascii=False)
    ))
    print(f"Upserted derivative ID {d['id']} ({d['item_type']}).")

conn.commit()
cur.close()
conn.close()

# 4. Synchronize swipefile_catalog.json (both output/ and frontend/public/data/)
catalog_paths = [
    'output/swipefile_catalog.json',
    'frontend/public/data/swipefile_catalog.json'
]

for cat_path in catalog_paths:
    with open(cat_path, 'r', encoding='utf-8') as f:
        catalog = json.load(f)
    
    # Update item 21 (ID 3425)
    catalog[21]["id"] = 3425
    catalog[21]["title"] = letter_title
    catalog[21]["author"] = letter_author
    catalog[21]["description"] = letter_desc
    catalog[21]["body_text"] = letter_full_body
    catalog[21]["full_text"] = f"{letter_title}\n\n{letter_full_body}"
    catalog[21]["niche"] = "Automóveis de Luxo e Bens Premium"
    catalog[21]["product_type"] = "Automóvel de Luxo (Rolls-Royce Silver Cloud)"
    catalog[21]["offer_type"] = "Core Offer / Space Ad"
    catalog[21]["awareness_level"] = "Product Aware"
    catalog[21]["framework"] = common_framework
    catalog[21]["primary_emotion"] = "Desejo de Excelência e Confiança Racional"
    catalog[21]["big_idea"] = "A verdadeira qualidade não precisa ser anunciada por adjetivos: ela é percebida nos detalhes, processos e no cuidado paciente que sustenta a entrega."
    catalog[21]["hook"] = "A 60 milhas por hora, o ruído mais alto dentro deste novo Rolls-Royce vem do relógio elétrico."
    catalog[21]["unique_mechanism"] = "Implied Benefit (Benefício Implícito) & TLC Payoff (Tender Loving Care)"
    catalog[21]["key_lessons"] = key_takeaways[:5]
    catalog[21]["tags"] = letter_tags
    catalog[21]["source_file"] = "35. smpl_HoF_cw_43.pdf"
    catalog[21]["unique_mechanism_type"] = "Implied Benefit & Fact Stacking"
    catalog[21]["big_idea_type"] = "Pesquisa e Demonstração Factual de Qualidade"
    catalog[21]["target_niches"] = target_niches

    # Remove any old entries with IDs 3730..3734 if they exist
    catalog = [item for item in catalog if item.get('id') not in [3730, 3731, 3732, 3733, 3734]]

    # Append the 5 derivatives
    for d in derivatives_data:
        catalog.append({
            "id": d["id"],
            "title": d["title"],
            "category": "Derivados & Aplicações",
            "type": d["item_type"],
            "item_type": d["item_type"],
            "author": letter_author,
            "description": d["description"],
            "body_text": d["body_text"],
            "full_text": d["body_text"],
            "source_file": "35. smpl_HoF_cw_43.pdf",
            "parent_item_id": 3425,
            "framework": common_framework,
            "target_niches": target_niches,
            "tags": d["tags"]
        })

    with open(cat_path, 'w', encoding='utf-8') as f:
        json.dump(catalog, f, ensure_ascii=False, indent=2)
    print(f"Synchronized {cat_path} -> Total items: {len(catalog)}")

print("All database updates and catalog syncs completed successfully!")
