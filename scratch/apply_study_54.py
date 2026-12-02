import os
import json
import psycopg2
from dotenv import load_dotenv

load_dotenv()
db_url = os.environ.get('DATABASE_URL')

# 1. Read clean text of Carta 26
with open('scratch/carta_26_clean.txt', 'r', encoding='utf-8') as f:
    text = f.read()

mod1_pos = text.find("MÓDULO 1 — TRANSCRIÇÃO INTEGRAL")
mod2_pos = text.find("MÓDULO 2 — DEBRIEFING ESTRATÉGICO")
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

# 2. Update library_items ID 3535
primary_title = "Empiricus Long & Short: Estratégia Para Ganhar no Curto Prazo — 5 de 5 Operações Lucrativas (Max Bohm)"
primary_desc = (
    "Campanha histórica de resposta direta da Empiricus (6 páginas) apresentando a série Empiricus Long & Short com Max Bohm. "
    "Constrói uma tese contraintuitiva em torno da volatilidade extrema do Ibovespa, demonstrando como operações de performance relativa "
    "(comprado em um ativo e vendido em outro, com exemplo Itaú x Banco do Brasil) permitem buscar retornos de curto prazo mesmo em mercados "
    "de baixa, com exposição líquida de capital próxima de zero e histórico inicial de 100% de acerto (5 de 5 operações lucrativas)."
)

primary_tags = [
    "Empiricus",
    "Max Bohm",
    "Long & Short",
    "Performance Relativa",
    "Volatilidade",
    "Trading de Curto Prazo",
    "Arbitragem de Pares",
    "Market Neutral",
    "Copywriting",
    "Direct Response"
]

primary_metadata = {
    "study_id": 57,
    "source_file": "11. Estratégia para ganhar no curto prazo (5 de 5 operações lucrativas) _ Empiricus.pdf",
    "pages": 6,
    "product": "Empiricus Long & Short",
    "expert": "Max Bohm",
    "original_author": "Max Bohm / Empiricus",
    "niche": "Finanças / Investimentos / Long & Short",
    "category": "Carta de Vendas",
    "item_type": "letter",
    "awareness_level": "Problem / Solution Aware",
    "framework": "Relative Performance / Market Neutral Strategy",
    "primary_emotion": "Ambição com Sensação de Proteção em Mercados Voláteis",
    "big_idea": "Em um mercado volátil, não é necessário acertar a direção do índice para buscar retorno: é possível montar uma posição comprada em um ativo e vendida em outro, tentando capturar a diferença entre suas performances relativas.",
    "unique_mechanism": "Long & Short — Exploração da distorção e performance relativa entre pares de ativos correlacionados (ex: Itaú x Banco do Brasil), com financiamento da perna comprada pela venda a descoberto da perna emprestada.",
    "hook": "Volatilidade Extrema / 5 de 5 Operações Lucrativas Sem Exposição Líquida",
    "pricing": {
        "promotional": "12x R$ 232,50 (R$ 2.790 no ano)",
        "cash_discount": "10% de desconto à vista no cartão (R$ 2.511)"
    },
    "guarantee": "Não há garantia de rentabilidade ou reembolso por desempenho na peça (rege o aviso legal padrão)",
    "deliverables": [
        "Recomendações e alertas de operações Long & Short",
        "Aula em vídeo introdutória para montagem das operações (mesmo para leigos)",
        "Acompanhamento integral das operações abertas",
        "Monitoria online de dúvidas na semana pós-Carnaval com Max Bohm"
    ]
}

cur.execute("""
    UPDATE library_items
    SET title = %s,
        description = %s,
        body_text = %s,
        category = 'Carta de Vendas',
        original_author = 'Max Bohm / Empiricus',
        tags = %s,
        is_active = TRUE,
        updated_at = NOW(),
        metadata_json = %s
    WHERE id = 3535;
""", (
    primary_title,
    primary_desc,
    mod1_text,
    json.dumps(primary_tags, ensure_ascii=False),
    json.dumps(primary_metadata, ensure_ascii=False)
))
print("Updated library_items ID 3535 successfully!")

# 3. Insert or update library_item_studies ID 57
study_title = "Estudo 54 — Empiricus: Estratégia Para Ganhar no Curto Prazo — Long & Short, Arbitragem Relativa e Volatilidade como Combustível"

key_takeaways = [
    "Reposicionamento da Pergunta de Mercado: Em vez de forçar o investidor a adivinhar se o Ibovespa vai subir ou cair, a estratégia muda o foco para a performance relativa ('qual ativo performará melhor que outro?').",
    "Transformação de Volatilidade de Ameaça em Matéria-Prima: A peça utiliza o medo natural de solavancos de mercado para justificar o mecanismo, mostrando que a dispersão de preços cria distorções ideais para operações casadas.",
    "Didática Operacional em 2 Pernas (Exemplo Itaú x Banco do Brasil): A desmistificação do jargão técnico através de um caso bancário claro (vender ação emprestada para financiar a compra da outra) torna a engenharia de pares acessível até para iniciantes.",
    "A Força de Prova em Lista Escaneável (5 de 5): A apresentação direta de 5 operações consecutivas com retornos expressivos (+31,1%, +4,7%, +3,9%, +13,4%, +6,6%) em prazos de 1 a 30 dias constrói tração retórica imediata.",
    "Onboarding e Redução da Barreira de Execução: A promessa de uma aula em vídeo introdutória e uma monitoria de dúvidas ao vivo assegura ao leitor que ele não ficará desamparado na hora de operacionalizar com a corretora."
]

