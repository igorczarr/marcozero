import json
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()
db_url = os.environ.get('DATABASE_URL')

with open('scratch/carta_40_clean.txt', 'r', encoding='utf-8') as f:
    text = f.read()

m1_idx = text.find('MÓDULO 1 — TRANSCRIÇÃO INTEGRAL')
m2_idx = text.find('MÓDULO 2 — DEBRIEFING ESTRATÉGICO')
m3_idx = text.find('MÓDULO 3 — EXTRAÇÃO E APLICAÇÃO PRÁTICA')
if m3_idx == -1:
    m3_idx = text.find('MÓDULO 3 —')
sf_idx = text.find('SÍNTESE FINAL — O QUE A CARTA 40 ACRESCENTA À BIBLIOTECA')

header = text[:m1_idx].strip()
m1_text = text[m1_idx:m2_idx].strip()
m2_text = text[m2_idx:m3_idx].strip()
m3_text = text[m3_idx:sf_idx].strip() if sf_idx != -1 else text[m3_idx:].strip()
sf_text = text[sf_idx:].strip() if sf_idx != -1 else ""

print(f"Header length: {len(header)}")
print(f"Módulo 1 length: {len(m1_text)}")
print(f"Módulo 2 length: {len(m2_text)}")
print(f"Módulo 3 length: {len(m3_text)}")
print(f"Síntese Final length: {len(sf_text)}")

conn = psycopg2.connect(db_url)
cur = conn.cursor()

# 1. Update Primary Item 3490
p_body = header + "\n\n" + m1_text
p_title = "Empiricus: Veja Como Investir SEM DINHEIRO — Long & Short (Max Bohm)"
p_desc = "Carta de vendas clássica da Empiricus em 23 páginas assinada por Max Bohm, apresentando a tese do 'investimento sem dinheiro' via estratégias de Long & Short (arbitragem de valor relativo entre pares de ações, como Cyrela x PDG e Itaú x Banco do Brasil). Explica a mecânica em 6 passos operacionais com financiamento cruzado e oferta a assinatura da série Empiricus Long & Short por 12x de R$ 232,00 com garantia de 20 dias em cartório."
p_tags = [
    "Empiricus",
    "Max Bohm",
    "Long & Short",
    "Investir Sem Dinheiro",
    "Performance Relativa",
    "Aluguel de Ações",
    "Venda a Descoberto",
    "Arbitragem de Ações",
    "Mercado de Ações",
    "Copywriting",
    "Direct Response"
]
p_meta = {
    "study_id": 69,
    "parent_item_id": None,
    "source_file": "1. Veja como investir SEM DINHEIRO e obter lucros de R$9 mil. R$50 mil ou R$ 90 mil.pdf",
    "author": "Max Bohm / Empiricus",
    "original_author": "Max Bohm / Empiricus",
    "niche": "Finanças Pessoais / Mercado Acionário / Estratégias Avançadas (Long & Short)",
    "product_type": "Assinatura de Recomendações Financeiras Premium (Série Empiricus Long & Short)",
    "offer_type": "Core Offer / Premium Back-End",
    "awareness_level": "Problem Aware / Solution Aware",
    "framework": "Promessa Paradoxal (Investir Sem Dinheiro) + Desmistificação Operacional em 6 Passos + Demonstração de Performance Relativa + Garantia em Cartório",
    "primary_emotion": "Curiosidade Chocante / Ambição de Alavancagem / Alívio Patrimonial",
    "big_idea": "Você pode lucrar com a diferença de desempenho entre duas ações sem desembolso líquido inicial, alugando e vendendo a ação considerada relativamente mais fraca para comprar a ação considerada relativamente mais forte.",
    "unique_mechanism": "Operação Long & Short Financiada por Aluguel de Ações (Performance Relativa de Pares)",
    "unique_mechanism_type": "Mecanismo Proprietário de Arbitragem e Valor Relativo",
    "key_lessons": [
        "Promessa Paradoxal Poderosa: 'investir sem dinheiro' e 'retorno infinito' quebram a inércia do investidor, embora exijam qualificação técnica sobre necessidade de margem de garantia.",
        "Didatismo Operacional em 6 Passos: transformar uma operação técnica de hedge fund (aluguel de ações, short selling e pair trading) em uma narrativa sequencial simples e acompanhável.",
        "Performance Relativa vs. Direcional: ensinar o investidor a olhar para o spread entre dois ativos em vez de tentar adivinhar a direção da Bolsa de Valores.",
        "Auditoria Crítica de Risco: o dossiê documenta as omissões da carta histórica (riscos de chamada de margem, custo de carregamento do aluguel, haircuts de garantia e aparente inversão de posições na tabela GUAR4/LREN3).",
        "Arquitetura de Assinatura Premium: precificação de R$ 232/mês ancorada na premissa de que uma única operação bem-sucedida cobriria o custo anual do serviço."
    ]
}

