import os
import json
import psycopg2
from dotenv import load_dotenv

load_dotenv()
db_url = os.environ.get('DATABASE_URL')

# 1. Read clean text of Carta 23
with open('scratch/carta_23_clean.txt', 'r', encoding='utf-8') as f:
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

# 2. Update library_items ID 3530
primary_title = "Empiricus: O Cheque — A Aposta de Felipe Miranda na Carteira Empiricus (Método TBK®)"
primary_desc = (
    "Campanha histórica de resposta direta da Empiricus (18 páginas, 2015) apresentando a Carteira Empiricus com Felipe Miranda. "
    "Utiliza o cheque ilustrativo como dispositivo visual de compromisso fiduciário, introduz o Método TBK® (Value Investing de Buffett + "
    "Finanças Comportamentais de Kahneman + Antifragilidade de Taleb) e estrutura uma inovadora aposta de risco reverso: caso a carteira "
    "não renda pelo menos 100% do CDI até o fim de 2016, o assinante recebe um ano de qualquer serviço Essencial inteiramente grátis, "
    "além de 20 dias de garantia com reembolso integral registrada em cartório."
)

primary_tags = [
    "Empiricus",
    "Felipe Miranda",
    "O Cheque",
    "Carteira Empiricus",
    "Método TBK",
    "Alocação de Ativos",
    "Value Investing",
    "Antifragilidade",
    "Garantia Condicional",
    "Copywriting",
    "Direct Response"
]

primary_metadata = {
    "study_id": 54,
    "source_file": "8. Cheque _ Empiricus.pdf",
    "pages": 18,
    "product": "Carteira Empiricus",
    "expert": "Felipe Miranda",
    "original_author": "Felipe Miranda / Empiricus",
    "niche": "Finanças / Investimentos / Alocação de Ativos",
    "category": "Carta de Vendas",
    "item_type": "letter",
    "awareness_level": "Problem / Solution Aware",
    "framework": "The Big Bet / Personal Guarantee / Antifragile Allocation",
    "primary_emotion": "Segurança / Confiança com Ambição Blindada",
    "big_idea": "Você não precisa escolher entre preservar o patrimônio e buscar oportunidades de crescimento: uma carteira bem estruturada pelo Método TBK® mantém a maior parte dos recursos em ativos de menor risco e reserva uma parcela menor para oportunidades de maior retorno, com acompanhamento constante.",
    "unique_mechanism": "Método TBK® — Integração de Value Investing (Buffett), Finanças Comportamentais (Kahneman) e Antifragilidade (Taleb) em uma alocação conservadora com assimetria de retorno.",
    "hook": "Aposta Pessoal / Compromisso Radical com Cheque Ilustrativo",
    "pricing": {
        "promotional": "12x R$ 232,50 (R$ 2.790)",
        "regular": "12x R$ 339 (R$ 4.068)",
        "savings": "R$ 1.278 (31,4% de desconto)",
        "cash_discount": "15% de desconto adicional à vista",
        "deadline": "Até meia-noite de sexta-feira, 4 de dezembro de 2015"
    },
    "guarantee": {
        "satisfaction_guarantee": "20 dias com reembolso integral de 100% (Cláusula de Confiança registrada em cartório)",
        "performance_commitment": "Caso a carteira renda menos de 100% do CDI até o final de 2016, 1 ano gratuito de qualquer serviço Essencial à escolha do assinante"
    },
    "deliverables": [
        "Relatório Mensal de Abertura da Carteira Empiricus",
        "Relatório Semanal de Monitoramento e Acompanhamento",
        "Vídeos Mensais Explicativos de Montagem do Portfólio (Felipe Miranda)",
        "Newsletter Diária Daily PRO (resumo matinal do mercado financeiro)"
    ]
}

cur.execute("""
    UPDATE library_items
    SET title = %s,
        description = %s,
        body_text = %s,
        category = 'Carta de Vendas',
        original_author = 'Felipe Miranda / Empiricus',
        tags = %s,
        is_active = TRUE,
        updated_at = NOW(),
        metadata_json = %s
    WHERE id = 3530;
""", (
    primary_title,
    primary_desc,
    mod1_text,
    json.dumps(primary_tags, ensure_ascii=False),
    json.dumps(primary_metadata, ensure_ascii=False)
))
print("Updated library_items ID 3530 successfully!")

# 3. Insert or update library_item_studies ID 54
study_title = "Estudo 51 — Empiricus: O Cheque — Método TBK®, Preservação Patrimonial e a Aposta de Felipe Miranda"

key_takeaways = [
    "O Cheque como Dispositivo Visual de Compromisso: A dramatização visual de um cheque preenchido com o nome do cliente transforma uma promessa contratual abstrata em uma obrigação psicológica concreta e imediata.",
    "Hierarquia Estratégica: Preservação Antes da Multiplicação: O posicionamento da carteira começa pela blindagem contra inflação e recessão, conquistando a confiança do investidor conservador antes de apresentar ganhos exponenciais seletivos.",
    "Método TBK® como Síntese Proprietária: A união de Value Investing (Buffett), Finanças Comportamentais (Kahneman) e Antifragilidade (Taleb) confere peso acadêmico e sofisticação intelectual à tese de alocação de ativos.",
    "Engenharia da Garantia Dupla: Distinção entre garantia incondicional de satisfação (20 dias com 100% de reembolso) e aposta de performance condicionada (1 ano de serviço Essencial grátis caso não supere 100% do CDI até o fim de 2016).",
    "Acompanhamento em Camadas como Solução Definitiva: O produto é empacotado como um 'Personal Advisor na tela', combinando visão macro mensal, monitoramento semanal, vídeos explicativos do fundador e boletins diários matinais."
]