actionable_steps = [
    "Mudar a Moldura Decisória de Absoluta para Relativa: Em vez de disputar previsões gerais incertas, ensine seu cliente a comparar duas variáveis correlacionadas (canais de mídia, produtos, processos) e focar na diferença de retorno entre elas.",
    "Usar Cenários de Crise como Justificativa de Eficiência: Demonstre como momentos de instabilidade revelam ineficiências que podem ser exploradas com abordagens estruturadas, transformando o pessimismo da audiência em curiosidade analítica.",
    "Explicar a Mecânica com uma Analogia do Cotidiano: Ao introduzir operações complexas ou multidisciplinares, use um exemplo familiar de compensação financeira (ex: financiar um ativo com o excedente de outro) para zerar a fricção cognitiva.",
    "Apresentar Provas com Ressalva Explícita de Custos e Fricções: Destaque números brutos de sucesso, mas mantenha a integridade da comunicação ressalvando que taxas operacionais, spread e slippage impactam o resultado líquido final.",
    "Construir Suporte Prático de Implementação (Aula + Plantão): Acompanhe a entrega analítica com um passo a passo em vídeo e uma sessão interativa para responder dúvidas de início de jornada.",
    "Distribuir Linha Editorial em 8 Pilares Estratégicos: Estruture conteúdos cobrindo volatilidade de mercado, lógica de performance relativa, mecânica de pares, gestão de margem e aluguel, estudos de caso e convites diretos."
]

framework_breakdown = {
    "hook": "Contraste entre volatilidade extrema que destrói ganhos comuns e estratégia capaz de capturar lucros de curto prazo sem exposição direcional.",
    "antagonist": "A aposta direcional ingênua na Bolsa ('comprar e torcer para subir') em meio a cenários de queda livre e solavancos violentos.",
    "authority": "Max Bohm (ex-gestor de fundos de investimento com vasta experiência prática em operações Long & Short).",
    "mechanism": "Long & Short — operação de arbitragem de performance relativa entre dois ativos (comprado em um, vendido no outro financiado por aluguel).",
    "offer_stack": "Assinatura Anual + Alertas de Operações + Aula Introdutória em Vídeo + Acompanhamento Integral + Monitoria Online pós-Carnaval.",
    "risk_reversal": "Não há garantia formal de desempenho na carta; o risco é delimitado pela própria lógica neutra de mercado e aviso legal fiduciário."
}

target_niches = [
    "Assinaturas de Recomendações de Ações, Derivativos e Trading Sistemático",
    "Consultorias de Alocação de Recursos, Family Offices e Gestão de Portfólio",
    "Agências de Otimização de Conversão e Testes A/B Comparativos em Marketing",
    "Consultorias de Precificação Relativa, Benchmarking e Eficiência de Custos B2B",
    "Programas de Educação Financeira Avançada e Formação de Operadores de Mercado"
]

study_metadata = {
    "study_number": 54,
    "letter_number": 26,
    "library_item_id": 3535,
    "author": "Max Bohm / Empiricus",
    "product": "Empiricus Long & Short",
    "pages": 6,
    "framework": "Relative Performance & Market Neutral Arbitrage",
    "source_pdf": "11. Estratégia para ganhar no curto prazo (5 de 5 operações lucrativas) _ Empiricus.pdf"
}

# Delete study 57 if exists, then insert
cur.execute("DELETE FROM library_item_studies WHERE id = 57;")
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
    57,
    3535,
    study_title,
    mod2_text,
    mod3_text,
    json.dumps(key_takeaways, ensure_ascii=False),
    json.dumps(actionable_steps, ensure_ascii=False),
    json.dumps(framework_breakdown, ensure_ascii=False),
    json.dumps(target_niches, ensure_ascii=False),
    json.dumps(study_metadata, ensure_ascii=False)
))
print("Inserted library_item_studies ID 57 successfully!")

# 4. Derivatives 3855 to 3859
cur.execute("DELETE FROM library_items WHERE id BETWEEN 3855 AND 3859;")

