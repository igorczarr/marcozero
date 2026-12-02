import os
import re
import json
import psycopg2
from dotenv import load_dotenv

load_dotenv()

# 1. Read raw text
with open('scratch/cold_sweat_raw.txt', 'r', encoding='utf-8') as f:
    raw_text = f.read()

# Clean trailing tags
if '</USER_REQUEST>' in raw_text:
    raw_text = raw_text[:raw_text.find('</USER_REQUEST>')].strip()

pos_m1 = raw_text.find('MÓDULO 1 — TRANSCRIÇÃO TRADUZIDA INTEGRAL')
if pos_m1 == -1:
    pos_m1 = raw_text.find('MÓDULO 1 — TRANSCRIÇÃO')

pos_m2 = raw_text.find('MÓDULO 2 — ESTUDO E DEBRIEFING ESTRATÉGICO')
if pos_m2 == -1:
    pos_m2 = raw_text.find('MÓDULO 2 — ESTUDO E DEBRIEFING')

pos_m3 = raw_text.find('MÓDULO 3 — EXTRAÇÃO E APLICAÇÃO PRÁTICA')
if pos_m3 == -1:
    pos_m3 = raw_text.find('MÓDULO 3 — EXTRAÇÃO E APLICAÇÃO')

intro_text = raw_text[:pos_m1].strip()
m1_text = raw_text[pos_m1:pos_m2].strip()
m2_text = raw_text[pos_m2:pos_m3].strip()
m3_text = raw_text[pos_m3:].strip()

print(f"M1 len: {len(m1_text)} chars")
print(f"M2 len: {len(m2_text)} chars")
print(f"M3 len: {len(m3_text)} chars")

# Slicing M3 into 5 derivatives
m3_lines = m3_text.splitlines()

def get_m3_section_range(start_title_regex, end_title_regex=None, include_before=False):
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

# Derivative 3780: Hook (Intro de M3 + Big Idea & Ângulos + 5 Ganchos - Seções 1 e 2 de M3)
m3_intro_lines = []
for line in m3_lines:
    if re.match(r'^1\.\s+EXTRAÇÃO DA BIG IDEA', line.strip()):
        break
    m3_intro_lines.append(line)
m3_intro = "\n".join(m3_intro_lines).strip()

d3780_body = get_m3_section_range(r'^1\.\s+EXTRAÇÃO DA BIG IDEA', r'^3\.\s+TEMPLATE DE ANÚNCIO')
d3780_text = m3_intro + "\n\n" + d3780_body if m3_intro else d3780_body

# Derivative 3781: Carousel (Template de Carrossel de 12 Slides - Seção 4 de M3)
d3781_text = get_m3_section_range(r'^4\.\s+TEMPLATE DE CARROSSEL', r'^5\.\s+EXTRAÇÃO DAS LINHAS')

# Derivative 3782: Ad (Template de Anúncio de Resposta Direta - Seção 3 de M3)
d3782_text = get_m3_section_range(r'^3\.\s+TEMPLATE DE ANÚNCIO', r'^4\.\s+TEMPLATE DE CARROSSEL')

# Derivative 3783: Letter (Mecanismo de Oferta em Biblioteca, Template de 10 Elementos & Garantia de 90 Dias - Seções 7, 8 e 9 de M3)
d3783_text = get_m3_section_range(r'^7\.\s+EXTRAÇÃO DO MECANISMO DE OFERTA', r'^10\.\s+A ARQUITETURA COMPLETA')

# Derivative 3784: Script (Linhas Argumentativas em 7 Pilares, 20 Pautas Editoriais, Arquitetura de 12 Etapas, Ficha & Comparativo - Seções 5, 6, 10, 11 e 12 de M3)
d3784_part1 = get_m3_section_range(r'^5\.\s+EXTRAÇÃO DAS LINHAS', r'^7\.\s+EXTRAÇÃO DO MECANISMO DE OFERTA')
d3784_part2 = get_m3_section_range(r'^10\.\s+A ARQUITETURA COMPLETA', None)
d3784_text = d3784_part1 + "\n\n" + d3784_part2

print(f"Derivative 3780 (hook): {len(d3780_text)} chars")
print(f"Derivative 3781 (carousel): {len(d3781_text)} chars")
print(f"Derivative 3782 (ad): {len(d3782_text)} chars")
print(f"Derivative 3783 (letter): {len(d3783_text)} chars")
print(f"Derivative 3784 (script): {len(d3784_text)} chars")

