import json
import os
import zipfile
import xml.etree.ElementTree as ET
import psycopg2
from dotenv import load_dotenv

load_dotenv()
db_url = os.environ.get('DATABASE_URL')
uploaded_dir = r"C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.user_uploaded"
W_NS = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'

def get_text(node):
    return ''.join(node.itertext()).strip()

def parse_docx(docx_path):
    with zipfile.ZipFile(docx_path) as docx:
        xml_content = docx.read('word/document.xml')
    root = ET.fromstring(xml_content)
    body = root.find(f'{{{W_NS}}}body')
    
    blocks = []
    for child in body:
        tag = child.tag
        if tag == f'{{{W_NS}}}p':
            text = get_text(child)
            if text:
                blocks.append(text)
        elif tag == f'{{{W_NS}}}tbl':
            rows = []
            for tr in child.findall(f'{{{W_NS}}}tr'):
                cells = []
                for tc in tr.findall(f'{{{W_NS}}}tc'):
                    cell_text = ' '.join(get_text(p) for p in tc.findall(f'{{{W_NS}}}p')).strip()
                    cells.append(cell_text)
                rows.append(cells)
            if rows:
                col_count = max(len(r) for r in rows)
                table_lines = []
                for i, r in enumerate(rows):
                    r += [''] * (col_count - len(r))
                    cleaned_r = [c.replace('|', '/') for c in r]
                    row_str = "| " + " | ".join(cleaned_r) + " |"
                    table_lines.append(row_str)
                    if i == 0:
                        table_lines.append("| " + " | ".join(['---'] * col_count) + " |")
                blocks.append('\n'.join(table_lines))
    return blocks