# Derivado 1: Hook (3855)
hook_body = """# GANCHOS E LINHAS ARGUMENTATIVAS: A COMPARAÇÃO RELATIVA, VOLATILIDADE COM MÉTODO E PARES DE ARBITRAGEM
**Item Derivado de Estudo — Estudo 54 / Carta 26 (Max Bohm / Empiricus Long & Short)**
*Coleção Estruturada para Aberturas de Vídeos, E-mails de Resposta Direta e Anúncios de Aquisição*

---

### GANCHO 1 — A Comparação Relativa (Mudar a Pergunta Crítica)
- **Headline / Hook:** *"E se a melhor oportunidade do mercado não estivesse em tentar adivinhar o que vai subir, mas em identificar com precisão qual alternativa tende a performar melhor que a outra?"*
- **Mecanismo Subjacente:** Deslocamento do foco de direção absoluta (subir/cair) para arbitragem de performance relativa entre pares.
- **Nível de Consciência:** Consciência de Solução (Solution Aware).
- **Emoção Primária:** Alívio da ansiedade preditiva e clareza analítica.
- **Aplicação Prática:** Gestão de investimentos, comparativos de canais de marketing e auditoria de processos de eficiência.
- **Variação para Abertura de Vídeo:** *"Todo mundo está tentando adivinhar se a Bolsa vai desabar ou se vai subir na próxima semana. A verdade é que ninguém sabe. Mas quando você olha para duas empresas concorrentes, você consegue ver com clareza matemática qual delas está muito mais barata em relação à outra. E é aí que nós lucramos."*

---

### GANCHO 2 — Volatilidade com Método (Aproveitar a Turbulência)
- **Headline / Hook:** *"Quando o mercado entra em parafuso e todo mundo corre para as trincheiras com medo das perdas, as maiores distorções de preço são criadas. Você sabe como tirar proveito delas?"*
- **Mecanismo Subjacente:** Reenquadramento da volatilidade de ameaça em combustível gerador de spread e distorção.
- **Nível de Consciência:** Consciência de Problema (Problem Aware).
- **Emoção Primária:** Coragem metodológica e sensação de controle profissional.
- **Aplicação Prática:** Trading quantitativo, reestruturação financeira em cenários de juros altos e gestão de hedge corporativo.
- **Variação para E-mail:** *"A oscilação violenta do Ibovespa pode destruir o patrimônio de quem só aposta na alta. Mas para a estratégia de Long & Short, volatilidade significa oportunidade de ouro para capturar diferenças de rentabilidade em questão de dias."*

---

### GANCHO 3 — O Par Que Revela a Oportunidade (Contraste Setorial)
- **Headline / Hook:** *"Duas empresas gigantes do mesmo setor reagem de formas completamente diferentes à mesma notícia. É nessa disparidade silenciosa que está a melhor oportunidade de lucro da semana."*
- **Mecanismo Subjacente:** Análise de pares correlacionados (Pairs Trading) explorando a reversão à média ou divergência de fundamentos.
- **Nível de Consciência:** Consciência de Problema e Solução.
- **Emoção Primária:** Curiosidade técnica e sofisticação intelectual.
- **Aplicação Prática:** Consultoria de inteligência competitiva e benchmarks de preços.

---

### GANCHO 4 — O Custo de Olhar Apenas Para a Direção
- **Headline / Hook:** *"Apostar todas as suas fichas na direção do mercado é jogar uma moeda para cima. Estratégias profissionais não dependem de torcida: elas ganham na alta, na baixa e no mercado de lado."*
- **Mecanismo Subjacente:** Princípio 'Market Neutral': neutralizar o risco sistêmico da Bolsa isolando o valor relativo dos ativos.
- **Nível de Consciência:** Inconsciente / Consciência de Problema.
- **Emoção Primária:** Desdém pelo amadorismo e busca por consistência.
- **Aplicação Prática:** Captação para fundos multimercado e educação de investidores qualificados.

---

### GANCHO 5 — A Prova Antes da Promessa (Transparência Operacional)
- **Headline / Hook:** *"Cinco operações recomendadas, cinco resultados no azul em prazos de 1 a 30 dias. Veja como funciona a mecânica por trás de 100% de acerto inicial sem promessas mágicas."*
- **Mecanismo Subjacente:** Autoridade baseada em tração de resultados imediatos, com honestidade de que lucros são brutos e envolvem regras de gestão.
- **Nível de Consciência:** Mais Consciente (Most Aware).
- **Emoção Primária:** Confiança factual e urgência em acompanhar a série."""

