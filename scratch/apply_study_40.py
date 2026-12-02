import os
import re
import json
import psycopg2
from dotenv import load_dotenv

load_dotenv()

# 1. Read raw text
with open('scratch/cafezinho_raw.txt', 'r', encoding='utf-8') as f:
    raw_text = f.read()

# Clean trailing tags
if '</USER_REQUEST>' in raw_text:
    raw_text = raw_text[:raw_text.find('</USER_REQUEST>')].strip()

pos_m1 = raw_text.find('MÓDULO 1 — TRANSCRIÇÃO INTEGRAL')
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

m3_intro_lines = []
for line in m3_lines:
    if re.match(r'^1\.\s+EXTRAÇÃO DA BIG IDEA', line.strip()):
        break
    m3_intro_lines.append(line)
m3_intro = "\n".join(m3_intro_lines).strip()

d3785_body = get_m3_section_range(r'^1\.\s+EXTRAÇÃO DA BIG IDEA', r'^3\.\s+TEMPLATE DE ANÚNCIO')
d3785_text = m3_intro + "\n\n" + d3785_body if m3_intro else d3785_body

d3786_text = get_m3_section_range(r'^4\.\s+TEMPLATE DE CARROSSEL', r'^5\.\s+EXTRAÇÃO DAS LINHAS')
d3787_text = get_m3_section_range(r'^3\.\s+TEMPLATE DE ANÚNCIO', r'^4\.\s+TEMPLATE DE CARROSSEL')
d3788_text = get_m3_section_range(r'^6\.\s+EXTRAÇÃO DO MECANISMO DE OFERTA', r'^9\.\s+DEBRIEFING FINAL')

d3789_part1 = get_m3_section_range(r'^5\.\s+EXTRAÇÃO DAS LINHAS', r'^6\.\s+EXTRAÇÃO DO MECANISMO DE OFERTA')
d3789_part2 = get_m3_section_range(r'^9\.\s+DEBRIEFING FINAL', None)
d3789_text = d3789_part1 + "\n\n" + d3789_part2

print(f"Derivative 3785 (hook): {len(d3785_text)} chars")
print(f"Derivative 3786 (carousel): {len(d3786_text)} chars")
print(f"Derivative 3787 (ad): {len(d3787_text)} chars")
print(f"Derivative 3788 (letter): {len(d3788_text)} chars")
print(f"Derivative 3789 (script): {len(d3789_text)} chars")

# Structured study fields for library_item_studies ID 43
actionable_steps = [
    "Construir o gancho de abertura sobre uma aparente contradição ('lucrar com ações sem comprar uma ação sequer') para criar curiosidade imediata e demanda por explicação.",
    "Utilizar analogias do cotidiano (a vaquinha, o chocolate Lindt vs Nestlé, a escalação do time dos sonhos com Messi, CR7 e Neymar) para tornar conceitos técnicos abstratos instantaneamente compreensíveis.",
    "Posicionar a solução como transferência de especialização e delegação inteligente: demonstrar que o cliente não precisa se tornar o jogador, mas sim o treinador que escala os melhores profissionais.",
    "Deslocar o problema do cliente da simples descoberta para a curadoria: mostrar que encontrar um fundo vencedor passado não basta, pois é essencial saber selecionar, diversificar e acompanhar a gestão.",
    "Utilizar a história pessoal de origem (família que achava finanças um assunto chato) para gerar identificação, humanizar a autoridade e justificar o propósito da simplificação.",
    "Empilhar valor em torno do produto principal (livro físico para os primeiros 100 assinantes, 3 meses de Empiricus Private, relatórios de desmistificação de COE e e-books de nicho).",
    "Ancorar o preço em um valor diário simbólico ('preço de um cafezinho' / 12x R$ 9,90) com desconto à vista no cartão de crédito para reduzir qualquer atrito de entrada.",
    "Oferecer garantia incondicional de 7 dias ('Compromisso Empiricus') com devolução integral do valor e retenção dos conhecimentos acessados, invertendo o risco da transação."
]