# Structured study fields for library_item_studies ID 42
actionable_steps = [
    "Iniciar a comunicação com uma cena sensorial cotidiana imersiva (horário exato, ação corriqueira que falha) para capturar a atenção imediata antes de falar em soluções.",
    "Quebrar o viés da normalidade demonstrando que sistemas complexos não entram em colapso gradualmente, mas por interrupção súbita de fluxo.",
    "Desconstruir diagnósticos superficiais separando a causa aparente (dívida pública, desgoverno) da causa mecânica real (fragilidade da teia de crédito eletrônico).",
    "Recorrer a precedentes históricos e analogias acessíveis (Roma Antiga, Lei de Gresham, Argentina) para validar a tese sem recorrer a jargão acadêmico.",
    "Construir autoridade pessoal profunda por meio da vulnerabilidade controlada e do histórico de independência editorial do autor/fundador.",
    "Estruturar a oferta comercial como uma 'Biblioteca de Conhecimento' empilhando relatórios complementares que tratam cada desdobramento do problema.",
    "Eliminar o risco percebido do front-end fixando um preço de entrada simbólico (US$ 39) com ancoragem de valor nobre (livro físico e 5 manuais).",
    "Oferecer uma garantia incondicional estendida (90 dias ou mais) com o compromisso de que o cliente mantém todos os relatórios mesmo em caso de cancelamento."
]

key_takeaways = [
    "O Viés da Normalidade como Maior Obstáculo Persuasivo: O público assume que o amanhã repetirá o hoje; para despertar ação imediata, a copy precisa expor a fragilidade invisível dessa premissa.",
    "Narrativa Cinematográfica em Vez de Tese Fria: Uma cena viva de um cartão bancário rejeitado às 17h37 gera mais identificação e urgência do que gráficos abstratos de dívida.",
    "Diferenciação Mecânica entre Crédito e Dinheiro Físico: Esclarecer que as pessoas não possuem dinheiro em contas, mas promessas digitais de crédito, altera radicalmente o modelo mental do leitor.",
    "A Autoridade do Criador Independente: Apresentar a trajetória de Bill Bonner construindo um império editorial global reforça a credibilidade necessária para sustentar previsões contraintuitivas.",
    "Empilhamento de Biblioteca vs. Produto Único: A newsletter mensal se torna irresistível porque vem embalada por 5 relatórios de inteligência prática que funcionam como apólice de seguro.",
    "A Ancoragem Pela Proporção Simbólica: Reduzir a oferta a uma fração do custo de bens cotidianos ($39 por ano) neutraliza a objeção financeira inicial.",
    "Garantia de Confiança Absoluta (Keep the Reports): Permitir retenção permanente dos materiais bônus inverte o risco e remove o medo de decepção ou arrependimento do comprador.",
    "Equilíbrio Ético na Comunicação de Risco: Diferenciar a mecânica da persuasão de urgência da responsabilidade de não promover pânico desmedido ou desinformação factual."
]

framework_breakdown = {
    "core_framework": "Cinematic Narrative Opening (ATM 5:37 PM) + Normalcy Bias Deconstruction (Credit vs Physical Money) + Deep Institutional Authority (Founder Legacy) + Knowledge Library Value Stacking (5 Reports + Hormegeddon Book) + 90-Day Zero-Risk Guarantee",
    "conversion_flow": "Cena Sensorial de Tensão Cotidiana (Caixa Eletrônico 17h37) -> Quebra do Viés da Normalidade (O Dinheiro Não Acabou, o Crédito Parou) -> Dissociação Fato Real vs Falsa Causa (Não é Dívida Pública, é Fragilidade do Sistema) -> Ancoragem em Analogias Históricas (Roma, John Law, Argentina) -> Construção de Autoridade do Fundador (Bill Bonner / Agora Inc.) -> Amplificação do Custo da Inação (Cenários Práticos de Bloqueio) -> Apresentação do Mecanismo de Preservação Patrimonial -> Empilhamento da Biblioteca de 5 Relatórios Especiais + Livro Hormegeddon -> Oferta Front-End Acessível (US$ 39/ano com 50% off) -> Garantia Incondicional de 90 Dias com Retenção dos Bônus -> Fechamento com Urgência Temporal e Moral",
    "retention_mechanics": "Assinatura anual da newsletter The Bill Bonner Letter com edições mensais, cartas e despachos semanais privados, atualizações de carteira e biblioteca viva de dossiês de defesa patrimonial",
    "psychological_drivers": "Medo da ruptura súbita da normalidade (Normalcy Bias), aversão ao risco de perda patrimonial e desabastecimento, validação por analogia histórica, confiança no pioneirismo do autor e alívio pela redução drástica do risco transacional"
}

