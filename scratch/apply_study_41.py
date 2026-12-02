import os
import re
import json
import psycopg2
from dotenv import load_dotenv

load_dotenv()

# 1. Read raw text
with open('scratch/novo_futuro_raw.txt', 'r', encoding='utf-8') as f:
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

d3790_body = get_m3_section_range(r'^1\.\s+EXTRAÇÃO DA BIG IDEA', r'^3\.\s+TEMPLATE DE ANÚNCIO')
d3790_text = m3_intro + "\n\n" + d3790_body if m3_intro else d3790_body

d3791_text = get_m3_section_range(r'^4\.\s+TEMPLATE DE CARROSSEL', r'^5\.\s+LINHA EDITORIAL')
d3792_text = get_m3_section_range(r'^3\.\s+TEMPLATE DE ANÚNCIO', r'^4\.\s+TEMPLATE DE CARROSSEL')
d3793_text = get_m3_section_range(r'^7\.\s+EXTRAÇÃO DO MECANISMO DE OFERTA', r'^9\.\s+COMPARAÇÃO COM AS CARTAS')

d3794_part1 = get_m3_section_range(r'^5\.\s+LINHA EDITORIAL', r'^7\.\s+EXTRAÇÃO DO MECANISMO DE OFERTA')
d3794_part2 = get_m3_section_range(r'^9\.\s+COMPARAÇÃO COM AS CARTAS', None)
d3794_text = d3794_part1 + "\n\n" + d3794_part2

print(f"Derivative 3790 (hook): {len(d3790_text)} chars")
print(f"Derivative 3791 (carousel): {len(d3791_text)} chars")
print(f"Derivative 3792 (ad): {len(d3792_text)} chars")
print(f"Derivative 3793 (letter): {len(d3793_text)} chars")
print(f"Derivative 3794 (script): {len(d3794_text)} chars")

# Structured study fields for library_item_studies ID 44
actionable_steps = [
    "Não atacar a identidade central do público conservador; validar seus valores de prudência e questionar unicamente a eficácia dos métodos tradicionais de acomodação (CDB, Fundo DI e Poupança).",
    "Vender tranquilidade, proteção e continuidade geracional (faculdade dos filhos, padrão de vida na aposentadoria) antes de discutir percentuais de rentabilidade.",
    "Utilizar o mecanismo de contraste e assimetria de acesso (varejo alta renda alocado 82% em renda fixa vs. clientes private alocados apenas 42%) para demonstrar a disparidade de tratamento bancário.",
    "Empregar analogias intuitivas de consumo e status (classe econômica vs. classe executiva no avião) para traduzir sofisticação financeira em um desejo aspiracional tangível.",
    "Construir um posicionamento de autoridade protetora com antagonismo transparente: combater taxas de administração hediondas e conflitos de interesse de gerentes de bancões.",
    "Reposicionar o formato do produto: transformar uma simples newsletter em um serviço editorial de 'Private Banking Acessível' focado em curadoria e blindagem patrimonial.",
    "Integrar o assinante ativamente à pauta editorial ('você pede a música e nós pesquisamos a verdade') para criar sentimento de coautoria e alto valor de acompanhamento.",
    "Montar uma oferta de entrada irresistível ('menos que um lanche na padaria' / R$ 7,90/mês) empilhada com 4 bônus de aprofundamento e garantia incondicional de 7 dias com acesso irrestrito."
]

key_takeaways = [
    "Conservadorismo Não é Inércia: O público confunde segurança com comodidade; a copy deve demonstrar que não se adaptar a quedas de juros e custos ocultos é, na prática, assumir o risco de empobrecimento lento.",
    "Proteção da Identidade no Reposicionamento: Ao invés de dizer que o cliente está errado, mostre que ele está sendo prudente da maneira errada — preservando sua autoimagem enquanto adota novas práticas.",
    "O Valor da Comparação de Segmentos: Contrastar como os ultrarricos investem com o tratamento dispensado ao correntista comum desperta indignação legítima e desejo de migração de categoria.",
    "Venda de Estrutura vs. Execução Isolada: O cliente prefere pagar por uma rotina de acompanhamento contínuo que traga paz de espírito a receber apenas recomendações pontuais desconectadas.",
    "A Coerência no Empilhamento de Bônus: Cada material adicional (Desmistificando o COE, Masterclass, SuperPrevidência, Telegram) deve resolver um gargalo específico da jornada de preservação do capital.",
    "Ancoragem por Despesas Cotidianas: Reduzir a anuidade a um valor comparável a um lanche rápido quebra a fricção financeira de entrada e acelera o impulso de compra.",
    "Inversão de Risco com Teste Total: Assumir o risco de cancelamento após o assinante ter acesso aos bônus do primeiro lote transmite convicção inabalável na qualidade do conteúdo.",
    "Limites Éticos na Promessa de Segurança: A promessa comercial de tranquilidade deve ser balanceada com transparência sobre os riscos reais de mercado e as limitações legais de uma casa de análise independente."
]

