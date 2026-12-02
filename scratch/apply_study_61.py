import os
import json
import psycopg2
from dotenv import load_dotenv

load_dotenv()
db_url = os.environ.get('DATABASE_URL')

# 1. Read clean text of Carta 34
with open('scratch/carta_34_clean.txt', 'r', encoding='utf-8') as f:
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

# 2. Update library_items ID 3548
primary_title = "Empiricus: Não Pague a Próxima Parcela do Seu Financiamento — Tática Combinada da Rentabilidade Adicional (T.C.R.A.)"
primary_desc = (
    "Campanha clássica de resposta direta da Empiricus (27 páginas) apresentando a Tática Combinada da Rentabilidade Adicional (T.C.R.A.). "
    "A narrativa ataca frontalmente o maior peso do orçamento das famílias brasileiras (financiamentos imobiliários, carnês de carro, boletos de terreno e consórcios), "
    "prometendo uma estratégia para liquidar essas parcelas sem usar R$ 1 do salário. O mecanismo proprietário combina a carteira de ações pagadoras de dividendos "
    "(Vacas Leiteiras) com fundos imobiliários (FIIs), utilizando o exemplo contábil de Matheus (R$ 3.040 de parcelas), a comparação de calendários de fluxo de caixa "
    "e o Desafio 365 (garantia condicional de pagar a parcela de até 30% da renda ou devolução da assinatura + 2 anos de acesso grátis) ancorado no baixo custo de 12x de R$ 12,90."
)

primary_tags = [
    "Empiricus",
    "TCRA",
    "T.C.R.A.",
    "Financiamento",
    "Dividendos",
    "Fundos Imobiliários",
    "FIIs",
    "Vacas Leiteiras",
    "Desafio 365",
    "Copywriting",
    "Direct Response"
]

primary_metadata = {
    "study_id": 64,
    "source_file": "4. Não pague a próxima parcela do seu financiamento.pdf",
    "pages": 27,
    "product": "Tática Combinada da Rentabilidade Adicional (T.C.R.A.) / Vacas Leiteiras + Fundos Imobiliários",
    "expert": "Sergio Oba, Daniel Malheiros",
    "original_author": "Empiricus",
    "niche": "Finanças / Investimentos / Renda Passiva e Dividendos",
    "category": "Carta de Vendas",
    "item_type": "letter",
    "awareness_level": "Problem / Solution Aware",
    "framework": "Debt-to-Cashflow Translation, Calendar Demonstration & Conditional Challenge",
    "primary_emotion": "Alívio Financeiro / Esperança / Aversão à Dívida",
    "big_idea": "Você não precisa depender exclusivamente do seu salário para arcar com as prestações pesadas do financiamento da sua casa ou do seu carro: ao direcionar aportes para uma carteira combinada de ações pagadoras de dividendos e fundos imobiliários (T.C.R.A.), o fluxo de proventos pode assumir essas parcelas mensais, liberando seu salário para viver melhor.",
    "unique_mechanism": "Tática Combinada da Rentabilidade Adicional (T.C.R.A.) — Alocação coordenada entre ações geradoras de dividendos (Vacas Leiteiras) e cotas de Fundos Imobiliários (FIIs) para gerar depósitos mensais sincronizados com o calendário de vencimentos de despesas recorrentes.",
    "hook": "Você tem algum financiamento? Não pague nenhuma dessas parcelas antes de ler o que vou mostrar aqui / Liquide suas prestações sem usar 1 real do seu salário.",
    "pricing": {
        "entry_fee": "12x de R$ 12,90 (R$ 154,80 no ano)",
        "regular_reference": "R$ 924,00 em produtos agregados"
    },
    "guarantees": [
        "Cláusula de Confiança de 20 dias com 100% de reembolso",
        "Desafio 365: gere lucros para pagar sua conta escolhida (até 30% da renda) em 12 meses ou receba o valor da assinatura de volta + 2 anos grátis"
    ],
    "deliverables": [
        "Acesso anual irrestrito à série Vacas Leiteiras",
        "Acesso anual irrestrito à série Fundos Imobiliários",
        "E-book Criando Riqueza (Olivia Alonso, 144 págs)",
        "Curso em vídeo FinanceiraMENTE (4 aulas exclusivas)"
    ]
}

cur.execute("""
    UPDATE library_items
    SET title = %s,
        description = %s,
        body_text = %s,
        category = 'Carta de Vendas',
        tags = %s,
        original_author = 'Empiricus',
        item_type = 'letter',
        is_active = TRUE,
        updated_at = NOW(),
        metadata_json = %s
    WHERE id = 3548;
""", (
    primary_title,
    primary_desc,
    mod1_text,
    json.dumps(primary_tags, ensure_ascii=False),
    json.dumps(primary_metadata, ensure_ascii=False)
))
print("Updated library_items ID 3548 successfully!")

# 3. Insert Study ID 64
study_title = "Estudo 61 — Empiricus: Não Pague a Próxima Parcela do Seu Financiamento — T.C.R.A., Tradução de Dívida em Fluxo de Caixa e o Desafio 365"

key_takeaways = [
    "Tradução da Dor em Benefício Concreto: Em vez de vender 'investimentos' ou 'dividend yield', a cópia ataca uma conta exata que o leitor já odeia pagar todo mês (parcela da casa, carro ou terreno), tornando o benefício imediatamente tangível.",
    "Contraste Visual de Calendários Financeiros: A oposição entre o 'Calendário Sem T.C.R.A.' (onde 90% do salário é drenado) e o 'Calendário Com T.C.R.A.' (onde proventos cobrem as despesas no meio do mês) materializa a transformação na rotina do leitor.",
    "Auditoria da Confusão Entre Rentabilidade Total e Proventos: A promessa histórica confunde rentabilidade acumulada (+31%) com renda distribuída líquida em dinheiro, revelando a necessidade de rigor analítico ao modelar fluxos de dividendos.",
    "Arquitetura do Desafio 365 Como Redutor de Risco: A garantia condicional (escolher 1 despesa de até 30% da renda e prometer reembolso + 2 anos grátis se a meta não for atingida) cria uma assimetria psicológica poderosa com escassez de 500 vagas.",
    "Empilhamento de Duas Séries em Low-Ticket: A fusão de Vacas Leiteiras (ações) e Fundos Imobiliários por 12x de R$ 12,90 (comparado a Netflix e Spotify) posiciona a assinatura como um produto de entrada irresistível."
]