key_takeaways = [
    "Venda de Curadoria vs. Execução Própria: O cliente contemporâneo prefere pagar pela seleção e inteligência de especialistas a ter que se sobrecarregar estudando e executando tarefas complexas.",
    "Analogias como Pontes Cognitivas: Comparar finanças a futebol e chocolates sofisticados permite que o público leigo compreenda imediatamente a proposta de valor sem barreiras de jargão.",
    "A Tríade de Posicionamento do Copywriter/Especialista: O comunicador atua simultaneamente como Especialista (conhece o mercado), Selecionador (filtra opções) e Tradutor (simplifica a linguagem).",
    "Criação de Necessidade Secundária: Demonstrar que ter opções no mercado é fácil, mas que saber avaliar riscos de concentração, troca de equipe e volatilidade exige acompanhamento contínuo.",
    "Valorização do Acompanhamento Recorrente: A assinatura se justifica não apenas pela carteira inicial recomendada, mas pelo monitoramento semanal e alertas de rebalanceamento.",
    "Urgência Positiva com Bônus Físico: Limitar o livro impresso aos 100 primeiros assinantes enquanto garante o e-book aos demais cria velocidade de compra sem alienar os retardatários.",
    "Separação Ética entre Curadoria de Conteúdo e Gestão Discricionária: A peça deve esclarecer os limites legais fiduciários de uma publicadora independente frente à execução individual do investidor.",
    "Reversão Total de Risco com Teste Livre: Permitir que o comprador consulte a carteira completa e ainda possa cancelar em 7 dias sem ressentimentos demonstra confiança inabalável no valor do produto."
]

framework_breakdown = {
    "core_framework": "Contradictory Hook (+85.63% without buying stocks) + Everyday Analogies (Cow funding, Lindt vs Nestlé, Dream Team Football) + Intelligent Delegation (Coach vs Player) + Value-Stacked Curated Subscription (Monthly/Weekly Research + Physical Book + Private 3-Month Bonus) + 7-Day Unconditional Trial Guarantee",
    "conversion_flow": "Promessa Contraditória de Impacto (+85,63% em ações sem comprar ações) -> Quebra de Crença sobre o Esforço Necessário (Em menos de 24 horas) -> Explicação do Mecanismo através da 'Vaquinha' -> Analogia do Chocolate de Boutique (Lindt vs Nestlé) -> Analogia do Treinador de Futebol (Escalar Messi, CR7 e Neymar) -> Demonstração Numérica com Rentabilidade Histórica dos Gestores (Stuhlberger, Xavier, Appel) -> Deslocamento do Problema (O risco de escolher sozinho e a troca de equipes) -> Prova Social e História Pessoal da Autora (Família médica/artística que achava finanças chato) -> Lançamento da Solução d'Os Melhores Fundos de Investimento -> Empilhamento de Bônus (Livro físico para os 100 primeiros + 3 meses de Empiricus Private + Guia COE) -> Preço Simbólico de Cafezinho (12x R$ 9,90) -> Compromisso Empiricus de 7 Dias -> CTA Direto com Retenção dos Bônus",
    "retention_mechanics": "Publicação mensal aprofundada, atualizações semanais com marcação cerrada, plantões de dúvidas, relatórios especiais de oportunidade e série paralela Empiricus Private",
    "psychological_drivers": "Desejo de retorno financeiro superior, alívio pelo descarte da obrigação de virar especialista, busca de status e sofisticação (gestoras boutique), segurança por ancoragem em nomes lendários do mercado e tranquilidade pela garantia de 7 dias"
}

target_niches = [
    "Consultorias de Negócios, Gestão Financeira B2B e Advisory Patrimonial",
    "Estúdios de Branding, Design Estratégico e Posicionamento de Marca",
    "Agências de Marketing de Performance, Growth e Criação de Conteúdo",
    "Escritórios de Arquitetura, Interiores e Projetos de Alto Padrão",
    "Plataformas de Cursos Online, Mentorias Executivas e Formações Profissionais"
]

