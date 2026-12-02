import os
import json
import psycopg2
from dotenv import load_dotenv

load_dotenv()
db_url = os.environ.get('DATABASE_URL')

# 1. Read clean text of Carta 22
with open('scratch/carta_22_clean.txt', 'r', encoding='utf-8') as f:
    text = f.read()

mod1_pos = text.find("MÓDULO 1 — TRANSCRIÇÃO INTEGRAL")
mod2_pos = text.find("MÓDULO 2 — ESTUDO E DEBRIEFING ESTRATÉGICO")
mod3_pos = text.find("MÓDULO 3 — EXTRAÇÃO E APLICAÇÃO PRÁTICA")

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

# 2. Update library_items ID 3534
primary_title = "Empiricus Serious Trader: Essa Tática Simples Vai Contra Tudo Que Estão Fazendo no Mercado! (Sérgio Oba)"
primary_desc = (
    "Campanha histórica de resposta direta da Empiricus (20 páginas) para a série Serious Trader — Tática Contrarian, "
    "conduzida por Sérgio Oba. A peça desconstrói a crença cega no investimento passivo de longo prazo através de perdas "
    "históricas em gigantes corporativas (BRF, Petrobras, Vale), introduz a anomalia de mercado documentada pela Pepperdine "
    "School of Business e propõe um fluxo recorrente de operações curtas guiadas por alertas em tempo real. Destaca-se pela "
    "inovadora 'Cláusula Exclusiva de Retorno', que oferece acesso vitalício caso não sejam entregues pelo menos 20 operações "
    "positivas em 12 meses."
)

primary_tags = [
    "Empiricus",
    "Sérgio Oba",
    "Serious Trader",
    "Tática Contrarian",
    "Mercado de Ações",
    "Short-term Trading",
    "Quebra de Mitos",
    "Garantia por Entregável",
    "Copywriting",
    "Direct Response"
]

primary_metadata = {
    "study_id": 53,
    "source_file": "7. ESSA TÁTICA SIMPLES VAI CONTRA TUDO QUE ESTÃO FAZENDO NO MERCADO! _ Empiricus.pdf",
    "pages": 20,
    "product": "Empiricus Serious Trader — Tática Contrarian",
    "expert": "Sérgio Oba",
    "original_author": "Sérgio Oba / Empiricus",
    "niche": "Finanças / Investimentos / Renda Variável",
    "category": "Carta de Vendas",
    "item_type": "letter",
    "awareness_level": "Problem / Solution Aware",
    "framework": "Us vs Them / Contrarian Positioning",
    "primary_emotion": "Esperança / Ambição com Alívio de Risco",
    "big_idea": "Ganhos de curto prazo podem ser buscados por uma tática contrária ao consenso, com operações rápidas orientadas por alertas profissionais e controle de risco.",
    "unique_mechanism": "Contrarian Trader — Exploração de anomalias estatísticas de curto prazo através de alertas de entrada e saída em tempo real, stop loss e retorno assimétrico.",
    "hook": "Declaração Chocante / Quebra de Paradigma",
    "pricing": {
        "promotional": "12x R$ 197 (R$ 2.364)",
        "reference": "12x R$ 290 (R$ 3.480)",
        "savings": "R$ 1.116",
        "cash_discount": "10% de redução à vista"
    },
    "guarantee": {
        "type": "Garantia Condicional por Entregável",
        "clause_name": "Cláusula Exclusiva de Retorno",
        "condition": "Se não receber pelo menos 20 operações positivas nos próximos 12 meses",
        "compensation": "Acesso vitalício gratuito à série Serious Trader"
    },
    "deliverables": [
        "Alertas de Operações Vencedoras (SMS e E-mail)",
        "Publicação Semanal Serious Trader (segundas-feiras)",
        "Seção de Perguntas e Respostas em Vídeo (Sérgio Oba & David)",
        "Guia Primeiros Passos",
        "Canal Exclusivo no Telegram",
        "Planilha de Acompanhamento Serious Trader"
    ]
}

cur.execute("""
    UPDATE library_items
    SET title = %s,
        description = %s,
        body_text = %s,
        category = 'Carta de Vendas',
        original_author = 'Sérgio Oba / Empiricus',
        tags = %s,
        is_active = TRUE,
        updated_at = NOW(),
        metadata_json = %s
    WHERE id = 3534;
""", (
    primary_title,
    primary_desc,
    mod1_text,
    json.dumps(primary_tags, ensure_ascii=False),
    json.dumps(primary_metadata, ensure_ascii=False)
))
print("Updated library_items ID 3534 successfully!")

# 3. Insert or update library_item_studies ID 53
study_title = "Estudo 50 — Empiricus: Essa Tática Simples Vai Contra Tudo Que Estão Fazendo no Mercado! — Tática Contrarian e Garantia por Entregável"

