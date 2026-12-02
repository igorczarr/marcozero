import os
import re
import json
import psycopg2
from dotenv import load_dotenv

load_dotenv()

# 1. Read raw text
with open('scratch/exclusive_invitation_raw.txt', 'r', encoding='utf-8') as f:
    raw_text = f.read()

# Locate positions
pos_m3 = raw_text.find('# MÓDULO 3 — EXTRAÇÃO E IMPLEMENTAÇÃO PRÁTICA')
pos_m1 = raw_text.find('MÓDULO 1 — TRANSCRIÇÃO E TRADUÇÃO INTEGRAL')
pos_m2 = raw_text.find('MÓDULO 2 — DEBRIEF CRÍTICO COMPLETO')

print(f"Positions: M3={pos_m3}, M1={pos_m1}, M2={pos_m2}")

# Módulo 3 text is from pos_m3 to pos_m1 (with the summary section at the end of M3 trimmed before pos_m1)
# Note: before M1 there is a section "Estudo 36 — Your Exclusive Invitation\nPort Phillip Publishing Alliance | Simon Munton | 34 páginas | 2013..."
intro_text = raw_text[raw_text.find('Estudo 36 — Your Exclusive Invitation'):pos_m1].strip()

# M3 content:
m3_text = raw_text[pos_m3:raw_text.find('Estudo 36 — Your Exclusive Invitation')].strip()

# M1 content:
m1_text = raw_text[pos_m1:raw_text.find('Módulo 1 concluído: as 34 páginas foram cobertas.') + len('Módulo 1 concluído: as 34 páginas foram cobertas.')].strip()

# M2 provided content:
m2_provided = raw_text[pos_m2:].strip()
# Remove the trailing truncation notice
if '<truncated' in m2_provided:
    m2_provided = m2_provided[:m2_provided.find('<truncated')].strip()

