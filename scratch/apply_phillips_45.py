import json
import sys
import psycopg2
from dotenv import load_dotenv
import os

load_dotenv()

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

# 1. Read Raw Text
with open('scratch/phillips_45_raw.txt', 'r', encoding='utf-8') as f:
    raw_text = f.read()

# Strip any wrapper
if "</USER_REQUEST>" in raw_text:
    raw_text = raw_text.replace("</USER_REQUEST>", "").strip()
if "<USER_REQUEST>" in raw_text:
    pos_req = raw_text.find("PHILLIPS LETTER #45")
    if pos_req != -1:
        raw_text = raw_text[pos_req:].strip()

pos_mod1 = raw_text.find("MÓDULO 1 — TRANSCRIÇÃO INTEGRAL TRADUZIDA")
pos_mod2 = raw_text.find("MÓDULO 2 — DEBRIEFING E ANÁLISE ESTRATÉGICA")
pos_mod3 = raw_text.find("MÓDULO 3 — EXTRAÇÃO E IMPLEMENTAÇÃO ESTRATÉGICA")

assert pos_mod1 != -1 and pos_mod2 != -1 and pos_mod3 != -1, "Module headers not found!"

intro_text = raw_text[:pos_mod1].strip()
mod1_text = raw_text[pos_mod1:pos_mod2].strip()
if mod1_text.endswith("34. smpl_HoF_cw_45.pdf"):
    mod1_text = mod1_text[:-len("34. smpl_HoF_cw_45.pdf")].strip()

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
# 1. Ganchos: Tópico 20 + Fascinations de Branding (32.4) e Consultoria (34.4)
deriv_hook_t20 = extract_section("20. Cinco variações de gancho", "21. Linhas argumentativas")
deriv_hook_t32_4 = extract_section("32.4. Cinco fascinations para o estúdio", "32.5. Anúncio preenchido")
deriv_hook_t34_4 = extract_section("34.4. Fascinations para a consultoria", "34.5. Anúncio preenchido")

deriv_hook_body = (
    "# Ganchos Estratégicos & Engenharia de Fascinations\n"
    "**Inspiração Histórica:** Phillips Letter #45 (Julian Whitaker, M.D. / AWAI Direct Mail Hall of Fame)\n"
    "**Mecanismo Persuasivo:** Fascinations, Insider Information, Quebra de Crença & Curadoria Prática\n\n"
    f"{deriv_hook_t20}\n\n"
    "## Fascinations Aplicadas ao Mercado de Branding B2B\n\n"
    f"{deriv_hook_t32_4}\n\n"
    "## Fascinations Aplicadas à Consultoria de Gestão e Processos\n\n"
    f"{deriv_hook_t34_4}"
)

# 2. Carrosséis: Tópico 31 (Template 12 slides) + Tópico 33 (Carrossel preenchido branding)
deriv_car_t31 = extract_section("31. Template de carrossel completo — 12 slides", "32. Aplicação completa")
deriv_car_t33 = extract_section("33. Carrossel preenchido — branding", "34. Aplicação completa")

deriv_carousel_body = (
    "# Estruturas de Carrossel Editorial: Big Promise + Little Promises (12 Slides)\n"
    "**Inspiração Histórica:** Phillips Letter #45\n\n"
    f"{deriv_car_t31}\n\n"
    "## Carrossel Preenchido & Aplicado: Branding e Posicionamento B2B\n\n"
    f"{deriv_car_t33}"
)

# 3. Anúncios: Tópicos 28, 29, 30 + Anúncios preenchidos de Branding (32.5) e Consultoria (34.5)
deriv_ad_t28_30 = extract_section("28. Template completo de anúncio — estrutura Phillips", "31. Template de carrossel completo")
deriv_ad_t32_5 = extract_section("32.5. Anúncio preenchido", "32.6. Aplicação dos mecanismos")
deriv_ad_t34_5 = extract_section("34.5. Anúncio preenchido", "34.6. O que preservamos da Phillips?")

deriv_ad_body = (
    "# Conjunto de Anúncios de Resposta Direta & Formato Magalog Editorial\n"
    "**Inspiração Histórica:** Phillips Letter #45\n\n"
    f"{deriv_ad_t28_30}\n\n"
    "## Anúncio Aplicado: Estúdio de Branding Estratégico\n\n"
    f"{deriv_ad_t32_5}\n\n"
    "## Anúncio Aplicado: Consultoria Empresarial e Gestão de Processos\n\n"
    f"{deriv_ad_t34_5}"
)