cur.execute("""
    UPDATE library_items
    SET title = %s,
        description = %s,
        category = %s,
        original_author = %s,
        item_type = %s,
        body_text = %s,
        tags = %s,
        metadata_json = %s,
        is_active = TRUE,
        updated_at = NOW()
    WHERE id = 3490;
""", (
    p_title,
    p_desc,
    "Finanças Pessoais / Mercado de Ações",
    "Max Bohm / Empiricus",
    "letter",
    p_body,
    json.dumps(p_tags),
    json.dumps(p_meta)
))
print("Updated library_items ID 3490 successfully!")

# 2. Insert or Update Study ID 69
s_title = "Estudo 67 — Empiricus: Veja Como Investir SEM DINHEIRO — Long & Short (Max Bohm, Performance Relativa e Auditoria do 'Investimento Zero')"
s_takeaways = [
    "Desconstrução do Slogan 'Investir Sem Dinheiro': A expressão funciona como ímã de atenção na copy, mas tecnicamente confunde desembolso de caixa inicial líquido com ausência de capital comprometido. A operação exige patrimônio depositado em garantia (R$ 13.500 no exemplo de Cyrela x PDG) sujeito a oscilações e chamadas de margem.",
    "Mecânica dos 6 Passos como Modelo Didático de Copy: A sequência alugar a desprezada -> vender a descoberto -> comprar a favorita -> aguardar convergência -> vender a favorita -> recomprar e devolver o short transforma jargões de mesa de operações em narrativa fluida para o investidor pessoa física.",
    "Independência da Direção do Índice: Ao demonstrar que a mesma operação pode lucrar na alta ou na baixa da Bolsa desde que o spread relativo convirja a favor da tese (como Itaú caindo 12% vs. Banco do Brasil caindo 31%), a carta neutraliza o medo de cenários macroeconômicos adversos.",
    "Auditoria Crítica de Erro em Tabela de Prova: A operação GUAR4 x LREN3 de 2016 apresenta lucro declarado de R$ 3.201,90 (+32,02%), mas os rótulos impressos ('Venda GUAR4' e 'Compra LREN3') gerariam prejuízo pelos preços descritos, evidenciando uma inversão de digitação não percebida na campanha original.",
    "Oferta Premium Ancorada em Retorno Esperado: Precificação de 12x de R$ 232,00 (R$ 2.784,00 anuais) justificada pelo argumento de que um lucro de R$ 5.000 em uma única operação pagaria o ano inteiro do produto com folga."
]
s_actionable_steps = [
    "Passo 1: Identificar operações ou estratégias que permitam arbitrage ou valor relativo no seu nicho, mudando a pergunta central do cliente de 'o que vai subir?' para 'qual opção performa melhor que a outra?'.",
    "Passo 2: Desenhar um passo a passo visual e numerado (em 5 a 6 etapas) que demonstre como o fluxo de valor se movimenta, tornando o mecanismo concreto e intuitivo.",
    "Passo 3: Auditar rigorosamente todas as provas numéricas, tabelas e rótulos antes de publicar qualquer material comercial, evitando incongruências matemáticas que minem a credibilidade.",
    "Passo 4: Tratar promessas de alavancagem com transparência ética, deixando explícito o capital exigido em margem/garantia e os cenários de risco adverso com o mesmo destaque dos cenários vencedores.",
    "Passo 5: Estruturar a entrega em múltiplos pontos de contato contínuos (relatório mensal de tese profunda + relatório semanal de monitoramento + alertas em tempo real via SMS/e-mail + onboarding em vídeo).",
    "Passo 6: Oferecer garantia de satisfação objetiva (20 dias com canal desburocratizado) dissociada de qualquer promessa de rentabilidade de mercado."
]
s_framework = {
    "nome": "Performance Relativa, Demonstração em 6 Etapas & Arbitragem de Valor",
    "pilar_1": "Inversão de Paradigma Direcional (Foco no spread entre dois ativos em vez de prever o índice)",
    "pilar_2": "Mecânica dos 6 Passos Operacionais (Narrativa visual de financiamento cruzado de posições)",
    "pilar_3": "Auditoria de Margem e Garantia (Separação entre desembolso de caixa e capital exposto)",
    "mecanismo_conversao": "Assinatura premium anual (12x R$ 232,00 com 15% de desconto à vista) ancorada em payoff de operação única",
    "arquitetura_garantias": "Garantia incondicional de 20 dias para reembolso de 100% da assinatura via e-mail direto"
}
s_niches = [
    "Casas de Análise e Research Financeiro focadas em Ações, Derivativos e Long & Short",
    "Gestoras de Recursos, Family Offices e Consultorias de Wealth Management",
    "Comunidades e Cursos Avançados de Trading, Arbitragem e Opções",
    "Consultorias de Eficiência Operacional e Benchmarking Competitivo B2B",
    "Agências de Inteligência de Mercado e Precificação Comparativa"
]
s_meta = {
    "study_number": 67,
    "letter_number": 40,
    "source_pdf": "1. Veja como investir SEM DINHEIRO e obter lucros de R$9 mil. R$50 mil ou R$ 90 mil.pdf",
    "author": "Max Bohm / Empiricus",
    "original_product": "Série Empiricus Long & Short"
}