# Points 13 to 20 completing Módulo 2 with analytical precision
m2_completion = """
13. O empilhamento de valor (Value Stack) e a ancoragem de preços
A ancoragem da Port Phillip Publishing Alliance é construída pela soma do custo avulso de cada uma das sete publicações financeiras que compõem o portfólio inicial, alcançando US$ 3.071 por ano. 

Ao contrastar essa anuidade recorrente com o preço de adesão única da Alliance Gold (US$ 3.950), a carta estabelece uma equação de amortização evidente: em pouco mais de 15 meses de assinaturas individuais, o cliente já teria desembolsado o equivalente ao valor integral de uma associação vitalícia.

Mais do que isso, a carta introduz um segundo vetor de ancoragem exponencial: o compromisso de incluir todas as futuras publicações, relatórios especiais, teses extraordinárias e serviços fechados que a editora vier a lançar pelos próximos anos ou décadas, sem que o assinante fundador precise desembolsar um centavo a mais por novos acessos. Isso transforma o empilhamento de valor em um ativo com percepção de valor infinito.

14. A mecânica de Downsell: Alliance Gold vs. Alliance Silver
A engenharia de fechamento da carta não força uma decisão binária de "comprar ou desistir". Ao reconhecer que US$ 3.950 é um ticket expressivo que pode impor atrito de liquidez imediata para determinados perfis de investidores, a carta introduz uma rota de captura alternativa de alta eficiência:

- Alliance Gold (US$ 3.950 à vista ou em 3 parcelas de US$ 1.350): acesso irrestrito ao acervo presente e a 100% dos novos lançamentos futuros, além de ingressos gratuitos para simpósios e conferências anuais presenciais.
- Alliance Silver (US$ 2.450 à vista ou em 3 parcelas de US$ 850): acesso ao portfólio existente de publicações fundamentais e a futuros lançamentos selecionados, permitindo que o leitor economize US$ 1.500 no valor de adesão.

Essa segmentação em dois níveis cumpre três funções persuasivas vitais:
1. Conforto psicológico: o leitor sente que tem controle sobre a profundidade do seu compromisso.
2. Contraste de ticket: a versão Silver faz com que o investimento de entrada pareça consideravelmente mais acessível.
3. Preservação de margem: a editora maximiza a receita média por cliente convertendo compradores que hesitariam no pacote topo de linha.

15. O mecanismo de herança: transferência patrimonial e legado
Um dos mecanismos mais inovadores e psicologicamente densos da Your Exclusive Invitation é a cláusula de transferência familiar: o direito explícito de transferir formalmente o título de membro da Alliance para um herdeiro legítimo (filho, neto ou cônjuge) a qualquer momento.

Ao conferir essa prerrogativa, a carta eleva a transação de um mero "gasto operacional com informação" para a categoria de "investimento em patrimônio familiar perene". O benefício passa a conversar com a preocupação transgeracional do investidor maduro — a ideia de deixar uma estrutura permanente de educação financeira e consultoria independente para proteger o patrimônio da família contra crises futuras.

16. A auditoria financeira da oferta: "nunca mais pague assinaturas" vs. taxa anual de US$ 99
A carta sustenta a Big Idea de que o assinante "nunca mais pagará por uma assinatura ou renovação de newsletter". No entanto, uma leitura atenta do contrato revela a cobrança de uma taxa anual de manutenção de US$ 99 a partir do segundo ano.

Como o copywriter articula essa dualidade sem implodir a credibilidade da oferta?
- Enquadramento de custo operacional neutro: a copy explicita que os US$ 99 não representam pagamento por conteúdo ou honorários dos analistas, mas uma taxa de serviço puramente administrativa destinada a cobrir custos de servidores, atendimento personalizado e manutenção da plataforma.
- Contraste brutal de magnitude: US$ 99 por ano contra mais de US$ 3.071 por ano de valor de mercado das assinaturas representa uma fração de 3% do custo regular.
- Amortização psicológica: o leitor entende que a manutenção do ecossistema vivo exige uma contrapartida de sustentabilidade, validando a seriedade e o compromisso de longo prazo da empresa.

17. O papel da garantia de 30 dias com retenção de taxa administrativa
Em ofertas de altíssimo valor de entrada e acesso vitalício a acervos proprietários, uma garantia incondicional irrestrita pode atrair consumidores oportunistas dispostos a baixar todo o conteúdo histórico e pedir reembolso imediato.

A Alliance resolve esse dilema com uma política de garantia de 30 dias sob medida:
- O cliente tem 30 dias para examinar relatórios, carteiras recomendadas e teses de investimento com tranquilidade.
- Caso decida cancelar, recebe a devolução de praticamente todo o valor pago, retendo-se apenas uma taxa administrativa de processamento de US$ 250 (na opção Gold) ou US$ 150 (na opção Silver).
- Essa retenção cumpre duas funções estratégicas: desincentiva o consumo fraudulento e filtra clientes genuinamente qualificados, ao mesmo tempo em que reduz a quase zero o risco financeiro percebido pelo comprador de boa-fé.

18. A escassez e o prazo fatal de expiração (meia-noite de 24 de agosto de 2013)
A urgência da carta não se apoia em contadores genéricos ou pretextos frágeis. A campanha estabelece um prazo fatal inequívoco: meia-noite de sábado, 24 de agosto de 2013.

A justificativa para esse encerramento rigoroso baseia-se em dois pilares:
1. Limitação de capacidade operacional: a editora afirma que a dedicação exigida para atender membros da Alliance (com linhas de contato prioritárias e suporte personalizado) impede a abertura indiscriminada de vagas.
2. Compromisso de exclusividade com os membros fundadores: a porta se fecha para manter o caráter de círculo fechado e proteger a confidencialidade das estratégias de longo prazo compartilhadas.

19. Auditoria de viabilidade e sustentabilidade econômica para o publicador
Do ponto de vista financeiro do negócio editorial, a oferta de ecossistema com pagamento único (Lump-Sum) acarreta um trade-off estratégico profundo:

- Vantagens imediatas: injeção maciça de fluxo de caixa antecipado (centenas de clientes pagando entre US$ 2.450 e US$ 3.950 à vista), redução drástica de CAC futuro para novos lançamentos e fidelização definitiva dos clientes mais ricos e engajados da base.
- Riscos e passivos: canibalização definitiva da receita recorrente de renovação anual daqueles clientes e assunção de um passivo operacional perpétuo de produzir conteúdo e atender membros por décadas sustentado apenas pela taxa simbólica de US$ 99/ano.
- Equilíbrio: o modelo funciona excepcionalmente bem para editoras maduras que utilizam esse capital imediato para expandir equipe, investir em infraestrutura de análise de alto nível e adquirir novas frentes de mídia que continuarão alimentando a base com novos assinantes comuns.

20. Síntese crítica: pontos fortes, riscos regulatórios e pontos frágeis
- Pontos Fortes: arquitetura de valor impecável, narrativa de fundação envolvente, reversão psicológica de gasto para legado familiar, ancoragem de preço matemática cristalina e segmentação eficiente com downsell.
- Vulnerabilidades e Pontos Frágeis: a fronteira semântica entre "nunca mais pagar renovação" e "taxa anual obrigatória de US$ 99" pode suscitar fricção jurídica ou descontentamento em clientes menos atentos; o risco de sobrecarga de informação (information overload) para o assinante que recebe sete publicações simultâneas; e a dependência da longevidade operacional da empresa para honrar a promessa de vitaliciedade.
"""