key_takeaways = [
    "Posicionamento Contrarian como Categoria Mental: O produto não se posiciona como mais um relatório de ações genérico, mas como uma escola de pensamento antagônica ao comportamento de rebanho do mercado financeiro.",
    "Desmistificação do Buy & Hold por Casos Extremos: A narrativa expõe a fragilidade da crença de 'comprar e esquecer' ao demonstrar desvalorizações brutais de empresas tidas como ultra-seguras (BRF, Petrobras, Vale), pavimentando a necessidade de flexibilidade de curto prazo.",
    "Ultra-Simplificação da Execução (5 Minutos por Trade): Redução drástica da barreira de entrada operacional — o investidor é informado de que uma equipe de elite faz a análise e emite sinais objetivos de compra e venda por SMS e e-mail.",
    "Garantia Inovadora por Critério de Entregável (Cláusula de Retorno): Em vez de prometer retorno financeiro líquido ou reembolso tradicional, a carta garante a entrega de pelo menos 20 trades positivos em 12 meses sob pena de acesso vitalício sem custos.",
    "Stack de Oferta em Ecossistema Fechado: A estrutura combina velocidade de execução (alertas SMS/Telegram), aprofundamento racional (publicação semanal), acolhimento de dúvidas (vídeos Q&A), aceleração inicial (guia primeiros passos) e tangibilidade prática (planilha de controle)."
]

actionable_steps = [
    "Mapear e Nomear o Inimigo Comum (Crença de Consenso): Identifique a premissa padrão adotada cegamente no seu mercado e demonstre, com casos reais, os custos e riscos invisíveis de continuar fazendo o que todos fazem.",
    "Batizar o Mecanismo com Nomenclatura Proprietária: Crie uma identidade forte para seu método (ex: 'Contrarian Trader', 'Engenharia Reversa de Sinais') e decomponha sua mecânica em 4 etapas claras: Observação, Identificação de Sinais, Orientação de Ação e Acompanhamento de Saída.",
    "Estruturar o Fluxo de Entrega em Formato de Alertas Acionáveis: Divida seu produto ou serviço em recomendações diretas e mastigadas, comunicando com máxima clareza o 'momento exato de agir' e o 'momento exato de encerrar'.",
    "Apresentar Provas Contextualizadas sem Promessas Irresponsáveis: Ao exibir estudos acadêmicos ou rentabilidades passadas, inclua advertências expressas de que retornos anteriores não garantem futuro e ressalte a gestão de riscos e stop loss.",
    "Modelar Garantia Condicional Vinculada à Performance Operacional: Desenvolva uma cláusula de risco reverso atrelada ao cumprimento de um volume mínimo de entregáveis de sucesso (ex: número de campanhas validadas, operações positivas ou auditorias completas), oferecendo continuidade gratuita em caso de descumprimento.",
    "Implementar Linha Editorial em 8 Pilares Estratégicos: Distribua conteúdos em canais digitais cobrindo questionamento do consenso, decodificação de sinais, explicação do método, gestão de risco, estudos de caso e ofertas pontuais."
]

framework_breakdown = {
    "hook": "Declaração provocativa contra o consenso do mercado financeiro e promessa de retorno equivalente a 5 anos de bolsa em curto prazo.",
    "antagonist": "A crença cega de que comprar ações e mantê-las indefinidamente (buy and hold passivo) é o único caminho seguro para o investidor.",
    "authority": "Sérgio Oba (ex-Santander, ex-gestor de Family Office, fundador da Albatroz Capital, 25 mil horas de pesquisa e 17 anos de mercado).",
    "mechanism": "Contrarian Trader — aproveitamento de anomalias estatísticas com operações curtas, alertas em tempo real de compra/venda, stop loss e assimetria de retorno.",
    "offer_stack": "Alertas SMS/E-mail + Publicação Semanal + Vídeos Q&A com assistente + Guia Primeiros Passos + Canal Telegram + Planilha de Controle.",
    "risk_reversal": "Cláusula Exclusiva de Retorno: garantia de pelo menos 20 operações positivas em 12 meses sob pena de acesso vitalício sem custos adicionais."
}

target_niches = [
    "Serviços de Assinatura, Newsletters e Alertas Especializados",
    "Consultorias de Investimentos, Gestão de Patrimônio e Finanças Pessoais",
    "Agências e Consultorias de Marketing de Performance e Tráfego Pago",
    "Consultorias de Estratégia Empresarial, Precificação e Gestão de Riscos",
    "Programas de Mentoria Executiva, Educação Continuada e Treinamentos B2B"
]

study_metadata = {
    "study_number": 50,
    "letter_number": 22,
    "library_item_id": 3534,
    "author": "Sérgio Oba / Empiricus",
    "product": "Empiricus Serious Trader — Tática Contrarian",
    "pages": 20,
    "framework": "Contrarian Positioning & Deliverable-Based Risk Reversal",
    "source_pdf": "7. ESSA TÁTICA SIMPLES VAI CONTRA TUDO QUE ESTÃO FAZENDO NO MERCADO! _ Empiricus.pdf"
}

# Delete study 53 if exists, then insert
cur.execute("DELETE FROM library_item_studies WHERE id = 53;")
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
    53,
    3534,
    study_title,
    mod2_text,
    mod3_text,
    json.dumps(key_takeaways, ensure_ascii=False),
    json.dumps(actionable_steps, ensure_ascii=False),
    json.dumps(framework_breakdown, ensure_ascii=False),
    json.dumps(target_niches, ensure_ascii=False),
    json.dumps(study_metadata, ensure_ascii=False)
))
print("Inserted library_item_studies ID 53 successfully!")

# 4. Derivative Items: IDs 3835 to 3839
# Delete existing if any
cur.execute("DELETE FROM library_items WHERE id BETWEEN 3835 AND 3839;")