actionable_steps = [
    "Materializar o Compromisso com um Artefato Visual: Crie um elemento gráfico forte (ex: cheque, contrato selado, certificado de compromisso fiduciário) que represente fisicamente a aposta que a sua empresa faz no próprio método.",
    "Construir um Método Baseado em Pilares Intelectuais Validados: Estruture seu processo em torno de 3 forças complementares (ex: valor intrínseco, psicologia do cliente e resiliência sistêmica), conferindo nomenclatura proprietária à metodologia.",
    "Separar Garantia de Satisfação de Compromisso de Desempenho: Ofereça um período inicial de degustação com reembolso total e, paralelamente, estabeleça uma meta futura verificável com compensação em entregáveis adicionais caso não seja atingida.",
    "Ancorar a Solução em Contraste com Soluções Ineficientes de Varejo: Demonstre como os canais tradicionais (bancos, agências genéricas) entregam pouco retorno para custos elevados, posicionando seu serviço como a alternativa profissional independente.",
    "Estruturar a Oferta em um Ecossistema de Acompanhamento: Em vez de vender um entregável estático, entregue um fluxo contínuo de direcionamento: diagnóstico inicial, revisões periódicas, reuniões de alinhamento e curadoria diária.",
    "Executar Linha Editorial Equilibrada em 8 Pilares: Distribua conteúdos cobrindo preservação de valor, arquitetura do método, estudos de caso transparentes, posicionamento anticonsenso e bastidores de análise do especialista."
]

framework_breakdown = {
    "hook": "Promessa chocante de rentabilidade superior acompanhada de cheque visual e proposta de trabalhar de graça caso a meta não seja cumprida.",
    "antagonist": "As aplicações convencionais de bancos tradicionais (Poupança, fundos DI, CDBs com taxas abusivas) que não batem a inflação.",
    "authority": "Felipe Miranda (Economista USP, Mestre FGV, ex-Deutsche Bank, ex-InfoMoney, fundador da Empiricus e autor da tese Fim do Brasil).",
    "mechanism": "Método TBK® — Alocação balanceada unindo Value Investing (Buffett), Finanças Comportamentais (Kahneman) e Antifragilidade (Taleb).",
    "offer_stack": "Relatório Mensal + Monitoramento Semanal + Vídeos Mensais + Daily PRO + Garantia Dupla.",
    "risk_reversal": "Reembolso integral em 20 dias + 1 ano gratuito de qualquer assinatura Essencial caso renda menos de 100% do CDI até o fim de 2016."
}

target_niches = [
    "Consultorias de Investimentos, Gestão de Patrimônio e Planejamento Financeiro",
    "Assinaturas de Relatórios de Inteligência de Mercado e Research Especializado",
    "Estúdios de Branding, Posicionamento e Consultorias de Estratégia de Negócios",
    "Agências de Performance, Tráfego Pago e Otimização de Conversão B2B",
    "Programas de Mentoria Executiva, Conselhos Consultivos e Treinamentos Corporativos"
]

study_metadata = {
    "study_number": 51,
    "letter_number": 23,
    "library_item_id": 3530,
    "author": "Felipe Miranda / Empiricus",
    "product": "Carteira Empiricus",
    "pages": 18,
    "campaign_year": 2015,
    "framework": "The Big Bet & Antifragile Asset Allocation",
    "source_pdf": "8. Cheque _ Empiricus.pdf"
}

# Delete study 54 if exists, then insert
cur.execute("DELETE FROM library_item_studies WHERE id = 54;")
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
    54,
    3530,
    study_title,
    mod2_text,
    mod3_text,
    json.dumps(key_takeaways, ensure_ascii=False),
    json.dumps(actionable_steps, ensure_ascii=False),
    json.dumps(framework_breakdown, ensure_ascii=False),
    json.dumps(target_niches, ensure_ascii=False),
    json.dumps(study_metadata, ensure_ascii=False)
))
print("Inserted library_item_studies ID 54 successfully!")

# 4. Derivatives 3840 to 3844
cur.execute("DELETE FROM library_items WHERE id BETWEEN 3840 AND 3844;")

