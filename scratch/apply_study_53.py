import os
import json
import psycopg2
from dotenv import load_dotenv

load_dotenv()
db_url = os.environ.get('DATABASE_URL')

# 1. Read clean text of Carta 25
with open('scratch/carta_25_clean.txt', 'r', encoding='utf-8') as f:
    text = f.read()

mod1_pos = text.find("MÓDULO 1\n\nMÓDULO 1")
if mod1_pos == -1:
    mod1_pos = text.find("MÓDULO 1")

mod2_pos = text.find("MÓDULO 2\n\nEstudo e debriefing estratégico")
if mod2_pos == -1:
    mod2_pos = text.find("MÓDULO 2")

mod3_pos = text.find("MÓDULO 3\n\nExtração e aplicação prática")
if mod3_pos == -1:
    mod3_pos = text.find("MÓDULO 3")

header_text = text[:mod1_pos].strip()
mod1_text = text[mod1_pos:mod2_pos].strip()
mod2_text = text[mod2_pos:mod3_pos].strip()
mod3_text = text[mod3_pos:].strip()

print(f"Header length: {len(header_text)}")
print(f"Módulo 1 length: {len(mod1_text)}")
print(f"Módulo 2 length: {len(mod2_text)}")
print(f"Módulo 3 length: {len(mod3_text)}")

# Connect to database
conn = psycopg2.connect(db_url)
cur = conn.cursor()

# 2. Update library_items ID 3539
primary_title = "Empiricus: O Código Secreto Para a Multiplicação de Capital — Microcap Alert (A Estratégia Fora do Radar)"
primary_desc = (
    "Campanha histórica de resposta direta da Empiricus (15 páginas, copyright 2009-2019) para o lançamento da série Microcap Alert. "
    "Constrói a narrativa de 'pensar pequeno' através da metáfora da Cinderella vs. a Rainha, demonstra uma sequência hipotética "
    "retrospectiva transformando R$ 500 em R$ 40 mil em menos de dois meses (ALL Ore, Tecnosolo, Karsten), posiciona a baixa liquidez "
    "e cobertura restrita como fonte de assimetria de valor escondido, e ancora a escassez real de 100 vagas na limitação de capacidade "
    "de absorção do mercado para não inflar artificialmente as cotações."
)

primary_tags = [
    "Empiricus",
    "Microcap Alert",
    "Microcaps",
    "Ações Fora do Radar",
    "Cinderella vs Rainha",
    "Baixa Liquidez",
    "Assimetria de Retorno",
    "Escassez Real",
    "Copywriting",
    "Direct Response"
]

primary_metadata = {
    "study_id": 56,
    "source_file": "10. Microcap Alert _ Empiricus.pdf",
    "pages": 15,
    "product": "Microcap Alert",
    "expert": "Equipe de Análise Empiricus (Micro e Small Caps)",
    "original_author": "Empiricus Research",
    "niche": "Finanças / Investimentos / Microcaps",
    "category": "Carta de Vendas",
    "item_type": "letter",
    "awareness_level": "Problem / Solution Aware",
    "framework": "Hidden Opportunity / Cinderella Mechanism / Economic Scarcity",
    "primary_emotion": "Ambição / Curiosidade com Desejo de Antecipação Exclusiva",
    "big_idea": "Em vez de concentrar a atenção nas ações mais conhecidas e negociadas (rainhas), procure empresas minúsculas, pouco acompanhadas e com valor ainda pouco percebido pelo mercado (Cinderellas). Uma pesquisa especializada fora do radar pode identificar movimentos expressivos antes que se tornem evidentes para a maioria.",
    "unique_mechanism": "Microcap Alert — Investigação de campo em ações de microcapitalização com valor escondido e baixa liquidez, com relatórios mensais, monitoramento semanal e alertas cirúrgicos de saída.",
    "hook": "Transformar R$ 500 em R$ 40 mil em dois meses / O Código Secreto Fora do Radar",
    "pricing": {
        "promotional": "12x R$ 175/mês (R$ 2.100 no ano)",
        "regular": "R$ 250/mês (R$ 3.000 no ano)",
        "savings": "30% de desconto (economia de R$ 900)",
        "cash_discount": "15% de desconto adicional à vista (R$ 1.785)"
    },
    "scarcity": "100 vagas adicionais para não inflar artificialmente as cotações dos papéis (turma anterior de 500 assinantes)",
    "guarantee": "Reembolso integral da assinatura em até 20 dias (Cláusula de risco zero)",
    "deliverables": [
        "Relatório Mensal de Investigação Microcap Alert",
        "E-mail Semanal de Monitoramento das Microcaps",
        "Alertas de Entrada e Saída em Tempo Real",
        "Guia das Microcaps: Membro Premium",
        "Convite Especial para o Evento Microcaps (250 vagas presenciais ou íntegra em vídeo)"
    ]
}

cur.execute("""
    UPDATE library_items
    SET title = %s,
        description = %s,
        body_text = %s,
        category = 'Carta de Vendas',
        original_author = 'Empiricus Research',
        tags = %s,
        is_active = TRUE,
        updated_at = NOW(),
        metadata_json = %s
    WHERE id = 3539;
""", (
    primary_title,
    primary_desc,
    mod1_text,
    json.dumps(primary_tags, ensure_ascii=False),
    json.dumps(primary_metadata, ensure_ascii=False)
))
print("Updated library_items ID 3539 successfully!")