# Derivado 2: Carousel (3856)
carousel_body = """# CARROSSEL ESTRATÉGICO DE 12 SLIDES: A OPORTUNIDADE ESTÁ NA RELAÇÃO ENTRE AS ALTERNATIVAS
**Item Derivado de Estudo — Estudo 54 / Carta 26 (Max Bohm / Empiricus Long & Short)**
*Roteiro Visual Completo para Redes Sociais (Instagram / LinkedIn / Threads)*

---

### DIREÇÃO VISUAL E IDENTIDADE DE ARTE
- **Paleta de Cores:** Fundo ardósia sofisticado (#0F172A), tipografia limpa em branco neve (#F8FAFC), contrastes em ciano técnico (#06B6D4) para representar neutralidade de mercado e verde menta (#34D399) para evidenciar lucros de performance relativa.
- **Estilo:** Diagramação limpa, focada em relações de pares (gráficos de spread, balança equilibrada e fluxos operacionais de compra e venda simultânea).

---

### ROTEIRO SLIDE A SLIDE

**SLIDE 1 — CAPA (Quebra de Paradigma e Curiosidade)**
- *Texto Principal:* VOCÊ ESTÁ OLHANDO PARA OS ATIVOS ISOLADAMENTE? A VERDADEIRA OPORTUNIDADE ESTÁ NA RELAÇÃO ENTRE ELES.
- *Subtexto:* Como lucrar na Bolsa sem depender de acertar se o mercado vai subir ou cair.
- *Visual:* Ilustração minimalista de dois pratos de balança conectados por vetores de força.

**SLIDE 2 — O MEDO DA VOLATILIDADE**
- *Texto Principal:* O mercado está de ponta-cabeça.
- *Corpo:* O Ibovespa oscila 8% em uma única semana. Para o investidor comum que só compra ações esperando que elas subam, essa montanha-russa é um teste para o coração — e muitas vezes termina em prejuízo.
- *Visual:* Gráfico de linha oscilando desordenadamente com zonas de perigo em destaque.

**SLIDE 3 — A PERGUNTA QUE MUDA TUDO**
- *Texto Principal:* E se você não precisasse torcer pela direção?
- *Corpo:* A maioria pergunta: "A Bolsa vai subir ou desabar?". O investidor profissional faz outra pergunta: "Entre o Ativo A e o Ativo B, qual tem maior potencial de superar o outro nos próximos dias?".
- *Visual:* Comparativo conceitual entre a seta vertical (direcional) e a seta relativa (spread entre dois pontos).

**SLIDE 4 — O MECANISMO DO LONG & SHORT**
- *Texto Principal:* O segredo da performance relativa:
  - Você fica **COMPRADO** no ativo que considera mais forte e com maior potencial de alta.
  - E fica **VENDIDO** no ativo que considera mais fraco, superavaliado ou vulnerável.
- *Visual:* Diagrama com duas caixas paralelas: [Comprado em A] vs. [Vendido em B].

**SLIDE 5 — O EXEMPLO PRÁTICO: ITAÚ VS. BANCO DO BRASIL**
- *Texto Principal:* De onde vem o dinheiro da compra?
- *Corpo:* Você não precisa desembolsar uma fortuna. Você toma as ações de Banco do Brasil emprestadas de um terceiro, vende no mercado e, com esse mesmo dinheiro recebido, compra ações de Itaú.
- *Visual:* Fluxo circular mostrando a venda financiada pelo empréstimo e a aquisição do ativo-alvo.

**SLIDE 6 — COMO SE GANHA NA PRÁTICA?**
- *Texto Principal:* Três formas de vencer:
  1. O ativo comprado sobe mais que o vendido.
  2. O ativo comprado cai menos que o vendido em uma crise.
  3. O ativo comprado sobe enquanto o vendido desaba.
- *Visual:* Três gráficos comparativos mostrando o spread favorável em cada cenário.

**SLIDE 7 — O RESULTADO REAL: 5 DE 5**
- *Texto Principal:* Histórico recente em operações de curto prazo:
  - Operação 1: **+31,1%** em 7 dias
  - Operação 2: **+4,7%** em 1 dia
  - Operação 3: **+3,9%** em 7 dias
  - Operação 4: **+13,4%** em 30 dias
  - Operação 5: **+6,6%** em 7 dias
- *Nota:* *Ganhos brutos sem custos operacionais. Retornos passados não garantem rentabilidade futura.*
- *Visual:* Tabela limpa com checks verdes e prazos em destaque.

**SLIDE 8 — TRANSPARÊNCIA: EXPOSIÇÃO LÍQUIDA NÃO É RISCO ZERO**
- *Texto Principal:* O que você precisa saber com honestidade.
- *Corpo:* Embora o desembolso inicial fique próximo do zero a zero, a corretora exige margem de garantia e existem custos de aluguel e corretagem. O risco existe se a relação entre os papéis andar ao contrário da tese.
- *Visual:* Caixa de texto com ícone de escudo reforçando a importância de gestão de risco.

**SLIDE 9 — QUEM CONDUZ A SÉRIE: MAX BOHM**
- *Texto Principal:* Experiência de quem viveu a mesa de gestão.
- *Corpo:* Max Bohm é ex-gestor de fundos de investimento com anos de prática comprovada montando e desmontando operações de Long & Short institucionais.
- *Visual:* Foto profissional de Max Bohm com resumo de credenciais no mercado financeiro.

**SLIDE 10 — SUPORTE COMPLETO PARA QUEM NUNCA OPEROU**
- *Texto Principal:* Você não faz nada sozinho:
  - Alertas diretos com os pares exatos recomendados.
  - Aula introdutória em vídeo ensinando o passo a passo da montagem na corretora.
  - Monitoria online exclusiva de esclarecimento de dúvidas.
- *Visual:* Mockup em 3 painéis com vídeo-aula, alerta e comunidade de monitoria.

**SLIDE 11 — A OFERTA DO EMPIRICUS LONG & SHORT**
- *Texto Principal:* Condição especial de acesso:
  - Acesso anual completo a todas as recomendações e acompanhamento.
  - De forma acessível: 12 parcelas de R$ 232,50 (com 10% de desconto adicional à vista no cartão).
- *Visual:* Selo de valor promocional e resumo dos bônus inclusos.

**SLIDE 12 — CTA FINAL**
- *Texto Principal:* Pare de torcer pela Bolsa e comece a operar com método relativo.
- *Corpo:* Salve este post para consultar antes do próximo solavanco do mercado e comente **PARES** para receber o link completo da série com Max Bohm.
- *Visual:* Botão de ação estilizado e indicação de salvamento."""

