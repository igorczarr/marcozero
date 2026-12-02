import os
import re
import json
import psycopg2
from dotenv import load_dotenv

load_dotenv()

# 1. Read raw text
with open('scratch/oxford_pre_ipo_raw.txt', 'r', encoding='utf-8') as f:
    raw_text = f.read()

# Clean trailing tags
if '</USER_REQUEST>' in raw_text:
    raw_text = raw_text[:raw_text.find('</USER_REQUEST>')].strip()

pos_m1 = raw_text.find('MÓDULO 1 — TRANSCRIÇÃO INTEGRAL TRADUZIDA')
pos_m2 = raw_text.find('MÓDULO 2 — ESTUDO E DEBRIEFING ESTRATÉGICO')
pos_m3 = raw_text.find('MÓDULO 3 — EXTRAÇÃO E APLICAÇÃO PRÁTICA')

intro_text = raw_text[:pos_m1].strip()
m1_text = raw_text[pos_m1:pos_m2].strip()
m2_text = raw_text[pos_m2:pos_m3].strip()
m3_text = raw_text[pos_m3:].strip()

print(f"M1 len: {len(m1_text)}")
print(f"M2 len: {len(m2_text)}")
print(f"M3 len: {len(m3_text)}")

# Slicing M3 into 5 derivatives
m3_lines = m3_text.splitlines()

def get_m3_section_range(start_title_regex, end_title_regex=None):
    in_section = False
    collected = []
    for line in m3_lines:
        if re.match(start_title_regex, line.strip()):
            in_section = True
        elif end_title_regex and in_section and re.match(end_title_regex, line.strip()):
            break
        if in_section:
            collected.append(line)
    return "\n".join(collected).strip()

# Derivative 3775: Hook (Big Idea e 5 Ângulos, 5 Ganchos - Seções 1 e 2 de M3)
d3775_text = get_m3_section_range(r'^1\.\s+Big Idea', r'^3\.\s+Template de anúncio')

# Derivative 3776: Carousel (Template de Carrossel de 10 Slides - Seção 4 de M3)
d3776_text = get_m3_section_range(r'^4\.\s+Template de carrossel', r'^5\.\s+Extração das linhas')

# Derivative 3777: Ad (Template de Anúncio de Resposta Direta - Seção 3 de M3)
d3777_text = get_m3_section_range(r'^3\.\s+Template de anúncio', r'^4\.\s+Template de carrossel')

# Derivative 3778: Letter (Mecanismo de Oferta & Garantia - Seções 6 e 7 de M3)
d3778_text = get_m3_section_range(r'^6\.\s+Extração do mecanismo', r'^8\.\s+Debriefing final')

# Derivative 3779: Script (Linha Editorial em 6 Pilares, Ciclo de 20 Conteúdos, 4 Aprendizados & Ficha - Seções 5, 8 e 9 de M3)
d3779_editorial = get_m3_section_range(r'^5\.\s+Extração das linhas', r'^6\.\s+Extração do mecanismo')
d3779_conclusion = get_m3_section_range(r'^8\.\s+Debriefing final', None)
d3779_text = d3779_editorial + "\n\n" + d3779_conclusion

print(f"Derivative 3775 (hook): {len(d3775_text)} chars")
print(f"Derivative 3776 (carousel): {len(d3776_text)} chars")
print(f"Derivative 3777 (ad): {len(d3777_text)} chars")
print(f"Derivative 3778 (letter): {len(d3778_text)} chars")
print(f"Derivative 3779 (script): {len(d3779_text)} chars")

