import json
import sys
import psycopg2
from dotenv import load_dotenv
import os

load_dotenv()

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

# 1. Read Raw Text
with open('scratch/pdr_49_raw.txt', 'r', encoding='utf-8') as f:
    raw_text = f.read()

# Strip any wrapper
if "</USER_REQUEST>" in raw_text:
    raw_text = raw_text.replace("</USER_REQUEST>", "").strip()
if "<USER_REQUEST>" in raw_text:
    pos_req = raw_text.find("BOB BLY'S PHYSICIANS' DESK REFERENCE LETTER #49")
    if pos_req != -1:
        raw_text = raw_text[pos_req:].strip()

pos_mod1 = raw_text.find("MÓDULO 1 — TRANSCRIÇÃO INTEGRAL TRADUZIDA")
pos_mod2 = raw_text.find("MÓDULO 2 — DEBRIEFING E ANÁLISE ESTRATÉGICA")
pos_mod3 = raw_text.find("MÓDULO 3 — EXTRAÇÃO E IMPLEMENTAÇÃO ESTRATÉGICA")

assert pos_mod1 != -1 and pos_mod2 != -1 and pos_mod3 != -1, "Module headers not found!"

intro_text = raw_text[:pos_mod1].strip()
mod1_text = raw_text[pos_mod1:pos_mod2].strip()
if mod1_text.endswith("36. smpl_HoF_cw_49.pdf"):
    mod1_text = mod1_text[:-len("36. smpl_HoF_cw_49.pdf")].strip()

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
# 1. Ganchos: Tópico 22 + Tópico 33 (Aplicação por segmento)
deriv_hook_t22 = extract_section("22. Cinco variações de gancho", "23. Linhas argumentativas")
deriv_hook_t33 = extract_section("33. Aplicação por segmento — como utilizar o mecanismo de atualização", "34. Matriz de objeções")

deriv_hook_body = (
    "# Ganchos Estratégicos: Reativação de Clientes & Obsolescência Programada\n"
    "**Inspiração Histórica:** Bob Bly – Physicians' Desk Reference 2005 (AWAI Direct Mail Hall of Fame, págs. 308–314)\n"
    "**Mecanismo Persuasivo:** Customer Reactivation, Product Obsolescence & Familiarity Leverage\n\n"
    f"{deriv_hook_t22}\n\n"
    "## Matriz de Aplicação por Segmento: O Motivo Real da Recompra\n\n"
    f"{deriv_hook_t33}"
)

# 2. Carrosséis: Tópico 39 (Template 12 slides) + Tópico 31 (Branding) + Tópico 32 (Consultoria)
deriv_car_t39 = extract_section("39. Template de carrossel completo — atualização e recompra", "40. Testes A/B")
deriv_car_t31_sub = extract_section("31.2. Anúncio de recompra para antigos clientes", "31.3. Aplicação dos mecanismos da carta")
deriv_car_t32_sub = extract_section("32.2. Anúncio preenchido", "33. Aplicação por segmento")

deriv_carousel_body = (
    "# Estruturas de Carrossel de Retenção: Você Já Conhece Nossa Solução, Mas Sabe o Que Mudou? (12 Slides)\n"
    "**Inspiração Histórica:** Bob Bly's Physicians' Desk Reference Letter #49\n\n"
    f"{deriv_car_t39}\n\n"
    "## Roteiro de Carrossel Aplicado a Branding B2B\n\n"
    f"{deriv_car_t31_sub}\n\n"
    "## Roteiro de Carrossel Aplicado a Consultoria Empresarial\n\n"
    f"{deriv_car_t32_sub}"
)

# 3. Anúncios: Tópicos 29, 30 + Tópicos 37, 38 + Aplicações 31 e 32
deriv_ad_t29_30 = extract_section("29. Template completo de Snap Pack — campanha de recompra", "31. Aplicação completa")
deriv_ad_t37_38 = extract_section("37. Template completo de anúncio — estrutura Bob Bly", "39. Template de carrossel completo")

deriv_ad_body = (
    "# Conjunto de Anúncios de Resposta Direta, Formato Snap Pack & Campanha de Reativação\n"
    "**Inspiração Histórica:** Bob Bly's Physicians' Desk Reference Letter #49\n\n"
    f"{deriv_ad_t29_30}\n\n"
    f"{deriv_ad_t37_38}"
)

# 4. Oferta: Tópicos 27, 28 + Tópico 34 (Matriz de Objeções)
deriv_off_t27_28 = extract_section("27. Mecanismo de oferta — construir uma oferta de recompra completa", "29. Template completo de Snap Pack")
deriv_off_t34 = extract_section("34. Matriz de objeções — como antecipar as barreiras da recompra", "35. Funil de aquisição e recompra")