# Derivado 3: Ad (3857)
ad_body = """# TEMPLATE DE ANÚNCIO DE RESPOSTA DIRETA: MECANISMO COMPARATIVO E CAPTURA DE SPREAD
**Item Derivado de Estudo — Estudo 54 / Carta 26 (Max Bohm / Empiricus Long & Short)**
*Copy Modular para Campanhas de Performance (Meta Ads, Google, YouTube e E-mail Broadcast)*

---

### HEADLINE PRINCIPAL
**Você tem acompanhado a volatilidade extrema do mercado? Descubra a estratégia que capturou 5 lucros consecutivos sem depender da direção da Bolsa.**

---

### ESTRUTURA MODULAR EM 10 BLOCOS

#### Bloco 1 — Gancho e Contexto de Mercado
O Ibovespa oscila 8% em uma única semana. A Bolsa sobe no boato, desaba no fato e deixa o investidor comum em pânico constante. Tentar adivinhar a direção do índice nesse cenário é o caminho mais rápido para ver seu dinheiro evaporar em um solavanco repentino.

#### Bloco 2 — A Pergunta Contraintuitiva
Mas e se você não precisasse correr para as trincheiras nem esperar a poeira baixar? E se existisse uma estratégia consolidada no mercado institucional capaz de transformar a própria volatilidade em lucro, independentemente do mercado estar subindo ou caindo?

#### Bloco 3 — O Mecanismo Único: Empiricus Long & Short
Essa estratégia se chama **Long & Short**. Em vez de apostar se uma ação vai subir ou desabar, você investe na **performance relativa** entre duas empresas do mesmo setor. Você fica comprado na ação mais forte e vendido na ação mais fraca.

#### Bloco 4 — Desembolso Próximo do Zero a Zero
A mecânica é simples: você toma emprestadas as ações da empresa mais fraca, vende no mercado e, com o dinheiro dessa venda, compra as ações da empresa vencedora. Como o dinheiro da venda financia a compra, sua exposição financeira líquida inicial fica próxima do zero a zero.

#### Bloco 5 — Prova de Tração Inicial (5 de 5 Acertos)
Desde o início da série, nossa equipe entregou **5 operações lucrativas em 5 recomendações**:
- Operação 1: **+31,1%** em 7 dias
- Operação 2: **+4,7%** em apenas 1 dia
- Operação 3: **+3,9%** em 7 dias
- Operação 4: **+13,4%** em 30 dias
- Operação 5: **+6,6%** em 7 dias
*(Lucros brutos, sem descontar custos operacionais. Retornos passados não são garantia de rendimento futuro).*

#### Bloco 6 — Autoridade e Gestão Profissional
Quem capitaneia a série é **Max Bohm**, ex-gestor de fundos de investimento com anos de experiência em mesas institucionais operando arbitragem e pares no mercado acionário brasileiro.

#### Bloco 7 — Redução Total da Fricção de Execução
Você nunca comprou ou vendeu uma ação na vida? Não tem problema. Ao entrar na série, você destrava imediatamente uma aula em vídeo passo a passo ensinando como montar a operação na sua corretora, além de suporte contínuo para você não ter nenhuma dúvida.

#### Bloco 8 — Oferta e Acompanhamento
Assinando hoje o **Empiricus Long & Short**, você recebe:
- Recomendações e alertas em tempo real de entrada e saída de cada par;
- Aula em vídeo de montagem operacional;
- Acompanhamento semanal de todas as posições abertas;
- Monitoria online exclusiva pós-Carnaval com Max Bohm para tirar dúvidas ao vivo.

#### Bloco 9 — Condições Especiais de Preço
Tudo isso por apenas **12 parcelas de R$ 232,50** no plano anual, com **10% de desconto adicional para pagamento à vista no cartão de crédito**.

#### Bloco 10 — Chamada para Ação (CTA)
As janelas de distorção de preços acontecem durante momentos de alta volatilidade como o atual.
👉 **Clique no botão abaixo, garanta sua vaga no Empiricus Long & Short e comece a lucrar com a performance relativa dos mercados.**"""