actionable_steps = [
    "Ancorar a Transformação em Despesas Recorrentes Conhecidas: Ao vender produtos financeiros ou de eficiência operacional, mostre qual boleto ou custo fixo específico o método se propõe a neutralizar.",
    "Utilizar a Comparação Visual de Calendários de Fluxo de Caixa: Demonstre graficamente a substituição de retiradas de salário por depósitos de proventos para tornar a proposta intuitiva para o leigo.",
    "Separar Proventos em Dinheiro de Retorno Total do Portfólio: Nunca prometa que valorização de cota paga contas de mercado sem venda do ativo; modele cálculos exclusivamente sobre dividend yield líquido.",
    "Estruturar Desafios Condicionais com Parâmetros Claros: Ao lançar garantias estendidas de 1 ano, estabeleça limites percentuais rígidos (como o teto de 30% da renda) e canais de registro prévio por e-mail.",
    "Desarmar a Objeção de Custódia Explicando a Titularidade: Deixe 100% explícito que a empresa fornece apenas recomendações de inteligência e que o dinheiro investido permanece na conta do próprio cliente.",
    "Empilhar Múltiplas Soluções em Preço de Entrada: Combine verticais complementares em um pacote único com valor ancorado alto e preço mensal inferior ao de serviços de streaming."
]

framework_breakdown = {
    "hook": "Você tem algum financiamento? Não pague nenhuma dessas parcelas antes de ler o que vou mostrar aqui.",
    "pain_points": "Prestação da casa, carnê do carro, boleto do terreno ou consórcio drenando 90% do salário.",
    "mechanism": "Tática Combinada da Rentabilidade Adicional (T.C.R.A.) — Ações de dividendos (Vacas Leiteiras) + Fundos Imobiliários.",
    "proof_cases": "Márcio (apartamento e decoração), Giovanna (carro melhor), José (terreno e construção), Matheus (planilha de despesas).",
    "calendar_contrast": "Calendário Sem T.C.R.A. (salário drenado) vs. Calendário Com T.C.R.A. (proventos cobrindo despesas).",
    "offer_stack": "Série Vacas Leiteiras (R$ 192) + Série Fundos Imobiliários (R$ 192) + E-book Criando Riqueza + Curso FinanceiraMENTE (R$ 500) por 12x R$ 12,90.",
    "guarantees": "Cláusula de Confiança de 20 dias + Desafio 365 com 500 vagas limitadas."
}

target_niches = [
    "Casas de Análise e Portais de Educação Financeira Focados em Renda Passiva e Proventos",
    "Plataformas de Planejamento Patrimonial, Gestão de Orçamento Familiar e Desendividamento",
    "Consultorias de Eficiência Operacional e Gestão de Custos Recorrentes para Pequenas Empresas",
    "Produtos de Entrada (Front-Ends de Baixo Ticket) em Finanças, Negócios e Desenvolvimento Pessoal",
    "Comunidades de Investimento em Fundos Imobiliários e Ações de Dividendos"
]

study_metadata = {
    "study_number": 61,
    "letter_number": 34,
    "library_item_id": 3548,
    "author": "Empiricus",
    "product": "T.C.R.A. / Vacas Leiteiras + Fundos Imobiliários",
    "pages": 27,
    "framework": "Debt-to-Cashflow Translation, Calendar Demonstration & Conditional Challenge",
    "source_pdf": "4. Não pague a próxima parcela do seu financiamento.pdf"
}

cur.execute("DELETE FROM library_item_studies WHERE id = 64;")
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
    64,
    3548,
    study_title,
    mod2_text,
    mod3_text,
    json.dumps(key_takeaways, ensure_ascii=False),
    json.dumps(actionable_steps, ensure_ascii=False),
    json.dumps(framework_breakdown, ensure_ascii=False),
    json.dumps(target_niches, ensure_ascii=False),
    json.dumps(study_metadata, ensure_ascii=False)
))
print("Inserted library_item_studies ID 64 successfully!")

# 4. Insert 5 Derivatives (IDs 3890..3894)
cur.execute("DELETE FROM library_items WHERE id BETWEEN 3890 AND 3894;")