study_metadata = {
    "source_file": "1. Cafezinho.pdf",
    "author": "Luciana Seabra / Empiricus",
    "library_item_id": 3493,
    "big_idea": "Você não precisa ser um especialista em finanças para investir como os maiores profissionais do mercado; você só precisa saber como escalar as melhores mentes para cuidar do seu patrimônio através de uma curadoria independente.",
    "hook": "Lucrei +85,63% nos últimos dois anos com ações sem precisar comprar UMA AÇÃO SEQUER.",
    "unique_mechanism": "Curadoria Independente de Fundos de Investimento + Modelo Treinador de Futebol (Delegação Inteligente de Especialistas) + Análise Semanal Contínua + Empilhamento de Bônus (Livro Físico + Empiricus Private) + Garantia de 7 Dias",
    "framework": "Contradictory Opening Hook, Accessible Analogies Architecture, Intelligent Delegation Paradigm, Value Stacking Library, 7-Day Unconditional Reversal Guarantee",
    "key_takeaways": key_takeaways,
    "actionable_steps": actionable_steps,
    "target_niches": target_niches,
    "framework_breakdown": framework_breakdown
}

# Connect to DB
conn = psycopg2.connect(os.environ.get('DATABASE_URL'))
cur = conn.cursor()

# 1. Update library_items for ID 3493
primary_title = "Empiricus: Os Melhores Fundos de Investimento — Cafezinho (Luciana Seabra)"
primary_author = "Luciana Seabra / Empiricus"
primary_description = "Carta de vendas clássica da Empiricus em formato de apresentação audiovisual (17 páginas): utiliza a contradição de lucrar com ações sem comprar ações para introduzir a série Os Melhores Fundos de Investimento por R$ 9,90/mês, ancorando autoridade em gestores renomados e simplificando o investimento através de analogias cotidianas."
primary_tags = [
    "copywriting", "empiricus", "luciana-seabra", "cafezinho", 
    "melhores-fundos", "curadoria", "fundos-de-investimento", 
    "delegacao-inteligente", "estudo-40", "biblioteca-copywriting"
]