# Derivado 4: Letter (3858)
letter_body = """# ARQUITETURA DE CARTA DE RESPOSTA DIRETA PARA SERVIÇOS DE ARBITRAGEM E DECISÕES RELATIVAS
**Item Derivado de Estudo — Estudo 54 / Carta 26 (Max Bohm / Empiricus Long & Short)**
*Framework Completo de Copywriting para Venda de Assinaturas de Trading, Consultorias de Eficiência e Soluções Comparativas*

---

### ANATOMIA ESTRUTURAL DA CARTA MODELAR

```
1. HEADLINE DE OPORTUNIDADE EM CENÁRIO ADVERSO ("Estratégia para ganhar no curto prazo — 5 de 5 operações...")
2. CONTEXTUALIZAÇÃO DO CAOS DO MERCADO (A oscilação brutal do Ibovespa em uma semana)
3. ILUSTRAÇÃO DO PERIGO DA DIREÇÃO ABSOLUTA (O exemplo da Petrobras a R$ 4,60)
4. A GRANDE VIRADA RETÓRICA: CORRER PARA AS TRINCHEIRAS OU CAPTURAR A VOLATILIDADE?
5. LISTA DE BENEFÍCIOS PARADOXAIS (Sem dinheiro inicial, lucro na baixa, ganhos rápidos)
6. APRESENTAÇÃO DO HISTÓRICO DE 100% DE ACERTO (5 operações consecutivas com percentuais e prazos)
7. DESMISTIFICAÇÃO DO NOME E EXPLICAÇÃO DO CONCEITO (Performance Relativa)
8. CASO PRÁTICO DIDÁTICO: A COMPARAÇÃO DE PARES (Itaú x Banco do Brasil)
9. QUEBRA DA OBJEÇÃO DE POSSE ("E quem disse que as ações precisam ser suas? O empréstimo de ações")
10. FECHAMENTO DA OPERAÇÃO CASADA (Vender Itaú e recomprar Banco do Brasil)
11. APRESENTAÇÃO DO ESPECIALISTA (Max Bohm, ex-gestor de fundos institucionais)
12. ELEMENTOS DE ONBOARDING E REDUÇÃO DE MEDO (Aula em vídeo e monitoria pós-Carnaval)
13. PREÇO DA ASSINATURA (12x R$ 232,50 e 10% de desconto à vista)
14. PROVA SOCIAL FOCADA EM VELOCIDADE DE RETORNO (Depoimento A. Jerônimo: assinatura paga em 5 dias)
15. CTA DIRETO E CONVITE PARA A EQUIPE ("Será uma honra compartilhar nossos lucros")
16. SUPORTE MULTICANAL (WhatsApp, Telefone e E-mail de Atendimento)
17. AVISO LEGAL RIGOROSO E INSTITUCIONAL EMPIRICUS / AGORA INC.
```

---

### MODELO DE APLICAÇÃO: CONSULTORIA DE COMPARAÇÃO DE PERFORMANCE DE MÍDIA B2B

#### 1. Abertura: O Caos dos Custos de Tráfego
*"Você tem acompanhado a disparada do custo por clique nas plataformas tradicionais nas últimas semanas? Tentar adivinhar qual rede social vai ser a salvadora da sua empresa no próximo trimestre é jogar dinheiro no escuro."*

#### 2. O Mecanismo de Arbitragem Relativa
Mostre ao decisor que a sua consultoria não aposta todas as fichas em um único canal. O método funciona comparando a performance relativa de dois canais em paralelo:
- *O Que Alocamos:* Redirecionamos a verba do canal saturado e ineficiente diretamente para o canal emergente de melhor custo de aquisição.
- *O Resultado:* Sua empresa reduz o custo global de marketing sem precisar aumentar um único centavo da verba total líquida aprovada.

#### 3. A Redução da Fricção Operacional
> *"Nossa equipe técnica não apenas indica para onde a verba deve migrar; nós realizamos a integração técnica em vídeo e realizamos reuniões quinzenais de monitoria com a sua equipe de marketing para garantir execução perfeita."*

Esse formato transfere a inteligência do mercado financeiro para serviços de gestão e marketing, agregando alto valor e segurança fiduciária para a contratação."""