target_niches = [
    "Gestão Patrimonial, Family Offices, Criptoativos e Proteção de Capital",
    "Mercado Imobiliário, Ativos Reais, Terras e Blindagem Patrimonial",
    "Consultoria Empresarial, Gestão de Continuidade de Negócios e Riscos Operacionais",
    "Educação Financeira, Macroeconomia e Newsletters de Inteligência Independente",
    "Infoprodutos e Mentorias Premium de Alta Resposta Direta e Construção de Autoridade"
]

study_metadata = {
    "source_file": "11. theres-a-cold-sweat-on-the-back-of-your-neck.pdf",
    "author": "Bill Bonner / Agora Inc. (Bonner & Partners)",
    "library_item_id": 3525,
    "big_idea": "O sistema financeiro moderno não opera com dinheiro físico, mas com uma teia frágil de crédito eletrônico; quando o crédito colapsa, a normalidade cotidiana evapora instantaneamente — e a única salvação é proteger seu patrimônio com ativos tangíveis e estratégias fora do circuito bancário tradicional.",
    "hook": "Há um suor frio escorrendo pela sua nuca. Eram 17h37 quando o caixa eletrônico rejeitou seu cartão... e o problema não é a sua conta, é a rede.",
    "unique_mechanism": "Narrativa Cinematográfica em Primeira Pessoa + Desconstrução do Viés da Normalidade (Crédito vs. Papel-Moeda) + Empilhamento de Biblioteca de Sobrevivência Financeira (5 Guias Práticos + Livro Hormegeddon) + Reversão Total de Risco (90 Dias)",
    "framework": "Cinematic Narrative Opening, Normalcy Bias Inversion, Systemic Credit Disruption, Institutional Founder Authority, Knowledge Stack Architecture, 90-Day Full Reversal Guarantee",
    "key_takeaways": key_takeaways,
    "actionable_steps": actionable_steps,
    "target_niches": target_niches,
    "framework_breakdown": framework_breakdown
}

# Connect to DB
conn = psycopg2.connect(os.environ.get('DATABASE_URL'))
cur = conn.cursor()

# 1. Update library_items for ID 3525
primary_title = "Agora Inc.: There's a Cold Sweat on the Back of Your Neck — The Great American Credit Collapse (Bill Bonner)"
primary_author = "Bill Bonner / Agora Inc. (Bonner & Partners)"
primary_description = "Carta clássica de resposta direta de 49 páginas escrita pelo fundador da Agora Inc., Bill Bonner: narrativa cinematográfica imersiva que desconstrói o viés da normalidade econômica, prevendo o colapso do sistema de crédito e oferecendo uma biblioteca completa de preservação de patrimônio por US$ 39 com 90 dias de garantia."
primary_tags = [
    "copywriting", "agora-inc", "bill-bonner", "resposta-direta", 
    "cold-sweat", "vies-da-normalidade", "colapso-do-credito", 
    "empilhamento-de-valor", "estudo-39", "biblioteca-copywriting"
]