deriv_offer_body = (
    "# Arquitetura de Oferta: Recompra com Standing Order, Bônus Complementar & Matriz de Objeções\n"
    "**Inspiração Histórica:** Bob Bly's Physicians' Desk Reference Letter #49\n\n"
    f"{deriv_off_t27_28}\n\n"
    f"{deriv_off_t34}"
)

# 5. Linha Editorial: Tópicos 23 a 26 + Tópicos 35, 36 + Tópicos 40 a 42
deriv_ed_t23_26 = extract_section("23. Linhas argumentativas — dez argumentos para sustentar a recompra", "27. Mecanismo de oferta")
deriv_ed_t35_36 = extract_section("35. Funil de aquisição e recompra inspirado na PDR Letter #49", "37. Template completo de anúncio")
deriv_ed_t40_42 = extract_section("40. Testes A/B — como identificar o melhor argumento de recompra", "43. Comparação com as cartas anteriores")

deriv_script_body = (
    "# Linha Editorial de Retenção em 8 Pilares, Calendário de 6 Semanas & Sequência de 5 E-mails\n"
    "**Inspiração Histórica:** Bob Bly's Physicians' Desk Reference Letter #49\n\n"
    f"{deriv_ed_t23_26}\n\n"
    f"{deriv_ed_t35_36}\n\n"
    f"{deriv_ed_t40_42}"
)

print(f"Derivative Hook length: {len(deriv_hook_body)} chars")
print(f"Derivative Carousel length: {len(deriv_carousel_body)} chars")
print(f"Derivative Ad length: {len(deriv_ad_body)} chars")
print(f"Derivative Offer length: {len(deriv_offer_body)} chars")
print(f"Derivative Script length: {len(deriv_script_body)} chars")

target_niches = [
    "Assinaturas Profissionais, Anuários e Publicações Técnicas",
    "Softwares B2B, SaaS e Atualizações de Versão/Plano",
    "Estúdios de Branding, Identidade Estratégica e Expansão de Ativos",
    "Consultorias Empresariais, Diagnósticos e Ciclos de Revisão",
    "Educação Corporativa, Treinamentos Continuados e Certificações"
]

common_framework = "Customer Reactivation, Personalized Copy, Product Obsolescence, Product Ladder, Cross-Selling, Free Gift, Standing Order & Prepayment Incentive"

# Database Operations
conn = psycopg2.connect(os.getenv("DATABASE_URL"))
cur = conn.cursor()