# Derivado 5: Script (3859)
script_body = """# LINHA EDITORIAL EM 8 PILARES, MATRIZ DE 24 PAUTAS E ROTEIRO AUDIOVISUAL LONG & SHORT
**Item Derivado de Estudo — Estudo 54 / Carta 26 (Max Bohm / Empiricus Long & Short)**
*Planejamento Estratégico de Conteúdo e Roteiro Audiovisual Completo para Gravação*

---

### MATRIZ EDITORIAL EM 8 PILARES ESTRATÉGICOS

1. **Pilar 1 — Volatilidade e Cenário de Mercado:** Educar o público sobre a dispersão de preços e os riscos de operar apenas na ponta compradora em períodos de crise.
2. **Pilar 2 — O Conceito de Performance Relativa:** Explicar a diferença vital entre tentar acertar a direção do índice e capturar o spread entre dois ativos correlacionados.
3. **Pilar 3 — A Mecânica do Long & Short:** Detalhar a perna comprada, a perna vendida, o empréstimo de ações e o encerramento simultâneo.
4. **Pilar 4 — Gestão de Riscos, Margem e Aluguel:** Apresentar com total honestidade o que são garantias exigidas por corretoras, custos de taxa de aluguel e limites de perda.
5. **Pilar 5 — Estudos de Caso Reais:** Analisar operações bem-sucedidas de pares (bancos, siderurgia, varejo) e dissecar teses onde o spread divergiu.
6. **Pilar 6 — Processo e Critérios de Seleção:** Revelar como a equipe de análise identifica distorções estatísticas e fundamentais entre concorrentes diretos.
7. **Pilar 7 — Bastidores do Especialista:** Compartilhar a vivência de Max Bohm como ex-gestor de fundos, a rotina de monitoramento e a preparação dos alertas.
8. **Pilar 8 — Oferta e Acompanhamento:** Apresentar a série Empiricus Long & Short, a aula em vídeo de apoio, a monitoria e as condições comerciais.

---

### CALENDÁRIO EDITORIAL — 24 DIAS ÚTEIS DE PUBLICAÇÃO

| Dia | Pilar | Tema / Título do Conteúdo | Formato Sugerido |
| :--- | :--- | :--- | :--- |
| **D1** | Volatilidade | *Ibovespa oscilando 8% na semana: hora de fugir ou hora de lucrar?* | Carrossel de Quebra de Padrão |
| **D2** | Performance | *A pergunta errada: por que tentar adivinhar se a Bolsa vai subir é um erro.* | Vídeo Curto / Reels |
| **D3** | Mecânica | *Long & Short explicado para leigos em 3 minutos.* | Post em Diagrama / Fluxograma |
| **D4** | Risco | *Exposição líquida zero não é risco zero: entenda o que é margem de garantia.* | Infográfico Didático |
| **D5** | Casos | *Caso Itaú x Banco do Brasil: como funciona a arbitragem entre os gigantes.* | Estudo de Caso Narrativo |
| **D6** | Processo | *Como escolhemos os pares de ações: correlação, fundamentos e distorção.* | Carrossel Metodológico |
| **D7** | Especialista | *O que aprendi como gestor de fundos institucional operando Long & Short.* | Artigo de Opinião / Post |
| **D8** | Oferta | *Por dentro da série: conheça como chegam as recomendações e os alertas.* | Demonstração em Telas |
| **D9** | Volatilidade | *Mercado em queda livre: por que você não precisa perder dinheiro.* | Vídeo de Quebra de Crença |
| **D10** | Performance | *Retorno Absoluto vs. Retorno Relativo: o segredo dos grandes fundos.* | Carrossel Técnico |
| **D11** | Mecânica | *Como vender uma ação que você não tem: o aluguel de ações desmistificado.* | Post Explicativo |
| **D12** | Risco | *Os 3 custos reais de uma operação Long & Short que você precisa conhecer.* | Carrossel de Transparência |
| **D13** | Casos | *Operação 1 da série: como capturamos +31,1% em apenas 7 dias.* | Relatório Visual de Desempenho |
| **D14** | Processo | *A hora de encerrar: por que o momento de sair do trade define o lucro.* | Vídeo Curto / Reels |
| **D15** | Educação | *Nunca comprei uma ação: como a nossa aula em vídeo resolve a burocracia.* | Stories / Carrossel |
| **D16** | Oferta | *Nossa monitoria pós-Carnaval: plantão de dúvidas ao vivo com Max Bohm.* | Post de Convite e Suporte |
| **D17** | Volatilidade | *Por que ações do mesmo setor reagem de formas opostas à mesma notícia.* | Estudo Setorial |
| **D18** | Performance | *Como o Long & Short protege seu patrimônio quando a Bolsa inteira desaba.* | Infográfico Comparativo |
| **D19** | Mecânica | *Comprado na mais forte, vendido na mais fraca: o equilíbrio perfeito.* | Diagrama em 2 Colunas |
| **D20** | Risco | *O que acontece se as duas ações caírem? A matemática do spread explicada.* | Carrossel Educativo |
| **D21** | Casos | *Depoimento A. Jerônimo: como um assinante recuperou a anuidade em 5 dias.* | Post de Prova Social |
| **D22** | Especialista | *Mesa de operações: como acompanhamos as distorções em tempo real.* | Foto de Bastidor + Copy |
| **D23** | Oferta | *Condição especial da série Long & Short com 10% de desconto à vista.* | Post de Apresentação de Oferta |
| **D24** | Fechamento | *Não deixe seu dinheiro refém do humor da Bolsa: entre para a série hoje.* | Convite Direto para Assinatura |

---

### ROTEIRO AUDIOVISUAL COMPLETO PARA GRAVAÇÃO (VÍDEO DE VENDAS / APRESENTAÇÃO COM MAX BOHM)

**[CENA 1 — PLANO MÉDIO / MAX BOHM EM AMBIENTE DE ANÁLISE DE MERCADO]**
- *Cenário:* Sala de análise elegante com gráficos em monitores ao fundo, iluminação sóbria e tom de voz calmo e profissional.
- *Max Bohm (olhando com serenidade para a câmera):*
  "Você tem acompanhado a volatilidade extrema que tomou conta do mercado nas últimas semanas?
  Num piscar de olhos, o Ibovespa oscila três mil pontos para cima e para baixo. É uma variação de mais de 8% em poucos dias.
  Para quem investe do jeito convencional — comprando uma ação e torcendo para que ela suba —, entrar num mercado como esse é como andar num campo minado: você pode ter um ganho rápido, mas um solavanco repentino pode colocar tudo a perder."

**[CENA 2 — O PARADOXO DA VOLATILIDADE / CORTE PARA PLANO FECHADO]**
- *Max Bohm:*
  "Mas a pergunta que quase ninguém se faz é: se o mercado está em fogo cruzado, a única solução é correr para as trincheiras e ficar parado?
  Definitivamente não.
  Para o investidor profissional, volatilidade não é sinônimo de perigo; é geradora de distorção. E são exatamente essas distorções que abrem as operações mais lucrativas da Bolsa através de uma estratégia consolidada: o **Long & Short**."

**[CENA 3 — A EXPLICAÇÃO DO MECANISMO E OS 5 ACERTOS CONSECUTIVOS]**
- *Max Bohm:*
  "O nome parece complexo, mas a lógica é fascinante: em vez de tentar adivinhar para onde a Bolsa vai, nós investimos na performance relativa entre duas empresas.
  Nós ficamos comprados na ação mais forte e vendidos na ação mais vulnerável. E o melhor: o dinheiro da venda da ação mais fraca financia a compra da outra, deixando a sua exposição líquida de capital próxima de zero.
  Foi exatamente aplicando esse método que, desde o lançamento da série, nós entregamos **5 operações lucrativas dentre 5 recomendadas**, com retornos expressivos como +31% em 7 dias e +13% em 30 dias."

**[CENA 4 — ACOMPANHAMENTO E APOIO INTEGRAL AO INICIANTE]**
- *Max Bohm:*
  "Você não precisa ser um expert em finanças nem ter medo da parte operacional. Nós preparamos uma aula completa em vídeo para você entender a montagem em poucos minutos, além de uma monitoria ao vivo exclusiva logo após o Carnaval para responder a todas as suas dúvidas.
  Nós cuidamos da análise e do acompanhamento; você só precisa seguir os alertas."

**[CENA 5 — CHAMADA PARA AÇÃO FINAL]**
- *Max Bohm:*
  "O valor para ter acesso a um ano inteiro de recomendações da série Empiricus Long & Short é de apenas 12 parcelas de R$ 232,50, com 10% de desconto adicional para pagamento à vista.
  Será uma honra receber você no nosso time e compartilhar nossos lucros com você.
  Clique no botão logo abaixo e comece a lucrar com o Long & Short agora mesmo."
- *(Grafismo final com resumo das 5 operações, botão de inscrição e contatos de suporte).*"""