cur.execute("SELECT metadata_json FROM library_items WHERE id = 3493")
row = cur.fetchone()
existing_meta = row[0] if row and row[0] else {}
existing_meta.update({
    "source_file": "1. Cafezinho.pdf",
    "author": primary_author,
    "big_idea": study_metadata["big_idea"],
    "hook": study_metadata["hook"],
    "unique_mechanism": study_metadata["unique_mechanism"],
    "framework": study_metadata["framework"],
    "niche": "Finanças & Curadoria de Investimentos",
    "product_type": "Carta de Vendas / Assinatura de Curadoria Financeira",
    "offer_type": "Front-End Annual Subscription with Curated Reports & Book Bonus",
    "has_study": True,
    "study_id": 43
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
    WHERE id = 3493
""", (
    primary_title,
    primary_author,
    primary_description,
    m1_text,
    json.dumps(primary_tags),
    json.dumps(existing_meta)
))
print("Updated library_items ID 3493")

# 2. Upsert library_item_studies ID 43
study_title = "Os Melhores Fundos de Investimento (Cafezinho): Como Vender Curadoria Especializada, Delegação Inteligente e Acesso a Gestores Profissionais"
cur.execute("SELECT id FROM library_item_studies WHERE id = 43 OR library_item_id = 3493")
existing_study = cur.fetchone()

if existing_study:
    cur.execute("""
        UPDATE library_item_studies
        SET library_item_id = 3493,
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
            43, 3493, %s, %s, %s, %s, %s, %s, %s, %s, NOW(), NOW()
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
    print("Inserted library_item_studies ID 43")

# 3. Upsert 5 derivatives into library_items (IDs 3785 to 3789)
derivatives = [
    {
        "id": 3785,
        "title": "Ganchos & Linhas Argumentativas: Os Melhores Fundos de Investimento (Empiricus / Luciana Seabra)",
        "item_type": "hook",
        "description": "Extração da Big Idea de transferência de especialização e delegação inteligente, 6 ângulos de comunicação persuasiva e 5 variações estratégicas de ganchos fundamentados em curadoria, autoridade e simplificação do complexo.",
        "body_text": d3785_text,
        "tags": ["ganchos", "copywriting", "empiricus", "luciana-seabra", "cafezinho", "curadoria", "transferencia-de-especializacao", "big-idea", "estudo-40"]
    },
    {
        "id": 3786,
        "title": "Carrossel Estratégico de 10 Slides: Você Não Precisa Fazer Tudo Sozinho (Empiricus / Luciana Seabra)",
        "item_type": "carousel",
        "description": "Roteiro completo de carrossel de 10 slides para Instagram estruturado em arco de autoridade e conversão: gancho de quebra de crença, identificação do cansaço operacional, analogia da escalação de equipe, revelação do mecanismo de curadoria, estudo de caso e chamada para ação.",
        "body_text": d3786_text,
        "tags": ["carrossel", "redes-sociais", "empiricus", "luciana-seabra", "copywriting", "instagram", "estudo-40"]
    },
    {
        "id": 3787,
        "title": "Template de Anúncio de Resposta Direta & Lógica da Curadoria (Empiricus / Luciana Seabra)",
        "item_type": "ad",
        "description": "Modelo prático de anúncio de alta conversão em 11 blocos adaptando a narrativa de Luciana Seabra: abertura contra-intuitiva, quebra de crença sobre esforço, analogia facilitadora, autoridade de campo, prova concreta, o problema de fazer sozinho e oferta irresistível.",
        "body_text": d3787_text,
        "tags": ["anuncios", "resposta-direta", "copywriting", "empiricus", "luciana-seabra", "curadoria", "cafezinho", "estudo-40"]
    },
    {
        "id": 3788,
        "title": "Arquitetura de Oferta por Curadoria Recorrente & Reversão de Risco (Empiricus / Luciana Seabra)",
        "item_type": "letter",
        "description": "Mecanismo de oferta baseado em produto principal + curadoria contínua + bônus de expansão, template prático de estruturação em 12 passos e matriz de aplicação de garantias de satisfação com prazo definido.",
        "body_text": d3788_text,
        "tags": ["oferta-irresistivel", "curadoria-recorrente", "garantia-7-dias", "copywriting", "empiricus", "luciana-seabra", "estudo-40"]
    },
    {
        "id": 3789,
        "title": "Linha Editorial em 7 Pilares, Ciclo de 20 Conteúdos, Ficha & Comparativo (Empiricus / Luciana Seabra)",
        "item_type": "script",
        "description": "Playbook de conteúdo contínuo com 7 pilares estratégicos, distribuição de 20 pautas no ciclo de relacionamento, 5 aprendizados essenciais de copywriting, Ficha de Referência para inteligência e comparativo analítico entre as Cartas 10, 11 e 12.",
        "body_text": d3789_text,
        "tags": ["linha-editorial", "pilares-de-conteudo", "calendario-editorial", "ficha-de-inteligencia", "comparativo-estrategico", "empiricus", "estudo-40"]
    }
]

for d in derivatives:
    d_meta = {
        "parent_item_id": 3493,
        "study_id": 43,
        "study_number": 40,
        "original_study_title": "Os Melhores Fundos de Investimento (Cafezinho) — Luciana Seabra / Empiricus",
        "author": primary_author,
        "source_folder": "14. Medo",
        "source_file": "1. Cafezinho.pdf"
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
    
    # 4.1 Update index 89
    primary_catalog_item = {
        "id": 3493,
        "title": primary_title,
        "original_author": primary_author,
        "author": primary_author,
        "item_type": "letter",
        "description": primary_description,
        "tags": primary_tags,
        "has_study": True,
        "study_id": 43,
        "study_title": study_title,
        "study_number": 40,
        "metadata_json": existing_meta
    }
    catalog[89] = primary_catalog_item
    print(f"Updated index 89 in {cat_path}")
    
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
                "study_id": 43,
                "parent_item_id": 3493,
                "study_number": 40,
                "metadata_json": {
                    "parent_item_id": 3493,
                    "study_id": 43,
                    "study_number": 40,
                    "author": primary_author,
                    "source_file": "1. Cafezinho.pdf"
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