# 4. Oferta: Tópicos 25, 26, 27 + Tópico 35 (Matriz de Objeções)
deriv_off_t25_27 = extract_section("25. Mecanismo de oferta — o relatório gratuito como porta de entrada", "28. Template completo de anúncio")
deriv_off_t35 = extract_section("35. Matriz de objeções — transformar dúvidas em argumentos", "36. Funil de aquisição")

deriv_offer_body = (
    "# Arquitetura de Oferta: Lead Magnet de Alto Valor, Oferta Composta & Matriz de Objeções\n"
    "**Inspiração Histórica:** Phillips Letter #45\n\n"
    f"{deriv_off_t25_27}\n\n"
    f"{deriv_off_t35}"
)

# 5. Linha Editorial: Tópicos 22, 23, 24 + Tópicos 36 a 40
deriv_ed_t22_24 = extract_section("22. Linha editorial — transformar a Phillips em uma estratégia própria de conteúdo", "25. Mecanismo de oferta")
deriv_ed_t36_40 = extract_section("36. Funil de aquisição inspirado na Phillips Letter #45", "41. Comparação com as cartas anteriores")

deriv_script_body = (
    "# Linha Editorial Estratégica em 8 Pilares, Calendário de 6 Semanas & Funil de Aquisição\n"
    "**Inspiração Histórica:** Phillips Letter #45\n\n"
    f"{deriv_ed_t22_24}\n\n"
    f"{deriv_ed_t36_40}"
)

print(f"Derivative Hook length: {len(deriv_hook_body)} chars")
print(f"Derivative Carousel length: {len(deriv_carousel_body)} chars")
print(f"Derivative Ad length: {len(deriv_ad_body)} chars")
print(f"Derivative Offer length: {len(deriv_offer_body)} chars")
print(f"Derivative Script length: {len(deriv_script_body)} chars")

target_niches = [
    "Saúde Alternativa, Longevidade e Medicina Preventiva",
    "Estúdios de Branding, Identidade Estratégica e Design B2B",
    "Consultorias Empresariais, Gestão de Processos e Produtividade",
    "Infoprodutos, E-books, Guias e Produtos Digitais",
    "Educação, Treinamentos Técnicos e Serviços Especializados"
]

common_framework = "Magalog, Big Promise + Little Promises, Fascinations, White Coat Effect, Health Crusader & Free Report"

# Database Operations
conn = psycopg2.connect(os.getenv("DATABASE_URL"))
cur = conn.cursor()