s_practical = m3_text + ("\n\n" + sf_text if sf_text else "")

cur.execute("DELETE FROM library_item_studies WHERE id = 69;")
cur.execute("""
    INSERT INTO library_item_studies (
        id, library_item_id, title, study_text, practical_implementation,
        key_takeaways, actionable_steps, framework_breakdown, target_niches,
        metadata_json, created_at, updated_at
    ) VALUES (
        69, 3490, %s, %s, %s,
        %s, %s, %s, %s,
        %s, NOW(), NOW()
    );
""", (
    s_title,
    m2_text,
    s_practical,
    json.dumps(s_takeaways),
    json.dumps(s_actionable_steps),
    json.dumps(s_framework),
    json.dumps(s_niches),
    json.dumps(s_meta)
))
print("Inserted library_item_studies ID 69 successfully!")

# 3. Insert 5 Derivative Items (IDs 3915 to 3919)
derivatives = [
    {
        "id": 3915,
        "item_type": "hook",
        "title": "Ganchos & Linhas Argumentativas: Performance Relativa, Fim da Previsão de Mercado e Desmistificação do Capital Zero",
        "description": "Banco de 5 ganchos persuasivos de alta retenção e matriz de 6 linhas argumentativas baseadas na quebra da dependência da direção do mercado e no mecanismo de arbitragem entre ativos.",
        "category": "Finanças Pessoais / Mercado de Ações",
        "tags": ["Ganchos", "Hooks", "Linhas Argumentativas", "Long & Short", "Max Bohm", "Empiricus", "Performance Relativa", "Copywriting"],
        "body_text": """# Ganchos Estratégicos & Linhas Argumentativas: O Poder da Performance Relativa

Dossiê de extração prática derivado da **Carta 40: Veja Como Investir SEM DINHEIRO** (Max Bohm / Empiricus — *Série Long & Short*).

---

## 1. Princípio Fundamental de Posicionamento

A imensa maioria dos investidores fracassa ou vive em constante ansiedade na Bolsa porque opera sob uma premissa exaustiva: **tentar prever a direção do mercado**.
A genialidade da Carta 40 consiste em inverter essa pergunta desgastante:
* Em vez de prometer: *"Eu sei se o Ibovespa vai subir ou desabar no mês que vem."*
* Ela propõe: *"Você não precisa adivinhar o rumo da Bolsa. Você só precisa identificar qual destas duas empresas é relativamente melhor que a outra."*

Ao mesmo tempo, ela utiliza o gancho paradoxal de 'investir sem dinheiro' — que na prática significa utilizar o caixa gerado pela venda da ponta alugada para financiar a compra da ponta favorita.

---

## 2. As Cinco Variações de Ganchos de Alta Conversão

### Gancho 1 — O Fim da Obsessão por Prever o Mercado
> *"E se a pergunta mais importante para ganhar dinheiro na Bolsa não for 'o mercado vai subir ou cair?', mas sim 'qual destas duas empresas vai se sair melhor que a outra?'*  
> *Descubra como os grandes gestores lucram na alta, na baixa ou de lado operando o spread entre pares de ações."*
* **Mecanismo:** Quebra de paradigma analítico e alívio do estresse macroeconômico.
* **Aplicação:** Conteúdos de aquisição para investidores intermediários frustrados com a volatilidade do Ibovespa.

### Gancho 2 — O Paradoxo do Investimento sem Desembolso
> *"Você sabia que é perfeitamente legal utilizar ações emprestadas para financiar a compra dos papéis que você mais acredita na Bolsa?*  
> *Veja como a estratégia de Long & Short permite montar operações de valor relativo sem precisar resgatar suas aplicações de renda fixa."*
* **Mecanismo:** Curiosidade técnica e remoção da barreira de falta de liquidez.
* **Aplicação:** Campanhas de topo/meio de funil para quem mantém reservas em CDI ou Tesouro Selic.

### Gancho 3 — Lucrando com a Queda de Gigantes
> *"Enquanto o investidor comum lamenta a desvalorização de estatais e empresas endividadas, quem opera pares pode transformar essa derrocada em lucro direto.*  
> *Entenda como a combinação de um banco sólido contra um banco em crise gerou quase 20% de retorno relativo mesmo no pior ano da Bolsa."*
* **Mecanismo:** Exploração de distorções setoriais evidentes (ex: Itaú vs. Banco do Brasil).
* **Aplicação:** Anúncios em vídeo e criativos estáticos de resposta direta.

### Gancho 4 — A Conta Transparente do Risco
> *"Cuidado com promessas de 'dinheiro grátis': no Long & Short, seu desembolso de caixa inicial pode ser próximo de zero, mas seu patrimônio em garantia responde pela operação.*  
> *Aprenda a analisar as duas pernas da estratégia com o rigor profissional que o mercado exige antes de dar a primeira ordem."*
* **Mecanismo:** Autoridade por integridade e educação de risco qualificada.
* **Aplicação:** Lançamentos de relatórios temáticos, cursos avançados e serviços de private wealth.

### Gancho 5 — A Eficiência da Assinatura por Payoff
> *"Quanto vale um serviço de recomendações onde o lucro de apenas uma operação bem calibrada é suficiente para pagar um ano inteiro de acompanhamento e suporte?*  
> *Conheça a série Empiricus Long & Short e receba alertas mastigados diretamente no seu celular."*
* **Mecanismo:** Ancoragem de preço por retorno marginal de um único acerto.
* **Aplicação:** Fechamento de webinars, e-mails de conversão e páginas de vendas de alto ticket.

---

## 3. Matriz de 6 Linhas Argumentativas Estratégicas

| Linha Argumentativa | Pergunta Central que Responde | Estrutura de Condução |
| :--- | :--- | :--- |
| **1. Independência de Cenário** | *Como lucrar se a Bolsa estiver caindo?* | Explicar que a operação ganha se a ação comprada cair menos do que a ação vendida, neutralizando a direção global do índice. |
| **2. O Financiamento Cruzado** | *De onde vem o dinheiro se eu não aplicar?* | Detalhar a mecânica de alugar a ação mais fraca e usar os recursos da venda para comprar o papel de fundamentos superiores. |
| **3. A Função da Margem de Garantia** | *Por que preciso ter patrimônio depositado?* | Explicar com responsabilidade que títulos públicos ou CDBs servem como colateral para a câmara de liquidação, continuando a render juros. |
| **4. Simplicidade Operacional dos 6 Passos** | *É muito difícil executar na corretora?* | Desmistificar o processo em 6 etapas claras: alugar, vender, comprar, aguardar convergência, vender e recomprar para devolução. |
| **5. Curadoria e Timing dos Alertas** | *Como saber o par certo e o momento de sair?* | Posicionar o analista Max Bohm e a equipe de research como o radar contínuo que monitora múltiplos e distorções setoriais. |
| **6. Blindagem da Decisão por Garantia** | *E se eu assinar e achar muito sofisticado?* | Destacar a garantia incondicional de 20 dias registrada em cartório para cancelamento com 100% de reembolso sem fricção. |
"""
    },
    {
        "id": 3916,
        "item_type": "carousel",
        "title": "Carrossel Estratégico de 12 Slides: Long & Short Descomplicado — Como Lucrar na Diferença entre Duas Empresas",
        "description": "Roteiro visual de 12 lâminas para redes sociais desdobrando o conceito de arbitragem de pares, neutralidade de mercado e a mecânica prática de aluguel e venda a descoberto.",
        "category": "Finanças Pessoais / Mercado de Ações",
        "tags": ["Carrossel", "Instagram", "LinkedIn", "Long & Short", "Max Bohm", "Mercado Acionário", "Visual Copy", "Educação Financeira"],
        "body_text": """# Carrossel Estratégico de 12 Slides: Long & Short Descomplicado

Roteiro visual e textual estruturado para Instagram e LinkedIn. Baseado no framework da Carta 40 (*Veja Como Investir SEM DINHEIRO*).

---

### Slide 01 — Capa (Gancho Visual)
* **Texto Principal:** E se a oportunidade na Bolsa não estiver em adivinhar para onde o mercado vai... mas em comparar duas empresas?
* **Subtítulo:** Como funciona o Long & Short, a estratégia dos grandes fundos para lucrar na alta, na baixa ou de lado.
* **Direção Visual:** Gráfico minimalista de duas linhas (uma verde e uma vermelha) que se distanciam e depois convergem, sobre fundo escuro editorial.

---

### Slide 02 — O Erro da Maioria
* **Título:** A Ilusão de Acertar o Topo e o Fundo
* **Texto:** A maioria das pessoas passa o dia tentando adivinhar se o Fed vai cortar juros, se a China vai crescer ou se a Bolsa vai despencar amanhã.
* **O Problema:** Prever o humor macroeconômico global é praticamente impossível. Mas comparar dois negócios do mesmo setor é muito mais tangível.

---

### Slide 03 — A Mudança de Pergunta
* **Título:** O Conceito de Performance Relativa
* **Texto:** Em vez de perguntar: *"A ação da empresa X vai subir?"*
* **Pergunte:** *"Entre a Empresa A (com pouco caixa e muita dívida) e a Empresa B (líder de mercado com caixa bilionário), qual delas deve se sair melhor ao longo dos próximos meses?"*

---

### Slide 04 — As Duas Pernas da Estratégia
* **Título:** O que Significa Long & Short?
* **Perna LONG (Comprada):** Você compra a ação que considera de fundamentos superiores (a Favorita).
* **Perna SHORT (Vendida):** Você aluga e vende a descoberto a ação que considera frágil e sobreavaliada (a Desprezada).

---

### Slide 05 — O Financiamento Cruzado
* **Título:** De Onde Vem o Dinheiro?
* **A Mecânica:**
  1. Você aluga ações da empresa fraca no mercado.
  2. Vende essas ações na Bolsa e arrecada o caixa.
  3. Com esse mesmo dinheiro arrecadado, compra as ações da empresa forte.
* **O Resultado:** O desembolso inicial líquido de caixa para montar as duas posições fica próximo de zero.

---

### Slide 06 — Os Três Cenários Vencedores
* **Título:** Como Você Ganha?
* **Cenário 1 (Bolsa em Alta):** As duas sobem, mas a Favorita sobe muito mais que a Desprezada.
* **Cenário 2 (Bolsa em Baixa):** As duas caem, mas a Desprezada derrete muito mais do que a Favorita.
* **Cenário 3 (Convergência Perfeita):** A Favorita sobe e a Desprezada cai. Você lucra nas duas pontas.

---

### Slide 07 — O Estudo de Caso Histórico
* **Título:** Cyrela vs. PDG (2014-2015)
* **Cenário:** Cyrela gerava R$ 1 bilhão em caixa, enquanto a PDG queimava recursos em meio à crise imobiliária.
* **Resultado:** Cyrela subiu modestamente (+6%), enquanto PDG desabou mais de 70%.
* **Saldo:** A operação gerou R$ 9.364 de lucro sobre um desembolso inicial líquido zero.

---

### Slide 08 — A Transparência que Ninguém Te Mostra
* **Título:** "Sem Dinheiro" Não Significa "Sem Risco"
* **A Verdade dos Fatos:**
  - A Bolsa exige **Margem de Garantia** (títulos públicos, CDBs ou ações que você já possui).
  - A posição vendida paga **taxa de aluguel** ao dono dos papéis.
  - Se a relação entre as ações andar contra a tese, a operação sofre prejuízo e pode exigir margem adicional.

---

### Slide 09 — A Importância dos Custos
* **Título:** A Conta Completa Importa
* **Atenção aos Detalhes:**
  - Taxas de corretagem nas 4 ordens (duas na entrada e duas na saída).
  - Emolumentos da B3 e Imposto de Renda sobre o ganho líquido.
  - Sobra de caixa inicial aplicada em Tesouro Selic para amortecer despesas.

---

### Slide 10 — Para Quem é (e Para Quem NÃO é)
* **É Para Você:** Se você já investe, compreende conceitos básicos de Bolsa e busca diversificação descorrelacionada do índice.
* **NÃO é Para Você:** Se você busca dinheiro fácil, não tem disciplina para respeitar stops ou tem pânico de volatilidade diária.

---

### Slide 11 — A Série Empiricus Long & Short
* **Título:** Acompanhamento Profissional Contínuo
* **O Que Você Recebe:**
  - Relatório Mensal aprofundado com teses e fundamentos.
  - Relatório Semanal com atualização de preços e spreads.
  - Alertas em tempo real por SMS/e-mail para abrir e fechar ordens.
  - Canal direto de contato com o analista Max Bohm.

---

### Slide 12 — Chamada para Ação (CTA)
* **Texto:** Pare de tentar adivinhar a Bolsa e comece a operar como os profissionais.
* **Instrução:** Salve este post para estudar a mecânica e comente **PARES** para conhecer o relatório completo da série.
"""
    },
    {
        "id": 3917,
        "item_type": "ad",
        "title": "Template de Anúncio de Resposta Direta: Você Não Precisa Adivinhar o Rumo da Bolsa para Lucrar",
        "description": "Script em 11 blocos para vídeo de tráfego pago (Meta Ads e YouTube), demonstrando a superioridade da performance relativa e a mecânica de pares de ações.",
        "category": "Finanças Pessoais / Mercado de Ações",
        "tags": ["Anúncio", "Meta Ads", "YouTube Ads", "Resposta Direta", "Long & Short", "Max Bohm", "Empiricus", "Tráfego Pago"],
        "body_text": """# Script de Anúncio de Resposta Direta: O Fim da Previsão de Mercado

Roteiro de vídeo de alta retenção em 11 blocos para tráfego pago (Meta Ads e YouTube).

---

### Bloco 1 — Gancho Provocativo (0:00 - 0:15)
*(Especialista diante de uma tela dividida com dois gráficos de ações)*  
*"Pare de tentar adivinhar se a Bolsa vai subir ou despencar amanhã.*  
*Os maiores fundos multimercado do país não perdem tempo tentando prever o índice. Eles ganham dinheiro operando a diferença entre duas empresas."*

---

### Bloco 2 — Quebra de Crença Comum (0:15 - 0:30)
*"Desde que você começou a investir, disseram que para ganhar na Bolsa você precisa comprar uma ação e torcer para ela subir.*  
*Mas e se a ação despencar junto com a crise? Você fica no prejuízo.*  
*Existe uma estratégia inteligente onde você pode lucrar mesmo que o mercado inteiro esteja derretendo."*

---

### Bloco 3 — Revelação do Mecanismo (0:30 - 0:50)
*"Essa estratégia se chama Long & Short.*  
*Em vez de apostar em uma única ação, você monta uma operação casada:*  
*Você compra a empresa mais sólida e bem gerida do setor e vende a empresa frágil e endividada, usando ações emprestadas do próprio mercado."*

---

### Bloco 4 — O Financiamento sem Resgate (0:50 - 1:10)
*"E aqui está a grande sacada: o dinheiro que você recebe ao vender a ação fraca é o mesmo que você usa para comprar a ação forte.*  
*Seu dinheiro da renda fixa continua rendendo juros normalmente no Tesouro ou no CDB, servindo apenas como garantia da operação."*

---

### Bloco 5 — Prova Histórica Documentada (1:10 - 1:30)
*"Foi exatamente isso o que fizemos na recomendação de Cyrela contra PDG.*  
*Enquanto a PDG despencou mais de 70% em meio aos seus problemas financeiros, nossos leitores embolsaram R$ 9.364 de lucro líquido sem tirar dinheiro do próprio bolso."*

---

### Bloco 6 — Apresentação da Autoridade (1:30 - 1:45)
*"Meu nome é Max Bohm. Tenho mais de 10 anos de experiência como analista e gestor de grandes fundos e hoje lidero a série Empiricus Long & Short."*

---

### Bloco 7 — Alerta Ético de Transparência (1:45 - 2:05)
*"Mas preciso ser 100% transparente com você: essa estratégia exige técnica, cálculo de margem e acompanhamento rigoroso.*  
*Não é mágica nem dinheiro fácil. É análise matemática pura aplicada ao mercado."*

---

### Bloco 8 — A Solução Pronta: Série Long & Short (2:05 - 2:25)
*"E você não precisa passar horas analisando balanços. Nossa equipe monitora as distorções do mercado diariamente e entrega a você:*  
*1. Relatórios mensais com as teses mastigadas.*  
*2. Acompanhamento semanal de cada par.*  
*3. Alertas imediatos no seu celular avisando a hora exata de entrar e sair de cada operação."*

---

### Bloco 9 — Ancoragem da Oferta (2:25 - 2:40)
*"O acesso completo por um ano custa apenas **12 parcelas de R$ 232,00**.*  
*Pense bem: o lucro de apenas uma operação bem calibrada ao longo do ano já é suficiente para pagar toda a sua assinatura e ainda sobrar dinheiro na sua conta."*

---

### Bloco 10 — Reversão Total de Risco (2:40 - 2:55)
*"E você tem 20 dias de garantia incondicional com compromisso registrado em cartório.*  
*Você entra, assiste ao vídeo de boas-vindas, lê os relatórios e, se achar que a estratégia não é para o seu perfil, pede o reembolso com um simples e-mail."*

---

### Bloco 11 — Chamada para Ação Final (2:55 - 3:10)
*"As distorções no mercado estão acontecendo agora mesmo.*  
*Clique no link abaixo, garanta sua vaga na série Empiricus Long & Short e comece a operar como os profissionais."*
"""
    },
    {
        "id": 3918,
        "item_type": "letter",
        "title": "Arquitetura de Oferta: A Engenharia da Série Long & Short, Precificação Premium e Ancoragem por Operação Única",
        "description": "Blueprint estratégico dissecando a arquitetura persuasiva da Carta 40: promessa paradoxal, mecânica em 6 passos, precificação de R$ 232/mês e ancoragem de valor por payoff único.",
        "category": "Finanças Pessoais / Mercado de Ações",
        "tags": ["Oferta", "Arquitetura de Conversão", "Long & Short", "Max Bohm", "Empiricus", "Assinatura Premium", "Copywriting"],
        "body_text": """# Arquitetura de Conversão: O Modelo Empiricus Long & Short

Estudo estrutural da engenharia de copy e empilhamento de valor da **Carta 40** (*Veja Como Investir SEM DINHEIRO*).

---

## 1. O Fluxo de Persuasão em Sete Estágios

A Carta 40 aborda um produto financeiro sofisticado convertendo a técnica em uma narrativa de empoderamento e alavancagem inteligente:

```
[ 1. Abertura Paradoxal ]
   --> Investir sem dinheiro e lucrar R$ 9 mil, R$ 50 mil ou R$ 90 mil.
         │
         ▼
[ 2. Remoção de Ansiedade Macro ]
   --> Pouco importa se a Bolsa sobe ou cai; lucramos com a diferença entre dois ativos.
         │
         ▼
[ 3. Didatismo Operacional em 6 Passos ]
   --> Alugar desprezada -> Vender -> Comprar favorita -> Aguardar -> Vender -> Devolver short.
         │
         ▼
[ 4. Prova Numérica do Caso Cyrela x PDG ]
   --> R$ 13.500 de venda financia R$ 12.450 de compra. Lucro final de R$ 9.364 após aluguel.
         │
         ▼
[ 5. Projeção de Escala & Juros Compostos ]
   --> R$ 50 mil/ano aplicados a 6% reais constroem R$ 2 milhões em 20 anos.
         │
         ▼
[ 6. Apresentação da Autoridade & Rotina Editorial ]
   --> Max Bohm (UFRJ, FGV, ex-gestor institucional) + Relatório Mensal, Semanal e Alertas.
         │
         ▼
[ 7. Ancoragem de Payoff & Garantia de 20 Dias ]
   --> 12x de R$ 232,00 justificados por uma única operação + reembolso em cartório.
```

---

## 2. A Composição da Entrega Editorial da Série

| Componente | Frequência / Formato | Função no Ciclo de Vida do Assinante |
| :--- | :--- | :--- |
| **Relatório Mensal** | Mensal / PDF aprofundado | Apresenta as teses macroeconômicas, valuation setorial e fundamentação dos pares recomendados. |
| **Relatório Semanal** | Semanal / PDF compacto | Monitora a evolução dos spreads, marcação a mercado e status de cada posição aberta. |
| **Alertas Operacionais** | Tempo Real / SMS e E-mail | Informa o momento exato de abertura, ajuste de stops ou liquidação de cada perna. |
| **Vídeo de Onboarding** | Acesso Imediato / Vídeo | Tutorial didático explicando a mecânica de execução no home broker e cálculo de margem. |
| **Canal Direto (E-mail)** | Contínuo / E-mail exclusivo | Canal de dúvidas com o analista Max Bohm, humanizando o suporte técnico. |

---

## 3. A Lógica de Precificação e Ancoragem por Payoff

* **Valor da Assinatura:** 12x de R$ 232,00 (total nominal parcelado de R$ 2.784,00 anuais).
* **Desconto à Vista:** 15% de desconto no pagamento único (R$ 2.366,40).
* **Posicionamento de Categoria:** Produto Premium de ticket mais elevado que as séries essenciais da casa (como *Você Milionário* ou *High Yield* de R$ 9,90/mês).
* **A Ancoragem por Operação Única:** A copy demonstra que um ganho de R$ 5.000 em uma única operação (como GUAR4/LREN3) não apenas pagaria a anuidade inteira de R$ 2.784, como deixaria mais de R$ 2.200 livres no bolso do leitor.
* **Efeito Psicológico:** A assinatura deixa de ser vista como um custo fixo de conteúdo e passa a ser precificada como uma fração modesta do retorno gerado pelo primeiro alerta correto.

---

## 4. Reversão de Risco com a Cláusula de Cartório

* **Prazo de 20 Dias:** Quase o triplo do prazo legal de reflexão (7 dias).
* **Canal Desburocratizado:** Pedido de cancelamento via e-mail direto, sem necessidade de telefonemas ou retenção agressiva.
* **Chancela Institucional:** Selo de "Compromisso Registrado em Cartório", que tranquiliza o investidor iniciante perante a sofisticação da promessa.
"""
    },
    {
        "id": 3919,
        "item_type": "script",
        "title": "Linha Editorial em 8 Pilares, Matriz de 24 Pautas e Framework de Comparação Relativa B2B",
        "description": "Manual editorial em 8 pilares, cronograma de 24 pautas estratégicas e metodologia de transposição do conceito de valor relativo para análise competitiva e negócios B2B.",
        "category": "Finanças Pessoais / Mercado de Ações",
        "tags": ["Linha Editorial", "24 Pautas", "Calendário Editorial", "Long & Short", "Valor Relativo", "Benchmarking", "Content Marketing", "B2B"],
        "body_text": """# Linha Editorial Estratégica em 8 Pilares & Framework de Comparação Relativa

Manual de governança de conteúdo e metodologia analítica derivado da **Carta 40** (*Veja Como Investir SEM DINHEIRO*).

---

## 1. Os Oito Pilares Editoriais e Matriz de 24 Pautas

### Pilar 1 — Desmistificação e Educação sobre Valor Relativo
1. *Long & Short em 60 segundos: o que significa operar pares na Bolsa.* (Reel)
2. *Performance relativa vs. retorno absoluto: por que a diferença entre ações importa mais que o índice.* (Carrossel)
3. *Por que a alta da Bolsa não garante lucro em toda operação.* (Post)

### Pilar 2 — Fundamentos, Valuation e Seleção de Pares
4. *Como duas empresas do mesmo setor podem negociar a múltiplos tão discrepantes.* (Carrossel)
5. *Dívida líquida, margem EBITDA e fluxo de caixa: o tripé para escolher a Favorita.* (Carrossel)
6. *Preço sobre Lucro (P/L): quando uma ação barata é uma oportunidade e quando é uma armadilha.* (Post)

### Pilar 3 — Mecânica Operacional Descomplicada
7. *O que acontece nos bastidores quando uma ação é alugada na B3.* (Infográfico)
8. *As duas pernas explicadas: como a venda da Desprezada financia a compra da Favorita.* (Carrossel)
9. *Passo a passo no Home Broker: como emitir ordens simultâneas sem se perder.* (Tutorial)

### Pilar 4 — Gestão de Riscos e Chamadas de Margem
10. *O que é margem de garantia e por que o Tesouro Direto é o melhor colateral.* (Carrossel)
11. *O que é chamada de margem e como evitar surpresas desagradáveis.* (Reel)
12. *Por que short selling não é 'aposta sem risco': o perigo de a ação fraca disparar.* (Post de Alerta)

### Pilar 5 — Estudos de Caso Reais e Auditoria de Resultados
13. *Caso Cyrela vs. PDG: como R$ 9.364 foram gerados sem desembolso inicial de caixa.* (Carrossel)
14. *Quando o spread não converge: a anatomia de uma operação que atingiu o stop.* (Estudo de Caso)
15. *Retorno bruto versus resultado líquido: descontando corretagem, emolumentos e taxa de aluguel.* (Post)

### Pilar 6 — Bastidores do Research e Inteligência de Mercado
16. *Como a nossa equipe monitora mais de 80 pares de ações toda semana.* (Stories / Bastidores)
17. *O checklist de cinco etapas antes de disparar um alerta oficial aos assinantes.* (Carrossel)
18. *Por que o timing de fechamento da operação é tão crítico quanto a entrada.* (Reel)

### Pilar 7 — Perfil de Investidor e Adequação Patrimonial
19. *Para quem a estratégia de Long & Short é indicada — e quem deve passar longe.* (Carrossel)
20. *Quanto do seu patrimônio pode ser destinado a operações de valor relativo.* (Post)
21. *Como combinar renda fixa conservadora com a alavancagem responsável de pares.* (Reel)

### Pilar 8 — Oferta, Acompanhamento e Governança
22. *O que você recebe ao assinar a série Empiricus Long & Short.* (Carrossel de Produto)
23. *Como funcionam os alertas em tempo real no celular.* (Vídeo / Demonstração)
24. *Transparência total: como funciona a nossa política de cancelamento em 20 dias em cartório.* (Post de Conversão)

---

## 2. Metodologia de Transposição da Lógica de Pares para Negócios e B2B

O princípio de **"Valor Relativo + Comparação Pareada + Arbitragem de Recursos"** é uma ferramenta analítica excepcional para consultorias e empresas fora do mercado financeiro:

| Conceito da Carta 40 | Aplicação em Consultoria Estratégica B2B | Aplicação em Marketing & Branding |
| :--- | :--- | :--- |
| **Ação Favorita (Long)** | Canal ou produto com alta margem de contribuição e retenção crescente. | Canal de aquisição com LTV elevado e CAC sustentável. |
| **Ação Desprezada (Short)** | Unidade de negócio que queima caixa operacional e consome horas da equipe. | Campanha inflada que gera tráfego volumoso mas zero receita real. |
| **Financiamento Cruzado** | Realocar o orçamento de marketing da unidade ineficiente diretamente para a líder. | Cortar o investimento do canal saturado para subsidiar o canal de alta conversão. |
| **Garantia de Margem** | Manter o core business estável gerando receita previsível durante a reestruturação. | Manter a base orgânica e clientes recorrentes enquanto testa novos canais. |

---

## 3. Checklist Ético de Integridade para Campanhas de Pares e Arbitragem

- [x] Toda menção a 'investir sem dinheiro' é imediatamente explicada como ausência de desembolso inicial líquido, destacando a necessidade de margem de garantia.
- [x] As taxas de aluguel de ações, emolumentos da B3 e custos de corretagem estão devidamente explicitados na memória de cálculo.
- [x] O material esclarece que retornos passados não garantem lucros futuros e que operações de spread sofrem riscos de perda.
- [x] Os rótulos de compra e venda nas tabelas de histórico são matematicamente consistentes com os resultados apresentados.
- [x] A política de garantia e cancelamento possui regras simples, canal direto e prazo documentado.
"""
    }
]