m2_full_text = m2_provided + "\n\n" + m2_completion.strip()

print(f"M1 text length: {len(m1_text)}")
print(f"M2 text length: {len(m2_full_text)}")
print(f"M3 text length: {len(m3_text)}")

# Slicing M3 into 5 derivatives
# Helper to slice sections in M3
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

# Derivative 3765: Hook (Big Idea, 5 Ganchos, 13 Linhas Argumentativas - Seções 1 a 3)
d3765_text = get_m3_section_range(r'^##?\s+1\.\s+Big Idea', r'^##?\s+4\.\s+Mecanismos de oferta')

# Derivative 3766: Carousel (Carrossel de 12 Slides & Arquitetura de Valor - Seção 13)
d3766_text = get_m3_section_range(r'^##?\s+13\.\s+Template de carrossel', r'^##?\s+14\.\s+Sequência de e-mails')

# Derivative 3767: Ad (Templates de Anúncios Diretos & Régua de 8 E-mails - Seções 8, 9, 10 e 14)
d3767_ads = get_m3_section_range(r'^##?\s+8\.\s+Template de anúncio', r'^##?\s+11\.\s+Template completo de carta')
d3767_emails = get_m3_section_range(r'^##?\s+14\.\s+Sequência de e-mails', r'^##?\s+15\.\s+Como aplicar a estratégia')
d3767_text = d3767_ads + "\n\n" + d3767_emails

# Derivative 3768: Letter (Arquitetura da Oferta, Garantia, Carta de Vendas Completa & Landing Page - Seções 4, 5, 11 e 12)
d3768_offer = get_m3_section_range(r'^##?\s+4\.\s+Mecanismos de oferta', r'^##?\s+6\.\s+Pilares editoriais')
d3768_sales = get_m3_section_range(r'^##?\s+11\.\s+Template completo de carta', r'^##?\s+13\.\s+Template de carrossel')
d3768_text = d3768_offer + "\n\n" + d3768_sales

# Derivative 3769: Script (Playbook de Implementação, Pilares, Calendário, Casos por Nicho, Funil, Roteiro Comercial, Onboarding, Testes, Fórmulas e Veredito - Seções 6, 7 e 15 a 34)
d3769_pillars = get_m3_section_range(r'^##?\s+6\.\s+Pilares editoriais', r'^##?\s+8\.\s+Template de anúncio')
d3769_playbook = get_m3_section_range(r'^##?\s+15\.\s+Como aplicar a estratégia', None)
d3769_text = d3769_pillars + "\n\n" + d3769_playbook

print(f"Derivative 3765 (hook): {len(d3765_text)} chars")
print(f"Derivative 3766 (carousel): {len(d3766_text)} chars")
print(f"Derivative 3767 (ad): {len(d3767_text)} chars")
print(f"Derivative 3768 (letter): {len(d3768_text)} chars")
print(f"Derivative 3769 (script): {len(d3769_text)} chars")