# Structured study fields for library_item_studies ID 41
actionable_steps = [
    "Vender uma nova percepção de mercado (assimetria de acesso e timing) antes de introduzir qualquer produto ou serviço comercial.",
    "Formular a Big Idea central em torno do custo invisível de exclusão: demonstrar que os maiores ganhos ocorrem antes de a oportunidade se tornar pública.",
    "Construir autoridade técnica por meio de formato de entrevista editorial, alternando a figura institucional de confiança com a do especialista operacional.",
    "Materializar o conhecimento intangível em um método proprietário nomeado (ex: 'As Sete Leis do Investimento Privado') com critérios verificáveis.",
    "Empilhar evidências numéricas por múltiplos ângulos (casos históricos, médias comparativas e cenários moderados de referência).",
    "Antecipar as principais objeções de risco, horizonte temporal e elegibilidade estruturando respostas processuais detalhadas antes da oferta.",
    "Arquitetar a oferta em duas camadas integradas: oportunidade transacional exclusiva de alto valor (fundo pré-IPO) combinada a um serviço de continuidade anual (Startup Investor).",
    "Reduzir o atrito decisório no call-to-action inicial encaminhando o prospect para uma página informativa sem compromisso financeiro imediato."
]

key_takeaways = [
    "A Assimetria de Acesso como Motor de Desejo: O público não busca apenas rentabilidade, mas o privilégio de cruzar a barreira que separa os investidores comuns dos insiders.",
    "Reinterpretação de Fatos Conhecidos: Reenquadrar eventos públicos familiares (IPOs de Facebook, Twitter e Uber) para revelar quem realmente capturou os maiores lucros.",
    "Autoridade Conectada ao Problema: A trajetória e as credenciais do especialista só vendem quando vinculadas diretamente ao método de seleção de oportunidades.",
    "Processo em Vez de Promessa de Segurança: Afirmações de segurança genéricas geram ceticismo; um procedimento rigoroso de diligência e diversificação gera confiança.",
    "Oferta em Duas Camadas para Maximizar LTV: Unir uma oportunidade de entrada relevante a uma assinatura de pesquisa recorrente amplia a retenção e o valor do cliente.",
    "Urgência Estrutural vs. Artificial: Justificar o limite de participantes (99 vagas) com base em restrições regulatórias da SEC confere legitimidade à escassez.",
    "Redução de Atrito no Primeiro Passo: Em ofertas de alta consideração e complexidade técnica, o CTA deve convidar à análise detalhada antes de exigir a transação.",
    "Responsabilidade na Amostragem de Dados: Médias calculadas apenas sobre casos vencedores distorcem o risco e devem ser temperadas com critérios transparentes de análise."
]

framework_breakdown = {
    "core_framework": "Private Placement Access + Stage-Gate Diligence (Seven Laws) + Two-Tier Offer (Placement + Annual Research) + Frictionless CTA",
    "conversion_flow": "Convite Confidencial com Senha -> Quebra de Atenção (Membros Chairman’s Circle) -> Revelação da Assimetria de Acesso -> Análise dos Retornos Pré-IPO (Uber, Airbnb, SpaceX) -> Entrevista com Andrew Gordon -> Trajetória e Filosofia de Investimento -> Apresentação do Portfólio de Candidatas -> As Sete Leis do Investimento Privado -> Cronograma Estimado de Saídas e Liquidez -> Lançamento da Assinatura Startup Investor -> Limite Regulatório de 99 Vagas -> CTA sem Compromisso para Página de Detalhes",
    "retention_mechanics": "Assinatura anual do Startup Investor com 4 recomendações de investimento por ano, eventos Startup Demo Day online, relatórios mensais e concierge dedicado",
    "psychological_drivers": "Aversão à perda de oportunidades históricas (FOMO), desejo de status e inclusão em círculos exclusivos, confiança em processos metodológicos e alívio pela redução de atrito decisório"
}

target_niches = [
    "Clubes de Investimento Privado, Research Financeiro e Family Offices",
    "Consultorias Estratégicas de Negócios e Fusões & Aquisições (M&A)",
    "Estúdios Boutique de Branding, Design e Posicionamento Premium",
    "Plataformas de Educação Executiva, Formações Avançadas e Comunidades",
    "Agências de Mídia de Performance e Growth para Serviços de Alto Ticket"
]