derivatives_data = [
    (3855, "hook", "Ganchos & Linhas Argumentativas: A Comparação Relativa, Volatilidade com Método e Pares de Arbitragem",
     "Coleção estruturada de 5 ganchos estratégicos com formulações de copy, níveis de consciência, emoções primárias e variações para campanhas de performance B2B e B2C.", hook_body),
    (3856, "carousel", "Carrossel Estratégico de 12 Slides: A Oportunidade Está na Relação Entre as Alternativas",
     "Roteiro visual slide a slide (1 a 12) com direção de arte, paleta neutra, desmistificação da volatilidade e copy de conversão para redes sociais.", carousel_body),
    (3857, "ad", "Template de Anúncio de Resposta Direta: Mecanismo Comparativo e Captura de Spread",
     "Script modular de 10 blocos de alta conversão para tráfego pago (Meta Ads, Google, YouTube), explorando autoridade institucional, neutralidade de mercado e 5 acertos consecutivos.", ad_body),
    (3858, "letter", "Arquitetura de Carta de Resposta Direta Para Serviços de Arbitragem e Decisões Relativas",
     "Framework de carta de vendas com 17 seções persuasivas, modelando o mecanismo comparativo de pares, redução de fricção operacional e prova social rápida.", letter_body),
    (3859, "script", "Linha Editorial em 8 Pilares, Matriz de 24 Pautas e Roteiro Audiovisual Long & Short",
     "Planejamento editorial de 24 dias úteis distribuídos em 8 pilares e roteiro audiovisual completo de vídeo de vendas/apresentação com rubricas de cena e teleprompter com Max Bohm.", script_body),
]

for d_id, d_type, d_title, d_desc, d_body in derivatives_data:
    d_tags = [
        "Empiricus", "Max Bohm", "Long & Short", "Performance Relativa", 
        "Derivado", d_type.capitalize(), "Copywriting", "Direct Response"
    ]
    d_metadata = {
        "parent_item_id": 3535,
        "study_id": 57,
        "derivative_type": d_type,
        "source_letter": "Carta 26 — Estratégia Para Ganhar no Curto Prazo (Empiricus Long & Short / Max Bohm)",
        "source_study": "Estudo 54"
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
        ) VALUES (%s, NULL, %s, %s, %s, %s, 'Derivado', %s, 'Orion Copywriting Studio / Max Bohm', TRUE, NOW(), NOW(), %s);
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
print("\nAll Database Operations for Study 54 Completed Successfully!")