# Derivado 1: Hook (3840)
hook_body = """# GANCHOS E LINHAS ARGUMENTATIVAS: O CHEQUE, COMPROMISSO FIDUCIÁRIO E PRESERVAÇÃO DE CAPITAL
**Item Derivado de Estudo — Estudo 51 / Carta 23 (Felipe Miranda / Carteira Empiricus)**
*Aplicação Prática para Aberturas de Vídeos, E-mails de Resposta Direta e Anúncios de Conversão*

---

### GANCHO 1 — O Compromisso Radical (Transformar Confiança em Obrigação Operacional)
- **Headline / Hook:** *"Não quero que você confie apenas na minha promessa. Quero que conheça o método, veja as evidências e saiba exatamente qual compromisso eu assumo com o seu resultado."*
- **Mecanismo Subjacente:** Risco reverso ancorado em dever fiduciário e obrigação mensurável.
- **Nível de Consciência:** Consciência de Solução (Solution Aware).
- **Emoção Primária:** Alívio de ceticismo e segurança institucional.
- **Aplicação Prática:** Consultorias de gestão, assessorias patrimoniais, agências de branding e serviços corporativos premium.
- **Variação para Abertura de Vídeo:** *"Todo profissional no mercado diz que é o melhor no que faz. Mas quantos deles estão dispostos a colocar a própria remuneração na linha se não entregarem exatamente o que prometeram? Deixa eu te mostrar o que acontece quando nós assumimos o risco pelo seu resultado."*

---

### GANCHO 2 — A Prova Documentada Antes da Venda (Transparência Radical)
- **Headline / Hook:** *"Antes de escolher onde aplicar o dinheiro que você levou anos para construir, veja o que o método entregou, como chegou aos números e quais foram as condições reais de cada período."*
- **Mecanismo Subjacente:** Abertura completa das contas e contextualização metodológica para desarmar desconfiança.
- **Nível de Consciência:** Consciência de Problema e Solução.
- **Emoção Primária:** Confiança baseada em evidência empírica.
- **Aplicação Prática:** Relatórios setoriais, research de investimentos, auditorias tributárias e empresas de tecnologia B2B.
- **Variação para E-mail:** *"Seria fácil pegar apenas os três melhores meses do ano e dizer que o método é infalível. Mas transparência de verdade exige mostrar a fotografia inteira — inclusive os meses difíceis e a velocidade com que a carteira se recuperou."*

---

### GANCHO 3 — A Preservação Antes da Multiplicação (Prioridade de Sobrevivência)
- **Headline / Hook:** *"Uma boa decisão financeira não depende apenas de buscar o maior ganho do mercado. Depende, em primeiro lugar, de garantir que o seu patrimônio continue de pé aconteça o que acontecer."*
- **Mecanismo Subjacente:** Inversão de foco — blindar o capital contra a ruína antes de buscar assimetrias especulativas.
- **Nível de Consciência:** Inconsciente / Consciência de Problema.
- **Emoção Primária:** Medo da perda patrimonial superado pela promessa de proteção sólida.
- **Aplicação Prática:** Planejamento sucessório, fundos conservadores, consultorias de governança e gestão de crises.

---

### GANCHO 4 — O Método Integrado (A Força do Conjunto)
- **Headline / Hook:** *"O diferencial entre quem constrói riqueza consistente e quem perde tudo na primeira crise não está em uma única ação mágica. Está na forma como todas as peças da sua carteira trabalham juntas."*
- **Mecanismo Subjacente:** Arquitetura sistêmica unindo valor (Buffett), comportamento (Kahneman) e antifragilidade (Taleb).
- **Nível de Consciência:** Consciência de Solução e Produto.
- **Emoção Primária:** Sofisticação e clareza mental.
- **Aplicação Prática:** Programas de formação estratégica, consultorias integradas de negócios e planejamento financeiro 360°.

---

### GANCHO 5 — A Responsabilidade Fiduciária (Autoridade Convertida em Alinhamento)
- **Headline / Hook:** *"Eu invisto 100% das minhas economias exatamente na mesma estratégia que recomendo para os meus leitores. Se você ganhar, nós comemoramos juntos. Se você perder, eu perco primeiro."*
- **Mecanismo Subjacente:** 'Skin in the game' (Pele em jogo) — eliminação do conflito de interesse de agentes e corretores.
- **Nível de Consciência:** Mais Consciente (Most Aware).
- **Emoção Primária:** Aliança incondicional e admiração profissional."""