# Derivado 1: Hook (3835)
hook_body = """# GANCHOS E LINHAS ARGUMENTATIVAS: TÁTICA CONTRARIAN, QUEBRA DE CONSENSO E SINAIS INVISÍVEIS
**Item Derivado de Estudo — Estudo 50 / Carta 22 (Sérgio Oba / Empiricus Serious Trader)**
*Aplicação Estratégica para Anúncios, Aberturas de Vídeos, E-mails e Campanhas de Performance*

---

### GANCHO 1 — Contra o Consenso Dominante (Quebra de Padrão)
- **Headline / Hook:** *"O que todo mundo está fazendo no seu mercado pode ser exatamente o que está impedindo sua empresa de encontrar uma oportunidade melhor."*
- **Mecanismo Subjacente:** Oposição frontal ao comportamento de rebanho.
- **Nível de Consciência:** Consciência de Problema (Problem Aware).
- **Emoção Primária:** Inquietação analítica e curiosidade estratégica.
- **Aplicação Prática:** Ideal para consultorias de estratégia empresarial, auditorias de processos e serviços B2B de alto valor agregado que buscam reposicionar clientes estagnados.
- **Variação para Abertura de Vídeo:** *"Se você olhar para os seus concorrentes hoje, vai ver todo mundo usando as mesmas ferramentas, anunciando nos mesmos canais e copiando as mesmas ofertas. E é justamente por isso que a margem do setor está desabando. Deixa eu te mostrar o que acontece quando você olha na direção oposta."*

---

### GANCHO 2 — O Sinal Ignorado (Oportunidade Invisível)
- **Headline / Hook:** *"Às vezes, a verdadeira oportunidade não está naquilo que todo mundo está disputando. Está no sinal que quase ninguém se deu ao trabalho de perceber."*
- **Mecanismo Subjacente:** Exploração de anomalias invisíveis ao investidor ou gestor comum.
- **Nível de Consciência:** Consciência de Solução (Solution Aware).
- **Emoção Primária:** Desejo de vantagem assimétrica e antecipação.
- **Aplicação Prática:** Serviços de inteligência de mercado, relatórios setoriais, newsletters de tendências e análise preditiva de dados.
- **Variação para E-mail:** *"Enquanto 99% das empresas brigam por migalhas na mesma palavra-chave inflacionada, um dado simples nos relatórios mostrava um segmento inteiro sem concorrência direta. Nós estruturamos uma operação de tiro curto para aproveitar essa assimetria."*

---

### GANCHO 3 — Menos Improviso, Mais Timing (Controle Operacional)
- **Headline / Hook:** *"Não basta saber o que fazer. Em mercados competitivos, a diferença entre lucro e prejuízo está em saber a hora exata de entrar e o momento exato de sair."*
- **Mecanismo Subjacente:** Valorização do timing e eliminação do apego emocional.
- **Nível de Consciência:** Mais Consciente (Most Aware / Product Aware).
- **Emoção Primária:** Alívio de ansiedade e busca por segurança metódica.
- **Aplicação Prática:** Gestão de tráfego, trading de commodities, automação de vendas e investimentos de curto prazo.
- **Variação para Anúncio de Performance:** *"O erro mais caro de um gestor não é escolher uma estratégia ruim. É insistir nela quando os fundamentos já mudaram. Nosso sistema envia alertas cirúrgicos de entrada e saída para que você nunca fique preso a decisões ultrapassadas."*

---

### GANCHO 4 — Método em Vez de Opinião (Processo Proprietário)
- **Headline / Hook:** *"Em vez de basear suas decisões no palpite do momento ou no conselho de quem não tem compromisso com o seu resultado, tenha critérios claros para agir com precisão."*
- **Mecanismo Subjacente:** Substituição do achismo por um protocolo validado de 4 etapas.
- **Nível de Consciência:** Inconsciente / Consciência de Problema.
- **Emoção Primária:** Ceticismo construtivo e confiança em autoridade testada.
- **Aplicação Prática:** Formação executiva, assessorias de investimentos e mentorias de negócios.

---

### GANCHO 5 — A Vantagem da Leitura Contrária (Diferenciação Radical)
- **Headline / Hook:** *"Quando todos estão eufóricos, é hora de olhar o risco. Quando todos estão com medo, surgem as maiores assimetrias de lucro."*
- **Mecanismo Subjacente:** O princípio Contrarian clássico de Baruch, Templeton e Klarman traduzido para a linguagem de resposta direta contemporânea.
- **Nível de Consciência:** Consciência de Problema e Solução.
- **Emoção Primária:** Ambição pragmática e sofisticação.
- **Aplicação Prática:** Captação de investidores qualificados, fundos imobiliários e aquisições de ativos depreciados."""