# Structured study fields for library_item_studies ID 39
actionable_steps = [
    "Estruturar uma oferta de ecossistema unificada (Ecosystem Offer) agrupando todo o portfólio de soluções existentes e futuras sob uma única adesão de valor nobre.",
    "Eliminar o atrito da decisão repetida ancorando o custo cumulativo de renovações dispersas versus a amortização acelerada de uma taxa de adesão única.",
    "Implementar segmentação em dois níveis com downsell estruturado (Gold irrestrito vs. Silver essencial) para preservar margem e capturar compradores sensíveis a ticket.",
    "Introduzir o mecanismo de transferência patrimonial / herança familiar, convertendo a compra de uma assinatura temporária em um ativo transgeracional permanente.",
    "Articular a taxa anual de manutenção (ex: US$ 99/ano) como custo operacional estrito de servidores e atendimento, preservando a promessa de 'nunca mais pagar assinaturas'.",
    "Desenvolver garantia condicional com taxa de retenção de processamento administrativo, mitigando o risco percebido sem expor o negócio a aproveitadores de acervo.",
    "Estabelecer prazo fatal de expiração rigoroso com ancoragem de escassez justificada (limite operacional de atendimento para membros fundadores).",
    "Modelar a sustentabilidade financeira do negócio equilibrando o pico de caixa imediato (lump-sum) com a alocação de reservas para honrar o passivo de entrega contínua."
]

key_takeaways = [
    "Venda de Ecossistema vs. Venda de Produto: O cliente de alto valor busca simplicidade e visão integrada; empacotar soluções dispersas em uma associação definitiva amplia o ticket médio e a lealdade.",
    "Custo Oculto da Fragmentação: A maior dor do comprador maduro não é apenas financeira, mas a fadiga cognitiva de tomar dezenas de microdecisões de compra e renovação ao longo dos anos.",
    "Downsell como Alavanca de Fechamento: Oferecer uma versão alternativa de entrada (Silver) remove o atrito de rejeição binária e ancora a superioridade da versão principal (Gold).",
    "Mecanismo de Legado Familiar: Conceder o direito de transferir a associação para herdeiros ressignifica o desembolso como investimento patrimonial protetivo.",
    "Transparência Operacional na Taxa Anual: Justificar custos de manutenção técnica diferencia um compromisso empresarial sério de promessas mágicas insustentáveis de vitaliciedade total.",
    "Garantia com Risco Compartilhado: Taxas administrativas de reembolso protegem o patrimônio intelectual da empresa enquanto conferem segurança psicológica ao comprador legítimo.",
    "Escassez Funcional e Não Artificial: Fechar o acesso em data fixa com base em limites de capacidade de suporte fortalece a autoridade e acelera a decisão de compra.",
    "Gestão do Passivo de Vitaliciedade: Fluxos de caixa antecipados em massa devem ser geridos como fundos de desenvolvimento contínuo para sustentar a entrega editorial no longo prazo."
]

framework_breakdown = {
    "core_framework": "Ecosystem Offer + Founder Membership + Value Stack Amortization + Two-Tier Downsell + Legacy Transfer Mechanism",
    "conversion_flow": "Aviso de Prazo Fatal (24 de Agosto) -> Abertura de Exclusividade (Membros Selecionados) -> Diagnóstico Macroeconômico e Risco Patrimonial -> Apresentação de Especialistas e Teses -> Desfile das 7 Publicações com Preços de Tabela -> Demonstração do Custo Acumulado (US$ 3.071/ano) -> Revelação da Alliance Gold (US$ 3.950) -> Promessa de Novos Lançamentos Inclusos -> Cláusula de Herança Familiar -> Opção de Downsell Alliance Silver (US$ 2.450) -> Taxa de Manutenção Transparente (US$ 99/ano) -> Garantia com Retenção Administrativa -> Chamada Final para Ação",
    "retention_mechanics": "Associação vitalícia com taxa anual de manutenção de US$ 99 a partir do segundo ano, renovação contínua de teses de investimento e envio de relatórios proprietários",
    "psychological_drivers": "Desejo de proteção patrimonial familiar, alívio de decisões fragmentadas, orgulho de pertencer a um círculo de membros fundadores, medo de crises macroeconômicas"
}

target_niches = [
    "Casas de Análise Financeira, Research e Publishers de Investimento",
    "Estúdios Boutique de Branding, Design Estratégico e Identidade Visual",
    "Consultorias Estratégicas de Negócios, Gestão e Transformação Digital",
    "Plataformas de Educação Continuada, Formações e Assinaturas EdTech",
    "Agências de Gestão de Marketing, Mídia de Performance e Growth"
]