# Derivado 1: Hook (3890)
hook_body = """# GANCHOS & LINHAS ARGUMENTATIVAS: A CONTA CONCRETA, O CALENDÁRIO DE CAIXA E O DESAFIO DA PARCELA
**Item Derivado de Estudo — Estudo 61 / Carta 34 (Empiricus / T.C.R.A. — Financiamento)**
*Diretrizes e Variações de Abertura Persuasiva para Tráfego Direto, Reels/Shorts e E-mails de Aquisição*

---

### VISÃO GERAL DO FRAMEWORK
A Carta 34 opera sobre um mecanismo mestre de conexão emocional: em vez de falar abstratamente sobre rentabilidade, juros compostos ou dividend yield, ela **ataca a dor financeira mais pesada e visível do mês** — as parcelas de financiamento da casa própria, do carro, do terreno ou do consórcio. A promessa é transformar essa despesa fixa em uma meta tangível de fluxo de caixa gerado por uma carteira combinada de ações e fundos imobiliários. Os ganchos abaixo adaptam esses conceitos com precisão e responsabilidade.

---

### GANCHO 1 — A Conta Concreta (A Dor do Boleto Recorrente)
- **Headline / Hook:** *"Você tem algum financiamento ativo hoje? Seja a parcela do apartamento, o carnê do carro ou o boleto de um terreno... não pague a próxima parcela antes de entender como o mercado financeiro pode começar a assumir esse boleto por você."*
- **Mecanismo Subjacente:** Conexão direta com uma dívida existente do prospect; suspensão de ação imediata para gerar curiosidade irresistível.
- **Nível de Consciência:** Consciência de Problema (Problem Aware).
- **Emoção Primária:** Alívio imediato da sensação de aprisionamento financeiro e curiosidade prática.
- **Aplicação Prática:** Séries de dividendos, cursos de planejamento patrimonial e consultorias de finanças pessoais.
- **Variação para Redes Sociais:** *"Quanto do seu salário sobra no dia 10 do mês depois que você paga a parcela da casa e do carro? Se você se sente trabalhando apenas para pagar boleto de banco, veja o que acontece quando você troca o modelo tradicional pela tática combinada de proventos."*

---

### GANCHO 2 — O Reenquadramento da Parcela Como Meta de Caixa
- **Headline / Hook:** *"Em vez de passar os próximos 30 anos sofrendo para pagar as prestações do seu imóvel com o dinheiro suado do seu trabalho, que tal transformar o valor dessa parcela na sua primeira meta de renda passiva?"*
- **Mecanismo Subjacente:** Reenquadramento psicológico: a dívida deixa de ser um fardo paralisante e vira uma meta quantitativa de ativos geradores de fluxo.
- **Nível de Consciência:** Consciência de Solução (Solution Aware).
- **Emoção Primária:** Esperança estratégica, empoderamento e clareza de direção.
- **Aplicação Prática:** Educação financeira, carteiras recomendadas de FIIs e planejamento de aposentadoria.

---

### GANCHO 3 — O Contraste Visual de Calendários
- **Headline / Hook:** *"Olhe para o seu extrato bancário: no dia 5 você recebe o salário e até o dia 10 ele praticamente desaparece pagando contas. Agora imagine um calendário onde nos dias 3, 4 e 9 pingam depósitos de dividendos programados para cobrir exatamente esses boletos."*
- **Mecanismo Subjacente:** Visualização do fluxo de caixa como um jogo de entradas sincronizadas, quebrando a dependência de uma única fonte de receita.
- **Nível de Consciência:** Consciência de Solução / Produto.
- **Emoção Primária:** Desejo de ordem financeira e alívio do estresse do fim do mês.
- **Aplicação Prática:** Softwares de controle de proventos, relatórios de alocação e assinaturas de research.

---

### GANCHO 4 — O Mito de Que Viver de Renda É Só Para Milionários
- **Headline / Hook:** *"Disseram a você que viver de dividendos é algo exclusivo para quem já tem milhões guardados na conta. Mas você sabia que direcionar apenas 20% do que você ganha para os ativos certos pode criar uma fonte de renda capaz de bancar despesas essenciais em poucos anos?"*
- **Mecanismo Subjacente:** Eliminação da objeção de falta de patrimônio e apresentação da disciplina de aportes regulares.
- **Nível de Consciência:** Inconsciente / Consciência de Problema.
- **Emoção Primária:** Democratização do acesso e quebra de crença limitante.
- **Aplicação Prática:** Produtos de entrada para leigos, comunidades de investidores iniciantes e e-books.

---

### GANCHO 5 — O Desafio da Parcela (A Garantia de Risco Zero)
- **Headline / Hook:** *"Escolha uma única conta recorrente da sua casa que não ultrapasse 30% da sua renda. Se a nossa estratégia não gerar lucros suficientes para cobrir esse boleto em até 12 meses, nós devolvemos o valor da sua assinatura e você ganha mais 2 anos de acesso de graça."*
- **Mecanismo Subjacente:** Reversão total de risco comercial por meio de um desafio público condicional com benefício assimétrico.
- **Nível de Consciência:** Mais Consciente (Most Aware).
- **Emoção Primária:** Confiança absoluta na autoridade da equipe e percepção de oportunidade imperdível."""