# Derivado 2: Carousel (3836)
carousel_body = """# CARROSSEL ESTRATÉGICO DE 12 SLIDES: POR QUE A MELHOR OPORTUNIDADE ESTÁ FORA DO CONSENSO
**Item Derivado de Estudo — Estudo 50 / Carta 22 (Sérgio Oba / Empiricus Serious Trader)**
*Roteiro Visual Completo para Instagram, LinkedIn e Redes Visuais*

---

### ESTRUTURA VISUAL E DIREÇÃO DE ARTE
- **Paleta de Cores:** Fundo grafite profundo (#121214), tipografia de impacto em branco puro (#FFFFFF), contrastes conceituais em vermelho alerta (#EF4444) para demonstrar as falhas do consenso e verde esmeralda (#10B981) para evidenciar assimetrias de retorno.
- **Tipografia:** Sans-serif pesada e geométrica (estilo Inter Black / Neue Haas Grotesk) para títulos provocativos; tipografia editorial legível para o corpo.

---

### ROTEIRO SLIDE A SLIDE

**SLIDE 1 — CAPA (Quebra de Padrão)**
- *Texto Principal:* ESSA ABORDAGEM SIMPLES VAI CONTRA TUDO O QUE ESTÃO FAZENDO NO MERCADO.
- *Subtexto:* Por que seguir a maioria pode ser a decisão mais arriscada para o seu patrimônio.
- *Visual:* Ícone de onda concêntrica com uma linha direcional rompendo na direção oposta em destaque verde.

**SLIDE 2 — O COMPORTAMENTO CONVENCIONAL**
- *Texto Principal:* O "Efeito Rebanho".
- *Corpo:* Quando surge uma incerteza, o instinto natural da maioria é buscar o que parece familiar e confortável. Copiar as empresas tradicionais. Repetir o que os grandes portais recomendam.
- *Visual:* Gráfico estilizado com múltiplas setas cinzas apontando para a mesma direção descendente.

**SLIDE 3 — A CONTRADIÇÃO HISTÓRICA**
- *Texto Principal:* O porto seguro que virou armadilha.
- *Corpo:* Gigantes consideradas "indestrutíveis" já derreteram mais de 40%, 50% ou 60% de valor no longo prazo. Ficar parado esperando anos nem sempre é prudência. Muitas vezes, é apenas negligência disfarçada de paciência.
- *Visual:* Caixa de alerta com exemplos históricos em vermelho (-69,7% / -47,6% / -35,1%).

**SLIDE 4 — O DIAGNÓSTICO DO PROBLEMA**
- *Texto Principal:* O que funcionou ontem pode custar caro amanhã.
- *Corpo:* O mercado não avisa com antecedência quando os fundamentos de uma empresa vão ruir. Quando a notícia sai nos jornais, quem estava no consenso já pagou a conta.
- *Visual:* Linha do tempo mostrando a defasagem entre a deterioração dos dados e a notícia pública.

**SLIDE 5 — A VIRADA DE PERSPECTIVA (A Tese Contrarian)**
- *Texto Principal:* A verdadeira saída: Agilidade e Leitura Oposta.
- *Corpo:* Em vez de ficar exposto a crises imprevisíveis por anos, existe uma forma metódica de operar: capturar anomalias rápidas, lucrar na contramão do ruído e colocar o dinheiro no bolso.
- *Visual:* Elemento visual de pivô estratégico dividindo a tela.

**SLIDE 6 — O MECANISMO EM 4 ETAPAS**
- *Texto Principal:* Como funciona a Tática Contrarian:
  1. **Observação Contínua:** Monitorar o comportamento de rebanho e identificar distorções de preço.
  2. **Identificação de Sinais:** Localizar anomalias estatísticas com assimetria favorável.
  3. **Orientação de Entrada:** Alerta direto e acionável com limite rigoroso de perda (Stop Loss).
  4. **Execução de Saída:** Encerramento do trade para embolsar o ganho e desarmar o risco.
- *Visual:* Diagrama circular em 4 quadrantes conectados.

**SLIDE 7 — A MATEMÁTICA DA ASSIMETRIA**
- *Texto Principal:* O Banquinho de 20 Pernas.
- *Corpo:* Um banquinho de 3 pernas cai se perder uma única perna. Um banquinho de 20 pernas absorve perdas pontuais sem abalar sua estrutura. Ao diversificar operações curtas com risco milimetricamente travado, você não depende de uma única aposta milagrosa.
- *Visual:* Ilustração minimalista comparando estabilidade de estruturas.

**SLIDE 8 — PROVA COM CONTEXTO E LIMITAÇÕES**
- *Texto Principal:* Lucrando na alta e na queda.
- *Corpo:* Quando uma empresa estica além da realidade, o método se posiciona para ganhar com a correção. Mas atenção: nenhuma estratégia acerta 100% das vezes. A diferença está em manter perdas pequenas e ganhos multiplicadores.
- *Visual:* Gráfico de reversão técnica com zona de gatilho e stop loss destacados.

**SLIDE 9 — SIMPLICIDADE DE IMPLEMENTAÇÃO**
- *Texto Principal:* Você não precisa passar o dia na frente da tela.
- *Corpo:* A análise pesada é feita por especialistas dedicados. Você só precisa receber a notificação, dedicar de 1 a 5 minutos para executar o sinal na sua corretora e seguir com a sua rotina.
- *Visual:* Mockup elegante de notificação push em smartphone com alerta limpo de compra/venda.

**SLIDE 10 — O QUE VOCÊ REALMENTE PRECISA**
- *Texto Principal:* O ecossistema de suporte:
  - Alertas em tempo real por SMS e Telegram.
  - Relatório semanal explicando o racional de cada movimento.
  - Vídeos semanais tirando dúvidas práticas da comunidade.
  - Planilha automatizada para rastrear cada operação.
- *Visual:* Grade organizada com os 4 pilares de suporte.

**SLIDE 11 — O COMPROMISSO DE ENTREGA (Garantia por Entregável)**
- *Texto Principal:* Risco reverso de verdade.
- *Corpo:* Não prometemos ganhos garantidos porque ninguém controla o mercado. Nosso compromisso é com a entrega: se a série não entregar pelo menos 20 operações vencedoras em 12 meses, seu acesso se torna vitalício, sem nenhum custo a mais.
- *Visual:* Selo de garantia destacando a meta mínima de entregáveis.

**SLIDE 12 — CTA FINAL (Chamada para Ação)**
- *Texto Principal:* Pare de seguir o rebanho e comece a operar com método.
- *Corpo:* Salve este post para consultar antes da sua próxima decisão de investimento e comente **CONTRARIAN** para conhecer a estrutura completa da nossa tática de operações curtas.
- *Visual:* Botão de ação estilizado e call-to-action em destaque."""