# 3. Insert or update library_item_studies ID 56
study_title = "Estudo 53 — Empiricus: O Código Secreto Para a Multiplicação de Capital — Microcap Alert, Assimetria Fora do Radar e Escassez por Liquidez"

key_takeaways = [
    "A Inversão do 'Pensar Pequeno' e a Metáfora da Cinderella: O mecanismo contrapõe as empresas consolidadas e amplamente cobertas ('rainhas') a companhias embrionárias fora do radar ('Cinderellas'), criando uma imagem mental vívida de multiplicação antecipada.",
    "Dramatização de Progressão Numérica em 3 Movimentos: A sequência All Ore (+671%) -> retirada do principal de R$ 500 -> Tecnosolo (+347%) -> Karsten ilustra como reinvestir lucros de pequenas fatias pode gerar montantes visualmente explosivos (R$ 39.592), ainda que retrospectiva.",
    "A Dupla Face da Baixa Liquidez como Justificativa de Escassez: A carta utiliza a restrição de liquidez do mercado como argumento econômico genuíno para limitar as vagas (apenas 100 novas inscrições), transformando um risco estrutural em motor de urgência e exclusividade.",
    "Autoridade por Pesquisa de Campo e Independência: O posicionamento enfatiza visitas presenciais a fábricas e sedes, reuniões com a alta administração e imunidade a conflitos de interesse de bancos de investimento e corretoras.",
    "Estrutura de Acompanhamento e Proteção de Saída: O produto se diferencia de uma mera dica ao oferecer cobertura mensal contínua, monitoramento semanal e alertas expressos de venda para embolsar lucros antes de eventuais reversões de mercado."
]

actionable_steps = [
    "Identificar um Subnicho Negligenciado pelo Mercado Convencional: Mapeie oportunidades, segmentos ou problemas que os gigantes do seu setor consideram 'pequenos demais' ou trabalhosos para atender, transformando essa negligência em sua principal bandeira de valor.",
    "Criar uma Metáfora Visual de Diferenciação: Nomeie o contraste entre o caminho comum e a sua tese (ex: Cinderella vs. Rainha, Oásis Oculto, Diamante Bruto), facilitando a retenção cognitiva do conceito pelo comprador leigo.",
    "Ancorar a Escassez em Restrições Operacionais Reais: Limite o número de clientes ou projetos com base em limites de capacidade, preservação de qualidade ou impacto no mercado, explicando com total transparência a razão econômica do teto.",
    "Dramatizar a Jornada em Etapas Sucessivas com Proteção do Principal: Ao estruturar estudos de caso ou projeções, mostre o processo de validação em marcos menores, evidenciando o momento em que o risco inicial é neutralizado.",
    "Oferecer Orientação Contínua de Saída e Manutenção: Não limite a entrega ao início do projeto; garanta acompanhamento sistemático (relatórios, reuniões periódicas, alertas de ajuste) para guiar o cliente até a consolidação do resultado.",
    "Distribuir Linha Editorial em 8 Pilares Estratégicos: Eduque o público alternando desmistificação técnica de microativos, critérios de análise fundamentalista, riscos de execução e liquidez, estudos de caso e convites com vagas limitadas."
]

framework_breakdown = {
    "hook": "Revelação do resultado de uma investigação secreta fora do radar e o exemplo de transformar R$ 500 em R$ 40 mil em dois meses.",
    "antagonist": "As grandes ações óbvias da Bolsa (Petrobras, Vale, AmBev, grandes bancos) e as corretoras que ignoram empresas pequenas por falta de margem de intermediação.",
    "authority": "Equipe de analistas dedicados da Empiricus com visitas presenciais a executivos, 5 anos de pesquisa contínua e modelo independente sem intermediação bancária.",
    "mechanism": "Microcap Alert — caça a Cinderellas da Bolsa com valor escondido e baixa capitalização, orientando entradas e saídas cirúrgicas.",
    "offer_stack": "Relatório Mensal + E-mails Semanais + Alertas de Saída + Guia Membro Premium + Convite Evento Microcaps (presencial ou vídeo).",
    "risk_reversal": "Reembolso integral em 20 dias (garantia de risco zero na assinatura) + alocação recomendada apenas com dinheiro pequeno."
}

target_niches = [
    "Assinaturas de Research de Ações, Criptoativos e Relatórios Especializados",
    "Fundos de Investimento e Clubes de Investidores com Foco em Small/Microcaps",
    "Consultorias de Fusões, Aquisições e Avaliação de Pequenas e Médias Empresas (M&A)",
    "Agências de Aquisição de Tráfego e Otimização para Mercados de Nicho B2B",
    "Programas de Mentoria para Startups, Empresas em Early-Stage e Investimento Anjo"
]

study_metadata = {
    "study_number": 53,
    "letter_number": 25,
    "library_item_id": 3539,
    "author": "Empiricus Research",
    "product": "Microcap Alert",
    "pages": 15,
    "framework": "Cinderella Mechanism & Hidden Asymmetry",
    "source_pdf": "10. Microcap Alert _ Empiricus.pdf"
}

# Delete study 56 if exists, then insert
cur.execute("DELETE FROM library_item_studies WHERE id = 56;")
cur.execute("""
    INSERT INTO library_item_studies (
        id,
        library_item_id,
        title,
        study_text,
        practical_implementation,
        key_takeaways,
        actionable_steps,
        framework_breakdown,
        target_niches,
        metadata_json
    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s);
""", (
    56,
    3539,
    study_title,
    mod2_text,
    mod3_text,
    json.dumps(key_takeaways, ensure_ascii=False),
    json.dumps(actionable_steps, ensure_ascii=False),
    json.dumps(framework_breakdown, ensure_ascii=False),
    json.dumps(target_niches, ensure_ascii=False),
    json.dumps(study_metadata, ensure_ascii=False)
))
print("Inserted library_item_studies ID 56 successfully!")