# Derivado 2: Carousel (3841)
carousel_body = """# CARROSSEL ESTRATÉGICO DE 12 SLIDES: POR QUE VOCÊ NÃO DEVE COMPRAR APENAS UMA PROMESSA
**Item Derivado de Estudo — Estudo 51 / Carta 23 (Felipe Miranda / Carteira Empiricus)**
*Roteiro Visual Completo para Redes Sociais (Instagram / LinkedIn)*

---

### DIREÇÃO DE ARTE E CONCEITO VISUAL
- **Paleta de Cores:** Azul marinho institucional profundo (#0A192F), tipografia em branco (#FFFFFF), detalhes em dourado refinado (#D4AF37) para representar solidez patrimonial e vermelho de alerta (#E63946) para destacar as armadilhas dos bancos tradicionais.
- **Identidade:** Visual limpo, editorial, transmitindo a seriedade de uma publicadora de inteligência financeira independente.

---

### ROTEIRO SLIDE A SLIDE

**SLIDE 1 — CAPA (Quebra de Padrão e Compromisso)**
- *Título:* NÃO COMPRE UMA PROMESSA. EXIJA O MÉTODO E O COMPROMISSO POR TRÁS DELA.
- *Subtexto:* Por que assinar um serviço sem garantias reais de entrega pode custar muito mais do que você imagina.
- *Visual:* Elemento gráfico de um documento selado / cheque em primeiro plano elegante.

**SLIDE 2 — A PERGUNTA CRÍTICA QUE QUASE NINGUÉM FAZ**
- *Título:* O que está em jogo?
- *Corpo:* Quando alguém te oferece uma recomendação de investimento ou de negócios, a primeira pergunta nunca deveria ser apenas: "Quanto posso ganhar?".
- *Destaque:* A pergunta essencial é: "Como isso funciona, o que pode dar errado e qual é a responsabilidade de quem está vendendo?".
- *Visual:* Ícone de balança equilibrando risco e retorno.

**SLIDE 3 — O CENÁRIO DE INCERTEZA**
- *Título:* Quando até os profissionais perdem dinheiro...
- *Corpo:* Inflação em alta, volatilidade política, juros oscilando e jornais gerando pânico diário. Se até os grandes gestores de fundos enfrentam dificuldades, o que esperar do investidor que tenta navegar sozinho?
- *Visual:* Gráfico de montanha-russa representando a volatilidade de mercado.

**SLIDE 4 — A ILUSÃO DO CONFORTO BANCÁRIO**
- *Título:* O custo oculto do seu banco.
- *Corpo:* A maioria dos gerentes de banco recomenda fundos com taxas de administração pesadas que raramente entregam 90% ou 100% do CDI. Você acha que está seguro, mas na realidade seu poder de compra está sendo corroído mês a mês.
- *Visual:* Gráfico comparativo mostrando a perda real frente à inflação.

**SLIDE 5 — A FILOSOFIA: PRESERVAR ANTES DE MULTIPLICAR**
- *Título:* A regra de ouro da Carteira.
- *Corpo:* Nossa diretriz primária não é buscar tacadas arriscadas. É blindar o seu patrimônio contra a perda de poder de compra. Só depois que a fortaleza está segura é que buscamos multiplicação seletiva.
- *Visual:* Ilustração estilizada de um escudo protetor com múltiplos níveis de barreira.

**SLIDE 6 — O MÉTODO TBK® REVELADO**
- *Título:* A união de 3 gigantes das finanças:
  1. **Value Investing (Warren Buffett):** Comprar ativos por um valor muito abaixo do que realmente valem.
  2. **Finanças Comportamentais (Daniel Kahneman):** Mapear o fator humano, aversão a risco e pânico coletivo.
  3. **Antifragilidade (Nassim Taleb):** Estruturar uma carteira que se beneficia da volatilidade em vez de ser destruída por ela.
- *Visual:* Diagrama de Venn com os três círculos convergindo no Método TBK®.

**SLIDE 7 — A PROVA: TRANSPARÊNCIA TOTAL DAS CONTAS**
- *Título:* Resultados construídos na prática.
- *Corpo:* Em 2015, enquanto os mercados sofriam com a crise, a Carteira apurou +22,9% contra 11,9% do CDI (o equivalente a 192% do CDI). Desde a criação, +35,52% acumulados. Sem abrir mão de um perfil conservador de risco.
- *Visual:* Tabela limpa de comparação com destaques nos índices acumulados.

**SLIDE 8 — PELE EM JOGO (SKIN IN THE GAME)**
- *Título:* Onde eu coloco o meu dinheiro.
- *Corpo:* Não recomendamos teorias de gabinete. Todas as minhas economias pessoais estão alocadas exatamente na mesma proporção e nos mesmos ativos da Carteira Empiricus.
- *Visual:* Citação assinada por Felipe Miranda com foto em tom profissional.

**SLIDE 9 — O QUE NÃO PROMETEMOS (HONESTIDADE INTELECTUAL)**
- *Título:* Nenhum método acerta 100% do tempo.
- *Corpo:* Desconfie de quem promete lucros fáceis sem oscilação. Tivemos meses abaixo da meta, mas a estrutura do portfólio garantiu recuperação rápida e consistente nos períodos seguintes.
- *Visual:* Caixa de texto com borda de aviso reforçando a responsabilidade fiduciária.

**SLIDE 10 — O ECOSSISTEMA COMPLETO DE APOIO**
- *Título:* Um Personal Advisor na sua tela:
  - Relatório Mensal de Abertura com as porcentagens exatas de alocação.
  - Monitoramento Semanal para você não perder noites de sono.
  - Vídeos Mensais explicando a montagem de cada classe de ativo.
  - Newsletter Diária Daily PRO com tudo o que importa no mercado.
- *Visual:* Mockup em 4 painéis ilustrando os entregáveis digitais.

**SLIDE 11 — A DUPLA GARANTIA INÉDITA**
- *Título:* Risco 100% transferido para o nosso lado:
  1. **Garantia de Satisfação:** 20 dias para experimentar todo o material com direito a reembolso de 100% do valor pago.
  2. **Compromisso de Desempenho:** Se a Carteira render menos de 100% do CDI até o final de 2016, você ganha 1 ano de outro serviço Essencial inteiramente DE GRAÇA.
- *Visual:* Selo gráfico duplo com ícones de cartório e compromisso fiduciário.

**SLIDE 12 — CTA FINAL**
- *Título:* Tome uma decisão racional para o seu patrimônio.
- *Corpo:* Salve este post e comente **CHEQUE** para conhecer a condição especial da Carteira Empiricus com valor promocional e garantia estendida.
- *Visual:* Chamada para ação com botão e indicação de salvamento."""