# Derivado 3: Ad (3837)
ad_body = """# TEMPLATE DE ANÚNCIO DE RESPOSTA DIRETA: A ABORDAGEM SIMPLES QUE VAI CONTRA O MERCADO
**Item Derivado de Estudo — Estudo 50 / Carta 22 (Sérgio Oba / Empiricus Serious Trader)**
*Copy Modular para Tráfego Pago (Meta Ads, Google Discovery, YouTube Ads e Native Ads)*

---

### HEADLINE PRINCIPAL
**Essa abordagem simples vai contra tudo o que estão fazendo no mercado (e é exatamente por isso que funciona).**

---

### ESTRUTURA MODULAR EM 10 BLOCOS

#### Bloco 1 — Quebra de Padrão
A esmagadora maioria dos investidores continua repetindo o mesmo roteiro previsível: escolhe três ou quatro ações famosas de empresas gigantes, aplica o dinheiro e passa anos esperando que a mágica da paciência aconteça. Mas será que essa ainda é a decisão mais segura para o seu patrimônio no Brasil?

#### Bloco 2 — O Problema Invisível do Consenso
O que ninguém te conta é que empresas tradicionais — que eram tratadas como verdadeiros portos seguros — já derreteram 40%, 50% e até 70% do valor de mercado ao longo de 5 a 10 anos. Ficar preso a um ativo em queda livre esperando que ele se recupere não é prudência; é custo de oportunidade e desgaste emocional.

#### Bloco 3 — A Nova Tese Contraintuitiva
Existe uma rota completamente diferente. Em vez de imobilizar seu capital por meia década na esperança de um retorno incerto, uma estratégia de operações curtas e cirúrgicas permite buscar lucros consistentes aproveitando distorções temporárias que o mercado cria toda semana.

#### Bloco 4 — O Mecanismo Único (Tática Contrarian)
Essa metodologia funciona em 4 etapas rigorosas:
1. **Monitoramento de Anomalias:** Rastreamos os ativos que foram empurrados para extremos irracionais pelo pânico ou pela euforia da maioria.
2. **Filtro de Assimetria:** Selecionamos apenas trades com potencial de alta muito superior ao risco assumido.
3. **Trava de Proteção (Stop Loss):** O risco de cada operação é limitado com precisão milimétrica.
4. **Alerta Cirúrgico de Saída:** Quando o movimento atinge o objetivo, avisamos a hora exata de embolsar o retorno.

#### Bloco 5 — Autoridade e Rigor de Análise
Quem lidera esse trabalho é Sérgio Oba, ex-Banco Santander, gestor com passagem por Family Office e fundador de gestora de recursos, acumulando mais de 25 mil horas dedicadas à pesquisa de ativos ao lado de um time focado exclusivamente em operações táticas.

#### Bloco 6 — Demonstração Real de Resultados
Nos últimos ciclos, essa mesma metodologia destravou retornos como +47,5% em 59 dias, +23,3% em apenas 7 dias e +32,7% em 5 dias — inclusive em operações que lucraram com a queda de ativos sobrevalorizados. *Lembrando: retornos passados não são garantia de rendimento futuro e operações envolvem riscos de mercado.*

#### Bloco 7 — Quebra de Objeções (Tempo e Complexidade)
Você não precisa passar o dia inteiro colado em gráficos nem entender de fórmulas matemáticas complicadas. A equipe faz toda a triagem técnica. Você só precisa de 1 a 5 minutos para receber o alerta por SMS ou Telegram, digitar a ordem na sua corretora e seguir com o seu dia.

#### Bloco 8 — Oferta e Componentes do Serviço
Ao garantir sua vaga no **Empiricus Serious Trader — Tática Contrarian**, você destrava imediatamente:
- **Alertas de Compra e Venda em Tempo Real** (SMS e E-mail).
- **Publicação Semanal** às segundas-feiras com todo o racional detalhado.
- **Canal Exclusivo no Telegram** com atualizações em tempo real.
- **Seção de Perguntas e Respostas em Vídeo** para sanar qualquer dúvida operacional.
- **Guia Primeiros Passos** para quem nunca comprou uma ação.
- **Planilha Oficial Serious Trader** para acompanhar seus resultados.

#### Bloco 9 — Garantia de Compromisso (Cláusula de Retorno)
Nós alinhamos nosso interesse diretamente ao seu. Se durante os seus primeiros 12 meses de assinatura você não receber **pelo menos 20 operações vencedoras**, basta avisar nossa equipe e você ganhará **acesso vitalício** à série sem pagar mais um centavo sequer.

#### Bloco 10 — Chamada para Ação (CTA)
As vagas com condição especial e desconto de lançamento estão abertas por tempo limitado. 
👉 **Toque no botão abaixo, conheça a Tática Contrarian e receba a próxima oportunidade de lucro rápido.**"""