# 4. Derivatives 3850 to 3854
cur.execute("DELETE FROM library_items WHERE id BETWEEN 3850 AND 3854;")

# Derivado 1: Hook (3850)
hook_body = """# GANCHOS E LINHAS ARGUMENTATIVAS: PENSAR PEQUENO, A METÁFORA DA CINDERELLA E OPORTUNIDADES FORA DO RADAR
**Item Derivado de Estudo — Estudo 53 / Carta 25 (Empiricus / Microcap Alert)**
*Coleção Estruturada para Aberturas de Vídeos, E-mails de Resposta Direta e Anúncios de Aquisição*

---

### GANCHO 1 — Pensar Fora do Radar (A Falsa Segurança do Óbvio)
- **Headline / Hook:** *"As maiores oportunidades de crescimento quase nunca estão nas marcas que todo mundo já conhece. Na maioria das vezes, o que verdadeiramente multiplica o capital está acontecendo fora do radar."*
- **Mecanismo Subjacente:** Reposicionamento da percepção de valor: desviar a atenção de players saturados para ativos negligenciados.
- **Nível de Consciência:** Consciência de Problema (Problem Aware).
- **Emoção Primária:** Curiosidade investigativa e ambição de vanguarda.
- **Aplicação Prática:** Investimentos em startups, consultorias de nicho inexplorado e fundos de venture capital.
- **Variação para Abertura de Vídeo:** *"Se você está investindo exatamente nas mesmas ações que o seu vizinho e o seu gerente de banco comentam no almoço de domingo, você está disputando migalhas com a torcida inteira. Deixa eu te mostrar o que acontece quando você olha para as empresas que os grandes bancos são obrigados a ignorar."*

---

### GANCHO 2 — O Valor Escondido (Cinderella vs. Rainha)
- **Headline / Hook:** *"Você prefere apostar na rainha que já conquistou todo o mercado possível... ou encontrar a próxima Cinderella enquanto ela ainda está esquecida no submundo da Bolsa?"*
- **Mecanismo Subjacente:** Metáfora de contraste entre ativos maduros com pouco espaço de expansão e negócios embrionários de alto potencial de assimetria.
- **Nível de Consciência:** Consciência de Solução (Solution Aware).
- **Emoção Primária:** Desejo de descoberta precoce e exclusividade.
- **Aplicação Prática:** Aceleração de empresas, captação de sócios minoritários e equity crowdfunding.
- **Variação para E-mail:** *"Grandes empresas como Ambev, Itaú e Natura têm uma coisa em comum: antes de valerem bilhões, todas começaram minúsculas, sendo ignoradas pelos grandes analistas. É exatamente nessa janela invisível que nós posicionamos o nosso capital."*

---

### GANCHO 3 — A Diferença Crítica Entre Preço e Valor
- **Headline / Hook:** *"Uma ação custar centavos ou poucos reais não significa que ela está barata. Aprenda a enxergar a diferença entre uma armadilha quebrada e um negócio com fundamentos prontos para explodir."*
- **Mecanismo Subjacente:** Desconstrução de ilusão nominal — filtrar lixo corporativo de oportunidades reais.
- **Nível de Consciência:** Consciência de Problema e Solução.
- **Emoção Primária:** Prudência inteligente e confiança técnica.
- **Aplicação Prática:** Educação financeira, cursos de valuation e assessorias de alocação patrimonial.

---

### GANCHO 4 — A Investigação de Campo Antes da Multidão
- **Headline / Hook:** *"Antes de uma empresa pequena estampar a capa dos jornais, existe um trabalho silencioso de meses: visitas na fábrica, conversas com os diretores e auditoria rigorosa de cada linha do balanço."*
- **Mecanismo Subjacente:** Autoridade construída por esforço investigativo presencial e 'on the ground'.
- **Nível de Consciência:** Consciência de Produto (Product Aware).
- **Emoção Primária:** Respeito à diligência técnica e alívio do trabalho solitário.
- **Aplicação Prática:** M&A, auditorias de governança e fundos de private equity.

---

### GANCHO 5 — O Risco e a Oportunidade da Baixa Liquidez
- **Headline / Hook:** *"Em ativos onde poucos negociam, qualquer faísca de interesse faz o preço disparar. Mas atenção: a mesma regra que multiplica os lucros exige que você saiba exatamente como e quando sair."*
- **Mecanismo Subjacente:** Transparência de risco operacional: transformar a liquidez em critério de seleção e trava de saída.
- **Nível de Consciência:** Mais Consciente (Most Aware).
- **Emoção Primária:** Alerta responsável e urgência por orientação qualificada."""

