import os
import re
import json
import psycopg2
from dotenv import load_dotenv

load_dotenv()

# 1. Read raw text
with open('scratch/quinto_mandato_raw.txt', 'r', encoding='utf-8') as f:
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

d3795_body = get_m3_section_range(r'^1\.\s+EXTRAÇÃO DA BIG IDEA', r'^3\.\s+TEMPLATE DE ANÚNCIO')
d3795_text = m3_intro + "\n\n" + d3795_body if m3_intro else d3795_body

d3796_text = get_m3_section_range(r'^4\.\s+TEMPLATE DE CARROSSEL', r'^5\.\s+EXTRAÇÃO DAS LINHAS')
d3797_text = get_m3_section_range(r'^3\.\s+TEMPLATE DE ANÚNCIO', r'^4\.\s+TEMPLATE DE CARROSSEL')
d3798_text = get_m3_section_range(r'^6\.\s+EXTRAÇÃO DO MECANISMO DE OFERTA', r'^9\.\s+COMPARAÇÃO DAS QUATRO')

d3799_part1 = get_m3_section_range(r'^5\.\s+EXTRAÇÃO DAS LINHAS', r'^6\.\s+EXTRAÇÃO DO MECANISMO DE OFERTA')
d3799_part2 = get_m3_section_range(r'^9\.\s+COMPARAÇÃO DAS QUATRO', None)
d3799_text = d3799_part1 + "\n\n" + d3799_part2

print(f"Derivative 3795 (hook): {len(d3795_text)} chars")
print(f"Derivative 3796 (carousel): {len(d3796_text)} chars")
print(f"Derivative 3797 (ad): {len(d3797_text)} chars")
print(f"Derivative 3798 (letter): {len(d3798_text)} chars")
print(f"Derivative 3799 (script): {len(d3799_text)} chars")

# Structured study fields for library_item_studies ID 45
actionable_steps = [
    "Ancorar a campanha em um acontecimento externo de máxima atenção pública (eleições presidenciais de 2018) para capturar relevância imediata sem custo de conscientização.",
    "Formular uma Big Idea contraintuitiva: apresentar um cenário percebido como apavorante pelo público (retorno do PT) e demonstrar como ele pode gerar enriquecimento rápido e proteção patrimonial.",
    "Conectar acontecimentos macroeconômicos e políticos abstratos diretamente ao bolso cotidiano do leitor (cotação do dólar, inflação e preço da gasolina na bomba).",
    "Empregar autoridade combinada: utilizar a biografia pessoal de enfrentamento político do fundador (processos no TSE) reforçada pela validação de gestores lendários de mercado (Luis Stuhlberger / Fundo Verde).",
    "Estruturar o mecanismo prático de oportunidade através de arbitragem de percepção: aproveitar picos de volatilidade para vender ativos dolarizados caros e comprar ações de qualidade baratas.",
    "Organizar o portfólio em três camadas balanceadas de risco-retorno (3 ativos de proteção à prova de bala, 4 de crescimento consistente e 3 de multiplicação exponencial).",
    "Utilizar um evento de grande urgência temporal como isca de aquisição front-end para introduzir a assinatura anual da newsletter perene (Palavra do Estrategista).",
    "Reduzir totalmente a barreira de entrada através de uma oferta de degustação sem custo por 7 dias, empilhada com 4 bônus de apoio e ancorada em R$ 9,90/mês."
]