# Derivado 2: Carousel (3891)
carousel_body = """# CARROSSEL ESTRATÉGICO DE 12 SLIDES: SUA DESPESA PODE VIRAR UMA META DE FLUXO DE CAIXA
**Item Derivado de Estudo — Estudo 61 / Carta 34 (Empiricus / T.C.R.A. — Financiamento)**
*Roteiro Visual Completo para Redes Sociais (Instagram / LinkedIn / Threads)*

---

### SLIDE 1 — CAPA (Gancho Visual & Quebra de Padrão)
- **Texto Principal:** E se a sua próxima meta não fosse apenas quitar uma parcela, mas criar uma renda para pagar ela por você?
- **Subtítulo:** Como transformar o boleto mais pesado do seu mês no seu maior acelerador de patrimônio.
- **Elemento Visual:** Imagem dividida ao meio: de um lado um carnê de financiamento pesado com carimbo vermelho de 'A Pagar'; do outro lado notificações de celular com depósitos verdes de dividendos cobrindo a conta.

---

### SLIDE 2 — A ROTINA DO SALÁRIO QUE DESAPARECE
- **Texto Principal:** O ciclo vicioso do dia 5 ao dia 10.
- **Corpo:** O salário cai na conta na sexta-feira. Na segunda-feira seguinte, saem a prestação da casa, o financiamento do carro, a escola das crianças e as contas básicas. O que sobra para você viver o resto do mês? Muitas vezes, menos de 10%.
- **Elemento Visual:** Calendário mensal com barras vermelhas consumindo 90% dos dias logo na primeira semana.

---

### SLIDE 3 — O IMPACTO DO FINANCIAMENTO LONGO
- **Texto Principal:** 30 ou 35 anos pagando juros para o banco.
- **Corpo:** Um financiamento imobiliário comum de R$ 300 mil pode fazer você devolver mais de R$ 800 mil para o banco ao longo das décadas. É uma fatia gigantesca da sua vida de trabalho entregue a uma instituição financeira.
- **Elemento Visual:** Linha do tempo longa de 35 anos com ícone de correntes e calculadora bancária.

---

### SLIDE 4 — O REENQUADRAMENTO: DO TRABALHO PARA O CAPITAL
- **Texto Principal:** E se o seu dinheiro começasse a trabalhar no seu lugar?
- **Corpo:** Você não precisa necessariamente se matar de fazer horas extras ou arrumar um segundo emprego exaustivo. Você precisa fazer com que parte do que você poupa gere uma fonte secundária de caixa: a renda dos investimentos.
- **Elemento Visual:** Ilustração conceitual de uma árvore de moedas crescendo ao lado de uma mesa de trabalho.

---

### SLIDE 5 — O QUE É O MÉTODO T.C.R.A.?
- **Texto Principal:** Tática Combinada da Rentabilidade Adicional.
- **Corpo:** É a união estratégica de duas classes de ativos geradores de renda:
  1. Ações de empresas sólidas que distribuem parte de seus lucros em dividendos.
  2. Fundos Imobiliários (FIIs) que distribuem aluguéis mensais isentos de IR.
- **Elemento Visual:** Diagrama com dois pilares convergindo para uma conta central de proventos: [Ações de Dividendos] + [Fundos Imobiliários] -> [Fluxo de Caixa Mensal].

---

### SLIDE 6 — O CALENDÁRIO COM T.C.R.A. NA PRÁTICA
- **Texto Principal:** Sincronizando recebimentos com vencimentos.
- **Corpo:** Em vez de depender apenas de um dia de pagamento no mês, sua carteira passa a depositar proventos ao longo das semanas:
  • Dia 3: Dividendos de empresas de energia;
  • Dia 9: Proventos de FIIs de galpões e shoppings;
  • Dia 15: Juros sobre capital próprio de bancos.
- **Elemento Visual:** Calendário interativo mostrando datas intercaladas com ícones verdes de dinheiro entrando.

---

### SLIDE 7 — O EXEMPLO REAL: O CASO MATHEUS
- **Texto Principal:** Como Matheus reorganizou R$ 3.040 de parcelas:
- **Corpo:**
  • Financiamento do apartamento: R$ 2.340/mês.
  • Financiamento do carro: R$ 700/mês.
  Ao construir uma carteira focada em proventos com aportes consistentes, o fluxo de dividendos começou a cobrir essas despesas, liberando o salário integralmente para a família.
- **Elemento Visual:** Tabela contábil antes e depois com os financiamentos riscados e sobra mensal multiplicada.

---

### SLIDE 8 — A REGRA DA DISCIPLINA: APORTES CONSTANTES
- **Texto Principal:** Não existe mágica: existe método e tempo.
- **Corpo:** Começando do zero, quem aloca 20% da sua renda mensal de forma disciplinada em ativos de alta geração de caixa cria o chamado 'efeito bola de neve': os proventos recebidos são reinvestidos para comprar mais cotas, que pagam mais dividendos.
- **Elemento Visual:** Gráfico exponencial em curva ascendente mostrando o crescimento acumulado ao longo dos anos.

---

### SLIDE 9 — SEU DINHEIRO FICA SEMPRE NO SEU NOME
- **Texto Principal:** Segurança institucional absoluta.
- **Corpo:** Uma casa de análise séria não pega o seu dinheiro para investir. A Empiricus é uma publicadora de conteúdo independente: seu capital fica 100% no seu nome, na corretora ou banco da sua escolha. Você recebe as recomendações e decide o que fazer.
- **Elemento Visual:** Ícone de escudo de segurança protegendo uma conta de corretora pessoal.

---

### SLIDE 10 — O QUE VOCÊ RECEBE AO ASSINAR HOJE
- **Texto Principal:** O pacote completo para transformar sua renda:
- **Corpo:**
  • Série Vacas Leiteiras (as melhores ações de dividendos).
  • Série Fundos Imobiliários (os melhores FIIs de tijolo e papel).
  • E-book Criando Riqueza (guia para leigos de 144 págs).
  • Curso em vídeo FinanceiraMENTE (4 aulas fundamentais).
- **Elemento Visual:** Mockup de todos os relatórios digitais, e-book e telas de vídeo reunidos em um kit elegante.

---

### SLIDE 11 — O INÉDITO DESAFIO 365
- **Texto Principal:** Nós assumimos o risco com você.
- **Corpo:** Escolha uma conta da sua casa de até 30% da sua renda. Se em 12 meses a estratégia não gerar lucros suficientes para cobrir essa despesa, você recebe 100% do que pagou pela assinatura de volta E mais 2 anos de acesso grátis.
- **Elemento Visual:** Selo dourado de compromisso com o número '365' em destaque e garantia de devolução.

---

### SLIDE 12 — CTA & FECHAMENTO
- **Texto Principal:** Dê o primeiro passo para se libertar das parcelas.
- **Corpo:** Acesse o link da bio e entre para a estratégia T.C.R.A. por apenas 12x de R$ 12,90 (menos que uma assinatura de streaming).
- **Elemento Visual:** Botão de chamada para ação com indicação visual para a bio."""