# Derivado 4: Letter (3838)
letter_body = """# ARQUITETURA DE OFERTA BASEADA EM SINAIS RECORRENTES E GARANTIA DE ENTREGÁVEL MÍNIMO
**Item Derivado de Estudo — Estudo 50 / Carta 22 (Sérgio Oba / Empiricus Serious Trader)**
*Framework Completo de Copywriting para Venda de Assinaturas, Curadorias Técnicas e Serviços High-Ticket Recorrentes*

---

### ESTRUTURA ANATÔMICA DA CARTA DE VENDAS

```
1. PRE-HEAD & HEADLINE CHOCANTE (Contraste com o Consenso do Mercado)
2. ALERTA DE RUPTURA & DEVER FIDUCIÁRIO (Posicionamento de Independência)
3. CREDENCIAIS VIVENCIAIS (Horas de Tela, Instituições Tradicionais e Gestora)
4. SÉRIE DE EXEMPLOS NÚMERICOS DE CURTO PRAZO (Ancoragem de Rapidez)
5. O ANTAGONISTA OCULTO: A FALÁCIA DO LONGO PRAZO PASSIVO (Casos de Gigantes)
6. A TESE CIENTÍFICA / ANOMALIA ESTATÍSTICA (Estudo Pepperdine)
7. SIMPLICIDADE OPERACIONAL: A PROMESSA DOS "5 MINUTOS POR TRADE"
8. PROVA SOCIAL E DEPOIMENTOS DE EXECUÇÃO
9. BATISMO DO MÉTODO: "CONTRARIAN TRADER"
10. DERRUBADA DA BARREIRA DE CAPITAL (Acessibilidade de Começo)
11. APRESENTAÇÃO FORMAL DA ASSINATURA (Série Serious Trader)
12. OPERAÇÕES BIDIRECIONAIS: COMO GANHAR NA QUEDA DE ATIVOS
13. TABELA COMPARATIVA: SOZINHO VS. COM O MÉTODO CONTRARIAN
14. GESTÃO DE RISCO MILIMÉTRICA: STOP LOSS & BANCO DE 20 PERNAS
15. STACK DA OFERTA: O ECOSSISTEMA FECHADO DE 6 ENTREGÁVEIS
16. ANCORAGEM DE PREÇO, ECONOMIA DECLARADA E CONDIÇÃO À VISTA
17. O MECANISMO DE RISCO REVERSO: CLÁUSULA EXCLUSIVA DE RETORNO (20 TRADES OU VITALÍCIO)
18. ESCASSEZ OPERACIONAL E FECHAMENTO COM CTA DUPLO
19. AVISO LEGAL RIGOROSO E IDENTIFICAÇÃO INSTITUCIONAL
```

---

### MODELO DE APLICAÇÃO PARA OUTROS NICHOS: ASSESSORIA TÉCNICA RECORRENTE

#### 1. Abertura e Declaração Contraintuitiva
*"O que vou revelar nas próximas linhas vai contra o manual tradicional ensinado nas faculdades e repetido pelas grandes agências. Mas meu dever fiduciário é com a saúde financeira do seu negócio — não com os dogmas do mercado."*

#### 2. O Antagonista: A Inércia do Comportamento Padrão
Mostre ao seu leitor que estratégias "canônicas" que funcionavam há 5 anos hoje corroem a margem de lucro. Cite exemplos claros de empresas sólidas que sofreram perdas crônicas por incapacidade de reação rápida às mudanças do cenário macro e microeconômico.

#### 3. O Mecanismo Único: Como sua Solução Identifica o Desvio
Não venda "horas de consultoria". Venda um sistema de diagnóstico contínuo que emite alertas claros para o tomador de decisão:
- *O Que Monitoramos:* Variáveis críticas ignoradas pela concorrência.
- *O Que Entregamos:* Notificação imediata com instrução de ajuste cirúrgico.
- *O Que Travamos:* Limite de orçamento ou de risco para cada movimento.

#### 4. A Stack de Entregáveis Redutora de Fricção
Para que o serviço tenha alto valor percebido e baixa taxa de churn, construa entregas complementares:
- **Núcleo Central:** Alertas em tempo real para tomada de ação rápida.
- **Racional Técnico:** Relatório periódico demonstrando a fundamentação de cada escolha.
- **Suporte Direto:** Canal de esclarecimento de dúvidas para desbloquear a execução.
- **Ferramental:** Painel ou planilha para medir progresso e registrar métricas.

#### 5. A Engenharia da Garantia por Entregável
Se a sua empresa não pode garantir o faturamento final do cliente (porque depende de fatores externos), garanta o volume e a assertividade da sua entrega:
> *"Durante os próximos 12 meses, nossa equipe técnica se compromete a entregar pelo menos [X recomendações validadas / auditorias completas / otimizações com ganho mensurável]. Caso esse marco quantitativo mínimo não seja cumprido, sua assinatura será renovada automaticamente de forma vitalícia, sem nenhum custo adicional."*

Esse formato transfere o risco do comprador para o vendedor de maneira ética, eliminando o medo da inação e acelerando a decisão de compra."""