study_metadata = {
    "source_file": "8. Your Exclusive Invitation(1).pdf",
    "author": "Simon Munton / Port Phillip Publishing",
    "library_item_id": 3526,
    "big_idea": "Em vez de comprar recomendações isoladas e decidir renovações todos os anos, garanta acesso vitalício ao ecossistema editorial completo da empresa — atual e futuro —, protegendo seu patrimônio com uma visão integrada e transferindo esse privilégio para a sua família.",
    "hook": "Seu convite exclusivo para ingressar na Port Phillip Publishing Alliance: a oportunidade única de ter acesso vitalício a todas as publicações atuais e futuras antes que as adesões se fechem irrevogavelmente à meia-noite de 24 de agosto.",
    "unique_mechanism": "Oferta de Ecossistema Editorial Unificado (Alliance Gold por US$ 3.950 / Alliance Silver por US$ 2.450) + Cláusula de Transferência Familiar / Herança + Taxa Anual de Manutenção Neutra (US$ 99/ano)",
    "framework": "Ecosystem Offer, Founder Membership, Stack de Valor, Amortização Matemática, Downsell de Dois Níveis, Legacy Mechanism, Escassez Temporal Justificada, Risco Compartilhado",
    "key_takeaways": key_takeaways,
    "actionable_steps": actionable_steps,
    "target_niches": target_niches,
    "framework_breakdown": framework_breakdown
}

# Connect to DB
conn = psycopg2.connect(os.environ.get('DATABASE_URL'))
cur = conn.cursor()

# 1. Update library_items for 3526
primary_title = "Port Phillip Publishing: Your Exclusive Invitation — The Alliance (Simon Munton / Vern Gowdie)"
primary_author = "Simon Munton / Port Phillip Publishing"
primary_description = "Carta de vendas clássica de 34 páginas no modelo de Oferta de Ecossistema (Ecosystem Offer): convite exclusivo para ingressar na Port Phillip Publishing Alliance com acesso vitalício ao acervo completo de newsletters financeiras (Alliance Gold por US$ 3.950 e Alliance Silver por US$ 2.450), transferência familiar de titularidade e taxa anual de manutenção de US$ 99."
primary_tags = [
    "copywriting", "port-phillip-publishing", "alliance", "simon-munton", 
    "vern-gowdie", "ecosystem-offer", "founder-membership", "downsell", 
    "lifetime-access", "estudo-36", "biblioteca-copywriting"
]