# Configurations for the 6 files:
studies_config = [
    {
        "study_id": 1,
        "item_id": 3408,
        "filename": "media_1795751323087_13bc55cf.docx",
        "h_range": (0, 16),
        "m1_range": (16, 64),
        "m2_range": (64, 106),
        "m3_range": (106, None),
        "letter_number": 1,
        "carta_number": 43,
        "title": "Carta 43 — The Wall Street Journal (Letter #1): O Conto dos Dois Homens",
        "study_title": "Carta 43 / Estudo 1 — The Wall Street Journal (Letter #1): A Carta de Dois Bilhões de Dólares (Conto dos Dois Homens, Conhecimento Aplicado e Comparação Narrativa)",
        "desc": "A clássica 'Tale of Two Men' escrita por Martin Conroy para o The Wall Street Journal. Considerada a carta de vendas de maior faturamento da história do direct response, constrói uma narrativa de contraste entre dois colegas de faculdade com vidas paralelas diferenciadas apenas pelo conhecimento aplicado e leitura regular do WSJ.",
        "author": "Martin Conroy / The Wall Street Journal",
        "niche": "Carreira / Negócios / Mídia de Informação Financeira",
        "tags": ["The Wall Street Journal", "Martin Conroy", "Dois Homens", "Carta 43", "Letter #1", "AWAI", "Direct Mail", "Storytelling", "Conhecimento Útil"],
        "takeaways": [
            "Narrativa de Contraste e Espelhamento: Dois indivíduos idênticos em origem, talentos e ambição têm destinos profissionais divergentes por conta de uma única variável — o conhecimento aplicado.",
            "Eliminação da Arrogância no Mecanismo: O diferencial de sucesso não é QI, herança familiar ou genialidade, tornando o resultado desejado democraticamente acessível através de um hábito diário de leitura.",
            "Estrutura Ternária de Posicionamento: O The Wall Street Journal se posiciona não como jornal de notícias cotidianas, mas como uma ferramenta indispensável de tomada de decisão executiva.",
            "Redução de Fricção Operacional: Oferta de assinatura de entrada (13 semanas por US$ 28) com garantia de cancelamento e reembolso pró-rata.",
            "Fechamento com Apelo Aspiracional: O convite final não é assinar um papel, mas garantir que sua própria trajetória profissional se assemelhe à do homem que comanda a empresa."
        ],
        "actionable_steps": [
            "Passo 1: Estabelecer um ponto de partida idêntico entre dois personagens para gerar identificação e afastar a desculpa de privilégio inicial.",
            "Passo 2: Apresentar a diferença dramática de resultado 25 anos depois sem humilhação, enfatizando a realização pessoal e profissional.",
            "Passo 3: Revelar o mecanismo único como um recurso acessível a qualquer leitor (conhecimento útil + aplicação prática).",
            "Passo 4: Ancorar o produto como a curadoria definitiva que entrega essa vantagem competitiva em doses diárias.",
            "Passo 5: Estruturar uma oferta de teste de baixo compromisso com garantia de devolução incondicional para reduzir o atrito de decisão."
        ],
        "framework": {
            "nome": "O Conto dos Dois Homens (Espelhamento, Contraste e Conhecimento Aplicado)",
            "pilar_1": "Espelhamento Simétrico (dois homens idênticos em partida)",
            "pilar_2": "Divergência Dramática (diferença nítida de resultado após anos)",
            "pilar_3": "Mecanismo Democrático (conhecimento útil acessível em vez de dom inato)",
            "mecanismo_conversao": "Período de teste trimestral de baixo risco com reembolso pró-rata",
            "garantia": "Garantia incondicional de reembolso para edições não entregues"
        },
        "niches": [
            "Educação Executiva e MBAs Corporativos",
            "Newsletters Financeiras e Portais de Inteligência de Mercado",
            "Softwares SaaS B2B para Tomada de Decisão",
            "Clubes de Leitura e Curadoria de Negócios",
            "Consultorias de Liderança e Gestão Estratégica"
        ]
    },
    {
        "study_id": 2,
        "item_id": 3431,
        "filename": "media_1795751323090_bb31affe.docx",
        "h_range": (0, 9),
        "m1_range": (9, 125),
        "m2_range": (125, 170),
        "m3_range": (170, None),
        "letter_number": 6,
        "carta_number": 44,
        "title": "Carta 44 — Bottom Line Personal (Letter #6): O Que Médicos e Advogados Fazem",
        "study_title": "Carta 44 / Estudo 2 — Bottom Line Personal (Letter #6): A Masterclass das Fascinações (Curiosidade, Variedade de Benefícios e Informação de Bastidores)",
        "desc": "A clássica carta promocional da Bottom Line Personal escrita por Mel Poretz / Boardroom Inc. Modelo supremo da técnica de fascinations (balas de curiosidade que prometem segredos de especialistas que médicos, advogados e contadores utilizam para si mesmos mas nunca contam aos clientes).",
        "author": "Mel Poretz / Bottom Line Personal",
        "niche": "Saúde, Finanças Pessoais e Dicas de Bastidores",
        "tags": ["Bottom Line Personal", "Mel Poretz", "Boardroom", "Carta 44", "Letter #6", "Fascinations", "Curiosidade", "Bastidores", "Direct Mail"],
        "takeaways": [
            "Arquitetura de 'Fascinations': Balas curtas de curiosidade e benefício condensado que provocam coceira mental irresistível sem revelar a resposta na carta.",
            "Autoridade Inversa por Bastidores: Promessa de revelar o que médicos, mecânicos e advogados fazem em suas próprias vidas, quebrando a assimetria de informação.",
            "Empilhamento Maciço de Curiosidade: Dezenas de fascinations agrupadas por áreas da vida (saúde, investimentos, impostos, família) garantem que todo leitor encontre ao menos 5 temas vitais.",
            "Oferta de Avaliação Gratuita (Free Examination): Envio de amostra grátis com direito a cancelamento sem pagar nada, transferindo todo o risco para o publisher.",
            "Bônus de Livro de Segredos: O bônus físico encadernado atua como âncora tangível de alto valor percebido que pode ser retido mesmo em caso de cancelamento."
        ],
        "actionable_steps": [
            "Passo 1: Mapear os 20 principais segredos e truques operacionais que profissionais da sua área usam nos bastidores.",
            "Passo 2: Redigir cada segredo no formato de 'fascination' (gatilho de como/quando/por que com contraste e benefício inesperado).",
            "Passo 3: Agrupar as fascinations em clusters temáticos para cobrir múltiplos ângulos de dor e interesse do prospect.",
            "Passo 4: Utilizar o mecanismo de 'amostra sem compromisso' para reduzir a barreira de conversão ao menor nível possível.",
            "Passo 5: Incluir um compêndio de bônus impresso ou de alto valor que o cliente pode reter mesmo se cancelar a assinatura."
        ],
        "framework": {
            "nome": "Engenharia de Fascinações e Assimetria de Bastidores",
            "pilar_1": "Fascinations em Cascata (balas curtas de curiosidade intensa)",
            "pilar_2": "O Que os Especialistas Fazem em Casa (segredos não compartilhados em consultas)",
            "pilar_3": "Curadoria Multitemática (saúde, finanças, compras e longevidade)",
            "mecanismo_conversao": "Amostra cortesia com opção de 'Keep the Book' mesmo cancelando",
            "garantia": "Garantia de retenção do bônus em caso de cancelamento"
        },
        "niches": [
            "Newsletters de Saúde Integrativa e Medicina Preventiva",
            "Portais de Dicas Financeiras e Planejamento Tributário",
            "Assinaturas de Curadoria de Consumo Inteligente",
            "Infoprodutos de Produtividade e Hábitos",
            "Clubes de Assinatura de Conteúdo Prático e Lifestyle"
        ]
    },
    {
        "study_id": 3,
        "item_id": 3436,
        "filename": "media_1795751323087_b62fe416.docx",
        "h_range": (0, 14),
        "m1_range": (14, 96),
        "m2_range": (96, 196),
        "m3_range": (196, None),
        "letter_number": 7,
        "carta_number": None,
        "title": "The Economist (Letter #7): O Segredo de Quem Toma Decisões no Mundo",
        "study_title": "Estudo 3 — The Economist (Letter #7): A Engenharia da Persuasão para Líderes Globais (Status Implícito, Cordão de Veludo e Síntese Geopolítica)",
        "desc": "A clássica carta de subscrição de The Economist. Exemplo magistral de apelo ao status implícito, onde a assinatura não é vendida por fatos banais, mas como o requisito essencial para quem comanda ou pretende comandar organizações de escala global.",
        "author": "David Ogilvy / The Economist",
        "niche": "Geopolítica / Economia Global / Liderança Executiva",
        "tags": ["The Economist", "David Ogilvy", "Letter #7", "AWAI", "Status Implícito", "Cordão de Veludo", "Liderança", "Geopolítica"],
        "takeaways": [
            "Status Implícito sem Gabolice: A carta trata o leitor como alguém que já toma decisões de peso ou que está destinado a isso, sem bajulação explícita.",
            "O Filtro da Síntese Semanal: A proposição de valor é poupar o tempo escasso do executivo ao condensar os acontecimentos globais mais críticos em análises profundas.",
            "Perspectiva Não-Local: O foco na cobertura internacional confere autoridade cosmopolita e descola o leitor do provincianismo do noticiário doméstico.",
            "Garantia de Devolução Total: Oferta de reembolso do valor total não utilizado a qualquer momento, reafirmando a soberania do assinante.",
            "Tom de Voz Contido e Elegante: A linguagem preserva o humor sutil britânico e a precisão analítica que se tornaram a marca registrada da publicação."
        ],
        "actionable_steps": [
            "Passo 1: Qualificar o público-alvo pelo nível de responsabilidade e complexidade das decisões que ele toma.",
            "Passo 2: Posicionar sua curadoria como uma economia de dezenas de horas de leitura redundante e dispersa.",
            "Passo 3: Construir uma perspectiva analítica única (top-down / global) que concorrentes locais não conseguem emular.",
            "Passo 4: Oferecer garantia de cancelamento simplificada para reforçar a confiança incondicional no valor do produto.",
            "Passo 5: Utilizar elementos de pertencimento a uma confraria silenciosa de líderes que compartilham o mesmo referencial intelectual."
        ],
        "framework": {
            "nome": "Filtro de Liderança e Status Implícito",
            "pilar_1": "Qualificação por Responsabilidade (falar com quem decide)",
            "pilar_2": "Economia do Recurso Mais Escasso (tempo executivo)",
            "pilar_3": "Visão Panorâmica Global (além das fronteiras locais)",
            "mecanismo_conversao": "Condições especiais para novos membros com cancelamento irrestrito",
            "garantia": "Reembolso proporcional imediato a qualquer momento"
        },
        "niches": [
            "Relatórios de Inteligência Macroeconômica e Geopolítica B2B",
            "Comunidades Fechadas para C-Level e Founders",
            "Consultorias de Relações Governamentais e ESG",
            "Bancos de Investimento e Wealth Management",
            "Programas de Educação Executiva Internacional"
        ]
    },
    {
        "study_id": 4,
        "item_id": 3406,
        "filename": "media_1795751323087_f3f10703.docx",
        "h_range": (0, 10),
        "m1_range": (10, 47),
        "m2_range": (47, 119),
        "m3_range": (119, None),
        "letter_number": 2,
        "carta_number": None,
        "title": "Newsweek (Letter #2): A Verdade Inconveniente que a Mídia Esconde",
        "study_title": "Estudo 4 — Newsweek (Letter #2): Anti-Promessa e o Cordão de Veludo na Era da Informação (Isenção, Rigor Factual e Desafio ao Leitor)",
        "desc": "A memorável carta de vendas da Newsweek escrita por Martin Conroy. Utiliza a técnica da 'Anti-Promessa' e do 'Cordão de Veludo': desafia abertamente o leitor comum ('Se você procura entretenimento fácil, esqueça a Newsweek') para selecionar leitores sérios interessados em fatos sem viés.",
        "author": "Martin Conroy / Newsweek",
        "niche": "Jornalismo Investigativo / Análise Política e Cultural",
        "tags": ["Newsweek", "Martin Conroy", "Letter #2", "AWAI", "Anti-Promessa", "Cordão de Veludo", "Isenção", "Fatos"],
        "takeaways": [
            "Técnica da Anti-Promessa: Abrir a carta avisando que o produto NÃO serve para quem procura receitas fáceis ou entretenimento superficial.",
            "O Cordão de Veludo: Criar uma barreira psicológica que faz o leitor querer provar a si mesmo que faz parte do grupo seleto e exigente.",
            "Desarmamento de Ceticismo: Admitir limitações e prometer apenas o que pode ser rigorosamente cumprido (fatos apurados sem distorção).",
            "Ancoragem de Preço por Fração Diária: Reformulação do custo de assinatura em centavos por semana para anular a barreira financeira.",
            "Fricção Zero no Formulário de Pedido: Facilidades operacionais (envelope pré-pago, fatura posterior) para maximizar o envio imediato."
        ],
        "actionable_steps": [
            "Passo 1: Iniciar a comunicação estabelecendo claramente para quem a sua solução NÃO é recomendada.",
            "Passo 2: Valorizar a inteligência e o senso crítico do consumidor em oposição ao mercado comoditizado.",
            "Passo 3: Demonstrar o poder de apuração e checagem da sua equipe como garantia de qualidade.",
            "Passo 4: Decompor o valor do investimento em um equivalente irrisório do dia a dia (ex: menos que um café por semana).",
            "Passo 5: Permitir o ingresso no produto com pagamento postergado ou garantia total de estorno."
        ],
        "framework": {
            "nome": "Anti-Promessa e Cordão de Veludo Investigativo",
            "pilar_1": "Filtro Negativo Inicial (repelir curiosos desqualificados)",
            "pilar_2": "Compromisso de Imparcialidade e Fatos Puros",
            "pilar_3": "Precificação Micronizada (centavos por exemplar)",
            "mecanismo_conversao": "Envio imediato com fatura posterior ou cancelamento fácil",
            "garantia": "Reembolso dos exemplares não lidos a qualquer momento"
        },
        "niches": [
            "Jornalismo Independente e Mídias de Investigação",
            "Comunidades de Fact-Checking e Pesquisa Científica",
            "Plataformas de Análise de Risco Político e Regulatório",
            "Portais Especializados em Tecnologia e Segurança Digital",
            "Cursos de Pensamento Crítico e Tomada de Decisão"
        ]
    },
    {
        "study_id": 5,
        "item_id": 3438,
        "filename": "media_1795751323090_e157c71e.docx",
        "h_range": (0, 15),
        "m1_range": (15, 123),
        "m2_range": (123, 190),
        "m3_range": (190, None),
        "letter_number": 10,
        "carta_number": None,
        "title": "The Rogue Trader (Letter #10): Lucro com os Insiders sem Infringir uma Lei",
        "study_title": "Estudo 5 — The Rogue Trader (Letter #10): A Engenharia da Informação Privilegiada Legalizada (Insiders Form 4, Ceticismo Técnico e Operação Assimétrica)",
        "desc": "A lendária promoção The Rogue Trader criada pela Agora Publishing / Mark Ford. Constrói um mecanismo irresistível em torno do rastreamento legal de transações de diretores corporativos via relatórios oficiais da SEC (Form 4), permitindo ao investidor comum seguir os passos dos insiders sem violar nenhuma lei.",
        "author": "Mark Ford (Michael Masterson) / Agora Inc.",
        "niche": "Mercado Financeiro / Swing Trade / Ações e Rastreamento de Insiders",
        "tags": ["The Rogue Trader", "Agora", "Mark Ford", "Letter #10", "AWAI", "Insiders", "Form 4", "Securities", "Trading"],
        "takeaways": [
            "Mecanismo de Descoberta Secreta Legal: O grande gancho é revelar que os dados dos insiders são públicos, bastando saber onde e quando ler os formulários regulatórios.",
            "Aproveitamento da Assimetria de Informação: Quem está dentro da empresa sabe melhor que qualquer analista de Wall Street o momento exato de comprar.",
            "Superação da Objeção Legal: A carta antecipa repetidamente a dúvida ('isso é legal?') e a transforma na própria prova da estratégia.",
            "Construção de Jornada do Trader Renegado: O avatar do Rogue Trader desafia os grandes fundos e joga pelas regras dos diretores executivos.",
            "Garantia com Dupla Trava de Risco: Proteção integral com devolução do dinheiro caso o número mínimo de operações vencedoras não seja atingido."
        ],
        "actionable_steps": [
            "Passo 1: Identificar fontes regulatórias ou dados públicos que o público geral desconhece e que contenham alto sinal preditivo.",
            "Passo 2: Explicar o funcionamento lógico do mecanismo de forma simples e matematicamente incontestável.",
            "Passo 3: Desarmar imediatamente dúvidas de compliance ou ética, demonstrando a legalidade irrestrita da abordagem.",
            "Passo 4: Apresentar estudos de caso retroativos mostrando a correlação entre a compra de insiders e a alta das ações.",
            "Passo 5: Oferecer garantia de performance condicionada ao acompanhamento dos sinais recomendados."
        ],
        "framework": {
            "nome": "Rastreamento Regulatório e Arbitragem de Informação",
            "pilar_1": "Sinal dos Insiders (quem tem a pele em jogo compra antes)",
            "pilar_2": "Filtro Regulatório Público (dados abertos na SEC / CVM)",
            "pilar_3": "Assimetria de Retorno com Gestão de Risco",
            "mecanismo_conversao": "Assinatura anual com alertas de tempo real e relatórios de execução",
            "garantia": "Garantia de acerto mínimo ou devolução do valor da assinatura"
        },
        "niches": [
            "Casas de Research Especializadas em Small Caps e Microcaps",
            "Serviços de Alertas de Opções e Swing Trade",
            "Softwares de Rastreamento de Ordens e Tape Reading",
            "Investigação Patrimonial e Due Diligence Corporativa",
            "Comunidades de Investidores de Valor e 'Follow the Money'"
        ]
    },
    {
        "study_id": 6,
        "item_id": 3404,
        "filename": "media_1795751323087_fabf8d8c.docx",
        "h_range": (0, 14),
        "m1_range": (14, 59),
        "m2_range": (59, 129),
        "m3_range": (129, None),
        "letter_number": 4,
        "carta_number": None,
        "title": "Fly Fisherman (Letter #4): Aqui se Fala a Língua das Trutas",
        "study_title": "Estudo 6 — Fly Fisherman (Letter #4): A Linguagem da Tribo e o Pertencimento Raiz (Vocabulário Iniciático, Autoridade de Campo e Paixão de Nicho)",
        "desc": "A clássica carta de vendas da revista Fly Fisherman (AWAI Letter #4). Modelo definitivo de copywriting de nicho profundo baseado na 'Língua da Tribo': utiliza vocabulário técnico e específico da pesca com mosca para provar imediatamente que os editores vivem a mesma paixão visceral que os leitores mais dedicados.",
        "author": "American Angler / Fly Fisherman Magazine",
        "niche": "Esportes e Hobbies de Nicho / Pesca com Mosca / Outdoor",
        "tags": ["Fly Fisherman", "Letter #4", "AWAI", "Língua da Tribo", "Pesca Esportiva", "Vocabulário Técnico", "Nicho Profundo"],
        "takeaways": [
            "A Linguagem da Tribo como Filtro de Autoridade: O uso de jargão autêntico (moscas secas, tippets, ninfas) funciona como credencial imediata perante iniciados.",
            "Conexão Emocional com a Experiência Real: Descrição vívida das manhãs frias de neblina e da tensão da linha na água cria ressonância instantânea com o leitor.",
            "Rejeição a Conteúdo Genérico de Massa: A carta deixa claro que não ensina o bê-á-bá para turistas, mas sim os segredos refinados dos rios mais desafiadores.",
            "Oferta de Teste sem Risco: Exemplar gratuito de avaliação com brinde colecionável imediato (guia de padrões de moscas).",
            "Retenção por Identidade: Assinar a publicação não é assinar um papel, é afirmar a si mesmo como um legítimo pescador de fly."
        ],
        "actionable_steps": [
            "Passo 1: Fazer uma imersão no vocabulário exato, gírias e dilemas reais da tribo mais apaixonada do seu nicho.",
            "Passo 2: Iniciar a mensagem com uma afirmação ousada que apenas quem pertence à comunidade reconhece e valida.",
            "Passo 3: Demonstrar autoridade através da descrição de situações práticas que nunca aparecem em manuais teóricos.",
            "Passo 4: Posicionar sua entrega como um refúgio contra o conteúdo superficial e pasteurizado da internet.",
            "Passo 5: Estruturar a oferta de boas-vindas com um bônus que sirva de emblema de pertencimento à confraria."
        ],
        "framework": {
            "nome": "A Língua da Tribo e a Identidade de Nicho Profundo",
            "pilar_1": "Vocabulário Iniciático (credencial imediata de quem é do ramo)",
            "pilar_2": "Cenários Sensoriais Vívidos (o ritual da atividade)",
            "pilar_3": "Filtro de Exclusividade (conteúdo para mestres, não iniciantes)",
            "mecanismo_conversao": "Edição de teste com brinde exclusivo de retenção imediata",
            "garantia": "Garantia de cancelamento a qualquer momento com reembolso pró-rata"
        },
        "niches": [
            "Hobbies Especializados e Colecionismo de Luxo",
            "Esportes Outdoor, Montanhismo e Aventura",
            "Gastronomia Artesanal, Café Especial e Enologia",
            "Artesanato de Precisão e Marcenaria Fina",
            "Comunidades de Especialistas em Áudio e Fotografia Analógica"
        ]
    }
]