# Derivado 3: Ad (3892)
ad_body = """# TEMPLATE DE ANÚNCIO DE RESPOSTA DIRETA: NÃO PAGUE O PRÓXIMO FINANCIAMENTO SEM ANTES VER ESTA ESTRATÉGIA
**Item Derivado de Estudo — Estudo 61 / Carta 34 (Empiricus / T.C.R.A. — Financiamento)**
*Copy Completa de Alta Conversão para Tráfego Pago (Meta Ads / YouTube / Google Discovery)*

---

### FICHA TÉCNICA DO ANÚNCIO
- **Formato:** Copy Long-Form para Feed e Roteiro de Vídeo Direto ao Ponto (Preço Low-Ticket: 12x de R$ 12,90)
- **Objetivo:** Assinatura Anual do Pacote T.C.R.A. (Vacas Leiteiras + Fundos Imobiliários + Bônus)
- **Público-Alvo:** Homens e mulheres de 25 a 60 anos que pagam financiamento imobiliário, prestação de carro, consórcios ou empréstimos e desejam construir renda passiva
- **Ângulo Central:** Parar de queimar o salário em parcelas fixas e construir uma carteira de proventos que banque esses boletos

---

### COPY DO ANÚNCIO (TEXTO PRINCIPAL)

**Headline do Feed:** Você tem algum financiamento de casa, carro ou consórcio? Não pague a próxima parcela antes de ler isto.

Responda com sinceridade: quanto do seu salário suado vai embora todo início de mês antes mesmo de você conseguir respirar?

Para a maioria dos brasileiros, a resposta é deprimente:
Quase 90% da renda é devorada imediatamente por:
• A prestação pesada do apartamento ou aluguel;
• O carnê do carro financiado em 48 ou 60 meses;
• O boleto do consórcio ou terreno;
• As contas básicas de água, luz, internet e escola.

Você trabalha o mês inteiro feito um condenado apenas para transferir o seu salário para a conta do banco.

Mas o que quase ninguém te ensina na faculdade ou no banco tradicional é que existe uma alternativa matemática inteligente para romper esse ciclo:

**A Tática Combinada da Rentabilidade Adicional (T.C.R.A.).**

Essa estratégia consiste em montar uma carteira focada exclusivamente em dois ativos geradores de caixa:
1. **Ações pagadoras de dividendos:** Empresas consolidadas que dividem seus lucros regularmente com você.
2. **Fundos Imobiliários (FIIs):** Cotas dos maiores imóveis do país que depositam 'aluguéis' na sua conta todo mês, livres de Imposto de Renda.

Ao sincronizar esses ativos, você cria um fluxo de depósitos caindo na sua conta ao longo de todo o mês.

E o objetivo é simples: fazer com que esses proventos comecem a pagar as suas parcelas de financiamento — sem que você precise tirar um único real do seu salário.

É exatamente o que assinantes comuns da Empiricus já estão fazendo:
• O Márcio está pagando as parcelas do apartamento e usou a sobra para decorar a casa;
• A Giovanna comprou um carro melhor pagando a prestação com os lucros;
• O José pagou o terreno e já começou a construir a casa nova.

E para provar que nós confiamos 100% no poder dessa estratégia, preparamos o **DESAFIO 365**:

Você escolhe uma conta mensal da sua casa (que represente até 30% da sua renda).
Se em até 12 meses a nossa estratégia não gerar lucros suficientes para cobrir esse boleto, você recebe **100% do valor da sua assinatura de volta E ganha mais 2 anos de acesso gratuito**.

Você não tem absolutamente nada a perder. O seu dinheiro investido fica o tempo todo no seu nome, na corretora ou banco que você preferir.

E o acesso a todo o pacote — incluindo a série Vacas Leiteiras, a série Fundos Imobiliários, o e-book Criando Riqueza e o curso em vídeo FinanceiraMENTE — custa **apenas 12 parcelas de R$ 12,90**.

É menos do que você gasta em uma assinatura de streaming para ter os melhores analistas do país cuidando da sua liberdade financeira.

👉 **Toque no botão abaixo agora mesmo, garanta uma das 500 vagas do Desafio 365 e dê o primeiro passo para se livrar das parcelas!**

---
**CTA do Botão:** [Quero Participar do Desafio 365 — 12x R$ 12,90]"""