key_takeaways = [
    "A Força da Oportunidade Contraintuitiva: A copy mais magnética é aquela que inverte a expectativa do público, provando que o evento que ele mais teme pode ser a sua maior janela de ganho financeiro.",
    "Eventos Externos como Catalisadores de Aquisição: Apoiar a campanha em um marco com data inegociável (o dia da votação) cria urgência natural sem parecer um artifício comercial manipulativo.",
    "O Evento Atrai, a Assinatura Retém: A oportunidade eleitoral pontual serve como gancho de atração, mas a entrega do produto é um serviço de relacionamento editorial de longo prazo.",
    "Venda de Controle em Meio ao Caos: Diante do desespero e da polarização, o leitor compra alívio ao perceber que o estrategista preparou um plano antifrágil que funciona em qualquer resultado.",
    "Organização em Camadas de Risco: Dividir os ativos entre proteção, crescimento e multiplicação torna a estratégia compreensível e permite ao investidor iniciar de acordo com seu perfil.",
    "O FAQ Estratégico como Último Conversor: A seção de perguntas frequentes no final da carta atua ativamente para desmontar objeções de tempo, capital inicial (R$ 100) e ceticismo sobre 'dinheiro fácil'.",
    "Perigo do Descompasso entre Promessa e Evidência: Prometer que a carteira é 'à prova de bala' e que o investidor 'não perderá dinheiro' conflita diretamente com a realidade de renda variável e com os disclaimers legais.",
    "Responsabilidade Ética na Comunicação: Polarização política extrema gera alto engajamento a curto prazo, mas cobra um preço severo em credibilidade e risco de cancelamento se não for manejada com responsabilidade."
]

framework_breakdown = {
    "core_framework": "External Macro Event Framing (2018 Presidential Election) + Counterintuitive Reinterpretation (Profiting from Political Nightmare) + Combined Authority (Founder Legacy + Fundo Verde Stuhlberger) + 3-Tier Antifragile Portfolio (Protection, Growth, Multiplication) + 7-Day Zero-Friction Tasting Offer + Extensive Strategic FAQ",
    "conversion_flow": "Manchete de Impacto Político (O Quinto Mandato Lula / Golpe contra o Judiciário) -> Subtítulo Contraintuitivo (Impacto Positivo no Bolso) -> Evidências das Pesquisas Eleitorais (Datafolha / Exame) -> Declaração de Identidade e Antagonismo (Felipe Miranda processado pelo PT) -> Conexão Macro com o Bolso do Leitor (Dólar, Combustíveis, Inflação) -> Oportunidade da Volatilidade (Dobrar o capital em semanas) -> Validação Técnica Externa (Entrevista de Luis Stuhlberger / Fundo Verde) -> Explicação da Mecânica da Arbitragem Cambial (Vender Dólar Alto, Comprar Bolsa Barata) -> Plano dos 10 Ativos em 3 Camadas (3 Proteção, 4 Crescimento, 3 Multiplicação) -> Antecipação de Objeção de Entrada (Comece com apenas 1 ativo / R$ 100) -> Convite de Degustação Gratuita por 7 Dias da série Palavra do Estrategista -> Empilhamento de Bônus (100 Ensaios, 100 Novos Ensaios, Kit do Assinante, Day One Pro) -> Ancoragem de Preço no P.S. (de 12x R$ 18 por 12x R$ 9,90) -> FAQ Completo de Quebra de Objeções",
    "retention_mechanics": "Publicação quinzenal Palavra do Estrategista com atualizações de carteira, newsletter diária Day One Pro com insights matinais, e-mail dedicado para dúvidas de assinantes e suporte por WhatsApp/telefone",
    "psychological_drivers": "Medo da ruína institucional e hiperinflação (polarização política), ganância estimulada por assimetria contraintuitiva (retornos de 3 e 4 dígitos), necessidade de controle e blindagem, segurança por autoridade institucional (Agora Inc. e Stuhlberger) e alívio pela degustação sem risco"
}

target_niches = [
    "Newsletters de Inteligência Financeira, Macroeconomia e Análise Política",
    "Gestão Patrimonial, Family Offices e Fundos de Investimento Macro",
    "Consultorias de Gestão Estratégica, Planejamento de Cenários e Governança",
    "Plataformas de Educação Executiva, Formações em Mercado Financeiro e Cursos Livres",
    "Agências de Growth, Campanhas de Resposta Direta e Lançamentos de Alto Impacto"
]