# Derivado 2: Carousel (3851)
carousel_body = """# CARROSSEL ESTRATÉGICO DE 12 SLIDES: O QUE EXISTE FORA DO RADAR DOS GRANDES PLAYERS
**Item Derivado de Estudo — Estudo 53 / Carta 25 (Empiricus / Microcap Alert)**
*Roteiro Visual Completo para Redes Sociais (Instagram / LinkedIn / Threads)*

---

### DIREÇÃO DE ARTE E CONCEITO VISUAL
- **Paleta de Cores:** Fundo carvão escuro (#111827), tipografia em branco puro (#F9FAFB), contrastes conceituais em amarelo âmbar (#F59E0B) para o ouro escondido/radar e vermelho alerta (#DC2626) para riscos de liquidez.
- **Identidade:** Diagramação estilo relatório de inteligência confidencial, com ícones minimalistas de radares, lupa e fluxos de mercado.

---

### ROTEIRO SLIDE A SLIDE

**SLIDE 1 — CAPA (Quebra de Padrão e Mistério)**
- *Texto Principal:* O QUE ACONTECE QUANDO VOCÊ DECIDE OLHAR FORA DO RADAR DOS GRANDES BANCOS?
- *Subtexto:* A tática das microações que transformou pequenas quantias em patrimônios expressivos.
- *Visual:* Grafismo de uma tela de radar com a maioria dos pontos agrupados no centro cinza e três pontos dourados isolados na borda externa.

**SLIDE 2 — O COMPORTAMENTO DE MANADA**
- *Texto Principal:* Onde 99% das pessoas colocam o dinheiro.
- *Corpo:* Todos os dias, milhões de investidores compram e vendem as mesmas 10 ações gigantescas da Bolsa. Como esses papéis negociam bilhões de reais diariamente, é quase impossível que eles dobrem ou tripliquem de valor do dia para a noite.
- *Visual:* Ilustração de multidão caminhando para o mesmo ativo consolidado.

**SLIDE 3 — O SUBMUNDO DA BOLSA (AS MICROCAPS)**
- *Texto Principal:* As menores dentre as menores.
- *Corpo:* Do outro lado, existem empresas pequenas, com valor de mercado reduzido e nenhuma cobertura das grandes corretoras. Elas são pequenas demais para os fundos gigantescos entrarem... e é exatamente aí que sobra espaço para você.
- *Visual:* Comparação gráfica de escala entre uma "baleia" corporativa e pequenas empresas ágeis.

**SLIDE 4 — A METÁFORA: CINDERELLA VS. RAINHA**
- *Texto Principal:* Quem tem mais espaço para crescer?
- *Corpo:* Jogar todas as suas fichas na "rainha" que já atingiu o topo é aceitar retornos modestos. A verdadeira assimetria está em encontrar a "Cinderella" — aquela empresa enxuta que tem potencial de se tornar o gigante de amanhã.
- *Visual:* Ícones estilizados de uma coroa real versus sapatinho de cristal.

**SLIDE 5 — O PODER DA BAIXA LIQUIDEZ**
- *Texto Principal:* Por que pequenas faíscas criam grandes saltos?
- *Corpo:* Como essas ações têm poucos negócios por dia, qualquer entrada de capital institucional ou melhora operacional pode provocar valorizações extraordinárias em semanas.
- *Visual:* Gráfico de alavanca demonstrando como pouco esforço financeiro move o preço em ativos ilíquidos.

**SLIDE 6 — PROVA COM CONTEXTO: KROTON E HERING**
- *Texto Principal:* Gigantes que começaram minúsculas.
- *Corpo:* Casos reais recomendados quando absolutamente ninguém olhava: Kroton a R$ 9,14 antes de entrar no Ibovespa; Hering recomendada a R$ 13,80 antes de superar R$ 50 (+260%).
- *Visual:* Linha do tempo de valorização histórica de small caps consolidadas.

**SLIDE 7 — O OUTRO LADO DA MOEDA: O RISCO REAL**
- *Texto Principal:* Baixa liquidez não é brincadeira.
- *Corpo:* Entrar em uma microcap é simples; conseguir vender pelo preço de tela sem derrubar as cotações exige técnica e disciplina. Por isso, nunca se deve alavancar ou usar recursos de emergência nesses ativos.
- *Visual:* Caixa de alerta com borda amarela reforçando prudência patrimonial.

**SLIDE 8 — O MÉTODO DE INVESTIGAÇÃO DE CAMPO**
- *Texto Principal:* Como separar ouro de armadilhas:
  1. Visitas presenciais às fábricas e sedes das companhias.
  2. Reuniões diretas com a diretoria executiva.
  3. Análise minuciosa de balanços, dívidas e governança.
  4. Cálculo criterioso de liquidez e volume de negócios.
- *Visual:* Fluxograma de 4 etapas de diligência prévia.

**SLIDE 9 — A NECESSIDADE DE UM GUIA DE SAÍDA**
- *Texto Principal:* Saber a hora de sair é tão importante quanto saber entrar.
- *Corpo:* De nada adianta ver o papel valorizar 100% ou 200% na tela se você não souber o momento exato de vender para colocar o lucro no bolso antes que o mercado reverta.
- *Visual:* Gráfico de pico com indicação cirúrgica de realização de lucro.

**SLIDE 10 — O QUE VOCÊ RECEBE NO MICROCAP ALERT**
- *Texto Principal:* O ecossistema completo de pesquisa:
  - Relatório Mensal com a tese aprofundada da próxima microação.
  - E-mails Semanais de acompanhamento e novidades do setor.
  - Alertas em tempo real indicando a melhor hora de vender.
  - Guia das Microcaps para membros Premium.
  - Acesso exclusivo ao Evento Microcaps.
- *Visual:* Mockup elegante dos 5 entregáveis em dispositivos digitais.

**SLIDE 11 — POR QUE AS VAGAS SÃO RIGOROSAMENTE LIMITADAS**
- *Texto Principal:* Uma razão puramente econômica.
- *Corpo:* Se abrirmos a estratégia para milhares de pessoas ao mesmo tempo, o fluxo de compras inflará artificialmente as cotações, prejudicando os próprios assinantes. Por isso, a turma é limitada a 100 vagas adicionais.
- *Visual:* Medidor de capacidade marcando o limite de participantes.

**SLIDE 12 — CTA FINAL**
- *Texto Principal:* Pare de disputar as ações óbvias e conheça o que está fora do radar.
- *Corpo:* Salve este post para consultar antes da sua próxima alocação e comente **MICROCAP** para receber o link com a condição especial e garantia de 20 dias.
- *Visual:* Botão de ação destacado e ícones de salvamento."""