# Derivado 5: Script (3839)
script_body = """# LINHA EDITORIAL EM 8 PILARES, CALENDÁRIO DE 24 PAUTAS E ROTEIRO COMPLETO PARA GRAVAÇÃO
**Item Derivado de Estudo — Estudo 50 / Carta 22 (Sérgio Oba / Empiricus Serious Trader)**
*Plano Editorial Completo e Script Audiovisual de Alta Conversão*

---

### MATRIZ EDITORIAL EM 8 PILARES ESTRATÉGICOS

1. **Pilar 1 — O Consenso e Seus Limites:** Questionar dogmas do mercado sem agressividade gratuita, expondo os custos ocultos de seguir a maioria.
2. **Pilar 2 — Sinais e Oportunidades Invisíveis:** Educar o público para enxergar mudanças de contexto e indicadores que passam despercebidos.
3. **Pilar 3 — O Método Contrarian:** Detalhar a metodologia proprietária em passos replicáveis (Observação, Sinal, Decisão, Saída).
4. **Pilar 4 — Análise Técnica e Bastidores:** Demonstrar autoridade prática, revelando como a equipe analisa dados reais e debates de teses.
5. **Pilar 5 — Gestão de Risco e Preservação:** Ensinar conceitos de stop loss, proteção patrimonial e assimetria de retorno.
6. **Pilar 6 — Estudos de Caso com Contexto:** Narrar operações vencedoras e perdedoras, explicitando o processo, lições aprendidas e limitações.
7. **Pilar 7 — Implementação e Desmistificação:** Demonstrar a simplicidade de execução, uso de ferramentas e redução do tempo gasto.
8. **Pilar 8 — Oferta, Alinhamento e Garantia:** Apresentar a série de assinaturas, detalhar os entregáveis e explicar a Cláusula de Retorno.

---

### CALENDÁRIO DE 24 DIAS ÚTEIS DE PUBLICAÇÃO

| Dia | Pilar | Tema / Headline Sugerida | Formato Recomendado |
| :--- | :--- | :--- | :--- |
| **D1** | Consenso | *O perigo invisível de fazer o que todo mundo faz no seu mercado.* | Carrossel de Quebra de Padrão |
| **D2** | Sinais | *3 anomalias silenciosas que a maioria dos gestores ignora.* | Vídeo Curto / Reels |
| **D3** | Método | *Como funciona a leitura na contramão: da observação à ação.* | Post Gráfico em Diagrama |
| **D4** | Riscos | *O mito do longo prazo: por que esperar anos nem sempre é seguro.* | Artigo de Opinião / Newsletter |
| **D5** | Bastidores | *Por dentro da nossa mesa de análise: como filtramos o ruído.* | Stories / Thread Técnica |
| **D6** | Estudos | *Caso real: o dia em que o consenso derreteu 35% e nós lucramos.* | Estudo de Caso Narrativo |
| **D7** | Implementação | *Você realmente precisa de horas por dia para operar com método?* | Vídeo Demonstrativo |
| **D8** | Oferta | *Como funciona o nosso fluxo de alertas em tempo real.* | Apresentação de Produto |
| **D9** | Consenso | *Por que as maiores quedas acontecem quando todos estão eufóricos.* | Post Comparativo Visual |
| **D10** | Sinais | *O indicador de divergência que usamos para antecipar correções.* | Carrossel Educativo |
| **D11** | Método | *Por que chamamos essa tática de 'Contrarian Trader'.* | Vídeo Manifesto |
| **D12** | Riscos | *O banquinho de 20 pernas: a matemática da diversificação rápida.* | Infográfico Explicativo |
| **D13** | Bastidores | *Debate de teses: quando especialistas discordam, quem decide?* | Carrossel de Cultura e Análise |
| **D14** | Estudos | *Como lucrar com a queda de um ativo: a lógica da venda coberta.* | Aula Aberta / Live Curta |
| **D15** | Implementação | *Passo a passo: do alerta no celular à execução em 3 minutos.* | Tutorial em Telas Reais |
| **D16** | Oferta | *Nossa Cláusula Exclusiva de Retorno explicada em detalhes.* | Post de Transparência e Risco |
| **D17** | Consenso | *O erro fatal de tratar empresas gigantes como portos perpétuos.* | Carrossel Histórico |
| **D18** | Sinais | *O sinal que antecedeu a virada de tendência do último trimestre.* | Gráfico Comentado |
| **D19** | Método | *Stop Loss: a ferramenta mais negligenciada pelo investidor comum.* | Vídeo Curto / Corte Estratégico |
| **D20** | Riscos | *Nenhuma estratégia acerta 100%: a importância da assimetria.* | Declaração de Posicionamento |
| **D21** | Estudos | *Trade review: entrada, alvo atingido e saída com disciplina.* | Relatório Visual de Desempenho |
| **D22** | Implementação | *Como usar a planilha de acompanhamento para blindar a mente.* | Download Gratuito / Isca |
| **D23** | Consenso | *A diferença entre ser teimoso e ser verdadeiramente Contrarian.* | Reflexão Filosófica de Mercado |
| **D24** | Oferta | *Condição final de entrada: garanta seu acesso com garantia vitalícia.* | Convite Direto para Assinatura |

---

### ROTEIRO AUDIOVISUAL COMPLETO PARA GRAVAÇÃO (VÍDEO DE VENDAS / MANIFESTO)

**[CENA 1 — ABERTURA / PLANO FECHADO NO ESPECIALISTA]**
- *Cenário:* Escritório com monitores em segundo plano levemente desfocados, iluminação contrastada e elegante.
- *Especialista (olhar firme na lente):*
  "Se você passar os próximos dez minutos conversando com qualquer investidor tradicional, vai ouvir quase sempre a mesma cartilha: compre boas empresas, esqueça que o dinheiro existe e espere dez anos para colher os frutos.
  Parece prudente, não é?
  Mas tem um detalhe que essa cartilha nunca te conta: empresas gigantes, respeitadas e tidas como 'portos seguros' já destruíram metade do patrimônio de quem confiou cegamente nessa promessa. E quando o investidor percebeu que a tese tinha ruído... já era tarde demais."

**[CENA 2 — QUEBRA DE CRENÇA E ANTECIPAÇÃO / CORTE PARA PLANO MÉDIO]**
- *Especialista:*
  "Meu nome é Sérgio Oba. Passei anos negociando ações no Banco Santander de Investimentos, gerenciei carteiras de grandes patrimônios e fundei minha própria gestora de recursos. Se há uma coisa que mais de 25 mil horas de tela me ensinaram, é esta:
  Em mercados voláteis, o verdadeiro lucro consistente não está em casar com um ativo e torcer para o melhor. Está em agir com timing cirúrgico, aproveitando distorções pontuais onde a maioria está apavorada ou cega de otimismo."

**[CENA 3 — DEMONSTRAÇÃO DO MECANISMO E PROVAS]**
- *Especialista:*
  "É exatamente isso que chamamos de Tática Contrarian. Em vez de imobilizar seu capital por meia década, nós rastreamos anomalias que acontecem toda semana no mercado. Identificamos o sinal, calculamos o risco de perda milimetricamente através de um stop loss e emitimos um alerta direto no seu celular.
  Você não precisa largar seu trabalho nem ficar o dia inteiro na frente de computadores. Leva de 1 a 5 minutos para receber o alerta, executar a ordem e voltar para o seu dia. Foi assim que capturamos ganhos de dois dígitos em prazos de dias e semanas — inclusive quando o mercado estava em queda livre."

**[CENA 4 — APRESENTAÇÃO DA OFERTA E CLÁUSULA DE RETORNO]**
- *Especialista:*
  "Tudo isso está organizado dentro de um programa contínuo: a série Serious Trader. Você recebe alertas em tempo real, publicação semanal explicando o racional, vídeos tirando dúvidas práticas e uma planilha completa para controlar cada passo.
  E para que você tenha absoluta segurança no nosso compromisso, nós criamos a Cláusula Exclusiva de Retorno: se durante os próximos 12 meses você não receber pelo menos 20 operações vencedoras, você ganha acesso vitalício a toda a série, sem pagar um centavo a mais."

**[CENA 5 — FECHAMENTO E CTA / PLANO FECHADO COM GRAFISMO NA TELA]**
- *Especialista:*
  "Você tem duas escolhas hoje: continuar fazendo exatamente o que a manada faz, aceitando a mediocridade do consenso... ou dar um passo definitivo para operar com método, inteligência e assimetria ao lado de quem vive o mercado todos os dias.
  O botão para destravar seu acesso está logo abaixo deste vídeo. Te espero do outro lado."
- *(Grafismo final com logo da série, condições promocionais e botão de acesso).*"""