study_metadata = {
    "source_file": "10. a-private-placement-in-an-exclusive-pre-ipo-opportunity.pdf",
    "author": "Julia C. Guth & Andrew Gordon / The Oxford Club",
    "library_item_id": 3520,
    "big_idea": "Os maiores ganhos do mercado acontecem antes de uma oportunidade se tornar pública; ao acessar uma estrutura privada de coinvestimento liderada por especialistas, investidores qualificados podem superar a barreira dos insiders e participar de empresas pré-IPO em estágio avançado.",
    "hook": "Descobri pessoalmente uma maneira de permitir que você tenha acesso a uma colocação privada em uma oportunidade pré-IPO exclusiva... Reivindique imediatamente uma das 99 vagas disponíveis.",
    "unique_mechanism": "Fundo Privado de Colocação Pré-IPO (Limite de 99 Participantes via SEC) + Filtro Analítico das Sete Leis do Investimento Privado + Assinatura Anual Startup Investor",
    "framework": "Private Placement Access, Information Asymmetry, Seven Laws of Private Investing, Two-Tier Offer Architecture, SEC Regulatory Scarcity, Frictionless Discovery CTA",
    "key_takeaways": key_takeaways,
    "actionable_steps": actionable_steps,
    "target_niches": target_niches,
    "framework_breakdown": framework_breakdown
}

# Connect to DB
conn = psycopg2.connect(os.environ.get('DATABASE_URL'))
cur = conn.cursor()

# 1. Update library_items for ID 3520
primary_title = "The Oxford Club: A Private Placement in an Exclusive Pre-IPO Opportunity (Julia Guth & Andrew Gordon)"
primary_author = "Julia C. Guth & Andrew Gordon / The Oxford Club"
primary_description = "Carta de vendas de resposta direta de 48 páginas no formato editorial/entrevista: convite exclusivo para membros do Chairman’s Circle participarem de uma colocação privada pré-IPO limitada a 99 investidores, acompanhada da assinatura anual do serviço de pesquisa Startup Investor (Early Investing LLC)."
primary_tags = [
    "copywriting", "oxford-club", "julia-guth", "andrew-gordon", 
    "pre-ipo", "private-placement", "startup-investor", 
    "early-investing", "estudo-38", "biblioteca-copywriting"
]

cur.execute("SELECT metadata_json FROM library_items WHERE id = 3520")
existing_meta = cur.fetchone()[0] or {}
existing_meta.update({
    "source_file": "10. a-private-placement-in-an-exclusive-pre-ipo-opportunity.pdf",
    "author": primary_author,
    "big_idea": study_metadata["big_idea"],
    "hook": study_metadata["hook"],
    "unique_mechanism": study_metadata["unique_mechanism"],
    "framework": study_metadata["framework"],
    "niche": "Investimentos & Private Equity",
    "product_type": "Carta de Vendas de Resposta Direta / Colocação Privada",
    "offer_type": "Pre-IPO Private Placement & Research Subscription",
    "has_study": True,
    "study_id": 41
})

cur.execute("""
    UPDATE library_items
    SET title = %s,
        original_author = %s,
        description = %s,
        item_type = 'letter',
        body_text = %s,
        tags = %s,
        metadata_json = %s,
        updated_at = NOW()
    WHERE id = 3520
""", (
    primary_title,
    primary_author,
    primary_description,
    m1_text,
    json.dumps(primary_tags),
    json.dumps(existing_meta)
))
print("Updated library_items ID 3520")

# 2. Upsert library_item_studies ID 41
study_title = "A Private Placement in an Exclusive Pre-IPO Opportunity: Como Vender Acesso Antecipado, Reinterpretar o Mercado e Construir Ofertas em Duas Camadas"
cur.execute("SELECT id FROM library_item_studies WHERE id = 41 OR library_item_id = 3520")
existing_study = cur.fetchone()