# Derivado 3: Ad (3852)
ad_body = """# TEMPLATE DE ANÚNCIO DE RESPOSTA DIRETA: VOCÊ ESTÁ OLHANDO APENAS PARA AS EMPRESAS ÓBVIAS?
**Item Derivado de Estudo — Estudo 53 / Carta 25 (Empiricus / Microcap Alert)**
*Copy Modular para Campanhas de Performance (Meta Ads, Google, YouTube e E-mail Broadcast)*

---

### HEADLINE PRINCIPAL
**Você está investindo apenas nas ações que todo mundo acompanha — ou já descobriu onde estão as verdadeiras assimetrias da Bolsa?**

---

### ESTRUTURA MODULAR EM 10 BLOCOS

#### Bloco 1 — Quebra de Padrão
A esmagadora maioria dos investidores pessoa física passa anos aplicando nas mesmas empresas de sempre: Petrobras, Vale, Ambev e grandes bancos. O problema é que essas companhias já são gigantescas, negociam bilhões por dia e dificilmente vão dobrar ou triplicar de tamanho em um curto intervalo de tempo.

#### Bloco 2 — A Revelação do Submundo da Bolsa
Existe um universo paralelo no mercado de capitais que 99% das pessoas ignora por completo: as **Microcaps**. São empresas pequenas, fora do radar dos grandes bancos e com valor de mercado muito reduzido. E é exatamente essa combinação que cria as maiores multiplicações de capital da história da Bolsa.

#### Bloco 3 — A Tese da Cinderella vs. a Rainha
Em vez de jogar suas fichas na "rainha" que já conquistou tudo o que podia, a nossa estratégia é encontrar a "Cinderella" — aquela empresa que hoje é ignorada, mas tem fundamentos sólidos, gestão eficiente e potencial para ser o grande player da próxima década.

#### Bloco 4 — Exemplos Reais de Multiplicação Fora do Radar
Foi assim que nossa equipe recomendou Kroton a R$ 9,14 antes dela entrar no Ibovespa, e Hering a R$ 13,80 antes de atingir quase R$ 50 (+260% em cerca de dois anos). Mais recentemente, indicamos CSU Cardsystem a R$ 1,81, que disparou para R$ 3,93 (+171%) em menos de quatro meses em meio a um mercado hostil. *(Retornos passados não garantem rentabilidade futura).*

#### Bloco 5 — O Método de Investigação de Campo
Não fazemos apostas no escuro. Nossa equipe de analistas dedicados viaja o país, visita fábricas, conversa pessoalmente com os executivos e audita balanços para separar as oportunidades reais das armadilhas sem liquidez.

#### Bloco 6 — O Fator Crítico da Liquidez (E Por Que Usamos Pouco Dinheiro)
Por se tratar de empresas pequenas, recomendamos que você participe apenas com valores pequenos — quantias que não façam falta no seu dia a dia. Você assume um risco patrimonial mínimo para buscar multiplicações que podem mudar o seu patamar financeiro.

#### Bloco 7 — A Razão Econômica da Escassez (Apenas 100 Vagas)
Como o volume de negociação dessas ações é restrito, não podemos abrir essa série para milhares de pessoas. Um excesso de compradores inflaria os preços artificialmente. Por isso, estamos liberando exatamente **100 vagas adicionais** para a nova turma do **Microcap Alert**.

#### Bloco 8 — Oferta Especial de Membro Premium
Ao garantir uma das 100 vagas, você recebe:
- **Relatório Mensal** com a investigação aprofundada da próxima microação;
- **E-mails Semanais** de monitoramento do mercado;
- **Alertas de Compra e Venda** em tempo real no seu e-mail;
- **Guia das Microcaps:** Membro Premium;
- **Convite Exclusivo para o Evento Microcaps** (presencial ou transmissão online).
Tudo isso de R$ 250/mês por apenas **12x de R$ 175/mês** (30% de desconto), com **mais 15% de desconto à vista**.

#### Bloco 9 — Garantia de Satisfação de 20 Dias
Você tem 20 dias para acessar os relatórios, conhecer a carteira e receber o primeiro alerta. Se achar que a estratégia não é para você, basta solicitar o cancelamento para receber 100% do valor da assinatura de volta.

#### Bloco 10 — Chamada para Ação (CTA)
As vagas por razões de liquidez costumam se esgotar com extrema rapidez.
👉 **Toque no botão abaixo, garanta sua vaga no Microcap Alert e receba a próxima recomendação fora do radar imediatamente.**"""