# Derivado 3: Ad (3842)
ad_body = """# TEMPLATE DE ANÚNCIO DE RESPOSTA DIRETA: MÉTODO, PROVA E COMPROMISSO MENSURÁVEL
**Item Derivado de Estudo — Estudo 51 / Carta 23 (Felipe Miranda / Carteira Empiricus)**
*Copy Modular para Campanhas de Performance (Meta Ads, Google, YouTube e E-mail Broadcast)*

---

### HEADLINE PRINCIPAL
**Esta será a alocação mais rentável e segura a que você terá acesso nos próximos 12 meses. Caso contrário, nós trabalhamos de graça.**

---

### ESTRUTURA MODULAR EM 10 BLOCOS

#### Bloco 1 — Abertura e Declaração de Ruptura
Existe uma diferença gritante entre um discurso publicitário que promete mundos e fundos e um compromisso financeiro formal, assumido por escrito e com penalidade direta para quem recomenda. O que estou colocando na mesa hoje não é apenas uma assinatura: é uma proposta fiduciária irrecusável para proteger e rentabilizar o seu dinheiro.

#### Bloco 2 — O Problema do Investidor no Cenário Atual
Inflação corroendo o poder de compra, crise fiscal, volatilidade nos mercados e gerentes de banco oferecendo produtos que mal cobrem os custos de administração. A maioria das pessoas tenta se defender aplicando em fundos DI comuns ou poupança, sem perceber que estão perdendo dinheiro em termos reais mês após mês.

#### Bloco 3 — A Nova Tese: Preservação Antes da Multiplicação
Você não precisa escolher entre a mediocridade das aplicações de varejo e a roleta-russa de apostas arriscadas na Bolsa. Existe uma terceira via: estruturar uma carteira balanceada onde a maior parte do capital está plenamente blindada em ativos conservadores, enquanto uma fatia pontual é reservada para capturar multiplicações exponenciais.

#### Bloco 4 — O Mecanismo Único: Método TBK®
Desenvolvido ao longo de mais de 10 anos, nosso método reúne o que há de mais consistente na história dos investimentos mundiais:
- **Value Investing (Warren Buffett):** Aquisição de valor substancial a preços depreciados.
- **Finanças Comportamentais (Daniel Kahneman):** Proteção contra impulsos emocionais e pânico do mercado.
- **Antifragilidade (Nassim Taleb):** Capacidade de se beneficiar da volatilidade e resistir a choques severos.

#### Bloco 5 — Prova Empírica com Abertura das Contas
No acumulado de 2015, enquanto o Ibovespa amargava perdas de -9,77%, a **Carteira Empiricus** entregou rentabilidade de **+22,9%**, o equivalente a **192% do CDI** no mesmo período. Desde a sua concepção, acumula **+35,52% (161% do CDI)** — mantendo rigorosamente um perfil de risco conservador. *(Retornos passados não garantem rentabilidade futura).*

#### Bloco 6 — Autoridade e Skin in the Game
Felipe Miranda é economista pela USP, mestre em Finanças pela FGV, ex-Deutsche Bank e estrategista-chefe da Empiricus, que antecipou integralmente a crise brasileira na tese 'O Fim do Brasil'. Mais importante do que seu currículo: **100% do patrimônio pessoal de Felipe está alocado exatamente na mesma proporção recomendada na Carteira.**

#### Bloco 7 — Quebra de Objeções (Complexidade e Tempo)
Você não precisa ser especialista em finanças nem passar horas decifrando balanços. A equipe mastiga toda a alocação em percentuais simples: quanto ter em renda fixa, dólar, ações e títulos públicos. Mudou o cenário? Você recebe um relatório semanal avisando o que ajustar para continuar dormindo tranquilo.

#### Bloco 8 — Oferta e Empilhamento de Valor
Ao garantir sua vaga na **Carteira Empiricus**, você destrava imediatamente:
1. **Relatório Mensal de Abertura:** A recomendação completa de alocação de ativos.
2. **Relatório Semanal de Acompanhamento:** Monitoramento contínuo de riscos e oportunidades.
3. **Vídeos Mensais Exclusivos com Felipe Miranda:** Explicação didática da composição do portfólio.
4. **Newsletter Diária Daily PRO:** Resumo executivo matinal dos mercados.
Tudo isso por apenas **12x de R$ 232,50** no plano anual (com **15% de desconto adicional à vista**).

#### Bloco 9 — O Duplo Mecanismo de Garantia (O Cheque)
- **Garantia de Satisfação de 20 Dias:** Acesse todo o conteúdo. Se não gostar, basta um e-mail para receber 100% do valor de volta, conforme a Cláusula de Confiança registrada em cartório.
- **Compromisso Contratual de Desempenho:** Se a Carteira Empiricus não entregar pelo menos 100% do CDI até o final de 2016, você ganha **UM ANO INTEIRO de qualquer serviço Essencial da casa totalmente DE GRAÇA**.

#### Bloco 10 — Chamada para Ação (CTA)
A oferta promocional e a condição inédita do compromisso são válidas apenas até a meia-noite da próxima sexta-feira.
👉 **Clique no link abaixo, emita o seu convite e garanta a melhor alocação para o seu patrimônio.**"""