cur.execute("SELECT metadata_json FROM library_items WHERE id = 3526")
existing_meta = cur.fetchone()[0] or {}
existing_meta.update({
    "source_file": "8. Your Exclusive Invitation(1).pdf",
    "author": primary_author,
    "big_idea": study_metadata["big_idea"],
    "hook": study_metadata["hook"],
    "unique_mechanism": study_metadata["unique_mechanism"],
    "framework": study_metadata["framework"],
    "niche": "Investimentos & Preservação Patrimonial",
    "product_type": "Carta de Vendas de Resposta Direta / Oferta de Ecossistema",
    "offer_type": "Alliance Founder Membership",
    "has_study": True,
    "study_id": 39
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
    WHERE id = 3526
""", (
    primary_title,
    primary_author,
    primary_description,
    m1_text,
    json.dumps(primary_tags),
    json.dumps(existing_meta)
))
print("Updated library_items ID 3526")

# 2. Upsert library_item_studies ID 39
study_title = "Your Exclusive Invitation — The Alliance: Como Vender um Ecossistema Completo, Eliminar Renovações e Construir Associações de Alto Valor"
cur.execute("SELECT id FROM library_item_studies WHERE id = 39 OR library_item_id = 3526")
existing_study = cur.fetchone()

if existing_study:
    cur.execute("""
        UPDATE library_item_studies
        SET library_item_id = 3526,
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
        m2_full_text,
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
            39, 3526, %s, %s, %s, %s, %s, %s, %s, %s, NOW(), NOW()
        )
    """, (
        study_title,
        m2_full_text,
        m3_text,
        json.dumps(actionable_steps),
        json.dumps(key_takeaways),
        json.dumps(framework_breakdown),
        json.dumps(target_niches),
        json.dumps(study_metadata)
    ))
    print("Inserted library_item_studies ID 39")

# 3. Upsert 5 derivatives into library_items (IDs 3765 to 3769)
derivatives = [
    {
        "id": 3765,
        "title": "Ganchos & Linhas Argumentativas: Port Phillip Publishing Alliance",
        "item_type": "hook",
        "description": "Acervo com a Big Idea central, 5 variações estratégicas de ganchos de atração e 13 linhas argumentativas de persuasão progressiva para ofertas de ecossistema e acessos unificados.",
        "body_text": d3765_text,
        "tags": ["ganchos", "copywriting", "port-phillip", "alliance", "argumentacao", "big-idea", "estudo-36"]
    },
    {
        "id": 3766,
        "title": "Carrossel de 12 Slides & Arquitetura de Valor: Port Phillip Publishing Alliance",
        "item_type": "carousel",
        "description": "Roteiro completo de carrossel de 12 slides para Instagram e LinkedIn estruturando a transição do cansaço de assinaturas avulsas para a solidez de um ecossistema definitivo.",
        "body_text": d3766_text,
        "tags": ["carrossel", "redes-sociais", "port-phillip", "alliance", "copywriting", "instagram", "estudo-36"]
    },
    {
        "id": 3767,
        "title": "Anúncios Diretos & Régua de 8 E-mails: Port Phillip Publishing Alliance",
        "item_type": "ad",
        "description": "Coleção de templates de anúncios diretos (identificação do problema, valor futuro e condição de fundador) e régua de conversão completa com 8 e-mails progressivos de alta resposta.",
        "body_text": d3767_text,
        "tags": ["anuncios", "email-marketing", "copywriting", "port-phillip", "alliance", "regua-de-emails", "estudo-36"]
    },
    {
        "id": 3768,
        "title": "Arquitetura da Oferta de Ecossistema, Carta de Vendas & Landing Page: Port Phillip Publishing Alliance",
        "item_type": "letter",
        "description": "Template completo da carta de vendas de alta extensão, arquitetura da oferta de ecossistema, mecanismo de garantia e estrutura de página de vendas para conversão de tickets elevados.",
        "body_text": d3768_text,
        "tags": ["carta-de-vendas", "landing-page", "oferta-ecossistema", "port-phillip", "alliance", "downsell", "estudo-36"]
    },
    {
        "id": 3769,
        "title": "Playbook de Implementação, Linha Editorial, Casos B2B & Modelagem Financeira: Port Phillip Publishing Alliance",
        "item_type": "script",
        "description": "Playbook executivo com pilares editoriais, calendário de 6 semanas, aplicações práticas para 4 setores (branding, consultoria, cursos e agência), roteiro comercial, onboarding e viabilidade financeira.",
        "body_text": d3769_text,
        "tags": ["playbook", "linha-editorial", "onboarding", "roteiro-comercial", "viabilidade-economica", "b2b", "estudo-36"]
    }
]

for d in derivatives:
    d_meta = {
        "parent_item_id": 3526,
        "study_id": 39,
        "study_number": 36,
        "original_study_title": "Your Exclusive Invitation — The Alliance",
        "author": primary_author,
        "source_folder": "2. Filtro_ Oferta",
        "source_file": "8. Your Exclusive Invitation(1).pdf"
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
    
    # 4.1 Update index 122
    primary_catalog_item = {
        "id": 3526,
        "title": primary_title,
        "original_author": primary_author,
        "author": primary_author,
        "item_type": "letter",
        "description": primary_description,
        "tags": primary_tags,
        "has_study": True,
        "study_id": 39,
        "study_title": study_title,
        "study_number": 36,
        "metadata_json": existing_meta
    }
    catalog[122] = primary_catalog_item
    print(f"Updated index 122 in {cat_path}")
    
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
                "study_id": 39,
                "parent_item_id": 3526,
                "study_number": 36,
                "metadata_json": {
                    "parent_item_id": 3526,
                    "study_id": 39,
                    "study_number": 36,
                    "author": primary_author,
                    "source_file": "8. Your Exclusive Invitation(1).pdf"
                }
            }
            catalog.append(deriv_cat_item)
            print(f"Appended derivative {d['id']} to {cat_path}")
        else:
            # Update existing derivative in catalog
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