# Derivado 4: Letter (3853)
letter_body = """# ARQUITETURA DE OFERTA DE PESQUISA ESPECIALIZADA COM ESCASSEZ OPERACIONAL LEGÍTIMA
**Item Derivado de Estudo — Estudo 53 / Carta 25 (Empiricus / Microcap Alert)**
*Framework Completo de Copywriting para Venda de Assinaturas de Inteligência, Clubes de Investimento e Curadorias Exclusivas*

---

### ESTRUTURA ANATÔMICA DA CARTA DE VENDAS MODELAR

```
1. PRE-HEAD CONFIDENCIAL & HEADLINE MISTERIOSA ("O Código Secreto Para a Multiplicação de Capital...")
2. QUALIFICAÇÃO RÍGIDA DO LEITOR (Teste das 3 Perguntas de Perfil e Risco)
3. QUEBRA DA CRENÇA CENTRAL: PENSAR PEQUENO (A metáfora da Cinderella vs. Rainha)
4. JUSTIFICATIVA ECONÔMICA DE RESTRIÇÃO DE CONTINGENTE (Capacidade de Absorção)
5. DEMONSTRAÇÃO HIPOTÉTICA EM MARCOS SUCESSIVOS (Passo 1, Retirada do Principal, Passo 2 e 3)
6. CARACTERIZAÇÃO DO SUBMUNDO DA BOLSA (Baixa Liquidez como Alavanca de Assimetria)
7. PROVAS HISTÓRICAS CONSOLIDADAS (Kroton, Hering, CSU Cardsystem, Positivo)
8. AUTORIDADE BASEADA EM INVESTIGAÇÃO DE CAMPO E INDEPENDÊNCIA EDITORIAL
9. STACK DOS ENTREGÁVEIS RECORRENTES (Relatório Mensal, Acompanhamento Semanal, Alertas)
10. O ALERTA DE RISCO RESPONSÁVEL: OPERAR COM CAPITAL PEQUENO E CONTROLADO
11. A ESCASSEZ REAL: O EXEMPLO DO IMPACTO DE VOLUME NAS AÇÕES DA POSITIVO (POSI3)
12. ANCORAGEM DE MERCADO PROFISSIONAL (Relatórios institucionais de R$ 20 mil)
13. PREÇO PROMOCIONAL (De R$ 250 por R$ 175/mês) E DESCONTO ADICIONAL À VISTA (15%)
14. BÔNUS DE EXPERIÊNCIA: O EVENTO MICROCAPS (Acesso a Palestrantes Inéditos)
15. CLÁUSULA DE RISCO ZERO: 20 DIAS DE DEGUSTAÇÃO COM REEMBOLSO INTEGRAL
16. BOTÃO DE INSCRIÇÃO COM URGÊNCIA POR LIMITE DE VAGAS (100 Vagas Adicionais)
17. CANAIS DE SUPORTE DIRETO (WhatsApp, Telefone e E-mail) E AVISO LEGAL RIGOROSO
```

---

### MODELO DE APLICAÇÃO: ASSINATURA DE INTELIGÊNCIA EM STARTUPS E M&A (B2B)

#### 1. Abertura: A Oportunidade Esquecida
*"Os grandes fundos de investimento só entram em rodadas de negócios quando as empresas já faturam dezenas de milhões. Isso deixa uma janela de ouro completamente aberta para empresários que sabem identificar pequenos negócios altamente lucrativos antes da concorrência."*

#### 2. O Mecanismo: Diligência 'On The Ground'
Mostre ao seu cliente que você não se limita a analisar planilhas públicas. Sua equipe visita as operações, audita processos internos, entrevista clientes e só recomenda negócios que possuem fundamentos sólidos e valor escondido.

#### 3. A Justificativa de Escassez Real
> *"Como lidamos com oportunidades de aquisição e parcerias em empresas de nicho com capacidade limitada de expansão simultânea, nosso grupo de inteligência aceita no máximo 20 novos membros por trimestre. Abrir para mais pessoas inviabilizaria a exclusividade das negociações."*

#### 4. A Stack de Entregáveis
- **Dossiê Mensal:** Raio-X profundo de 2 empresas fora do radar com potencial de crescimento.
- **Radar Semanal:** Atualizações de movimentações societárias e oportunidades quentes.
- **Canal Direto de Alertas:** Notificações rápidas assim que uma oportunidade entra em janela de negociação.
- **Garantia de 30 Dias:** Experimente o primeiro mês; se a qualidade dos relatórios não superar suas expectativas, devolvemos 100% da anuidade.

Essa estrutura posiciona a consultoria como um ativo indispensável de estratégia e expansão, afastando qualquer comparação com cursos ou conteúdos genéricos de internet."""