# Derivado 4: Letter (3843)
letter_body = """# ARQUITETURA DE OFERTA DE ALOCAÇÃO PATRIMONIAL E DUPLO MECANISMO DE GARANTIA
**Item Derivado de Estudo — Estudo 51 / Carta 23 (Felipe Miranda / Carteira Empiricus)**
*Framework Completo de Copywriting para Venda de Consultorias de Alocação, Gestão Patrimonial e Assinaturas High-Ticket*

---

### ANATOMIA ESTRUTURAL DA CARTA DE VENDAS MODELAR

```
1. HEADLINE DE APOSTA PESSOAL ("Esta será a solução mais rentável... ou trabalho de graça")
2. ARTEFATO VISUAL DE COMPROMISSO (O Cheque preenchido nominalmente)
3. REDUÇÃO DE RISCO COGNITIVO: O DILEMA DAS DUAS ALTERNATIVAS VENCEDORAS
4. ANTAGONISTA REAL: A INEFICIÊNCIA DOS PRODUTOS CONVENCIONAIS DE BANCO
5. TESE FILOSÓFICA: PRESERVAÇÃO ANTES DA EXPANSÃO (A Blindagem)
6. ABERTURA TOTAL DE RESULTADOS COM CONTEXTO E LIMITAÇÕES
7. DEPOIMENTOS DE ASSINANTES (Resultado, Lucidez, Praticidade, Custo-Benefício)
8. O MÉTODO PROPRIETÁRIO (TBK®: Tradição Intelectual + Antifragilidade)
9. CURRÍCULO E ANTECIPAÇÃO DE CRISES (USP, FGV, Fim do Brasil)
10. SKIN IN THE GAME: TODAS AS MINHAS ECONOMIAS ESTÃO AQUI
11. APRESENTAÇÃO FORMAL DA OFERTA (Carteira Empiricus como Personal Advisor)
12. STACK DOS 4 ENTREGÁVEIS DE ACOMPANHAMENTO REVOLUCIONÁRIO
13. ANCORAGEM DE PREÇO (R$ 4.068 por R$ 2.790 — Economia de R$ 1.278)
14. DUPLA GARANTIA: DEGUSTAÇÃO INCONDICIONAL (20 Dias) + CLÁUSULA DE RETORNO (Meta de CDI)
15. ESCASSEZ TEMPORAL COM PRAZO FATAL (Sexta-feira à meia-noite)
16. CLÁUSULA DE CONFIANÇA REGISTRADA EM CARTÓRIO
17. AVISO LEGAL RIGOROSO E INSTITUCIONAL
```

---

### MODELO DE APLICAÇÃO: CONSULTORIA DE ALOCAÇÃO DE RECURSOS CORPORATIVOS (B2B)

#### 1. Abertura e Apresentação do Artefato
*"Não peço que você tome uma decisão com base em apresentações bonitas de slides ou promessas de mercado. Se o nosso planejamento operacional não gerar para a sua empresa uma economia líquida superior aos honorários cobrados, nosso próximo ciclo de consultoria será executado sem nenhum custo para a sua organização."*

#### 2. O Diagnóstico: O Custo Invisível da Fragmentação
Mostre ao decisor que sua empresa perde dinheiro não por falta de esforço, mas por fragmentação de decisões: compras atuando de um lado, marketing gastando de outro e finanças operando no escuro. Isso equivale ao investidor comum espalhando capital em produtos bancários ineficientes.

#### 3. O Mecanismo em 3 Forças
Apresente uma metodologia que equilibre:
- *Eficiência de Custos:* Eliminação de gorduras operacionais imediatas.
- *Gestão Comportamental:* Alinhamento de incentivos entre as lideranças da empresa.
- *Antifragilidade Estrutural:* Processos preparados para suportar crises setoriais sem interrupção de fluxo de caixa.

#### 4. A Engenharia da Dupla Garantia
- **Garantia 1 (Experimentação Segura):** 30 dias para avaliar o diagnóstico inicial. Se a metodologia não se mostrar viável, o contrato é rescindido com reembolso integral dos valores adiantados.
- **Garantia 2 (Meta de Entrega Contratual):** Se os marcos de otimização estabelecidos em conjunto não forem atingidos em 12 meses, a equipe continua prestando suporte mensal gratuito até que a meta seja plenamente cumprida.

Essa estrutura neutraliza as principais objeções de comitês de compras e diretores financeiros, permitindo que serviços premium fechem contratos de longo prazo com alta conversão."""

