import json
import sys
import psycopg2
from dotenv import load_dotenv
import os
from datetime import datetime

load_dotenv()

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

# 1. Read Raw Text
with open('scratch/hsi_46_raw.txt', 'r', encoding='utf-8') as f:
    raw_text = f.read()

# Strip any user tags if present
if "</USER_REQUEST>" in raw_text:
    raw_text = raw_text.replace("</USER_REQUEST>", "").strip()
if "<USER_REQUEST>" in raw_text:
    p_req = raw_text.find("<USER_REQUEST>")
    # check where actual text starts
    p_start = raw_text.find("HEALTH SCIENCES INSTITUTE LETTER #46")
    if p_start != -1:
        raw_text = raw_text[p_start:].strip()

pos_mod1 = raw_text.find("MÓDULO 1 — TRANSCRIÇÃO INTEGRAL TRADUZIDA")
pos_mod2 = raw_text.find("MÓDULO 2 — DEBRIEFING E ANÁLISE ESTRATÉGICA")
pos_mod3 = raw_text.find("MÓDULO 3 — EXTRAÇÃO E IMPLEMENTAÇÃO ESTRATÉGICA")

assert pos_mod1 != -1 and pos_mod2 != -1 and pos_mod3 != -1, "Module headers not found!"

intro_text = raw_text[:pos_mod1].strip()
mod1_text = raw_text[pos_mod1:pos_mod2].strip()
if mod1_text.endswith("33. smpl_HoF_cw_46.pdf"):
    mod1_text = mod1_text[:-len("33. smpl_HoF_cw_46.pdf")].strip()

mod2_text = raw_text[pos_mod2:pos_mod3].strip()
mod3_text = raw_text[pos_mod3:].strip()

print(f"Intro length: {len(intro_text)} chars")
print(f"Módulo 1 length: {len(mod1_text)} chars")
print(f"Módulo 2 length: {len(mod2_text)} chars")
print(f"Módulo 3 length: {len(mod3_text)} chars")

# Full letter text for library_items (Intro + Modulo 1)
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

# Derivatives text extraction
# 1. Ganchos: Tópico 27
deriv_hook_text = extract_section("27. Cinco variações de gancho", "28. Linhas argumentativas")
# Add intro note
deriv_hook_body = (
    "# Ganchos Estratégicos: O Banquete de Previsões & Assimetria de Informação\n"
    "**Inspiração Histórica:** Health Sciences Institute Letter #46 (AWAI Direct Mail Hall of Fame)\n"
    "**Mecanismo Persuasivo:** Feast of Predictions (Banquete de Previsões) & Curated Asymmetry\n\n"
    f"{deriv_hook_text}"
)

# 2. Carrosséis: Tópico 38 + Tópico 40 (Branding carousel)
deriv_car_t38 = extract_section("38. Template de carrossel — 12 slides", "39. Aplicação completa")
deriv_car_t40 = extract_section("40. Anúncio preenchido para o estúdio de branding", "41. Aplicação completa")
deriv_carousel_body = (
    "# Estruturas de Carrossel de Alta Retenção (12 Slides)\n"
    "**Inspiração Histórica:** Health Sciences Institute Letter #46 (Feast of Predictions)\n\n"
    f"{deriv_car_t38}\n\n"
    "## Aplicação B2B para Marcas & Posicionamento Estratégico\n\n"
    f"{deriv_car_t40}"
)

# 3. Anúncios: Tópico 35 + 36 + 37 + 41 (Market Intelligence)
deriv_ad_t35 = extract_section("35. Template completo de anúncio — estrutura Health Sciences Institute", "36. Anúncios curtos")
deriv_ad_t36 = extract_section("36. Anúncios curtos — três abordagens para campanhas de aquisição", "37. Roteiro de anúncio em vídeo")
deriv_ad_t37 = extract_section("37. Roteiro de anúncio em vídeo — o futuro do mercado", "38. Template de carrossel")
deriv_ad_t41 = extract_section("41. Aplicação completa — uma consultoria de inteligência de mercado", "42. Matriz de objeções")
deriv_ad_body = (
    "# Conjunto de Anúncios de Resposta Direta & Roteiros de Vídeo\n"
    "**Inspiração Histórica:** Health Sciences Institute Letter #46 (Banquete de Previsões)\n\n"
    f"{deriv_ad_t35}\n\n"
    f"{deriv_ad_t36}\n\n"
    f"{deriv_ad_t37}\n\n"
    "## Aplicação Prática B2B: Consultoria de Inteligência de Mercado\n\n"
    f"{deriv_ad_t41}"
)