cur.execute("SELECT metadata_json FROM library_items WHERE id = 3525")
row = cur.fetchone()
existing_meta = row[0] if row and row[0] else {}
existing_meta.update({
    "source_file": "11. theres-a-cold-sweat-on-the-back-of-your-neck.pdf",
    "author": primary_author,
    "big_idea": study_metadata["big_idea"],
    "hook": study_metadata["hook"],
    "unique_mechanism": study_metadata["unique_mechanism"],
    "framework": study_metadata["framework"],
    "niche": "Finanças & Preservação Patrimonial",
    "product_type": "Carta de Vendas de Resposta Direta / Newsletter Financeira",
    "offer_type": "Front-End Annual Subscription with 5 Value-Stacked Reports",
    "has_study": True,
    "study_id": 42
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
    WHERE id = 3525
""", (
    primary_title,
    primary_author,
    primary_description,
    m1_text,
    json.dumps(primary_tags),
    json.dumps(existing_meta)
))
print("Updated library_items ID 3525")

# 2. Upsert library_item_studies ID 42
study_title = "There’s a Cold Sweat on the Back of Your Neck: Como Utilizar Narrativa Cinematográfica, o Viés da Normalidade e Empilhamento de Valor para Vender Resposta Direta"
cur.execute("SELECT id FROM library_item_studies WHERE id = 42 OR library_item_id = 3525")
existing_study = cur.fetchone()

if existing_study:
    cur.execute("""
        UPDATE library_item_studies
        SET library_item_id = 3525,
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
            42, 3525, %s, %s, %s, %s, %s, %s, %s, %s, NOW(), NOW()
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
    print("Inserted library_item_studies ID 42")

# 3. Upsert 5 derivatives into library_items (IDs 3780 to 3784)
derivatives = [
    {
        "id": 3780,
        "title": "Ganchos & Linhas Argumentativas: There's a Cold Sweat on the Back of Your Neck (Bill Bonner / Agora Inc.)",
        "item_type": "hook",
        "description": "Extração da Big Idea de ruptura de normalidade, 5 variações estratégicas de ganchos (tensão sensorial, contradição de dados, desmistificação de causas, pergunta provocativa e perspectiva histórica) e 5 ângulos argumentativos fundamentados no colapso sistêmico do crédito.",
        "body_text": d3780_text,
        "tags": ["ganchos", "copywriting", "agora-inc", "bill-bonner", "cold-sweat", "vies-da-normalidade", "big-idea", "estudo-39"]
    },
    {
        "id": 3781,
        "title": "Carrossel Estratégico de 12 Slides: A Falha Invisível do Sistema (Bill Bonner / Agora Inc.)",
        "item_type": "carousel",
        "description": "Roteiro completo de carrossel de 12 slides estruturado em progressão narrativa cinematográfica: gancho sensorial, quebra da normalidade, o mistério do cartão recusado, o erro comum de diagnóstico, a revelação do mecanismo do crédito, analogia histórica, amplificação das consequências, posicionamento da solução e CTA educativo.",
        "body_text": d3781_text,
        "tags": ["carrossel", "redes-sociais", "agora-inc", "bill-bonner", "copywriting", "narrativa-cinematografica", "instagram", "estudo-39"]
    },
    {
        "id": 3782,
        "title": "Template de Anúncio de Resposta Direta & Narrativa Cinematográfica (Bill Bonner / Agora Inc.)",
        "item_type": "ad",
        "description": "Modelo prático de anúncio em 10 etapas adaptando a estrutura narrativa de Bill Bonner: cena sensorial imersiva, quebra do viés de normalidade, nova explicação da causa raiz, amplificação das consequências cotidianas, autoridade editorial e transição para o mecanismo de proteção.",
        "body_text": d3782_text,
        "tags": ["anuncios", "resposta-direta", "copywriting", "agora-inc", "bill-bonner", "storytelling", "cold-sweat", "estudo-39"]
    },
    {
        "id": 3783,
        "title": "Arquitetura de Oferta por Empilhamento de Biblioteca & Garantia de 90 Dias (Bill Bonner / Agora Inc.)",
        "item_type": "letter",
        "description": "Mecanismo de oferta por biblioteca de conhecimento (produto principal + 5 relatórios especiais + livro físico/digital), matriz de construção de oferta em 10 elementos e estrutura de garantia estendida de 90 dias com retenção integral dos bônus.",
        "body_text": d3783_text,
        "tags": ["oferta-irresistivel", "empilhamento-de-valor", "garantia-90-dias", "copywriting", "agora-inc", "bill-bonner", "estudo-39"]
    },
    {
        "id": 3784,
        "title": "Linha Editorial em 7 Pilares, Ciclo de 20 Conteúdos & Ficha de Inteligência (Bill Bonner / Agora Inc.)",
        "item_type": "script",
        "description": "Matriz de 7 pilares editoriais contínuos, ciclo completo de 20 pautas estratégicas para maturidade do lead, arquitetura de reutilização em 12 etapas, Ficha de Referência para inteligência e comparativo estratégico com o modelo de Private Placement.",
        "body_text": d3784_text,
        "tags": ["linha-editorial", "pilares-de-conteudo", "calendario-editorial", "ficha-de-inteligencia", "agora-inc", "bill-bonner", "estudo-39"]
    }
]

for d in derivatives:
    d_meta = {
        "parent_item_id": 3525,
        "study_id": 42,
        "study_number": 39,
        "original_study_title": "There’s a Cold Sweat on the Back of Your Neck — Bill Bonner / Agora Inc.",
        "author": primary_author,
        "source_folder": "2. Filtro_ Oferta",
        "source_file": "11. theres-a-cold-sweat-on-the-back-of-your-neck.pdf"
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
    
    # 4.1 Update index 121
    primary_catalog_item = {
        "id": 3525,
        "title": primary_title,
        "original_author": primary_author,
        "author": primary_author,
        "item_type": "letter",
        "description": primary_description,
        "tags": primary_tags,
        "has_study": True,
        "study_id": 42,
        "study_title": study_title,
        "study_number": 39,
        "metadata_json": existing_meta
    }
    catalog[121] = primary_catalog_item
    print(f"Updated index 121 in {cat_path}")
    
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
                "study_id": 42,
                "parent_item_id": 3525,
                "study_number": 39,
                "metadata_json": {
                    "parent_item_id": 3525,
                    "study_id": 42,
                    "study_number": 39,
                    "author": primary_author,
                    "source_file": "11. theres-a-cold-sweat-on-the-back-of-your-neck.pdf"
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