derivatives_data = [
    (3835, "hook", "Ganchos & Linhas Argumentativas: Tática Contrarian, Quebra de Consenso e Sinais Invisíveis",
     "Coleção estruturada de 5 ganchos estratégicos com formulações de copy, níveis de consciência, emoções primárias e variações para campanhas de performance B2B e B2C.", hook_body),
    (3836, "carousel", "Carrossel Estratégico de 12 Slides: Por Que a Melhor Oportunidade Está Fora do Consenso",
     "Roteiro visual slide a slide (1 a 12) com direção de arte, paleta de cores, tipografia de impacto, quebra de crenças e copy de conversão para redes sociais.", carousel_body),
    (3837, "ad", "Template de Anúncio de Resposta Direta: A Abordagem Simples que Vai Contra o Mercado",
     "Script modular de 10 blocos de alta conversão para tráfego pago (Meta Ads, Google, YouTube), explorando autoridade, quebra de objeções e garantia de entregáveis.", ad_body),
    (3838, "letter", "Arquitetura de Oferta Baseada em Sinais Recorrentes e Garantia de Entregável Mínimo",
     "Framework de carta de vendas estruturada com 19 seções persuasivas, modelando o ecossistema fechado de entregáveis e risco reverso para serviços recorrentes e consultorias.", letter_body),
    (3839, "script", "Linha Editorial em 8 Pilares, Calendário de 24 Pautas e Roteiro Completo para Gravação",
     "Planejamento editorial de 24 dias úteis distribuídos em 8 pilares e roteiro audiovisual completo de vídeo de vendas/manifesto institucional com rubricas de cena e teleprompter.", script_body),
]

for d_id, d_type, d_title, d_desc, d_body in derivatives_data:
    d_tags = [
        "Empiricus", "Sérgio Oba", "Serious Trader", "Tática Contrarian", 
        "Derivado", d_type.capitalize(), "Copywriting", "Direct Response"
    ]
    d_metadata = {
        "parent_item_id": 3534,
        "study_id": 53,
        "derivative_type": d_type,
        "source_letter": "Carta 22 — Essa Tática Simples Vai Contra Tudo Que Estão Fazendo no Mercado! (Sérgio Oba)",
        "source_study": "Estudo 50"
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
        ) VALUES (%s, NULL, %s, %s, %s, %s, 'Derivado', %s, 'Orion Copywriting Studio / Sérgio Oba', TRUE, NOW(), NOW(), %s);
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
print("\nAll Database Operations Completed Successfully!")
