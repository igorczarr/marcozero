import json
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()
db_url = os.environ.get('DATABASE_URL')

with open('scratch/carta_37_clean.txt', 'r', encoding='utf-8') as f:
    text = f.read()

m1_idx = text.find('MÓDULO 1 — TRANSCRIÇÃO INTEGRAL')
m2_idx = text.find('MÓDULO 2 — DEBRIEFING ESTRATÉGICO')
m3_idx = text.find('MÓDULO 3 — APLICAÇÃO PRÁTICA E TEMPLATES')

header = text[:m1_idx].strip()
m1_text = text[m1_idx:m2_idx].strip()
m2_text = text[m2_idx:m3_idx].strip()
m3_text = text[m3_idx:].strip()

print(f"Header length: {len(header)}")
print(f"Módulo 1 length: {len(m1_text)}")
print(f"Módulo 2 length: {len(m2_text)}")
print(f"Módulo 3 length: {len(m3_text)}")

conn = psycopg2.connect(db_url)
cur = conn.cursor()

# 1. Update Primary Item 3495
p_body = header + "\n\n" + m1_text
p_title = "Empiricus: O Quinto Mandato Lula — Palavra do Estrategista (Felipe Miranda)"
p_desc = "Carta de vendas histórica e icônica da Empiricus assinada por Felipe Miranda durante as eleições presidenciais de 2018, utilizando polarização política, sequestro de atenção macroeconômica e inversão contraintuitiva ('O Quinto Mandato Lula') para vender assinatura da série Palavra do Estrategista via degustação gratuita de 7 dias ancorada em 12x de R$ 9,90."
p_tags = [
    "Empiricus",
    "Felipe Miranda",
    "Palavra do Estrategista",
    "O Quinto Mandato Lula",
    "Eleições 2018",
    "Volatilidade",
    "Dólar",
    "Bolsa",
    "Carteira Antifrágil",
    "Copywriting",
    "Direct Response"
]
p_meta = {
    "study_id": 45,
    "study_number": 64,
    "parent_item_id": None,
    "source_file": "7. O Quinto Mandato LULA.pdf",
    "author": "Felipe Miranda / Empiricus",
    "original_author": "Felipe Miranda / Empiricus",
    "niche": "Finanças & Macroeconomia / Resposta Direta / Análise Política",
    "product_type": "Carta de Vendas / Assinatura de Inteligência Financeira (Palavra do Estrategista)",
    "offer_type": "Front-End Free Trial & Low-Ticket Continuity Subscription",
    "awareness_level": "Problem Aware / Solution Aware",
    "framework": "Macro Event Hijacking, Counterintuitive Reinterpretation, 3-Tier Antifragile Allocation, Dual Authority Layering, Low-Ticket Front-End Acquisition, 7-Day Free Tasting Trial",
    "primary_emotion": "Medo / Incerteza / Oportunidade Contraintuitiva",
    "big_idea": "Uma eleição altamente volátil pode criar movimentos bruscos entre dólar e Bolsa; quem se preparar com liquidez, diversificação e uma carteira tática pode vender ativos valorizados no choque e comprar ações com grandes descontos.",
    "unique_mechanism": "Arbitragem da Volatilidade Eleitoral (Dólar Alto + Bolsa em Queda) + Carteira Antifrágil de 10 Ativos (3 Proteção, 4 Crescimento, 3 Multiplicação) + Degustação Gratuita de 7 Dias",
    "unique_mechanism_type": "Alerta de Inflexão e Arbitragem de Cenários",
    "key_lessons": [
        "Inversão Contraintuitiva do Medo: a copy mais magnética transforma a maior ameaça percebida pelo lead em sua maior oportunidade de ganho financeiro.",
        "Aproveitamento de Macro-Eventos com Data Inegociável: ancorar a copy em um calendário eleitoral público gera urgência real sem soar forçado.",
        "Organização de Portfólio por Funções de Risco: dividir ativos em 3 camadas (proteção, crescimento, multiplicação) torna o plano intuitivo e modular.",
        "Paradoja entre Promessa e Disclaimer: promessas de 'não perder dinheiro' ou 'blindagem à prova de bala' contrastam com os avisos regulatórios de risco e devem ser calibradas com rigor ético."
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
    WHERE id = 3495;
""", (
    p_title,
    p_desc,
    "Medo",
    "Felipe Miranda / Empiricus",
    "letter",
    p_body,
    json.dumps(p_tags),
    json.dumps(p_meta)
))
print("Updated library_items ID 3495 successfully!")

# 2. Update Study ID 45
s_title = "Estudo 64 — Empiricus: O Quinto Mandato Lula — Felipe Miranda (Campanha Eleitoral de 2018, Arbitragem de Volatilidade e Carteira Antifrágil em Três Camadas)"
s_takeaways = [
    "Inversão Contraintuitiva de Cenário: Em vez de paralisar o leitor no medo da vitória eleitoral da esquerda, a carta demonstra como a volatilidade de curto prazo (disparada do dólar e queda da bolsa) cria a melhor assimetria para comprar ativos baratos.",
    "Sequestro de Atenção por Macro-Evento: O timing da campanha é acoplado a um evento inegociável da agenda pública (eleição presidencial de 2018), gerando urgência orgânica impossível de ser ignorada.",
    "Construção de Autoridade Dual: O autor utiliza a persona de 'analista perseguido' (processos judiciais movidos pelo PT) associada à autoridade emprestada de grandes gestores do mercado (Luís Stuhlberger / Fundo Verde).",
    "Portfólio Antifrágil em Três Camadas: A estratégia é organizada em 3 ativos de proteção ('porto seguro'), 4 de crescimento com qualidade e 3 de multiplicação exponencial, permitindo ao investidor dosar a exposição.",
    "Auditoria e Riscos Regulatórios: A tensão entre a promessa de 'blindagem total e garantia de não perder dinheiro' e o aviso formal de que 'renda variável envolve riscos e não garante lucros' serve de alerta fundamental para o copywriting contemporâneo."
]
s_actionable_steps = [
    "Passo 1: Identificar eventos externos inevitáveis de alta volatilidade na agenda do público (mudanças regulatórias, viradas eleitorais, crises setoriais) e analisar os desdobramentos operacionais.",
    "Passo 2: Desenvolver a tese contraintuitiva de inversão: mostrar que o cenário que todos temem possui janelas de assimetria positiva para quem se prepara com antecedência.",
    "Passo 3: Mapear e ancorar a conexão imediata do macro-evento com a vida cotidiana do lead (cotação do câmbio, inflação, preços nas bombas, juros e poder de compra).",
    "Passo 4: Estruturar a solução prática em camadas funcionais de alocação (Fundação de Proteção, Motor de Crescimento e Alavancagem de Risco Controlado).",
    "Passo 5: Desenhar a oferta de aquisição front-end com barreira nula de entrada (degustação gratuita de 7 dias) acoplada a bônus de implementação imediata (e-books, planilhas, tutoriais).",
    "Passo 6: Implementar esteira de comunicação e FAQ de alta persuasão para desmontar objeções sobre legitimidade ('esquema de dinheiro fácil'), tempo de dedicação e capital inicial mínimo."
]
s_framework = {
    "nome": "Macro Event Hijacking & Inversão Contraintuitiva",
    "pilar_1": "Narrativa de Risco Iminente (Urgência Eleitoral / Sequestro de Atenção)",
    "pilar_2": "Inversão de Perspectiva (Arbitragem de Volatilidade: Dólar Alto vs. Bolsa Barata)",
    "pilar_3": "Carteira Antifrágil em Três Camadas (3 Proteção, 4 Crescimento, 3 Multiplicação)",
    "mecanismo_conversao": "Degustação Gratuita por 7 Dias + Ancoragem de Preço no P.S. (12x R$ 9,90)",
    "arquitetura_garantias": "Período de teste sem compromisso com cancelamento via telefone sem atrito"
}
s_niches = [
    "Newsletters de Inteligência Financeira, Macroeconomia e Análise Política",
    "Gestão Patrimonial, Family Offices e Fundos de Investimento Macro",
    "Consultorias de Gestão Estratégica, Planejamento de Cenários e Governança Corporativa",
    "Plataformas de Educação Executiva, Formações em Mercado Financeiro e Cursos Livres",
    "Agências de Growth, Campanhas de Resposta Direta e Lançamentos de Alto Impacto"
]
s_meta = {
    "study_number": 64,
    "letter_number": 37,
    "source_pdf": "7. O Quinto Mandato LULA.pdf",
    "author": "Felipe Miranda / Empiricus",
    "original_product": "Série Palavra do Estrategista"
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
    WHERE id = 45;
""", (
    s_title,
    m2_text,
    m3_text,
    json.dumps(s_takeaways),
    json.dumps(s_actionable_steps),
    json.dumps(s_framework),
    json.dumps(s_niches),
    json.dumps(s_meta)
))
print("Updated library_item_studies ID 45 successfully!")

# 3. Update 5 Derivative Items (IDs 3795 to 3799)
derivatives = [
    {
        "id": 3795,
        "item_type": "hook",
        "title": "Ganchos & Linhas Argumentativas: Antecipação de Cenários vs. Reação Tardia à Volatilidade",
        "description": "Banco de 5 ganchos estratégicos e matriz de 6 linhas argumentativas baseadas na inversão contraintuitiva de crises, arbitragem de volatilidade e planejamento de múltiplos cenários.",
        "category": "Medo",
        "tags": ["Ganchos", "Hooks", "Linhas Argumentativas", "O Quinto Mandato Lula", "Felipe Miranda", "Cenários", "Copywriting", "Direct Response"],
        "body_text": """# Ganchos Estratégicos & Linhas Argumentativas: Navegando a Volatilidade

Dossiê de extração prática derivado da **Carta 37: O Quinto Mandato Lula** (Felipe Miranda / Empiricus — Série *Palavra do Estrategista*).

---

## 1. Princípio Fundamental de Posicionamento

Em momentos de crise, polarização ou virada de cenário econômico, a reação instintiva da maioria é o desespero paralisante ou a busca ingênua por prever o futuro.
A engenharia da **Carta 37** demonstra que:
1. **Você não precisa adivinhar o vencedor:** Você precisa de um plano de contingência para as reações do mercado.
2. **A volatilidade é combustível:** Choques de preços criam assimetrias onde ativos superavaliados financiam a compra de ativos descontados.
3. **Organização por funções:** Uma carteira resiliente combina âncoras de proteção com motores de crescimento e multiplicação.

---

## 2. As Cinco Variações de Ganchos de Alta Conversão

### Gancho 1 — A Mudança de Cenário
> *"O mercado muda muito mais rápido do que os nossos planos.*  
> *Você já sabe quais decisões tomar e quais ativos revisar quando o cenário macroeconômico virar de repente?"*
* **Mecanismo:** Antecipação diagnóstica e quebra da inércia.
* **Aplicação:** Ideal para campanhas de inteligência financeira, gestão de risco e consultoria patrimonial.

### Gancho 2 — O Custo Devastador de Reagir Tarde
> *"Em momentos de forte volatilidade, não é apenas o que você compra que importa.*  
> *É quando você decide, quanto você arrisca e o que você já deixou preparado para fazer antes que o choque aconteça."*
* **Mecanismo:** Consequência do atraso decisório e valorização do preparo técnico.
* **Aplicação:** Meio de funil para investidores e decisores corporativos.

### Gancho 3 — Plano Antes do Evento (Preparação vs. Previsão)
> *"Você não precisa de uma bola de cristal para adivinhar o próximo movimento da economia.*  
> *Você só precisa de um plano estruturado em três cenários claros para agir com frieza, aconteça o que acontecer."*
* **Mecanismo:** Contraste contraintuitivo que alivia a ansiedade de ter que adivinhar o futuro.
* **Aplicação:** Serviços de research, newsletters macro e planejamento financeiro familiar.

### Gancho 4 — A Carteira com Funções Reais
> *"Uma carteira de investimentos não deveria ser uma lista aleatória de ativos.*  
> *Cada posição precisa ter uma função específica: um bloco para proteger, um bloco para crescer e um bloco para capturar assimetrias."*
* **Mecanismo:** Clareza estrutural e desmistificação da diversificação ingênua.
* **Aplicação:** Apresentação de novas carteiras recomendadas e fundos multimercado.

### Gancho 5 — O Relatório que Explica Decisões
> *"Antes de seguir qualquer dica de mercado, você precisa saber por que aquele ativo foi escolhido, qual risco você assume e sob qual condição a tese deixa de fazer sentido.*  
> *Sem isso, você não está investindo — está apenas torcendo."*
* **Mecanismo:** Transparência radical e diferenciação de autoridade contra aventureiros.
* **Aplicação:** Captação de investidores conscientes e venda de assinaturas de longo prazo.

---

## 3. Matriz de 6 Linhas Argumentativas Estratégicas

| Linha Argumentativa | Pergunta Central que Responde | Estrutura de Condução |
| :--- | :--- | :--- |
| **1. Inversão do Medo** | *Como uma crise pode ser uma boa notícia para o meu bolso?* | Demonstrar que o choque de aversão ao risco derruba preços de excelentes negócios para patamares irracionais. |
| **2. Preparo de Cenários** | *E se o candidato ou evento que eu temo realmente vencer?* | Mostrar que o pragmatismo econômico e as forças institucionais impedem catástrofes extremas e abrem oportunidades pontuais. |
| **3. Liquidez Tática** | *Por que manter caixa em períodos incertos?* | Explicar que liquidez não é rentabilidade perdida, mas a opção de comprar ativos no fundo da curva. |
| **4. Alocação em 3 Camadas** | *Como me proteger sem abrir mão de lucros expressivos?* | Dividir o portfólio em ativos de proteção (porto seguro), crescimento consistente e multiplicação assimétrica. |
| **5. Redução de Fricção** | *O que eu preciso fazer para começar sem risco?* | Oferecer período de experimentação sem custo (7 dias) com acesso imediato à carteira completa. |
| **6. FAQ Desmistificador** | *Isso é promessa de dinheiro fácil ou marketing?* | Responder abertamente às dúvidas do leitor ancorando na solidez da empresa e na transparência das recomendações. |
"""
    },
    {
        "id": 3796,
        "item_type": "carousel",
        "title": "Carrossel Estratégico de 12 Slides: O Mercado Mudou. Seu Plano de Investimento Acompanha Essa Mudança?",
        "description": "Roteiro de 12 slides para redes sociais desconstruindo decisões precipitadas diante da volatilidade e ensinando a navegação estratégica por múltiplos cenários.",
        "category": "Medo",
        "tags": ["Carrossel", "Instagram", "LinkedIn", "O Quinto Mandato Lula", "Cenários", "Macroeconomia", "Visual Copy"],
        "body_text": """# Carrossel Estratégico de 12 Slides: Navegando Cenários de Incerteza

Roteiro visual e textual estruturado para LinkedIn e Instagram. Baseado na arquitetura da Carta 37 (*O Quinto Mandato Lula*).

---

### Slide 01 — Capa (Gancho Reflexivo)
* **Texto Principal:** O cenário econômico mudou. O seu plano de investimento acompanha essa mudança?
* **Subtítulo:** Por que tentar adivinhar o futuro é a pior estratégia em momentos de volatilidade.
* **Direção Visual:** Estilo editorial sofisticado, fundo cinza chumbo, tipografia minimalista em branco e detalhes em amarelo mostarda.

---

### Slide 02 — O Erro Comum
* **Título:** A Armadilha da Notícia Isolada
* **Texto:** Diante de manchetes alarmistas, a reação de quase todo investidor é tomar decisões precipitadas:
  - Vender tudo no fundo por desespero.
  - Tentar adivinhar para onde o dólar ou a bolsa vão amanhã.
  - Ficar completamente paralisado enquanto a inflação consome seu caixa.

---

### Slide 03 — A Realidade do Mercado
* **Título:** O Preço Não Segue Opiniões Políticas
* **Texto:** Mercados não se movem por paixões ou torcidas ideológicas.
* **Princípio:** O mercado opera precificando probabilidades, fluxo de capital e assimetrias de risco. Quem reage com o fígado sempre entrega dinheiro para quem opera com estratégia.

---

### Slide 04 — A Mudança de Perspectiva
* **Título:** Pare de Prever. Comece a se Preparar.
* **Texto:** Você não precisa adivinhar qual será o resultado exato de uma eleição, de uma reunião de juros ou de uma crise geopolítica.
* **Virada de Chave:** Os maiores gestores do mundo não trabalham com uma única previsão: trabalham com **matrizes de cenários**.

---

### Slide 05 — O Mecanismo da Arbitragem de Volatilidade
* **Título:** O Que Acontece no Olho do Furacão?
* **Texto:** Quando um evento temido se aproxima:
  1. A aversão ao risco dispara a cotação de ativos de proteção (como o dólar).
  2. O pânico derruba o preço de ações de empresas excelentes para níveis de liquidação.
* **Oportunidade:** Vender o que está supervalorizado para comprar o que está excessivamente barato.

---

### Slide 06 — O Conceito de Portfólio Antifrágil
* **Título:** As Três Funções da Sua Carteira
* **Texto:** Um patrimônio inteligente não é uma lista aleatória de ativos, mas uma engrenagem dividida em três frentes:
  - **3 Ativos de Proteção:** O porto seguro para amortecer o impacto.
  - **4 Ativos de Crescimento:** Empresas sólidas que capturam a recuperação cíclica.
  - **3 Ativos de Multiplicação:** Pequenas posições assimétricas para capturar grandes altas.

---

### Slide 07 — Camada 1: O Porto Seguro
* **Título:** Blindagem Não É Imunidade Mágica
* **Texto:** Ativos defensivos garantem que, mesmo no pior cenário possível, você mantenha liquidez e preserve sua capacidade de ação.
* **Papel:** É a âncora emocional que impede você de vender suas ações na pior hora.

---

### Slide 08 — Camada 2: Geração de Caixa e Valor
* **Título:** Empresas que Lucram em Qualquer Governo
* **Texto:** Passada a tempestade eleitoral, as empresas continuam produzindo, cortando custos e gerando caixa livre.
* **Métrica:** Companhias com alto fluxo de caixa (Free Cash Flow Yield) cedo ou tarde recuperam o valor de mercado.

---

### Slide 09 — Camada 3: A Assimetria Extrema
* **Título:** Risco Pequeno, Retorno Gigantesco
* **Texto:** Destinar uma fatia controlada (ex: 5% a 10%) para ativos com potencial de valorização de 3 e 4 dígitos.
* **Equação:** Se a tese der errado, você perde pouco. Se der certo, ela multiplica o patrimônio de toda a carteira.

---

### Slide 10 — O Papel da Curadoria Profissional
* **Título:** Passo a Passo Descomplicado
* **Texto:** Você não precisa passar horas na frente do computador analisando balanços.
* **Facilidade:** Uma boa casa de análise entrega o que comprar, quando balancear e onde alocar com linguagem direta e acessível.

---

### Slide 11 — A Oferta Sem Risco
* **Título:** Degustação Total por 7 Dias
* **Texto:** Conheça a série **Palavra do Estrategista** com acesso imediato à carteira completa e relatórios especiais.
* **Trato Limpo:** Teste por uma semana sem custo. Se não fizer sentido para o seu momento, basta cancelar sem burocracia.

---

### Slide 12 — Chamada para Ação (CTA)
* **Título:** Não Deixe Seu Dinheiro à Deriva
* **Texto:** Acesse o link da bio / comente **CENÁRIOS** para receber nossa análise completa e preparar sua carteira para os próximos ciclos de mercado.
* **Assinatura:** Estratégia e clareza para navegar qualquer mar.
"""
    },
    {
        "id": 3797,
        "item_type": "ad",
        "title": "Template de Anúncio de Resposta Direta & Oportunidade Contraintuitiva (Empiricus / Felipe Miranda)",
        "description": "Script de anúncio em 10 blocos sequenciais para tráfego pago focado na quebra de padrão contraintuitiva diante de crises políticas e macroeconômicas.",
        "category": "Medo",
        "tags": ["Anúncio", "Meta Ads", "YouTube Ads", "Resposta Direta", "O Quinto Mandato Lula", "Felipe Miranda", "Tráfego Pago"],
        "body_text": """# Template de Anúncio de Resposta Direta: A Oportunidade na Crise

Script persuasivo em 10 blocos modulares para aquisição em tráfego pago (Reels, TikTok, YouTube e Meta Ads).

---

### Bloco 1 — Gancho Provocativo e Quebra de Padrão
*"A maioria das pessoas entra em pânico toda vez que o cenário político ou econômico entra em ebulição.*  
*Elas correm para a poupança, assistem aos noticiários com medo e deixam o patrimônio ser corroído pela inflação e pelo dólar.*  
*Mas os investidores mais experientes do país fazem exatamente o oposto."*

---

### Bloco 2 — A Revelação Contraintuitiva
*"Existe uma verdade desconfortável no mercado financeiro:*  
*É justamente nos momentos de maior volatilidade e medo generalizado que surgem as maiores oportunidades de enriquecimento das últimas décadas."*

---

### Bloco 3 — A Lógica da Arbitragem de Cenários
*"Você não precisa tentar adivinhar quem vai ganhar a próxima eleição ou para onde os juros vão amanhã.*  
*O que você precisa é de um plano antifrágil preparado para agir diante das oscilações do mercado:*  
*Aproveitando picos de alta para realizar lucros e usando a queda da bolsa para comprar empresas fantásticas com desconto histórico."*

---

### Bloco 4 — A Apresentação da Carteira dos 10 Ativos
*"Nós estruturamos uma seleção exclusiva de 10 ativos pensados para atravessar momentos de tempestade:*  
*- 3 ativos focados em proteção patrimonial inegociável.*  
*- 4 ativos de crescimento consistente e geração de caixa.*  
*- 3 ativos de alta assimetria, com potencial de retorno de 3 e até 4 dígitos."*

---

### Bloco 5 — Acessibilidade Total
*"E você não precisa de centenas de milhares de reais para colocar esse plano em prática.*  
*Dá para começar com quantias muito pequenas, como R$ 100, alocando diretamente na sua própria conta, sem intermediários."*

---

### Bloco 6 — Autoridade Inquestionável
*"Eu sou Felipe Miranda, sócio-fundador da Empiricus. Há mais de uma década nós ajudamos centenas de milhares de brasileiros comuns a tomarem as rédeas de suas finanças com independência e rigor técnico."*

---

### Bloco 7 — A Oferta de Entrada (Degustação Gratuita)
*"Para que você veja esse plano com seus próprios olhos e sem nenhum compromisso, eu liberei 7 DIAS DE DEGUSTAÇÃO GRATUITA da minha série principal: Palavra do Estrategista.*  
*Você entra hoje, destrava o relatório com os 10 ativos recomendados e avalia tudo sem pagar nada."*

---

### Bloco 8 — Empilhamento de Bônus Imediatos
*"Ao garantir sua vaga agora, você ainda recebe de presente:*  
*- Meus dois livros digitais '100 Ensaios'.*  
*- O Kit Básico do Assinante com tutoriais e planilhas.*  
*- Acesso à newsletter matinal Day One Pro."*

---

### Bloco 9 — Ancoragem e Transparência
*"Se após os 7 dias você decidir continuar com nosso acompanhamento quinzenal, pagará apenas 12 parcelas de R$ 9,90 por um ano inteiro.*  
*E se quiser cancelar dentro do prazo, basta ligar que a amizade continua a mesma, sem cobrança e sem mágoas."*

---

### Bloco 10 — Chamada para Ação Final (CTA)
*"Clique no botão abaixo agora mesmo, destrave sua degustação gratuita de 7 dias e descubra como proteger e multiplicar seu patrimônio em qualquer cenário."*
"""
    },
    {
        "id": 3798,
        "item_type": "letter",
        "title": "Arquitetura de Oferta por Evento Pontual & Degustação Gratuita de 7 Dias (Empiricus / Felipe Miranda)",
        "description": "Blueprint estratégico dissecando a engenharia de copy da série Palavra do Estrategista: conversão por macro-evento, reversão de risco freemium e quebra de objeções via FAQ.",
        "category": "Medo",
        "tags": ["Oferta", "Arquitetura de Conversão", "Palavra do Estrategista", "Freemium", "Degustação", "FAQ Estratégico", "Copywriting"],
        "body_text": """# Arquitetura de Oferta por Macro-Evento: O Modelo Palavra do Estrategista

Estudo estrutural da engenharia de conversão e esteira de aquisição da campanha histórica **Carta 37: O Quinto Mandato Lula**.

---

## 1. O Mecanismo do Macro-Event Hijacking

A conversão massiva da campanha decorre da capacidade de "sequestrar" a atenção pública dominada por um evento externo de enorme apelo emocional e transformá-la em ação comercial racional:

```
[ Acontecimento Externo Massivo ] 
  --> Eleições Presidenciais de 2018 / Polarização Extrema
        │
        ▼
[ Gancho Dramático & Pessoal ] 
  --> O Quinto Mandato Lula + Felipe Miranda processado pelo PT
        │
        ▼
[ Inversão Contraintuitiva ] 
  --> "O atentado contra o Judiciário pode ter impacto POSITIVO no seu bolso"
        │
        ▼
[ Mecanismo Técnico & Autoridade ] 
  --> Citação de Stuhlberger + Arbitragem Cambial (Dólar vs. Bolsa)
        │
        ▼
[ Entrega Prática Concreta ] 
  --> Carteira dos 10 Ativos em 3 Camadas de Risco
        │
        ▼
[ Oferta de Fricção Zero ] 
  --> Degustação Gratuita por 7 Dias da série Palavra do Estrategista
        │
        ▼
[ Ancoragem de Continuidade ] 
  --> 12x R$ 9,90/ano (no P.S.) + FAQ Extensivo de Blindagem
```

---

## 2. Matriz dos Componentes da Proposta de Valor

| Camada | Elemento da Oferta | Função de Conversão |
| :--- | :--- | :--- |
| **Isca de Atenção** | Título dramático e recortes de jornais de época. | Captura atenção imediata explorando o medo coletivo. |
| **Relatório-Âncora** | Passo a passo dos 10 ativos para o cenário eleitoral. | Materializa a solução em um entregável prático e acionável. |
| **Veículo Contínuo** | Assinatura quinzenal da série Palavra do Estrategista. | Constrói relacionamento recorrente e retenção de longo prazo. |
| **Bônus 1 e 2** | Livros digitais "100 Ensaios" e "100 Novos Ensaios". | Ancora a solidez intelectual e a autoridade do autor. |
| **Bônus 3** | Kit Básico do Assinante com tutoriais e planilhas. | Elimina o medo técnico de execução do investidor iniciante. |
| **Bônus 4** | Newsletter diária matinal Day One Pro. | Cria rotina de contato diário entre o cliente e a publicadora. |
| **Reversão de Risco** | 7 dias de degustação gratuita sem cobrança prévia. | Reduz a zero a barreira psicológica de entrada do lead. |
| **FAQ Estratégico** | 6 perguntas aprofundadas no final da carta. | Neutraliza ceticismo sobre "dinheiro fácil", capital inicial e suporte. |

---

## 3. A Engenharia do FAQ como Fechamento Ativo

A Carta 37 introduz um dos fechamentos mais eficazes do direct response brasileiro: o **FAQ Tático**, posicionado após a assinatura do autor.
Em vez de dúvidas burocráticas, o FAQ aborda as três maiores defesas do cético:
1. *"Isso parece esquema de dinheiro fácil..."* -> Respondido com a escala do grupo Agora Inc. (3 milhões de assinantes mundiais, superior ao NYT).
2. *"Quanto dinheiro preciso para começar?"* -> Reduzido para R$ 100 ou o valor que puder poupar.
3. *"Preciso de experiência?"* -> Enfatizado que o serviço foi desenhado para quem não entende nada de economia e não quer perder tempo.
"""
    },
    {
        "id": 3799,
        "item_type": "script",
        "title": "Linha Editorial em 8 Pilares, Ciclo de 24 Conteúdos, Ficha & Comparativo (Empiricus / Felipe Miranda)",
        "description": "Manual editorial em 8 pilares, matriz de 24 pautas estratégicas e checklist de integridade para campanhas contemporâneas baseadas em cenários macroeconômicos.",
        "category": "Medo",
        "tags": ["Linha Editorial", "24 Pautas", "Calendário Editorial", "Macroeconomia", "Palavra do Estrategista", "Content Marketing", "Gestão de Risco"],
        "body_text": """# Linha Editorial Estratégica em 8 Pilares & Gestão de Cenários

Manual de governança de conteúdo derivado do estudo crítico da **Carta 37: O Quinto Mandato Lula**.

---

## 1. Os Oito Pilares Editoriais e Matriz de 24 Pautas

### Pilar 1 — Cenários Macroeconômicos e Impacto no Bolso
1. *O que realmente muda na sua carteira de investimentos quando o dólar dispara.*
2. *Como juros mais altos impactam simultaneamente suas ações, seu crédito e a renda fixa.*
3. *A anatomia de um cenário-base: por que até as melhores projeções dos economistas falham.*

### Pilar 2 — Tomada de Decisão sob Extrema Incerteza
4. *Por que preparar três cenários alternativos é infinitamente melhor do que tentar prever um só.*
5. *O que você deve revisar na sua carteira 48 horas antes de um grande evento de volatilidade.*
6. *A armadilha da manchete: como evitar que a polarização política contamine suas decisões de alocação.*

### Pilar 3 — Construção e Arquitetura de Carteira
7. *O que significa diversificar de verdade: por que ter 10 ações do mesmo setor não é proteção.*
8. *O papel estratégico da liquidez: como o caixa te dá poder de compra no momento do pânico.*
9. *Proteção, Crescimento e Multiplicação: como equilibrar as três forças sem anular os retornos.*

### Pilar 4 — Assimetria de Risco e Dimensionamento de Posição
10. *O que é Drawdown máximo e por que essa métrica importa muito mais do que o seu melhor mês.*
11. *A regra do dimensionamento: como calcular o tamanho exato de uma aposta de alto risco.*
12. *Por que a expressão 'à prova de bala' é perigosa no mercado financeiro e como calibrar expectativas.*

### Pilar 5 — Estudos de Caso Reais e Auditoria de Teses
13. *Anatomia de uma tese vencedora: hipótese inicial, execução tática, custos e resultado líquido.*
14. *Lições de uma tese que falhou: o que o investidor deveria ter observado antes de tomar o stop.*
15. *O que um gráfico de rentabilidade precisa mostrar obrigatoriamente para ser considerado confiável.*

### Pilar 6 — Educação Operacional e Execução Prática
16. *Ordem a mercado vs. Ordem limitada: a diferença prática que salva o seu lucro na abertura do pregão.*
17. *O peso dos custos invisíveis: como corretagem, emolumentos e imposto de renda afetam o retorno total.*
18. *Como manter um diário de bordo das suas decisões financeiras para auditar sua evolução anual.*

### Pilar 7 — Transparência Editorial e Independência
19. *A prestação de contas pública: por que publicamos o histórico integral de recomendações (inclusive as perdas).*
20. *Critérios de saída: o que nossa equipe faz quando as premissas macroeconômicas de uma tese deixam de valer.*
21. *Conflito de interesses no mercado financeiro: como identificar análises patrocinadas por emissores.*

### Pilar 8 — Oferta, Relacionamento e Governança
22. *O que está incluído na assinatura da série Palavra do Estrategista e o cronograma de publicações.*
23. *Como funciona a nossa política de degustação gratuita e como cancelar sem nenhum atrito.*
24. *O perfil do assinante: para quem o nosso serviço é essencial e quem NÃO deve contratar este acompanhamento.*

---

## 2. Checklist de Integridade para Campanhas Baseadas em Cenários

- [x] O foco da comunicação está em educar o investidor para navegar cenários, eliminando promessas de ganhos fáceis.
- [x] O mecanismo financeiro proposto (ex: arbitragem cambial) é explicado com clareza de riscos e premissas.
- [x] Gráficos de rentabilidade informam ativos, períodos, benchmarks e custos envolvidos.
- [x] A carteira é apresentada com pesos e exposições transparentes, desmistificando o mito de "blindagem sem risco".
- [x] A degustação gratuita possui regras explícitas de duração e canais simples de cancelamento.
- [x] O FAQ atua para esclarecer dúvidas reais de legitimidade e governança corporativa.
"""
    }
]

for d in derivatives:
    d_meta = {
        "parent_item_id": 3495,
        "study_id": 45,
        "study_number": 64,
        "letter_number": 37,
        "source_file": "7. O Quinto Mandato LULA.pdf",
        "author": "Felipe Miranda / Empiricus",
        "original_author": "Felipe Miranda / Empiricus",
        "niche": "Finanças & Macroeconomia / Resposta Direta / Análise Política",
        "product_type": "Ativo Derivado de Copywriting",
        "derivative_format": d['item_type']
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
        WHERE id = %s;
    """, (
        d['title'],
        d['description'],
        d['category'],
        "Felipe Miranda / Empiricus",
        d['item_type'],
        d['body_text'].strip(),
        json.dumps(d['tags']),
        json.dumps(d_meta),
        d['id']
    ))
    print(f"Updated derivative {d['id']} ({d['item_type']}): {d['title'][:45]}...")

conn.commit()
cur.close()
conn.close()

print("\nAll Database Operations for Study 64 (Carta 37) Completed Successfully!")