# Derivado 5: Script (3854)
script_body = """# LINHA EDITORIAL EM 8 PILARES, MATRIZ DE 24 PAUTAS E ROTEIRO AUDIOVISUAL FORA DO RADAR
**Item Derivado de Estudo — Estudo 53 / Carta 25 (Empiricus / Microcap Alert)**
*Planejamento Estratégico de Conteúdo e Roteiro Audiovisual Completo para Gravação*

---

### MATRIZ EDITORIAL EM 8 PILARES ESTRATÉGICOS

1. **Pilar 1 — Microcaps sem Mistério:** Conceituar empresas de baixa capitalização, free float, volume de negociação e diferenças para blue chips.
2. **Pilar 2 — Fundamentos e Valor Escondido:** Ensinar a avaliar balanços, margens, dívidas e governança em companhias emergentes.
3. **Pilar 3 — O Fator Liquidez e Execução:** Explicar com transparência o spread, slippage e a importância de gerenciar o tamanho da ordem.
4. **Pilar 4 — Estudos de Caso Reais:** Contar as histórias de teses vencedoras (Kroton, Hering, CSU) e também as lições de teses que não performaram.
5. **Pilar 5 — Psicologia e Sentimento de Mercado:** Combater o efeito manada, a obsessão por ações famosas e a ilusão de preço baixo.
6. **Pilar 6 — O Método de Pesquisa de Campo:** Mostrar os bastidores das visitas a fábricas, conversas com executivos e filtragem de relatórios.
7. **Pilar 7 — Gestão de Risco e Alocação:** Reforçar a regra de ouro de utilizar apenas pequenas quantias patrimoniais para buscar assimetrias.
8. **Pilar 8 — Oferta e Escassez Legítima:** Apresentar a série Microcap Alert, os bônus e a razão pela qual as vagas precisam ser limitadas.

---

### CALENDÁRIO EDITORIAL — 24 DIAS ÚTEIS DE PUBLICAÇÃO

| Dia | Pilar | Tema / Título do Conteúdo | Formato Sugerido |
| :--- | :--- | :--- | :--- |
| **D1** | Mitos | *O que é uma Microcap — e por que ela não se parece em nada com as ações que você conhece.* | Carrossel Educativo |
| **D2** | Psicologia | *A armadilha da rainha: por que as empresas famosas têm menos espaço para crescer.* | Vídeo Curto / Reels |
| **D3** | Método | *Como funciona a nossa investigação de campo em empresas fora do radar.* | Post com Fotos de Bastidor |
| **D4** | Liquidez | *O fator liquidez explicado: por que um pequeno fluxo pode fazer a ação disparar.* | Infográfico Técnico |
| **D5** | Casos | *Caso Kroton: a empresa de R$ 9,14 que saiu do submundo para entrar no Ibovespa.* | Estudo de Caso Narrativo |
| **D6** | Gestão | *A regra de ouro das Microcaps: por que você só deve investir dinheiro pequeno.* | Carrossel de Prudência |
| **D7** | Educação | *Preço baixo não significa ação barata: como calcular o verdadeiro valor de uma empresa.* | Aula Curta em Vídeo |
| **D8** | Oferta | *Por dentro do Microcap Alert: conheça a rotina de relatórios e alertas.* | Demonstração em Telas |
| **D9** | Fundamentos | *5 perguntas indispensáveis antes de comprar qualquer ação fora do radar.* | Carrossel Checklist |
| **D10** | Liquidez | *Spread e Slippage: os dois custos invisíveis que a maioria dos investidores ignora.* | Post Explicativo |
| **D11** | Casos | *Caso Hering: como capturamos mais de 260% de ganho e a importância do alerta de saída.* | Gráfico Comentado |
| **D12** | Método | *O que conversamos com o presidente da empresa antes de recomendar um papel.* | Thread / Artigo |
| **D13** | Psicologia | *Por que os grandes bancos são obrigados a ignorar as melhores oportunidades da Bolsa.* | Vídeo de Quebra de Crença |
| **D14** | Gestão | *A tática da retirada do principal: como operar com o lucro e blindar o bolso.* | Carrossel Financeiro |
| **D15** | Educação | *Free Float e Governança: como saber se os sócios jogam no mesmo time que você.* | Infográfico Didático |
| **D16** | Oferta | *Por que precisamos limitar as turmas do Microcap Alert a apenas 100 vagas.* | Post de Transparência e Limite |
| **D17** | Fundamentos | *Dívida líquida em empresas pequenas: quando o endividamento vira uma bomba-relógio.* | Carrossel de Análise |
| **D18** | Casos | *Transparência radical: o estudo de uma tese que não funcionou e o que aprendemos.* | Post de Governança |
| **D19** | Liquidez | *Caso Positivo: o que acontece quando um alerta de research chega a mercado ilíquido.* | Estudo de Volume |
| **D20** | Psicologia | *FOMO em microações: por que você nunca deve perseguir um papel que já subiu 50%.* | Vídeo Direto e Austero |
| **D21** | Método | *Como filtramos o submundo de centenas de papéis para escolher apenas 1 ou 2 por mês.* | Diagrama de Filtro |
| **D22** | Bônus | *Evento Microcaps: conheça o encontro exclusivo para os membros da nossa comunidade.* | Apresentação de Experiência |
| **D23** | Oferta | *Condição especial de Membro Premium: 30% de desconto e garantia de 20 dias.* | Post de Oferta Completa |
| **D24** | Escassez | *Últimas vagas disponíveis para a nova turma antes do encerramento das inscrições.* | Convite com Prazo Fatal |

---

### ROTEIRO AUDIOVISUAL COMPLETO PARA GRAVAÇÃO (VÍDEO DE VENDAS / APRESENTAÇÃO)

**[CENA 1 — PLANO MÉDIO / ESPECIALISTA EM AMBIENTE INDUSTRIAL OU SEDE CORPORATIVA]**
- *Cenário:* Imagens de fundo de uma fábrica moderna ou sala de reuniões corporativa, transmitindo sensação de investigação presencial.
- *Especialista (olhar compenetrado na câmera):*
  "Se você é daquelas pessoas que sonham em multiplicar seu patrimônio, mas tem a cautela necessária para não jogar seu dinheiro no lixo, você precisa entender o que está acontecendo fora do radar do mercado.
  Enquanto a multidão de investidores continua disputando centavos nas mesmas ações gigantescas de sempre, um grupo muito restrito de pessoas está descobrindo que o verdadeiro segredo da multiplicação não é pensar grande.
  É pensar pequeno."

**[CENA 2 — A METÁFORA DA CINDERELLA / CORTE PARA PLANO FECHADO]**
- *Especialista:*
  "Pense comigo: quem tem mais espaço para crescer? Uma empresa gigantesca que já vale centenas de bilhões de reais e tem ações em todos os fundos do país... ou aquela companhia enxuta, eficiente, que hoje está esquecida no submundo da Bolsa, mas tem fundamentos prontos para explodir?
  Nós chamamos isso de buscar a Cinderella em vez da rainha coroada.
  Foi exatamente assim que identificamos empresas como Kroton a R$ 9,14 antes dela entrar no Ibovespa, e Hering a R$ 13,80 antes de superar os R$ 50. E é isso que nossa equipe de analistas faz todos os dias: nós viajamos pelo Brasil, visitamos sedes, conversamos com executivos e auditamos balanços para encontrar as próximas jóias antes da multidão."

**[CENA 3 — A GESTÃO DE RISCO E A BAIXA LIQUIDEZ]**
- *Especialista:*
  "Mas eu preciso ser extremamente transparente com você: essas empresas não são para qualquer um. Como elas possuem liquidez reduzida de negociação, você nunca deve investir dinheiro que possa comprometer seu patrimônio.
  Nós recomendamos que você comece com quantias pequenas — quinhentos, mil ou dois mil reais. Você assume um risco desprezível para sua vida financeira, mas se posiciona para surfar multiplicações que podem transformar esses poucos reais em quantias expressivas."

**[CENA 4 — APRESENTAÇÃO DA OFERTA E A ESCASSEZ REAL]**
- *Especialista:*
  "Toda essa inteligência está reunida no Microcap Alert. Você recebe relatórios mensais com nossas investigações completas, e-mails semanais de monitoramento e alertas em tempo real avisando exatamente quando vender para embolsar os lucros.
  E tem mais: como essas ações negociam volumes pequenos, nós não podemos abrir essa série para milhares de pessoas ao mesmo tempo. Isso inflaria os preços e prejudicaria a estratégia. Por isso, estamos abrindo rigorosamente apenas 100 vagas adicionais hoje."

**[CENA 5 — GARANTIA E CHAMADA FINAL]**
- *Especialista:*
  "Você terá acesso a tudo isso com 30% de desconto e uma garantia total de 20 dias: acesse os relatórios, veja a carteira e, se não gostar, peça seu reembolso de 100%. O risco é zero para você conhecer.
  Toque no botão abaixo e garanta seu lugar entre os 100 investidores que vão receber a próxima oportunidade fora do radar."
- *(Grafismo final elegante com selo de 20 dias, contador de vagas e botão de acesso).*"""