framework_breakdown = {
    "core_framework": "Repositioning Conventional Safety (False Security in Banking Products) + Asymmetric Access Contrast (Retail 82% Fixed Income vs Private Banking 42%) + Executive Class Analogy + Accessible Private Banking Concept + Active Subscriber Participation + Low-Ticket Value Stack (R$ 7.90/month + 4 Practical Bonuses) + 7-Day Unconditional Guarantee",
    "conversion_flow": "Promessa de 10 Anos de Tranquilidade -> Questionamento da Falsa Segurança (Poupança, CDB, Fundo DI) -> Alerta sobre Custos Futuros (Faculdade dos filhos, aposentadoria) -> O Custo Oculto da Queda de Juros e das Taxas dos Bancões -> Contraste Numérico (Varejo Alta Renda 82% vs Private 42%) -> Analogia da Classe Executiva no Avião -> Posicionamento Antagônico contra Gestores Incompetentes e Conflito de Interesses -> Apresentação da Série Empiricus Private – Investimentos para Conservadores -> Critérios de Qualificação e Compromisso Semanal do Assinante -> Mecanismo de Interação Quinzenal ('Você pede a música...') -> Empilhamento de 4 Bônus (Desmistificando o COE + Masterclass de 2 Listas + SuperPrevidência + Canal Telegram) -> Preço Simbólico de Lanche na Padaria (R$ 7,90/mês) -> Garantia Incondicional de 7 Dias -> CTA com Encerramento de Lote",
    "retention_mechanics": "Publicações quinzenais de monitoramento, respostas a dúvidas enviadas pelos assinantes, relatórios periódicos de 'Bolas da Vez' e 'Cascas de Banana', canal ativo no Telegram e acompanhamento das carteiras de previdência",
    "psychological_drivers": "Busca primária por paz de espírito e estabilidade patrimonial, medo de comprometer o futuro da família por inação, indignação pela assimetria de tratamento bancário, aspiração de status (acesso private) e alívio pela redução total da barreira de preço"
}

target_niches = [
    "Consultorias Financeiras, Advisory de Investimentos e Planejamento Patrimonial",
    "Estúdios de Branding, Identidade Corporativa e Design Estratégico",
    "Consultorias de Gestão Empresarial, Finanças B2B e Governança",
    "Escritórios de Arquitetura, Interiores e Projetos Residenciais de Alto Padrão",
    "Plataformas de Educação Continuada, Formações Técnicas e Assinaturas de Conteúdo"
]

study_metadata = {
    "source_file": "1. O novo futuro do seu dinheiro – 10 anos de tranquilidade _ Empiricus(1).pdf",
    "author": "Luciana Seabra / Empiricus",
    "library_item_id": 3528,
    "big_idea": "Ser conservador não significa deixar seu patrimônio estagnado nas opções cômodas dos grandes bancos; você pode preservar seus princípios de segurança e, ao mesmo tempo, acessar o padrão de curadoria e diversificação do segmento private.",
    "hook": "Se você tem dinheiro na Poupança, em Fundo DI ou CDB, você está com a falsa ilusão de que tudo está bem encaminhado... ninguém te contou, mas você pode estar jogando dinheiro fora.",
    "unique_mechanism": "Democratização Editorial do Private Banking (Acesso Classe Executiva) + Desconstrução da Inércia da Renda Fixa (Contraste 82% vs 42%) + Curadoria Quinzenal Participativa + 4 Bônus de Defesa Patrimonial + Garantia de 7 Dias",
    "framework": "False Security Deconstruction, Segment Asymmetry Contrast, Airplane Class Analogy, Accessible Private Banking Metaphor, Low-Ticket Value Stacking, 7-Day Risk Reversal",
    "key_takeaways": key_takeaways,
    "actionable_steps": actionable_steps,
    "target_niches": target_niches,
    "framework_breakdown": framework_breakdown
}