# Derivado 4: Letter (3893)
letter_body = """# ARQUITETURA DE CARTA DE VENDAS BASEADA EM TRADUÇÃO DE DÍVIDA, CONTRASTE DE CALENDÁRIOS E DESAFIO 365
**Item Derivado de Estudo — Estudo 61 / Carta 34 (Empiricus / T.C.R.A. — Financiamento)**
*Framework Completo de Copywriting para Venda de Séries de Renda Passiva, Desendividamento e Produtos de Entrada*

---

### ESTRUTURA SECCIONAL DA CARTA (15 BLOCOS ESTRATÉGICOS)

#### BLOCO 1: A PERGUNTA DE QUALIFICAÇÃO PELO BOLETO MAIS PESADO
- **Abertura Direta:** *"Você tem algum financiamento? Apartamento, carnê de carro, terreno, consórcio? Não pague nenhuma dessas parcelas antes de ler o que vou mostrar aqui"*.
- **A Grande Promessa:** Liquidar as prestações do seu financiamento sem precisar usar 1 real do seu salário.

#### BLOCO 2: A PROJEÇÃO DO ALÍVIO EMOCIONAL
- O que muda na rotina quando a prestação deixa de drenar o trabalho: dinheiro sobrando para viajar, fazer cursos, mobiliar a casa ou acelerar a quitação dos anos restantes.
- A concessão inteligente: *"Mesmo que você não tenha financiamento nenhum, o método gera renda extra da mesma forma para você gastar como quiser"*.

#### BLOCO 3: PROVAS SOCIAIS INICIAIS (HISTÓRIAS DE BENEFÍCIO DOMÉSTICO)
- Apresentação de três e-mails reais de assinantes com conquistas tangíveis:
  • Márcio A. (financiamento do apartamento + decoração);
  • Giovanna M. (parcela do carro novo + modelo superior);
  • José A. (prestações de terreno + início da construção da casa).

#### BLOCO 4: A PLANILHA DO PERSONAGEM (O CASO MATHEUS)
- Demonstração matemática didática:
  • Salário de R$ 7.800 bruto;
  • Parcela do apartamento (R$ 2.340) + Parcela do carro (R$ 700) = R$ 3.040 de dívidas mensais;
  • Descontos de INSS, IR/FGTS e despesas básicas deixando apenas R$ 1.043 no fim do mês;
  • O contraste com o método: os R$ 3.040 retornam ao orçamento, elevando a sobra para R$ 4.083.

#### BLOCO 5: A REVELAÇÃO DO MECANISMO PROPRIETÁRIO (T.C.R.A.)
- Nomeação do conceito: **Tática Combinada da Rentabilidade Adicional (T.C.R.A.)**.
- Checklist de habilitação simples para criar pertencimento: ter CPF válido, acesso à internet, 30 minutos livres por mês e renda superior a R$ 2.000.

#### BLOCO 6: O CONCEITO BÁSICO DE DIVIDENDOS PARA LEIGOS
- Explicação cristalina sem jargões: dividendos são a divisão de parte dos lucros reais das maiores empresas e fundos do país depositados na sua conta.

#### BLOCO 7: O CONTRASTE DOS DOIS CALENDÁRIOS
- **Calendário Sem T.C.R.A.:** Salário no dia 1 e saída violenta de pagamentos até o dia 10 (restando 10% da renda).
- **Calendário Com T.C.R.A.:** Entrada escalonada de proventos nos dias 3, 4 e 9 cobrindo as datas de vencimento dos boletos.

#### BLOCO 8: A TESE DE SOBREVIVÊNCIA E O ALERTA DE RISCO
- Conectar a oferta ao medo de desemprego e crise: ter uma carteira de dividendos funciona como um 'segundo emprego sem precisar trabalhar'.
- Alerta de responsabilidade fiduciária: aplicação envolve riscos controlados, retorno passado não é garantia futura.

#### BLOCO 9: A SIMULAÇÃO DE ACUMULAÇÃO EM 3 ANOS (DO ZERO)
- Apresentação das tabelas de simulação com aporte de 20% do salário:
  • Cenário Otimista (+31% histórico): autossuficiência da parcela em 3 anos;
  • Cenário Conservador (metade da rentabilidade): autossuficiência em 6 anos.

#### BLOCO 10: O EFEITO BOLA DE NEVE E A PRESERVAÇÃO DO CAPITAL
- Explicar que os dividendos cobrem as contas sem corroer o saldo principal investido, permitindo que os juros compostos continuem trabalhando.

#### BLOCO 11: A DESCONSTRUÇÃO DA OBJEÇÃO DE CUSTÓDIA
- Explicação enfática em caixa alta: **A EMPIRICUS NÃO RECEBE O DINHEIRO DE NINGUÉM**.
- O dinheiro fica o tempo todo no nome do assinante nas instituições financeiras autorizadas; a empresa ganha apenas com a assinatura editorial.

#### BLOCO 12: O EMPILHAMENTO DE VALOR DA OFERTA (R$ 924 DE VALOR DECLARADO)
- Série Vacas Leiteiras (R$ 192);
- Série Fundos Imobiliários (R$ 192);
- E-book Criando Riqueza (Olivia Alonso, 144 págs);
- Curso em vídeo FinanceiraMENTE (R$ 500).

#### BLOCO 13: O PREÇO DE BAIXO TICKET (12X DE R$ 12,90)
- Comparação com Netflix (R$ 19,90) e Spotify (R$ 16,90);
- O equivalente a 3 cafezinhos por mês.

#### BLOCO 14: A DUPLA GARANTIA — CLÁUSULA DE 20 DIAS & DESAFIO 365
- **Garantia 1:** 20 dias para testar todo o conteúdo e pedir 100% de reembolso.
- **Garantia 2 (Desafio 365):** Escolha 1 despesa de até 30% da renda; se em 12 meses os lucros não cobrirem essa conta, receba o dinheiro de volta E mais 2 anos de acesso grátis.

#### BLOCO 15: ESCASSEZ DE 500 VAGAS & CALL TO ACTION FINAL
- Justificativa operacional do limite de vagas e chamada final com 4 passos de cadastro simples."""