# 1. Update library_items row for Letter #49 (ID: 3429)
letter_title = "Bob Bly's Physicians' Desk Reference Letter #49 (PDR 2005 Snap Pack)"
letter_author = "Bob Bly / Thomson PDR / AWAI Direct Mail Hall of Fame"
letter_desc = (
    "Correspondência direta clássica no formato Snap Pack de Bob Bly para o Physicians' Desk Reference (AWAI Direct Mail Hall of Fame, páginas 308–314). "
    "Engenharia de reativação de clientes anteriores (Customer Reactivation), obsolescência de informação técnica, cross-selling de 7 títulos complementares, "
    "incentivo de pagamento antecipado e assinatura recorrente anual (Standing Order)."
)
letter_tags = [
    "Physicians Desk Reference",
    "PDR",
    "Bob Bly",
    "AWAI Hall of Fame",
    "Snap Pack",
    "Customer Reactivation",
    "Standing Order",
    "Cross-Selling",
    "Product Obsolescence",
    "Recompra"
]
letter_metadata = {
    "source_file": "36. smpl_HoF_cw_49.pdf",
    "format": "Snap Pack / Direct Mail de 7 páginas",
    "pages": "308-314",
    "product_type": "Compêndio Médico Anual & Catálogo de Publicações Complementares",
    "framework": common_framework,
    "target_niches": target_niches,
    "word_count": len(letter_full_body.split()),
    "unique_mechanism": "Customer Reactivation, Snap Pack Format & Standing Order Renewal",
    "primary_emotion": "Responsabilidade Profissional, Aversão à Perda e Conveniência"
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
    WHERE id = 3429;
""", (
    letter_title,
    letter_author,
    letter_desc,
    letter_full_body,
    json.dumps(letter_tags, ensure_ascii=False),
    json.dumps(letter_metadata, ensure_ascii=False)
))
print("Updated library_items row 3429.")

# 2. Upsert study in library_item_studies
key_takeaways = [
    "Customer Reactivation & Base Instalada: A campanha é direcionada a antigos compradores; o texto não gasta tempo explicando o que é o PDR, partindo do pressuposto de que o leitor já reconhece a sigla e confia na obra.",
    "Product Obsolescence (Obsolescência de Informação): A headline não tenta vender um livro novo, mas alerta para o perigo de continuar usando uma referência defasada em prescrições médicas diárias.",
    "Formato Snap Pack como Roteiro Físico: Embalagem postal interativa com abas que revelam a mensagem em camadas lógicas (identificação -> alerta -> apresentação -> bônus -> formulário/catálogo).",
    "Standing Order (Recorrência Anual Automática): Transforma uma compra avulsa anual em um programa contínuo com envio automático das edições futuras após aviso prévio.",
    "Prepayment Incentive (Incentivo Financeiro): Frete grátis e US$ 9,95 de desconto por livro para pagamento imediato, penalizando a opção 'fature-me depois' para reduzir inadimplência.",
    "Free Gift Alinhado (Pocket Dosing Guide): O bônus oferecido pela adesão ao Standing Order resolve um erro comum de dosagem (Harvard) e complementa o grande volume de mesa.",
    "Product Ladder & Cross-Selling: Apresentação de 7 títulos complementares especializados (fitoterápicos, suplementos, saúde mental, oftalmologia) para elevar o ticket médio.",
    "Order Form Optimization: O formulário é um instrumento ativo de conversão e cálculo, integrando códigos de produto, fax, cartão e escolha de plano recorrente."
]

actionable_steps = [
    "Mapear a base histórica de clientes e segmentar por produto adquirido, data da compra e estágio atual do negócio.",
    "Construir a Big Idea da recompra baseada na evolução do cliente: o produto antigo cumpriu seu papel, mas novas demandas exigem atualização.",
    "Estruturar o gancho de entrada questionando a obsolescência da solução atual sem desvalorizar a compra inicial.",
    "Desenvolver a oferta com ancoragem de preço (preço de referência vs preço de atualização com desconto).",
    "Incluir um bônus de utilidade imediata (guia rápido/checklist) atrelado à adesão ao programa de continuidade/recorrência.",
    "Oferecer incentivo financeiro para pagamento antecipado (desconto extra e frete grátis) versus faturamento posterior.",
    "Ativar linha editorial em 8 pilares demonstrando o que mudou, bastidores das melhorias e tutoriais de uso avançado.",
    "Implementar fluxo de automação de 5 e-mails para antigos clientes e rodar testes A/B medindo taxa de recompra e LTV."
]

framework_breakdown = {
    "core_framework": "Customer Reactivation + Product Obsolescence + Standing Order Engine",
    "conversion_flow": "Reativação por Histórico -> Demonstração de Mudanças -> Cross-Sell de Catálogo -> Bônus por Recorrência",
    "financial_incentives": "Desconto de mais de 30% + US$ 9,95 de economia extra e frete grátis no pagamento antecipado",
    "retention_mechanics": "Standing Order com menor preço garantido, entrega prioritária e envio automático anual após aviso prévio"
}

study_title = "Estudo Estratégico & Engenharia de Retenção: Bob Bly – Physicians' Desk Reference (Letter #49)"
study_metadata = {
    "source_file": "36. smpl_HoF_cw_49.pdf",
    "pages": "308-314",
    "study_number": 30,
    "framework": common_framework,
    "topics_covered": "1 a 48 completos",
    "target_niches": target_niches
}

cur.execute("SELECT id FROM library_item_studies WHERE library_item_id = 3429;")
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
        WHERE library_item_id = 3429;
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
    print(f"Updated existing study {study_exist[0]} for library item 3429.")
else:
    cur.execute("""
        INSERT INTO library_item_studies (
            library_item_id, title, study_text, practical_implementation,
            key_takeaways, actionable_steps, framework_breakdown, target_niches,
            metadata_json, created_at, updated_at
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, NOW(), NOW())
        RETURNING id;
    """, (
        3429,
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
    print(f"Inserted new study {new_study_id} for library item 3429.")

# 3. Insert or update 5 Derivatives: IDs 3735 to 3739
derivatives_data = [
    {
        "id": 3735,
        "title": "Ganchos: Reativação de Clientes & Obsolescência Programada – [Bob Bly / PDR]",
        "item_type": "hook",
        "description": "Cinco variações estratégicas de gancho focadas em reativação de clientes anteriores, obsolescência técnica de soluções e matriz de aplicação setorial de recompra.",
        "body_text": deriv_hook_body,
        "tags": ["Ganchos", "Customer Reactivation", "Product Obsolescence", "Recompra", "Bob Bly", "PDR"]
    },
    {
        "id": 3736,
        "title": "Carrossel: Você Já Conhece Nossa Solução, Mas Sabe o Que Mudou? (12 Slides) – [Bob Bly / PDR]",
        "item_type": "carousel",
        "description": "Template completo de carrossel de 12 slides para reativação de clientes, com comparativo de evolução e aplicações preenchidas para Branding B2B e Consultoria.",
        "body_text": deriv_carousel_body,
        "tags": ["Carrossel", "12 Slides", "Reativação", "Branding B2B", "Consultoria", "PDR"]
    },
    {
        "id": 3737,
        "title": "Anúncios: Formato Snap Pack, Reativação & 3 Variações Curtas – [Bob Bly / PDR]",
        "item_type": "ad",
        "description": "Conjunto de anúncios no formato postal Snap Pack em camadas, modelo de e-mail de recompra e 3 anúncios curtos de reativação com alto apelo de continuidade.",
        "body_text": deriv_ad_body,
        "tags": ["Anúncios", "Snap Pack", "Customer Reactivation", "Copy de Recompra", "Bob Bly", "PDR"]
    },
    {
        "id": 3738,
        "title": "Oferta: Recompra com Standing Order, Bônus Complementar & Matriz de Objeções – [Bob Bly / PDR]",
        "item_type": "letter",
        "description": "Mecanismo de oferta completa com ancoragem de preço, programa recorrente Standing Order, bônus de alto valor percebido e matriz completa de objeções da recompra.",
        "body_text": deriv_offer_body,
        "tags": ["Oferta", "Standing Order", "Recorrência", "Cross-Selling", "Matriz de Objeções", "Bob Bly", "PDR"]
    },
    {
        "id": 3739,
        "title": "Linha Editorial: 8 Pilares de Retenção, Calendário de 6 Semanas & Sequência de 5 E-mails – [Bob Bly / PDR]",
        "item_type": "script",
        "description": "Estratégia editorial em 8 pilares focada em retenção e valor do cliente, calendário de 6 semanas, funil CRM, sequência completa de 5 e-mails e checklist.",
        "body_text": deriv_script_body,
        "tags": ["Linha Editorial", "Calendário Editorial", "Retenção", "Email Marketing", "CRM", "Bob Bly", "PDR"]
    }
]

for d in derivatives_data:
    d_meta = {
        "source_file": "36. smpl_HoF_cw_49.pdf",
        "parent_item_id": 3429,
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
    
    # Update item 25 (ID 3429)
    catalog[25]["id"] = 3429
    catalog[25]["title"] = letter_title
    catalog[25]["author"] = letter_author
    catalog[25]["description"] = letter_desc
    catalog[25]["body_text"] = letter_full_body
    catalog[25]["full_text"] = f"{letter_title}\n\n{letter_full_body}"
    catalog[25]["niche"] = "Saúde, Medicina e Referências Profissionais"
    catalog[25]["product_type"] = "Compêndio Médico Anual & Catálogo de Publicações Complementares"
    catalog[25]["offer_type"] = "Core Offer / Snap Pack de Reativação"
    catalog[25]["awareness_level"] = "Most Aware (Antigos Compradores)"
    catalog[25]["framework"] = common_framework
    catalog[25]["primary_emotion"] = "Responsabilidade Profissional e Aversão à Perda"
    catalog[25]["big_idea"] = "Uma solução que você já confia precisa acompanhar a evolução das suas necessidades. Não basta adquirir uma ferramenta uma vez: é preciso mantê-la atualizada."
    catalog[25]["hook"] = "Não confie em informações medicamentosas desatualizadas!"
    catalog[25]["unique_mechanism"] = "Customer Reactivation, Snap Pack Format & Standing Order Renewal"
    catalog[25]["key_lessons"] = key_takeaways[:5]
    catalog[25]["tags"] = letter_tags
    catalog[25]["source_file"] = "36. smpl_HoF_cw_49.pdf"
    catalog[25]["unique_mechanism_type"] = "Customer Reactivation & Standing Order"
    catalog[25]["big_idea_type"] = "Recompra, Atualização e Retenção de Clientes"
    catalog[25]["target_niches"] = target_niches

    # Remove any old entries with IDs 3735..3739 if they exist
    catalog = [item for item in catalog if item.get('id') not in [3735, 3736, 3737, 3738, 3739]]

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
            "source_file": "36. smpl_HoF_cw_49.pdf",
            "parent_item_id": 3429,
            "framework": common_framework,
            "target_niches": target_niches,
            "tags": d["tags"]
        })

    with open(cat_path, 'w', encoding='utf-8') as f:
        json.dump(catalog, f, ensure_ascii=False, indent=2)
    print(f"Synchronized {cat_path} -> Total items: {len(catalog)}")

print("All database updates and catalog syncs completed successfully!")