# 4. Oferta: Tópicos 32, 33, 34 + 42 (Matriz de Objeções)
deriv_off_t32_34 = extract_section("32. Mecanismo de oferta — vender uma relação continuada, não apenas um produto", "35. Template completo de anúncio")
deriv_off_t42 = extract_section("42. Matriz de objeções — como antecipar a resistência à assinatura", "43. Funil de aquisição")
deriv_offer_body = (
    "# Arquitetura de Oferta de Associação Recorrente, Valor Acumulado & Garantia Estendida\n"
    "**Inspiração Histórica:** Health Sciences Institute Letter #46\n\n"
    f"{deriv_off_t32_34}\n\n"
    f"{deriv_off_t42}"
)

# 5. Linha Editorial: Tópicos 29, 30, 31 + 43 a 47
deriv_ed_t29_31 = extract_section("29. Linha editorial — transformar a HSI em uma estratégia de conteúdo", "32. Mecanismo de oferta")
deriv_ed_t43_47 = extract_section("43. Funil de aquisição inspirado na Health Sciences Institute Letter #46", "48. O que devemos extrair")
deriv_script_body = (
    "# Linha Editorial Estratégica, Calendário de 6 Semanas & Funil de Retenção\n"
    "**Inspiração Histórica:** Health Sciences Institute Letter #46\n\n"
    f"{deriv_ed_t29_31}\n\n"
    f"{deriv_ed_t43_47}"
)

print(f"Derivative Hook length: {len(deriv_hook_body)} chars")
print(f"Derivative Carousel length: {len(deriv_carousel_body)} chars")
print(f"Derivative Ad length: {len(deriv_ad_body)} chars")
print(f"Derivative Offer length: {len(deriv_offer_body)} chars")
print(f"Derivative Script length: {len(deriv_script_body)} chars")

# Target niches common
target_niches = [
    "Saúde Alternativa, Longevidade e Medicina Integrativa",
    "Newsletters Financeiras e Publicações de Inteligência de Mercado",
    "Clubes de Assinatura, Comunidades e Associações de Membros",
    "Estúdios de Branding, Identidade Estratégica e Posicionamento",
    "Consultorias de Tendências, Inovação e Inteligência Competitiva"
]

common_framework = "Feast of Predictions, Picture Lead, Fear Appeal, Common Enemy, Authority Stacking & Membership Positioning"

# Database Operations
conn = psycopg2.connect(os.getenv("DATABASE_URL"))
cur = conn.cursor()