# Derivado 5: Script (3894)
script_body = """# LINHA EDITORIAL EM 8 PILARES, MATRIZ DE 24 PAUTAS E ROTEIRO AUDIOVISUAL T.C.R.A.
**Item Derivado de Estudo — Estudo 61 / Carta 34 (Empiricus / T.C.R.A. — Financiamento)**
*Planejamento Editorial de 24 Dias Úteis e Roteiro de Vídeo de Vendas para Oferta Low-Ticket*

---

## PARTE 1 — MATRIZ EDITORIAL DE 24 DIAS ÚTEIS (8 PILARES ESTRATÉGICOS)

| Dia | Pilar Editorial | Pauta & Tema Específico | Formato Recomendado | Objetivo Estratégico |
| :---: | :--- | :--- | :--- | :--- |
| **01** | 1. Orçamento e Dívidas | Quanto do seu salário realmente sobra no dia 10? Calculando o custo fixo | Carrossel Analítico | Gerar choque de realidade no orçamento |
| **02** | 1. Orçamento e Dívidas | Financiamento de 35 anos: quanto você realmente devolve para o banco? | Reel / Shorts de Impacto | Expor o custo dos juros bancários |
| **03** | 1. Orçamento e Dívidas | A armadilha do consignado e do carnê: por que viver endividado rouba seu futuro | Post de Posicionamento | Desconstruir a normalização da dívida |
| **04** | 2. Fluxo de Caixa | A diferença entre ganhar um salário e construir um fluxo de caixa pessoal | Infográfico Comparativo | Introduzir conceitos de renda passiva |
| **05** | 2. Fluxo de Caixa | Por que trabalhar mais horas não resolve um problema de modelo financeiro | Post Quebra de Crença | Desarmar a solução de horas extras |
| **06** | 2. Fluxo de Caixa | O calendário de dividendos: como sincronizar proventos com seus boletos | Carrossel Visual | Apresentar a tese dos calendários |
| **07** | 3. Ações e Dividendos | O que são dividendos na prática: como se tornar sócio das maiores empresas | Reel Didático | Desmistificar a Bolsa para leigos |
| **08** | 3. Ações e Dividendos | As vacas leiteiras da Bolsa: por que empresas maduras pagam proventos altos | Carrossel de Fundamentos | Explicar o modelo de empresas estáveis |
| **09** | 3. Ações e Dividendos | Dividend Yield alto demais: quando o provento alto é uma armadilha perigosa | Post de Alerta Técnico | Demonstrar rigor analítico |
| **10** | 4. Fundos Imobiliários | Por que comprar cotas de FIIs é mais inteligente do que financiar um imóvel | Vídeo Comparativo | Contrastar FIIs com financiamento |
| **11** | 4. Fundos Imobiliários | Aluguel caindo na conta todo mês sem pagar Imposto de Renda: como funciona? | Infográfico Explicativo | Evidenciar a vantagem tributária |
| **12** | 4. Fundos Imobiliários | Vacância e tijolo: como escolher prédios que nunca ficam vazios | Carrossel Prático | Ensinar análise de qualidade de ativos |
| **13** | 5. Acumulação e Juros | A regra dos 20%: como poupar um quinto do salário muda seu jogo em 3 anos | Guia Passo a Passo | Estimular a disciplina de aportes |
| **14** | 5. Acumulação e Juros | O efeito bola de neve: quando os dividendos compram mais cotas sozinhos | Gráfico Exponencial | Visualizar o poder dos juros compostos |
| **15** | 5. Acumulação e Juros | Preservação do saldo: tirando renda da carteira sem queimar o patrimônio | Post de Planejamento | Esclarecer a perenidade da renda |
| **16** | 6. Diagnóstico e Seleção | Por que não investir em apenas uma empresa ou um único fundo imobiliário | Carrossel de Risco | Defender a diversificação da T.C.R.A. |
| **17** | 6. Diagnóstico e Seleção | O que a nossa equipe de 30 analistas avalia antes de recomendar um ativo | Bastidores em Vídeo | Valorizar a autoridade da casa |
| **18** | 6. Diagnóstico e Seleção | O dinheiro fica no meu nome? Desmistificando a segurança da corretora | Post de Transparência | Eliminar o medo de golpe ou custódia |
| **19** | 7. Casos e Testes | O caso de quem pagou a prestação do carro em 18 meses com dividendos | Estudo de Caso Real | Comprovar a viabilidade com prova |
| **20** | 7. Casos e Testes | Autópsia de uma planilha: como um salário de R$ 5.000 monta uma carteira | Carrossel Prático | Tangibilizar o início para classe média |
| **21** | 7. Casos e Testes | O que aconteceu quando a Bolsa oscilou: mantendo os proventos em dia | História de Resiliência | Ensinar postura em momentos de crise |
| **22** | 8. Produto e Desafio | Por dentro da T.C.R.A.: o que você recebe por R$ 12,90 ao mês | Demonstração em Vídeo | Apresentar o pacote completo da oferta |
| **23** | 8. Produto e Desafio | Como funciona o Desafio 365: o compromisso de pagar uma conta em 1 ano | Post de Quebra de Objeção | Explicar a mecânica da garantia |
| **24** | 8. Produto e Desafio | Últimas vagas das 500 liberadas: por que você não deve adiar sua inscrição | Carrossel de Urgência | Fechar conversões do lote |

---

## PARTE 2 — ROTEIRO AUDIOVISUAL COMPLETO: VSL / VÍDEO DE VENDAS T.C.R.A. (12X R$ 12,90)

- **Tempo Estimado:** 4 minutos e 30 segundos
- **Tom:** Empático, direto, esclarecedor, fiduciário e com forte apelo de alívio doméstico
- **Cenário:** Sala confortável ou escritório acolhedor, com mesa organizada, extratos bancários discretos e gráficos em tela limpa.

---

### [CENA 1 — O GANCHO DIRETO NA DOR (00:00 - 00:45)]
*(Câmera abre em plano médio no apresentador. Expressão direta e compreensiva)*

**Apresentador:**
Você tem algum financiamento ativo hoje?

Pode ser a parcela do seu apartamento... O carnê do carro na garagem... O boleto daquele terreno ou até mesmo um consórcio.

Se você tem alguma dessas contas, eu tenho um pedido muito sério para te fazer: não pague nenhuma dessas parcelas antes de ver o que eu vou te mostrar aqui hoje.

Você já parou para pensar em como seria a sua vida se você pudesse liquidar as prestações desses financiamentos sem precisar tirar um único real do seu salário?

Imagine ver esse dinheiro sobrando todo mês na sua conta para você fazer o que quiser: viajar com a sua família, reformar a casa ou simplesmente ter a tranquilidade de quem não vive sufocado por dívidas bancárias.

Parece bom demais para ser verdade?

Eu concordo com você. Mas é exatamente isso que um grupo seleto de pessoas já está fazendo.

---

### [CENA 2 — AS HISTÓRIAS REAIS (00:45 - 01:30)]
*(Depoimentos e extratos surgem na lateral da tela ilustrando os casos)*

**Apresentador:**
O Márcio nos escreveu dizendo que está pagando as parcelas do apartamento com os lucros da nossa estratégia e ainda usou a sobra para mobiliar a casa nova.

A Giovanna, que trabalha como vendedora, começou a pagar o carnê do carro e conseguiu até trocar por um modelo superior.

E o José, professor do interior, usou essa mesma renda para pagar as prestações de um terreno e já começou a construir.

Elas não ganharam na loteria e não precisaram arrumar um segundo emprego exaustivo.

Elas simplesmente descobriram um método simples chamado **Tática Combinada da Rentabilidade Adicional (T.C.R.A.)**.

---

### [CENA 3 — O MECANISMO E OS DOIS CALENDÁRIOS (01:30 - 02:30)]
*(Dois calendários visuais surgem em contraste na tela)*

**Apresentador:**
Dê uma olhada no seu calendário financeiro hoje:

O seu salário cai no dia 5. E até o dia 10, quase 90% dele vai embora pagando financiamento da casa, parcela do carro, condomínio e contas básicas. Você trabalha o mês inteiro para enriquecer o banco.

Com a estratégia T.C.R.A., o seu calendário muda completamente:

Nós combinamos os dois investimentos mais geradores de caixa da economia brasileira:
Primeiro: as ações de empresas sólidas que pagam excelentes **dividendos**.
Segundo: os **Fundos Imobiliários**, que são donos dos maiores shoppings e galpões do país e depositam aluguéis mensais na sua conta livres de Imposto de Renda.

Ao combinar esses ativos com o acompanhamento dos nossos analistas, você passa a receber proventos caindo na sua conta ao longo de todo o mês. Depósitos que entram com uma única missão: cobrir as suas parcelas de financiamento.

E o seu dinheiro investido fica 100% no seu nome, na instituição financeira da sua preferência. Nós somos uma publicadora de inteligência; nós não pegamos o dinheiro de ninguém.

---

### [CENA 4 — O PACOTE COMPLETO & O VALOR DE STREAMING (02:30 - 03:30)]
*(Apresentador mostra os produtos em tela com selo promocional)*

**Apresentador:**
Para que você tenha acesso a todo o passo a passo mastigado, nós preparamos uma oferta muito especial.

Ao se inscrever hoje na estratégia T.C.R.A., você garante:
1. Um ano inteiro da série **Vacas Leiteiras**, com as melhores ações de dividendos;
2. Um ano inteiro da série **Fundos Imobiliários**, com a carteira recomendada de FIIs;
3. O e-book completo **Criando Riqueza**, com 144 páginas de educação financeira prática;
4. E o curso em vídeo **FinanceiraMENTE**, com 4 aulas exclusivas para você investir como profissional.

Se você comprasse cada um desses conteúdos separadamente, gastaria mais de R$ 900.

Mas hoje, nesta condição de lançamento, você terá acesso a todo o pacote por **APENAS 12 PARCELAS DE R$ 12,90**.

É menos do que uma mensalidade da Netflix ou do Spotify para ter mais de 30 analistas profissionais cuidando do seu futuro financeiro.

---

### [CENA 5 — O DESAFIO 365 E A CHAMADA FINAL (03:30 - 04:30)]
*(Aparece o selo do Desafio 365 com garantia estendida)*

**Apresentador:**
E para que você não tenha nenhuma dúvida de que este método funciona, nós lançamos o inédito **DESAFIO 365**:

Escolha uma única conta da sua casa — a parcela do carro, da casa ou o condomínio — que represente até 30% da sua renda.

Se em até 12 meses a nossa estratégia não gerar lucros suficientes para cobrir esse boleto, você recebe **100% do valor da assinatura de volta E ganha mais 2 anos de acesso gratuito**.

Nós assumimos o risco financeiro da assinatura por você.

Mas por conta desse compromisso audacioso, nós fomos obrigados a limitar essa oferta a apenas **500 pessoas**.

Não continue trabalhando apenas para pagar parcelas ao banco.

Toque no botão abaixo agora mesmo, garanta a sua vaga no Desafio 365 e comece a construir a sua independência financeira ainda hoje.

Te espero lá dentro."""