if existing_study:
    cur.execute("""
        UPDATE library_item_studies
        SET library_item_id = 3520,
            title = %s,
            study_text = %s,
            practical_implementation = %s,
            actionable_steps = %s,
            key_takeaways = %s,
            framework_breakdown = %s,
            target_niches = %s,
            metadata_json = %s,
            updated_at = NOW()
        WHERE id = %s
    """, (
        study_title,
        m2_text,
        m3_text,
        json.dumps(actionable_steps),
        json.dumps(key_takeaways),
        json.dumps(framework_breakdown),
        json.dumps(target_niches),
        json.dumps(study_metadata),
        existing_study[0]
    ))
    print(f"Updated library_item_studies ID {existing_study[0]}")
else:
    cur.execute("""
        INSERT INTO library_item_studies (
            id, library_item_id, title, study_text, practical_implementation,
            actionable_steps, key_takeaways, framework_breakdown, target_niches,
            metadata_json, created_at, updated_at
        ) VALUES (
            41, 3520, %s, %s, %s, %s, %s, %s, %s, %s, NOW(), NOW()
        )
    """, (
        study_title,
        m2_text,
        m3_text,
        json.dumps(actionable_steps),
        json.dumps(key_takeaways),
        json.dumps(framework_breakdown),
        json.dumps(target_niches),
        json.dumps(study_metadata)
    ))
    print("Inserted library_item_studies ID 41")

# 3. Upsert 5 derivatives into library_items (IDs 3775 to 3779)
derivatives = [
    {
        "id": 3775,
        "title": "Ganchos & Linhas Argumentativas: Pre-IPO Placement (The Oxford Club)",
        "item_type": "hook",
        "description": "Acervo com a Big Idea de antecipação e assimetria de acesso, 5 variações estratégicas de ganchos e 5 ângulos argumentativos fundamentados na exclusividade e timing de mercado.",
        "body_text": d3775_text,
        "tags": ["ganchos", "copywriting", "oxford-club", "pre-ipo", "antecipacao", "big-idea", "estudo-38"]
    },
    {
        "id": 3776,
        "title": "Carrossel Estratégico de 10 Slides: Pre-IPO Placement (The Oxford Club)",
        "item_type": "carousel",
        "description": "Roteiro completo de carrossel de 10 slides estruturado em arco narrativo persuasivo: gancho, tensão, nova interpretação, mecanismo, estudo de caso, autoridade, objeções e chamada para ação.",
        "body_text": d3776_text,
        "tags": ["carrossel", "redes-sociais", "oxford-club", "pre-ipo", "copywriting", "instagram", "estudo-38"]
    },
    {
        "id": 3777,
        "title": "Template de Anúncio de Resposta Direta: Pre-IPO Placement (The Oxford Club)",
        "item_type": "ad",
        "description": "Modelo prático de anúncio em 10 etapas para ofertas de alta consideração: quebra de padrão, problema estrutural, nova interpretação, autoridade, demonstração de prova e seletividade.",
        "body_text": d3777_text,
        "tags": ["anuncios", "resposta-direta", "copywriting", "oxford-club", "pre-ipo", "alto-ticket", "estudo-38"]
    },
    {
        "id": 3778,
        "title": "Mecanismo de Oferta em Duas Camadas & Garantia: Pre-IPO Placement (The Oxford Club)",
        "item_type": "letter",
        "description": "Arquitetura da oferta em duas camadas (oportunidade transacional + assinatura recorrente), matriz de construção de entregáveis e diretrizes éticas para garantias operacionais de execução.",
        "body_text": d3778_text,
        "tags": ["oferta-duas-camadas", "garantia", "copywriting", "oxford-club", "startup-investor", "estudo-38"]
    },
    {
        "id": 3779,
        "title": "Linha Editorial em 6 Pilares & Ficha de Inteligência: Pre-IPO Placement (The Oxford Club)",
        "item_type": "script",
        "description": "Playbook editorial com 6 pilares de conteúdo, distribuição estratégica de 20 temas no ciclo de maturidade do lead, 4 aprendizados definitivos de copywriting e Ficha de Referência para inteligência.",
        "body_text": d3779_text,
        "tags": ["linha-editorial", "pilares-de-conteudo", "aprendizados", "ficha-de-inteligencia", "oxford-club", "estudo-38"]
    }
]