# 1. Update library_items row for Letter #45 (ID: 3426)
letter_title = "Phillips Letter #45: Medically-Proven Miracles of Healing (Julian Whitaker, M.D.)"
letter_author = "Phillips / Julian Whitaker, M.D. / AWAI Direct Mail Hall of Fame"
letter_desc = (
    "Magalog histórico de 8 páginas da Phillips (AWAI Direct Mail Hall of Fame, páginas 266–273). "
    "Utiliza a arquitetura de revista combinando Big Promise com Little Promises, chamadas de fascínio (fascinations), "
    "White Coat Effect, posicionamento de cruzado da saúde e o relatório gratuito como mecanismo de entrada para aquisição."
)
letter_tags = [
    "Phillips",
    "AWAI Hall of Fame",
    "Julian Whitaker",
    "Magalog",
    "Big Promise Little Promises",
    "Fascinations",
    "White Coat Effect",
    "Health Crusader",
    "Free Report",
    "Lead Magnet"
]
letter_metadata = {
    "source_file": "34. smpl_HoF_cw_45.pdf",
    "format": "Magalog de 8 páginas",
    "pages": "266-273",
    "product_type": "Relatório Especial / Newsletter de Saúde",
    "framework": common_framework,
    "target_niches": target_niches,
    "word_count": len(letter_full_body.split()),
    "unique_mechanism": "Magalog Editorial, Fascinations & Free Report Lead Magnet",
    "primary_emotion": "Curiosidade, Esperança e Indignação (Curiosity & Hope Appeal)"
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
    WHERE id = 3426;
""", (
    letter_title,
    letter_author,
    letter_desc,
    letter_full_body,
    json.dumps(letter_tags, ensure_ascii=False),
    json.dumps(letter_metadata, ensure_ascii=False)
))
print("Updated library_items row 3426.")

# 2. Upsert study in library_item_studies
key_takeaways = [
    "Formato Magalog: Estrutura comercial desenhada como publicação editorial de revista, permitindo leitura por varredura (skimmability) e múltiplos pontos de entrada independentes.",
    "Big Promise + Little Promises: Uma grande transformação geral sustentada por dezenas de pequenas promessas concretas e específicas que facilitam a identificação pessoal do leitor.",
    "Fascinations (Chamadas de Fascínio): Micro-unidades de texto construídas com benefício tangível, especificidade numérica e curiosidade aberta, gerando forte tração de leitura.",
    "White Coat Effect (Efeito Jaleco Branco): Uso intencional de códigos visuais institucionais (médico com estetoscópio) para estabelecer autoridade instantânea antes da leitura.",
    "Health Crusader Position: Posicionamento do especialista como defensor corajoso do consumidor, lutando contra um adversário estrutural (Common Enemy).",
    "Reader Empowerment: Devolução do poder de escolha ao leitor, tratando a informação como ferramenta de autonomia para decisões conscientes.",
    "Lead Magnet / Free Report: Utilização de um relatório gratuito de alto valor percebido (129 Curas) para reduzir a barreira de entrada e iniciar o relacionamento de aquisição.",
    "Limites Éticos e Publicitários: Reconhecimento explícito de que alegações de cura da peça são estratégias de copywriting histórico e não representam orientação médica válida."
]

actionable_steps = [
    "Definir a Big Promise central da transformação do cliente e desdobrá-la em 5 a 10 Little Promises específicas.",
    "Redigir um repertório de fascinations com especificidade e curiosidade para criar múltiplos ganchos de entrada.",
    "Mapear os códigos visuais de autoridade do nicho (White Coat Effect adaptado) para elementos gráficos, fotos e diagramação.",
    "Estruturar o posicionamento de cruzado (Crusader Position) defendendo uma causa legítima contra uma prática ineficiente do mercado.",
    "Criar um material introdutório gratuito (Lead Magnet / Free Report / Diagnóstico) com valor real e utilidade imediata.",
    "Organizar uma oferta composta onde cada bônus (checklist, modelo, aula, atualização) cumpre uma função complementar clara.",
    "Implementar linha editorial em 8 pilares alternando descoberta, quebra de crenças, metodologia, evidências e conversão.",
    "Desenvolver funil de aquisição de 8 etapas acompanhado de sequência de 6 e-mails de onboarding e testes A/B estruturados."
]

framework_breakdown = {
    "core_framework": "Magalog Editorial Architecture + Big Promise / Little Promises Engine",
    "reading_dynamics": "Skimmability: Manchetes, fascinations laterais, caixas de destaque e múltiplos pontos de entrada",
    "authority_mechanics": "White Coat Effect + Health Crusader Positioning + Proof Stacking",
    "conversion_funnel": "Free Report Lead Magnet -> Relationship Onboarding Sequence -> Core Offer"
}

study_title = "Estudo Estratégico & Engenharia Persuasiva: Phillips – Medically-Proven Miracles of Healing (Letter #45)"
study_metadata = {
    "source_file": "34. smpl_HoF_cw_45.pdf",
    "pages": "266-273",
    "study_number": 28,
    "framework": common_framework,
    "topics_covered": "1 a 45 completos",
    "target_niches": target_niches
}

cur.execute("SELECT id FROM library_item_studies WHERE library_item_id = 3426;")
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
        WHERE library_item_id = 3426;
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
    print(f"Updated existing study {study_exist[0]} for library item 3426.")
else:
    cur.execute("""
        INSERT INTO library_item_studies (
            library_item_id, title, study_text, practical_implementation,
            key_takeaways, actionable_steps, framework_breakdown, target_niches,
            metadata_json, created_at, updated_at
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, NOW(), NOW())
        RETURNING id;
    """, (
        3426,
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
    print(f"Inserted new study {new_study_id} for library item 3426.")

# 3. Insert or update 5 Derivatives: IDs 3725 to 3729
derivatives_data = [
    {
        "id": 3725,
        "title": "Ganchos: A Engenharia de Fascinations & Descoberta – [Phillips / Dr. Whitaker]",
        "item_type": "hook",
        "description": "Cinco variações de gancho baseadas em fascinations, assimetria de informação e quebra de percepção, com aplicações para Branding B2B e Consultoria.",
        "body_text": deriv_hook_body,
        "tags": ["Ganchos", "Fascinations", "Curiosidade", "Descoberta", "Phillips Letter #45"]
    },
    {
        "id": 3726,
        "title": "Carrossel: Big Promise + Little Promises (12 Slides) – [Phillips / Dr. Whitaker]",
        "item_type": "carousel",
        "description": "Template completo de carrossel de 12 lâminas com leitura rápida (skimmability), descobertas e carrossel aplicado de Branding B2B.",
        "body_text": deriv_carousel_body,
        "tags": ["Carrossel", "12 Slides", "Big Promise Little Promises", "Branding B2B", "Phillips Letter #45"]
    },
    {
        "id": 3727,
        "title": "Anúncios: Template Completo, Formato Magalog & 3 Variações Curtas – [Phillips / Dr. Whitaker]",
        "item_type": "ad",
        "description": "Conjunto de anúncios com template longo estrutura Phillips, template de magalog de 8 páginas, 3 anúncios curtos e exemplos preenchidos para Branding e Consultoria.",
        "body_text": deriv_ad_body,
        "tags": ["Anúncios", "Magalog", "Copy Longa", "Meta Ads", "Consultoria", "Branding", "Phillips Letter #45"]
    },
    {
        "id": 3728,
        "title": "Oferta: Lead Magnet de Alto Valor, Oferta Composta & Matriz de Objeções – [Phillips / Dr. Whitaker]",
        "item_type": "letter",
        "description": "Arquitetura de oferta com relatório gratuito como porta de entrada, sistema de bônus complementares, modelo de diagnóstico e matriz de objeções.",
        "body_text": deriv_offer_body,
        "tags": ["Oferta", "Lead Magnet", "Relatório Gratuito", "Oferta Composta", "Matriz de Objeções", "Phillips Letter #45"]
    },
    {
        "id": 3729,
        "title": "Linha Editorial: 8 Pilares Editoriais, Calendário de 6 Semanas & Funil de Aquisição – [Phillips / Dr. Whitaker]",
        "item_type": "script",
        "description": "Estratégia de conteúdo em 8 pilares, diretriz editorial, calendário de 6 semanas, funil de aquisição de 8 etapas, sequência de 6 e-mails e checklist.",
        "body_text": deriv_script_body,
        "tags": ["Linha Editorial", "Calendário Editorial", "Funil de Aquisição", "Email Marketing", "Phillips Letter #45"]
    }
]

for d in derivatives_data:
    d_meta = {
        "source_file": "34. smpl_HoF_cw_45.pdf",
        "parent_item_id": 3426,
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
    
    # Update item 22 (ID 3426)
    catalog[22]["id"] = 3426
    catalog[22]["title"] = letter_title
    catalog[22]["author"] = letter_author
    catalog[22]["description"] = letter_desc
    catalog[22]["body_text"] = letter_full_body
    catalog[22]["full_text"] = f"{letter_title}\n\n{letter_full_body}"
    catalog[22]["niche"] = "Saúde e Longevidade"
    catalog[22]["product_type"] = "Relatório Especial / Newsletter de Saúde"
    catalog[22]["offer_type"] = "Core Offer / Relatório Gratuito"
    catalog[22]["awareness_level"] = "Problem Aware"
    catalog[22]["framework"] = common_framework
    catalog[22]["primary_emotion"] = "Curiosidade e Esperança"
    catalog[22]["big_idea"] = "Existem informações, possibilidades e soluções que você ainda não conhece. Ter acesso a um conhecimento organizado muda a maneira como você decide."
    catalog[22]["hook"] = "Milagres de cura comprovados pela medicina, censurados pelo sistema médico (129 curas censuradas)"
    catalog[22]["unique_mechanism"] = "Magalog Editorial, Fascinations & Free Report Lead Magnet"
    catalog[22]["key_lessons"] = key_takeaways[:5]
    catalog[22]["tags"] = letter_tags
    catalog[22]["source_file"] = "34. smpl_HoF_cw_45.pdf"
    catalog[22]["unique_mechanism_type"] = "Magalog & Fascinations"
    catalog[22]["big_idea_type"] = "Conhecimento Organizado e Descoberta"
    catalog[22]["target_niches"] = target_niches

    # Remove any old entries with IDs 3725..3729 if they exist
    catalog = [item for item in catalog if item.get('id') not in [3725, 3726, 3727, 3728, 3729]]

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
            "source_file": "34. smpl_HoF_cw_45.pdf",
            "parent_item_id": 3426,
            "framework": common_framework,
            "target_niches": target_niches,
            "tags": d["tags"]
        })

    with open(cat_path, 'w', encoding='utf-8') as f:
        json.dump(catalog, f, ensure_ascii=False, indent=2)
    print(f"Synchronized {cat_path} -> Total items: {len(catalog)}")

print("All database updates and catalog syncs completed successfully!")