study_metadata = {
    "source_file": "10. O Quinto Mandato LULA _ Empiricus.pdf",
    "author": "Felipe Miranda / Empiricus",
    "library_item_id": 3495,
    "big_idea": "O cenário político que a maioria teme e considera uma catástrofe econômica pode se tornar a maior oportunidade de enriquecimento para quem souber interpretar a volatilidade do mercado e estruturar uma carteira antifrágil de proteção e multiplicação.",
    "hook": "A poucos dias das eleições, golpe arquitetado pelo PT nunca esteve tão próximo de se materializar… mas, de forma surpreendente, documento inédito mostra que o atentado contra o Judiciário pode ter impacto POSITIVO no seu bolso.",
    "unique_mechanism": "Arbitragem da Volatilidade Eleitoral (Venda de Dólar no Pico + Compra de Ações Descontadas) + Portfólio Antifrágil em 3 Camadas (3 Proteção, 4 Crescimento, 3 Multiplicação) + Degustação Gratuita de 7 Dias + Série Palavra do Estrategista",
    "framework": "Macro Event Hijacking, Counterintuitive Reinterpretation, 3-Tier Antifragile Allocation, Dual Authority Layering, Low-Ticket Front-End Acquisition, 7-Day Free Tasting Trial",
    "key_takeaways": key_takeaways,
    "actionable_steps": actionable_steps,
    "target_niches": target_niches,
    "framework_breakdown": framework_breakdown
}

# Connect to DB
conn = psycopg2.connect(os.environ.get('DATABASE_URL'))
cur = conn.cursor()

# 1. Update library_items for ID 3495
primary_title = "Empiricus: O Quinto Mandato Lula — Palavra do Estrategista (Felipe Miranda)"
primary_author = "Felipe Miranda / Empiricus"
primary_description = "Carta de vendas clássica de 19 páginas de direct response financeira e política publicada nas eleições de 2018: utiliza polarização eleitoral e tese contraintuitiva sobre a vitória do PT para vender a assinatura da série Palavra do Estrategista por 12x R$ 9,90 com 7 dias de degustação gratuita."
primary_tags = [
    "copywriting", "empiricus", "felipe-miranda", "palavra-do-estrategista", 
    "quinto-mandato", "polarizacao-politica", "oportunidade-contraintuitiva", 
    "eleicoes-2018", "estudo-42", "biblioteca-copywriting"
]