# Derivado 5: Script (3844)
script_body = """# LINHA EDITORIAL EM 8 PILARES, MATRIZ DE 24 PAUTAS E ROTEIRO AUDIOVISUAL DE VENDAS
**Item Derivado de Estudo — Estudo 51 / Carta 23 (Felipe Miranda / Carteira Empiricus)**
*Planejamento de Conteúdo e Script de Vídeo de Conversão de Alto Impacto*

---

### MATRIZ EDITORIAL EM 8 PILARES ESTRATÉGICOS

1. **Pilar 1 — Preservação e Prioridades:** Educar o público sobre a importância de proteger o capital acumulado contra a inflação antes de buscar riscos desnecessários.
2. **Pilar 2 — Método e Arquitetura:** Detalhar a integração entre Value Investing, Finanças Comportamentais e Antifragilidade.
3. **Pilar 3 — Provas e Transparência Radical:** Apresentar a evolução histórica das recomendações, abrindo as contas com honestidade.
4. **Pilar 4 — Anticonsenso Responsável:** Questionar os produtos tradicionais de bancos e corretoras com argumentos técnicos e números comparativos.
5. **Pilar 5 — Autoridade e Bastidores do Especialista:** Compartilhar o dia a dia do estrategista, sua formação, debates de equipe e leituras de mercado.
6. **Pilar 6 — Acompanhamento e Execução Prática:** Demonstrar como é simples colocar a carteira em prática e o alívio de ter um especialista monitorando o cenário.
7. **Pilar 7 — Oferta e Entregáveis:** Descrever os relatórios mensais, semanais, vídeos e canais de atualização diária.
8. **Pilar 8 — Compromisso e Risco Reverso:** Explicar a mecânica da garantia dupla (reembolso em 20 dias e serviço grátis caso não supere a meta).

---

### CALENDÁRIO EDITORIAL — 24 DIAS ÚTEIS DE PUBLICAÇÃO

| Dia | Pilar | Tema / Título do Conteúdo | Formato Sugerido |
| :--- | :--- | :--- | :--- |
| **D1** | Preservação | *Por que a primeira regra para enriquecer é não perder dinheiro.* | Carrossel Educativo |
| **D2** | Anticonsenso | *O que o seu gerente de banco não te conta sobre os fundos DI.* | Vídeo Curto / Reels |
| **D3** | Método | *A fórmula de 3 forças: Buffett, Kahneman e Taleb em um só portfólio.* | Post em Diagrama |
| **D4** | Provas | *Como superamos o CDI em quase 200% em meio à recessão.* | Gráfico Comentado |
| **D5** | Bastidores | *O que significa ter 'Skin in the Game' no mercado financeiro.* | Artigo de Opinião |
| **D6** | Execução | *Quanto tempo você realmente precisa dedicar para cuidar dos seus investimentos?* | Carrossel Tutorial |
| **D7** | Oferta | *Por dentro da Carteira: conheça os 4 entregáveis de acompanhamento.* | Vídeo Tour / Demonstração |
| **D8** | Compromisso | *Por que assumi um compromisso por escrito de trabalhar de graça se errar.* | Vídeo Manifesto / Depoimento |
| **D9** | Preservação | *A diferença crítica entre retorno nominal e poder de compra real.* | Infográfico Comparativo |
| **D10** | Anticonsenso | *Poupança no Brasil: como a falsa sensação de segurança destrói seu futuro.* | Post Provocativo |
| **D11** | Método | *Antifragilidade na prática: como fazer a volatilidade trabalhar a seu favor.* | Carrossel Conceitual |
| **D12** | Provas | *Estudo de caso real: a recuperação da carteira após períodos difíceis.* | Relatório de Desempenho |
| **D13** | Bastidores | *Por que antecipamos a crise de 2014 na tese do 'Fim do Brasil'.* | Thread / Post Histórico |
| **D14** | Execução | *A rotina do investidor sereno: como dormir tranquilo em semanas de caos.* | Reflexão Pessoal |
| **D15** | Oferta | *Como o Daily PRO organiza as notícias essenciais antes do mercado abrir.* | Bastidores em Stories |
| **D16** | Compromisso | *Cláusula de Confiança em cartório: como funciona a garantia de 20 dias.* | Post de Transparência |
| **D17** | Preservação | *A ilusão de tentar adivinhar a próxima ação que vai multiplicar 10x.* | Carrossel de Quebra de Crença |
| **D18** | Anticonsenso | *Taxas abusivas de administração: o ralo invisível do seu patrimônio.* | Tabela Comparativa |
| **D19** | Método | *O viés comportamental que faz 90% dos investidores venderem no fundo.* | Aula Curta / Vídeo |
| **D20** | Provas | *Depoimentos reais: o que mudou na vida de quem segue a Carteira.* | Post de Prova Social |
| **D21** | Execução | *Checklist mensal de rebalanceamento de ativos em 15 minutos.* | Download / Isca Digital |
| **D22** | Bastidores | *Mesa de análise: como decidimos a porcentagem exata de cada ativo.* | Foto de Bastidor + Copy |
| **D23** | Oferta | *Condição especial de fim de ano com 31% de desconto.* | Apresentação de Oferta |
| **D24** | Compromisso | *Últimas horas da aposta de 100% do CDI: feche seu ano blindado.* | Convite com Prazo Fatal |

---

### ROTEIRO AUDIOVISUAL COMPLETO PARA GRAVAÇÃO (VÍDEO DE VENDAS / APRESENTAÇÃO)

**[CENA 1 — PLANO MÉDIO / ESPECIALISTA EM SUA MESA DE TRABALHO]**
- *Cenário:* Escritório com livros de economia ao fundo, relatórios impressos organizados e iluminação quente e austera.
- *Especialista (segurando um documento com seriedade):*
  "Esta será a decisão financeira mais rentável e segura que você tomará nos próximos doze meses.
  E caso eu não consiga entregar exatamente o que estou prometendo aqui, eu me comprometo a prestar os meus serviços inteiramente de graça."

**[CENA 2 — PLANO FECHADO / DRAMATIZAÇÃO DO CHEQUE]**
- *Especialista:*
  "Eu sei que isso soa radical. Ninguém no mercado financeiro tem coragem de assumir uma postura dessas. Os bancos lucram cobrando taxas mesmo quando você perde dinheiro. Os consultores tradicionais se escondem atrás de cláusulas confusas.
  Eu prefiro a via da transparência absoluta. Por isso, estou assinando simbolicamente um compromisso direto com você: ou a Carteira Empiricus supera 100% do CDI até o final de 2016, ou você terá um ano de qualquer outro serviço essencial da nossa empresa totalmente de graça."

**[CENA 3 — A TESE DA PRESERVAÇÃO E O MÉTODO TBK®]**
- *Especialista:*
  "O momento econômico do país é delicado. Vemos inflação alta, recessão e volatilidade generalizada. Em tempos assim, o investidor inteligente não busca aventuras; busca blindagem patrimonial.
  Ao longo de dez anos desenvolvi o Método TBK®. Nós unimos a busca por valor de Warren Buffett, o entendimento dos erros humanos de Daniel Kahneman e a antifragilidade de Nassim Taleb. A maior parte do seu dinheiro fica em ativos ultra-seguros, protegidos da inflação. E uma pequena fatia fica posicionada para capturar grandes multiplicações."

**[CENA 4 — ABERTURA DE CONTAS E 'SKIN IN THE GAME']**
- *Especialista:*
  "Não é uma promessa teórica. No ano de 2015, enquanto a Bolsa derretia quase 10%, a Carteira Empiricus avançou +22,9%, o que representa quase o dobro do CDI.
  E tem mais: rigorosamente todas as minhas economias pessoais estão alocadas exatamente da mesma forma. Seus ganhos são meus ganhos; seus riscos são meus riscos."

**[CENA 5 — OFERTA, DUPLA GARANTIA E ENCERRAMENTO]**
- *Especialista:*
  "Você terá acesso ao relatório mensal com todas as porcentagens de alocação, monitoramento semanal para não perder noites de sono, vídeos explicativos gravados por mim e o resumo matinal do mercado.
  Tudo isso com um valor promocional exclusivo e duas garantias de ferro: 20 dias para experimentar tudo com reembolso integral, e o compromisso contratual de entrega frente ao CDI.
  A decisão racional está em suas mãos. Toque no botão abaixo e comece agora mesmo."
- *(Grafismo final com resumo das entregas, selo registrado em cartório e contagem regressiva para a sexta-feira).*"""