derivatives_data = [
    (3850, "hook", "Ganchos & Linhas Argumentativas: Pensar Pequeno, A Metáfora da Cinderella e Oportunidades Fora do Radar",
     "Coleção estruturada de 5 ganchos estratégicos com formulações de copy, níveis de consciência, emoções primárias e variações para campanhas de performance B2B e B2C.", hook_body),
    (3851, "carousel", "Carrossel Estratégico de 12 Slides: O Que Existe Fora do Radar dos Grandes Players",
     "Roteiro visual slide a slide (1 a 12) com direção de arte, paleta de inteligência, desmistificação da baixa liquidez e copy de conversão para redes sociais.", carousel_body),
    (3852, "ad", "Template de Anúncio de Resposta Direta: Você Está Olhando Apenas Para as Empresas Óbvias?",
     "Script modular de 10 blocos de alta conversão para tráfego pago (Meta Ads, Google, YouTube), explorando autoridade investigativa, escassez por liquidez e risco reverso de 20 dias.", ad_body),
    (3853, "letter", "Arquitetura de Oferta de Pesquisa Especializada com Escassez Operacional Legítima",
     "Framework de carta de vendas com 17 seções persuasivas, modelando o ecossistema de microações, diligência presencial e justificativa econômica de teto de vagas.", letter_body),
    (3854, "script", "Linha Editorial em 8 Pilares, Matriz de 24 Pautas e Roteiro Audiovisual Fora do Radar",
     "Planejamento editorial de 24 dias úteis distribuídos em 8 pilares e roteiro audiovisual completo de vídeo de vendas/manifesto institucional com rubricas de cena e teleprompter.", script_body),
]

for d_id, d_type, d_title, d_desc, d_body in derivatives_data:
    d_tags = [
        "Empiricus", "Microcap Alert", "Microcaps", "Ações Fora do Radar", 
        "Derivado", d_type.capitalize(), "Copywriting", "Direct Response"
    ]
    d_metadata = {
        "parent_item_id": 3539,
        "study_id": 56,
        "derivative_type": d_type,
        "source_letter": "Carta 25 — O Código Secreto Para a Multiplicação de Capital (Microcap Alert)",
        "source_study": "Estudo 53"
    }
    cur.execute("""
        INSERT INTO library_items (
            id,
            tenant_id,
            item_type,
            title,
            description,
            body_text,
            category,
            tags,
            original_author,
            is_active,
            created_at,
            updated_at,
            metadata_json
        ) VALUES (%s, NULL, %s, %s, %s, %s, 'Derivado', %s, 'Orion Copywriting Studio / Empiricus', TRUE, NOW(), NOW(), %s);
    """, (
        d_id,
        d_type,
        d_title,
        d_desc,
        d_body,
        json.dumps(d_tags, ensure_ascii=False),
        json.dumps(d_metadata, ensure_ascii=False)
    ))
    print(f"Inserted derivative {d_id} ({d_type}): {d_title[:45]}...")

conn.commit()
cur.close()
conn.close()
print("\nAll Database Operations for Study 53 Completed Successfully!")