# 1. Update library_items row for Letter #46 (ID: 3427)
letter_title = "Health Sciences Institute: 11 Avanços e Ameaças Médicas que Vão Abalar o Mundo (AWAI #46)"
letter_author = "Health Sciences Institute / Jenny Thompson / AWAI Direct Mail Hall of Fame"
letter_desc = (
    "Magalog histórico de 22 páginas da Health Sciences Institute (AWAI Direct Mail Hall of Fame, páginas 274–295). "
    "Apresenta a técnica central Feast of Predictions (Banquete de Previsões), alternando medo e esperança através de 11 avanços "
    "e ameaças médicas para conduzir à adesão a uma associação de informações exclusivas de saúde."
)
letter_tags = [
    "Health Sciences Institute",
    "AWAI Hall of Fame",
    "Feast of Predictions",
    "Magalog",
    "Saúde e Longevidade",
    "Newsletter e Recorrência",
    "Picture Lead",
    "Authority Stacking",
    "Common Enemy",
    "Teaser Bullets"
]
letter_metadata = {
    "source_file": "33. smpl_HoF_cw_46.pdf",
    "format": "Magalog de 22 páginas",
    "pages": "274-295",
    "product_type": "Newsletter / Associação Contínua",
    "framework": common_framework,
    "target_niches": target_niches,
    "word_count": len(letter_full_body.split()),
    "unique_mechanism": "Feast of Predictions (Banquete de Previsões) & Membership Access",
    "primary_emotion": "Medo e Esperança (Fear & Hope Appeal)"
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
    WHERE id = 3427;
""", (
    letter_title,
    letter_author,
    letter_desc,
    letter_full_body,
    json.dumps(letter_tags, ensure_ascii=False),
    json.dumps(letter_metadata, ensure_ascii=False)
))
print("Updated library_items row 3427.")

# 2. Upsert study in library_item_studies
key_takeaways = [
    "Feast of Predictions (Banquete de Previsões): Apresentação em cascata de previsões de perigo e esperança que prendem a atenção e criam demanda urgente por informação privilegiada.",
    "Picture Lead Cinematográfico: Em vez de explicar conceitos abstratos, transporta o leitor para cenas vívidas (e.g., micróbios inteligentes invadindo hospitais locais).",
    "Alternância Emocional Medo-Esperança: O texto oscila ritmicamente entre ameaças existenciais à saúde e soluções inovadoras protegidas por segredo.",
    "Common Enemy (Inimigo Comum): Posiciona o establishment médico e farmacêutico como burocrático e lento, criando cumplicidade com o leitor.",
    "Crusader Position & Authority Stacking: Betty Kamen e o conselho médico são apresentados como cruzados independentes defendendo a verdade.",
    "Teaser Bullets & Open Loops: Cada tópico antecipa uma revelação fantástica sem entregar a substância completa na carta, forçando a assinatura para obter os relatórios.",
    "Membership Positioning: O produto real não é uma pílula ou suplemento, mas a associação contínua a uma rede fechada de inteligência médica.",
    "Limites Éticos e Regulatórios: Reconhecimento rigoroso de que alegações médicas históricas não constituem aconselhamento clínico nem fatos científicos provados."
]

actionable_steps = [
    "Mapear as grandes forças de mudança, rupturas regulatórias e ameaças emergentes no mercado-alvo.",
    "Desenvolver a Big Idea baseada em assimetria de informação: quem antecipa o futuro lidera o presente.",
    "Construir uma narrativa de Feast of Predictions com 5 a 11 tópicos entre perigos iminentes e oportunidades transformadoras.",
    "Empilhar autoridade com conselho curador, comitê técnico ou especialistas de mercado independentes.",
    "Estruturar a oferta de associação recorrente com kit de boas-vindas, dossiês de inteligência e boletins periódicos.",
    "Implementar garantia estendida ou teste de risco reverso para adesão contínua.",
    "Ativar linha editorial em 8 pilares alternando conscientização, análise de tendências, estudos de caso e convite à adesão.",
    "Executar testes A/B estruturados de ganchos (medo vs curiosidade vs oportunidade) e medir métricas de retenção e LTV."
]

framework_breakdown = {
    "core_framework": "Feast of Predictions + Membership Recurring Engine",
    "emotional_pacing": "Alternância cíclica: Tensão/Ameaça (Fear) -> Alívio/Esperança (Hope) -> Exclusividade (Secret) -> Ação (Membership)",
    "structural_components": [
        "Picture Lead",
        "11 Predictions Matrix",
        "Storytelling / Case Study Martha",
        "Authority Stacking (Betty Kamen / Panel)",
        "Teaser Bullets & Page Turners",
        "Subscription Risk Reversal",
        "Multi-tiered Membership Offer"
    ],
    "conversion_mechanics": "Venda de assimetria de informação contínua através de relatórios de inteligência e acesso exclusivo."
}

study_title = "Estudo Estratégico & Engenharia Persuasiva: Health Sciences Institute – 11 Avanços e Ameaças Médicas (Letter #46)"
study_metadata = {
    "source_file": "33. smpl_HoF_cw_46.pdf",
    "pages": "274-295",
    "study_number": 27,
    "framework": common_framework,
    "topics_covered": "1 a 52 completos",
    "target_niches": target_niches
}

# Check if study already exists for 3427
cur.execute("SELECT id FROM library_item_studies WHERE library_item_id = 3427;")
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
        WHERE library_item_id = 3427;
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
    print(f"Updated existing study {study_exist[0]} for library item 3427.")
else:
    cur.execute("""
        INSERT INTO library_item_studies (
            library_item_id, title, study_text, practical_implementation,
            key_takeaways, actionable_steps, framework_breakdown, target_niches,
            metadata_json, created_at, updated_at
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, NOW(), NOW())
        RETURNING id;
    """, (
        3427,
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
    print(f"Inserted new study {new_study_id} for library item 3427.")

# 3. Insert or update 5 Derivatives: IDs 3720 to 3724
derivatives_data = [
    {
        "id": 3720,
        "title": "Ganchos: O Banquete de Previsões & Assimetria de Informação – [Health Sciences Institute]",
        "item_type": "hook",
        "description": "Cinco variações estratégicas de ganchos inspiradas no Feast of Predictions da Carta #46 (Curiosidade, Alerta de Risco, Promessa de Reversão, Contraste e Ceticismo).",
        "body_text": deriv_hook_body,
        "tags": ["Ganchos", "Feast of Predictions", "Assimetria de Informação", "Alerta de Risco", "Health Sciences Institute"]
    },
    {
        "id": 3721,
        "title": "Carrossel: As Grandes Ameaças e Oportunidades do Mercado (12 Slides) – [Health Sciences Institute]",
        "item_type": "carousel",
        "description": "Template completo de carrossel de 12 lâminas com narrativa cinematográfica de antecipação, escalada de tensão e convite para associação, com adaptação para Branding B2B.",
        "body_text": deriv_carousel_body,
        "tags": ["Carrossel", "12 Slides", "Picture Lead", "Branding B2B", "Health Sciences Institute"]
    },
    {
        "id": 3722,
        "title": "Anúncios: Copy Longa, 3 Variações Curtas & Roteiro de Vídeo (90s) – [Health Sciences Institute]",
        "item_type": "ad",
        "description": "Conjunto de anúncios de resposta direta e roteiro de vídeo de 90 segundos com abertura dramática, prova e chamada para ação, incluindo aplicação para Inteligência de Mercado.",
        "body_text": deriv_ad_body,
        "tags": ["Anúncios", "Copy Longa", "Roteiro Vídeo", "Meta Ads", "Inteligência de Mercado", "Health Sciences Institute"]
    },
    {
        "id": 3723,
        "title": "Oferta: Arquitetura de Associação Recorrente, Valor Acumulado & Garantia – [Health Sciences Institute]",
        "item_type": "letter",
        "description": "Mecanismo de oferta contínua de associação, níveis de membresia, antecipação de valor futuro, reversão de risco para assinaturas e matriz completa de objeções.",
        "body_text": deriv_offer_body,
        "tags": ["Oferta", "Associação Recorrente", "Membership", "Garantia Estendida", "Matriz de Objeções", "Health Sciences Institute"]
    },
    {
        "id": 3724,
        "title": "Linha Editorial: 8 Pilares de Conteúdo, Calendário de 6 Semanas & Funil de Retenção – [Health Sciences Institute]",
        "item_type": "script",
        "description": "Estratégia de conteúdo em 8 pilares, diretriz de tom editorial investigativo, calendário de 6 semanas, sequência de 6 e-mails de integração, matriz A/B e checklist.",
        "body_text": deriv_script_body,
        "tags": ["Linha Editorial", "Calendário Editorial", "Funil de Vendas", "Email Marketing", "Health Sciences Institute"]
    }
]

for d in derivatives_data:
    d_meta = {
        "source_file": "33. smpl_HoF_cw_46.pdf",
        "parent_item_id": 3427,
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
    
    # Update item 23 (ID 3427)
    catalog[23]["id"] = 3427
    catalog[23]["title"] = letter_title
    catalog[23]["author"] = letter_author
    catalog[23]["description"] = letter_desc
    catalog[23]["body_text"] = letter_full_body
    catalog[23]["full_text"] = f"{letter_title}\n\n{letter_full_body}"
    catalog[23]["niche"] = "Saúde e Longevidade"
    catalog[23]["product_type"] = "Newsletter / Associação Contínua"
    catalog[23]["offer_type"] = "Core Offer / Assinatura"
    catalog[23]["awareness_level"] = "Problem Aware"
    catalog[23]["framework"] = common_framework
    catalog[23]["primary_emotion"] = "Medo e Esperança"
    catalog[23]["big_idea"] = "O futuro da saúde pertence a quem descobre os avanços e ameaças médicas antes que se tornem de conhecimento público."
    catalog[23]["hook"] = "Banquete de Previsões (11 avanços e ameaças que vão abalar o mundo)"
    catalog[23]["unique_mechanism"] = "Feast of Predictions (Banquete de Previsões) & Membership Access"
    catalog[23]["key_lessons"] = key_takeaways[:5]
    catalog[23]["tags"] = letter_tags
    catalog[23]["source_file"] = "33. smpl_HoF_cw_46.pdf"
    catalog[23]["unique_mechanism_type"] = "Feast of Predictions"
    catalog[23]["big_idea_type"] = "Assimetria de Informação e Acesso Contínuo"
    catalog[23]["target_niches"] = target_niches

    # Remove any old entries with IDs 3720..3724 if they exist
    catalog = [item for item in catalog if item.get('id') not in [3720, 3721, 3722, 3723, 3724]]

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
            "source_file": "33. smpl_HoF_cw_46.pdf",
            "parent_item_id": 3427,
            "framework": common_framework,
            "target_niches": target_niches,
            "tags": d["tags"]
        })

    with open(cat_path, 'w', encoding='utf-8') as f:
        json.dump(catalog, f, ensure_ascii=False, indent=2)
    print(f"Synchronized {cat_path} -> Total items: {len(catalog)}")

print("All database updates and catalog syncs completed successfully!")