for d in derivatives:
    d_meta = {
        "parent_item_id": 3520,
        "study_id": 41,
        "study_number": 38,
        "original_study_title": "A Private Placement in an Exclusive Pre-IPO Opportunity — The Oxford Club",
        "author": primary_author,
        "source_folder": "2. Filtro_ Oferta",
        "source_file": "10. a-private-placement-in-an-exclusive-pre-ipo-opportunity.pdf"
    }
    cur.execute("SELECT id FROM library_items WHERE id = %s", (d["id"],))
    if cur.fetchone():
        cur.execute("""
            UPDATE library_items
            SET title = %s,
                original_author = %s,
                description = %s,
                item_type = %s,
                body_text = %s,
                tags = %s,
                metadata_json = %s,
                updated_at = NOW()
            WHERE id = %s
        """, (
            d["title"],
            primary_author,
            d["description"],
            d["item_type"],
            d["body_text"],
            json.dumps(d["tags"]),
            json.dumps(d_meta),
            d["id"]
        ))
        print(f"Updated derivative {d['id']}")
    else:
        cur.execute("""
            INSERT INTO library_items (
                id, title, original_author, description, item_type,
                body_text, tags, metadata_json, created_at, updated_at
            ) VALUES (
                %s, %s, %s, %s, %s, %s, %s, %s, NOW(), NOW()
            )
        """, (
            d["id"],
            d["title"],
            primary_author,
            d["description"],
            d["item_type"],
            d["body_text"],
            json.dumps(d["tags"]),
            json.dumps(d_meta)
        ))
        print(f"Inserted derivative {d['id']}")

conn.commit()
conn.close()
print("PostgreSQL operations completed successfully!")

# 4. Synchronize Catalogs
for cat_path in ['output/swipefile_catalog.json', 'frontend/public/data/swipefile_catalog.json']:
    with open(cat_path, 'r', encoding='utf-8') as f:
        catalog = json.load(f)
    
    # 4.1 Update index 116
    primary_catalog_item = {
        "id": 3520,
        "title": primary_title,
        "original_author": primary_author,
        "author": primary_author,
        "item_type": "letter",
        "description": primary_description,
        "tags": primary_tags,
        "has_study": True,
        "study_id": 41,
        "study_title": study_title,
        "study_number": 38,
        "metadata_json": existing_meta
    }
    catalog[116] = primary_catalog_item
    print(f"Updated index 116 in {cat_path}")
    
    # 4.2 Append 5 derivatives (if not already present)
    existing_ids = {item.get('id') for item in catalog if item.get('id')}
    for d in derivatives:
        if d["id"] not in existing_ids:
            deriv_cat_item = {
                "id": d["id"],
                "title": d["title"],
                "original_author": primary_author,
                "author": primary_author,
                "item_type": d["item_type"],
                "description": d["description"],
                "tags": d["tags"],
                "has_study": False,
                "study_id": 41,
                "parent_item_id": 3520,
                "study_number": 38,
                "metadata_json": {
                    "parent_item_id": 3520,
                    "study_id": 41,
                    "study_number": 38,
                    "author": primary_author,
                    "source_file": "10. a-private-placement-in-an-exclusive-pre-ipo-opportunity.pdf"
                }
            }
            catalog.append(deriv_cat_item)
            print(f"Appended derivative {d['id']} to {cat_path}")
        else:
            for idx, it in enumerate(catalog):
                if it.get('id') == d["id"]:
                    catalog[idx].update({
                        "title": d["title"],
                        "original_author": primary_author,
                        "description": d["description"],
                        "item_type": d["item_type"],
                        "tags": d["tags"]
                    })
                    print(f"Updated existing derivative {d['id']} at index {idx} in {cat_path}")
    
    with open(cat_path, 'w', encoding='utf-8') as f:
        json.dump(catalog, f, ensure_ascii=False, indent=2)
    print(f"Catalog {cat_path} saved! Total items: {len(catalog)}")