for d in derivatives:
    cur.execute("DELETE FROM library_items WHERE id = %s;", (d['id'],))
    d_meta = {
        "parent_item_id": 3490,
        "study_id": 69,
        "source_file": "1. Veja como investir SEM DINHEIRO e obter lucros de R$9 mil. R$50 mil ou R$ 90 mil.pdf",
        "author": "Max Bohm / Empiricus",
        "original_author": "Max Bohm / Empiricus",
        "niche": "Finanças Pessoais / Mercado Acionário / Estratégias Avançadas (Long & Short)",
        "product_type": "Ativo Derivado de Copywriting",
        "derivative_format": d['item_type'],
        "letter_number": 40,
        "study_number": 67
    }
    cur.execute("""
        INSERT INTO library_items (
            id, tenant_id, title, description, category, original_author,
            item_type, body_text, tags, metadata_json, is_active,
            created_at, updated_at
        ) VALUES (
            %s, NULL, %s, %s, %s, %s,
            %s, %s, %s, %s, TRUE,
            NOW(), NOW()
        );
    """, (
        d['id'],
        d['title'],
        d['description'],
        d['category'],
        "Max Bohm / Empiricus",
        d['item_type'],
        d['body_text'].strip(),
        json.dumps(d['tags']),
        json.dumps(d_meta)
    ))
    print(f"Inserted derivative {d['id']} ({d['item_type']}): {d['title'][:45]}...")

conn.commit()
cur.close()
conn.close()

print("\nAll Database Operations for Study 67 (Carta 40) Completed Successfully!")