derivatives_data = [
    (3890, "hook", "Ganchos & Linhas Argumentativas: A Conta Concreta, O Calendário de Caixa e o Desafio da Parcela",
     "Coleção de 5 variações de ganchos de alta conversão explorando a dor do boleto recorrente, reenquadramento da parcela em meta de proventos, contraste visual de calendários e o Desafio 365.", hook_body),
    (3891, "carousel", "Carrossel Estratégico de 12 Slides: Sua Despesa Pode Virar Uma Meta de Fluxo de Caixa",
     "Roteiro visual de 12 slides para redes sociais desconstruindo financiamentos de 35 anos, apresentando a sincronização de dividendos com FIIs e o compromisso do Desafio 365.", carousel_body),
    (3892, "ad", "Template de Anúncio de Resposta Direta: Não Pague o Próximo Financiamento Sem Antes Ver Esta Estratégia",
     "Copy completa de alta conversão para tráfego pago contrastando a escravidão do carnê com a liberdade dos proventos da T.C.R.A. com entrada de 12x de R$ 12,90.", ad_body),
    (3893, "letter", "Arquitetura de Carta de Vendas Baseada em Tradução de Dívida, Contraste de Calendários e Desafio 365",
     "Framework de copywriting em 15 blocos estruturando a dor do financiamento, planilha do caso Matheus, contraste de calendários, desmistificação de custódia e garantia condicional de 1 ano.", letter_body),
    (3894, "script", "Linha Editorial em 8 Pilares, Matriz de 24 Pautas e Roteiro Audiovisual T.C.R.A.",
     "Planejamento editorial de 24 dias úteis em 8 pilares estratégicos e roteiro audiovisual de 4min30s com rubricas de cena e teleprompter para conversão de produto low-ticket de dividendos.", script_body),
]

for d_id, d_type, d_title, d_desc, d_body in derivatives_data:
    d_tags = [
        "Empiricus", "TCRA", "T.C.R.A.", "Financiamento", 
        "Derivado", d_type.capitalize(), "Copywriting", "Direct Response"
    ]
    d_metadata = {
        "parent_item_id": 3548,
        "study_id": 64,
        "derivative_type": d_type,
        "source_letter": "Carta 34 — Não pague a próxima parcela do seu financiamento: T.C.R.A. (Empiricus)",
        "source_study": "Estudo 61"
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
print("\nAll Database Operations for Study 61 Completed Successfully!")