cur.execute("SELECT metadata_json FROM library_items WHERE id = 3495")
row = cur.fetchone()
existing_meta = row[0] if row and row[0] else {}
existing_meta.update({
    "source_file": "10. O Quinto Mandato LULA _ Empiricus.pdf",
    "author": primary_author,
    "big_idea": study_metadata["big_idea"],
    "hook": study_metadata["hook"],
    "unique_mechanism": study_metadata["unique_mechanism"],
    "framework": study_metadata["framework"],
    "niche": "Finanças & Macroeconomia",
    "product_type": "Carta de Vendas / Assinatura de Inteligência Financeira",
    "offer_type": "Front-End Free Trial & Low-Ticket Continuity Subscription",
    "has_study": True,
    "study_id": 45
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
    WHERE id = 3495
""", (
    primary_title,
    primary_author,
    primary_description,
    m1_text,
    json.dumps(primary_tags),
    json.dumps(existing_meta)
))
print("Updated library_items ID 3495")

# 2. Upsert library_item_studies ID 45
study_title = "O Quinto Mandato Lula: Como Utilizar Polarização Política, Inversão Contraintuitiva e Eventos Pontuais para Vender Assinaturas Recorrentes"
cur.execute("SELECT id FROM library_item_studies WHERE id = 45 OR library_item_id = 3495")
existing_study = cur.fetchone()

if existing_study:
    cur.execute("""
        UPDATE library_item_studies
        SET library_item_id = 3495,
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
            45, 3495, %s, %s, %s, %s, %s, %s, %s, %s, NOW(), NOW()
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
    print("Inserted library_item_studies ID 45")

# 3. Upsert 5 derivatives into library_items (IDs 3795 to 3799)
derivatives = [
    {
        "id": 3795,
        "title": "Ganchos & Linhas Argumentativas: O Quinto Mandato Lula (Empiricus / Felipe Miranda)",
        "item_type": "hook",
        "description": "Extração da Big Idea de oportunidade contraintuitiva na volatilidade, 7 ângulos argumentativos fundamentados em antecipação de cenários e 5 variações estratégicas de ganchos de alto contraste.",
        "body_text": d3795_text,
        "tags": ["ganchos", "copywriting", "empiricus", "felipe-miranda", "quinto-mandato", "oportunidade-contraintuitiva", "volatilidade", "big-idea", "estudo-42"]
    },
    {
        "id": 3796,
        "title": "Carrossel Estratégico de 12 Slides: A Oportunidade que Aparece Quando o Cenário Muda (Empiricus / Felipe Miranda)",
        "item_type": "carousel",
        "description": "Roteiro completo de carrossel de 12 slides estruturado em arco de descoberta e posicionamento: acontecimento de mercado, impacto prático, quebra de percepção, revelação da oportunidade, método em 3 frentes e chamada para ação.",
        "body_text": d3796_text,
        "tags": ["carrossel", "redes-sociais", "empiricus", "felipe-miranda", "copywriting", "instagram", "estudo-42"]
    },
    {
        "id": 3797,
        "title": "Template de Anúncio de Resposta Direta & Oportunidade Contraintuitiva (Empiricus / Felipe Miranda)",
        "item_type": "ad",
        "description": "Modelo prático de anúncio long-form de resposta direta em 12 blocos: gancho de acontecimento, impactos diretos, inversão contraintuitiva, tese de cenários, autoridade pessoal, prova concreta e oferta irresistível.",
        "body_text": d3797_text,
        "tags": ["anuncios", "resposta-direta", "copywriting", "empiricus", "felipe-miranda", "long-form", "estudo-42"]
    },
    {
        "id": 3798,
        "title": "Arquitetura de Oferta por Evento Pontual & Degustação Gratuita de 7 Dias (Empiricus / Felipe Miranda)",
        "item_type": "letter",
        "description": "Mecanismo de aquisição em duas camadas (evento de atração pontual + assinatura de continuidade anual), template comercial em 10 elementos e estrutura operacional de degustação gratuita de 7 dias.",
        "body_text": d3798_text,
        "tags": ["oferta-irresistivel", "evento-pontual", "degustacao-gratuita", "palavra-do-estrategista", "copywriting", "estudo-42"]
    },
    {
        "id": 3799,
        "title": "Linha Editorial em 8 Pilares, Ciclo de 24 Conteúdos, Ficha & Comparativo (Empiricus / Felipe Miranda)",
        "item_type": "script",
        "description": "Playbook editorial em 8 pilares estratégicos de leitura de mercado, matriz de distribuição de 24 pautas, comparação analítica das Cartas 10 a 14, Ficha de Inteligência e aprendizados definitivos.",
        "body_text": d3799_text,
        "tags": ["linha-editorial", "pilares-de-conteudo", "calendario-editorial", "ficha-de-inteligencia", "comparativo-estrategico", "empiricus", "estudo-42"]
    }
]

for d in derivatives:
    d_meta = {
        "parent_item_id": 3495,
        "study_id": 45,
        "study_number": 42,
        "original_study_title": "O Quinto Mandato Lula — Felipe Miranda / Empiricus",
        "author": primary_author,
        "source_folder": "14. Medo",
        "source_file": "10. O Quinto Mandato LULA _ Empiricus.pdf"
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
    
    # 4.1 Update index 91
    primary_catalog_item = {
        "id": 3495,
        "title": primary_title,
        "original_author": primary_author,
        "author": primary_author,
        "item_type": "letter",
        "description": primary_description,
        "tags": primary_tags,
        "has_study": True,
        "study_id": 45,
        "study_title": study_title,
        "study_number": 42,
        "metadata_json": existing_meta
    }
    catalog[91] = primary_catalog_item
    print(f"Updated index 91 in {cat_path}")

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
                "study_id": 45,
                "parent_item_id": 3495,
                "study_number": 42,
                "metadata_json": {
                    "parent_item_id": 3495,
                    "study_id": 45,
                    "study_number": 42,
                    "author": primary_author,
                    "source_file": "10. O Quinto Mandato LULA _ Empiricus.pdf"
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