# Connect to DB
conn = psycopg2.connect(os.environ.get('DATABASE_URL'))
cur = conn.cursor()

# 1. Update library_items for ID 3528
primary_title = "Empiricus: O Novo Futuro do Seu Dinheiro — 10 Anos de Tranquilidade (Luciana Seabra)"
primary_author = "Luciana Seabra / Empiricus"
primary_description = "Carta de vendas de resposta direta em formato audiovisual de 14 páginas: reposiciona a percepção de segurança do investidor conservador, compara o varejo ao private banking através da analogia da classe executiva e introduz a série Empiricus Private por R$ 7,90/mês com 4 bônus e 7 dias de garantia."
primary_tags = [
    "copywriting", "empiricus", "luciana-seabra", "empiricus-private", 
    "novo-futuro", "tranquilidade", "conservadorismo-inteligente", 
    "falsa-seguranca", "estudo-41", "biblioteca-copywriting"
]

cur.execute("SELECT metadata_json FROM library_items WHERE id = 3528")
row = cur.fetchone()
existing_meta = row[0] if row and row[0] else {}
existing_meta.update({
    "source_file": "1. O novo futuro do seu dinheiro – 10 anos de tranquilidade _ Empiricus(1).pdf",
    "author": primary_author,
    "big_idea": study_metadata["big_idea"],
    "hook": study_metadata["hook"],
    "unique_mechanism": study_metadata["unique_mechanism"],
    "framework": study_metadata["framework"],
    "niche": "Finanças & Blindagem Patrimonial",
    "product_type": "Carta de Vendas / Assinatura de Curadoria Conservadora",
    "offer_type": "Front-End Annual Subscription with 4 Tactical Bonuses",
    "has_study": True,
    "study_id": 44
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
    WHERE id = 3528
""", (
    primary_title,
    primary_author,
    primary_description,
    m1_text,
    json.dumps(primary_tags),
    json.dumps(existing_meta)
))
print("Updated library_items ID 3528")

# Also update 3494 metadata to link it as alternate source
cur.execute("SELECT metadata_json FROM library_items WHERE id = 3494")
row_3494 = cur.fetchone()
if row_3494:
    meta_3494 = row_3494[0] or {}
    meta_3494.update({
        "study_id": 44,
        "has_study": True,
        "alternate_to_id": 3528
    })
    cur.execute("UPDATE library_items SET metadata_json = %s WHERE id = 3494", (json.dumps(meta_3494),))
    print("Updated library_items ID 3494 alternate reference")

# 2. Upsert library_item_studies ID 44
study_title = "O Novo Futuro do Seu Dinheiro: 10 Anos de Tranquilidade — Como Reposicionar o Conservadorismo e Vender Curadoria e Acompanhamento Private"
cur.execute("SELECT id FROM library_item_studies WHERE id = 44 OR library_item_id = 3528")
existing_study = cur.fetchone()

if existing_study:
    cur.execute("""
        UPDATE library_item_studies
        SET library_item_id = 3528,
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
            44, 3528, %s, %s, %s, %s, %s, %s, %s, %s, NOW(), NOW()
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
    print("Inserted library_item_studies ID 44")

# 3. Upsert 5 derivatives into library_items (IDs 3790 to 3794)
derivatives = [
    {
        "id": 3790,
        "title": "Ganchos & Linhas Argumentativas: O Novo Futuro do Seu Dinheiro (Empiricus / Luciana Seabra)",
        "item_type": "hook",
        "description": "Extração da Big Idea de conservadorismo inteligente, 6 ângulos de comunicação persuasiva (falsa segurança, acesso privilegiado, custo da acomodação, especialização, curadoria e tranquilidade) e 5 variações estratégicas de ganchos de alto impacto.",
        "body_text": d3790_text,
        "tags": ["ganchos", "copywriting", "empiricus", "luciana-seabra", "empiricus-private", "conservadorismo-inteligente", "falsa-seguranca", "big-idea", "estudo-41"]
    },
    {
        "id": 3791,
        "title": "Carrossel Estratégico de 10 Slides: Será Que Você Está Fazendo da Melhor Maneira? (Empiricus / Luciana Seabra)",
        "item_type": "carousel",
        "description": "Roteiro completo de carrossel de 10 slides para Instagram estruturado em arco de reposicionamento e autoridade: gancho de reflexão, identificação de hábitos consolidados, questionamento de método, custo da inércia, analogia de integração e chamada para ação.",
        "body_text": d3791_text,
        "tags": ["carrossel", "redes-sociais", "empiricus", "luciana-seabra", "copywriting", "instagram", "estudo-41"]
    },
    {
        "id": 3792,
        "title": "Template de Anúncio de Resposta Direta & Evolução sem Abandonar a Segurança (Empiricus / Luciana Seabra)",
        "item_type": "ad",
        "description": "Modelo prático de anúncio de alta resposta em 11 blocos adaptando a abordagem de Luciana Seabra: identificação de crenças, questionamento de adequação, consequências futuras, analogia da classe executiva, autoridade metodológica e transição para a oferta.",
        "body_text": d3792_text,
        "tags": ["anuncios", "resposta-direta", "copywriting", "empiricus", "luciana-seabra", "private-banking", "estudo-41"]
    },
    {
        "id": 3793,
        "title": "Arquitetura de Oferta por Acompanhamento Private & Reversão de Risco (Empiricus / Luciana Seabra)",
        "item_type": "letter",
        "description": "Mecanismo comercial baseado em produto principal + acompanhamento participativo quinzenal + 4 bônus táticos, matriz de adaptação para serviços de clientes e aplicação de garantias de satisfação com teste livre.",
        "body_text": d3793_text,
        "tags": ["oferta-irresistivel", "empiricus-private", "acompanhamento-estrategico", "garantia-7-dias", "copywriting", "estudo-41"]
    },
    {
        "id": 3794,
        "title": "Linha Editorial em 7 Pilares, Ciclo de 20 Conteúdos, Ficha & Comparativo (Empiricus / Luciana Seabra)",
        "item_type": "script",
        "description": "Playbook editorial contínuo com 7 pilares estratégicos, distribuição de 20 temas no ciclo de conscientização, matriz comparativa entre as Cartas 10, 11, 12 e 13, Ficha de Referência para inteligência e conclusões definitivas de copywriting.",
        "body_text": d3794_text,
        "tags": ["linha-editorial", "pilares-de-conteudo", "calendario-editorial", "ficha-de-inteligencia", "comparativo-estrategico", "empiricus", "estudo-41"]
    }
]

for d in derivatives:
    d_meta = {
        "parent_item_id": 3528,
        "study_id": 44,
        "study_number": 41,
        "original_study_title": "O Novo Futuro do Seu Dinheiro: 10 Anos de Tranquilidade — Luciana Seabra / Empiricus",
        "author": primary_author,
        "source_folder": "4. Filtro_ Medo",
        "source_file": "1. O novo futuro do seu dinheiro – 10 anos de tranquilidade _ Empiricus(1).pdf"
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
    
    # 4.1 Update index 124
    primary_catalog_item = {
        "id": 3528,
        "title": primary_title,
        "original_author": primary_author,
        "author": primary_author,
        "item_type": "letter",
        "description": primary_description,
        "tags": primary_tags,
        "has_study": True,
        "study_id": 44,
        "study_title": study_title,
        "study_number": 41,
        "metadata_json": existing_meta
    }
    catalog[124] = primary_catalog_item
    print(f"Updated index 124 in {cat_path}")
    
    # Also update index 90 to link to study 44 and ID 3494
    if len(catalog) > 90 and '10 anos de tranquilidade' in str(catalog[90].get('title', '')).lower():
        catalog[90].update({
            "id": 3494,
            "has_study": True,
            "study_id": 44,
            "study_title": study_title,
            "study_number": 41
        })
        print(f"Updated index 90 cross-reference in {cat_path}")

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
                "study_id": 44,
                "parent_item_id": 3528,
                "study_number": 41,
                "metadata_json": {
                    "parent_item_id": 3528,
                    "study_id": 44,
                    "study_number": 41,
                    "author": primary_author,
                    "source_file": "1. O novo futuro do seu dinheiro – 10 anos de tranquilidade _ Empiricus(1).pdf"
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