conn = psycopg2.connect(db_url)
cur = conn.cursor()

print("Connected to PostgreSQL! Starting ingestion of the 6 upgraded studies...\n")

for cfg in studies_config:
    fpath = os.path.join(uploaded_dir, cfg["filename"])
    blocks = parse_docx(fpath)
    
    h_start, h_end = cfg["h_range"]
    m1_start, m1_end = cfg["m1_range"]
    m2_start, m2_end = cfg["m2_range"]
    m3_start = cfg["m3_range"][0]
    
    header = '\n\n'.join(blocks[h_start:h_end])
    m1 = '\n\n'.join(blocks[m1_start:m2_start])
    m2 = '\n\n'.join(blocks[m2_start:m3_start])
    m3 = '\n\n'.join(blocks[m3_start:])
    body = header + '\n\n' + m1
    
    item_id = cfg["item_id"]
    study_id = cfg["study_id"]
    title = cfg["title"]
    study_title = cfg["study_title"]
    desc = cfg["desc"]
    author = cfg["author"]
    niche = cfg["niche"]
    tags = cfg["tags"]
    
    meta_item = {
        "study_id": study_id,
        "letter_number": cfg["letter_number"],
        "carta_number": cfg.get("carta_number"),
        "author": author,
        "niche": niche,
        "tags": tags
    }
    
    # 1. Update library_items
    cur.execute("""
        UPDATE library_items
        SET title = %s,
            description = %s,
            original_author = %s,
            body_text = %s,
            tags = %s,
            metadata_json = %s,
            is_active = TRUE,
            updated_at = NOW()
        WHERE id = %s;
    """, (
        title,
        desc,
        author,
        body,
        json.dumps(tags),
        json.dumps(meta_item),
        item_id
    ))
    
    # 2. Update library_item_studies
    meta_study = {
        "study_number": study_id,
        "letter_number": cfg["letter_number"],
        "carta_number": cfg.get("carta_number"),
        "author": author,
        "original_product": title
    }
    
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
        WHERE id = %s;
    """, (
        study_title,
        m2,
        m3,
        json.dumps(cfg["takeaways"]),
        json.dumps(cfg["actionable_steps"]),
        json.dumps(cfg["framework"]),
        json.dumps(cfg["niches"]),
        json.dumps(meta_study),
        study_id
    ))
    
    print(f"✅ Upgraded Study {study_id} (Item {item_id}): '{title}'")
    print(f"   Body: {len(body):,} chars | M2: {len(m2):,} chars | M3: {len(m3):,} chars")

conn.commit()
cur.close()
conn.close()
print("\nAll 6 studies successfully persisted and committed to Neon DB!")