derivatives_data = [
    (3840, "hook", "Ganchos & Linhas Argumentativas: O Cheque, Compromisso Fiduciário e Preservação de Capital",
     "Coleção estruturada de 5 ganchos estratégicos com formulações de copy, níveis de consciência, emoções primárias e variações para campanhas de performance B2B e B2C.", hook_body),
    (3841, "carousel", "Carrossel Estratégico de 12 Slides: Por Que Você Não Deve Comprar Apenas uma Promessa",
     "Roteiro visual slide a slide (1 a 12) com direção de arte, paleta institucional, desmistificação de bancos convencionais e copy de conversão para redes sociais.", carousel_body),
    (3842, "ad", "Template de Anúncio de Resposta Direta: Método, Prova e Compromisso Mensurável",
     "Script modular de 10 blocos de alta conversão para tráfego pago (Meta Ads, Google, YouTube), explorando autoridade, transparência de resultados e risco reverso duplo.", ad_body),
    (3843, "letter", "Arquitetura de Oferta de Alocação Patrimonial e Duplo Mecanismo de Garantia",
     "Framework de carta de vendas com 17 seções persuasivas, modelando o ecossistema fechado de alocação, blindagem contra inflação e garantia condicional de performance.", letter_body),
    (3844, "script", "Linha Editorial em 8 Pilares, Matriz de 24 Pautas e Roteiro Audiovisual de Vendas",
     "Planejamento editorial de 24 dias úteis distribuídos em 8 pilares e roteiro audiovisual completo de vídeo de vendas/manifesto institucional com rubricas de cena e teleprompter.", script_body),
]

for d_id, d_type, d_title, d_desc, d_body in derivatives_data:
    d_tags = [
        "Empiricus", "Felipe Miranda", "O Cheque", "Carteira Empiricus", 
        "Derivado", d_type.capitalize(), "Copywriting", "Direct Response"
    ]
    d_metadata = {
        "parent_item_id": 3530,
        "study_id": 54,
        "derivative_type": d_type,
        "source_letter": "Carta 23 — O Cheque (Felipe Miranda / Carteira Empiricus)",
        "source_study": "Estudo 51"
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
        ) VALUES (%s, NULL, %s, %s, %s, %s, 'Derivado', %s, 'Orion Copywriting Studio / Felipe Miranda', TRUE, NOW(), NOW(), %s);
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
print("\nAll Database Operations for Study 51 Completed Successfully!")
