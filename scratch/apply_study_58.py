import os
import json
import psycopg2
from dotenv import load_dotenv

load_dotenv()
db_url = os.environ.get('DATABASE_URL')

# 1. Read clean text of Carta 30
with open('scratch/carta_30_clean.txt', 'r', encoding='utf-8') as f:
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

# 2. Update library_items ID 3537
primary_title = "Empiricus: Flash Trader System® — De R$ 500 para R$ 43.853,08 em 4 Operações (Rodolfo Amstalden)"
primary_desc = (
    "Campanha histórica clássica da Empiricus (29 páginas) apresentando a série Flash Trader System® liderada por Rodolfo Amstalden (sócio-fundador e CEO). "
    "A narrativa introduz o mercado de opções sobre ações através de um caso extremo de multiplicação de capital (+8.670% em 72 dias através de 4 operações encadeadas: "
    "PETRE24, PETRF27, PETRR21 e BBDCS71). Desconstrói o mito de que opções são instrumentos arriscados para a pessoa física (posicionando-as como hedge assimétrico), "
    "utiliza a analogia do 'Waze' para curadoria de sinais rápidos e estrutura a qualificação do investidor baseada no controle do risco e alocação de pequenas quantias (R$ 500)."
)

primary_tags = [
    "Empiricus",
    "Rodolfo Amstalden",
    "Flash Trader",
    "Flash Trader System",
    "Opções",
    "Derivativos",
    "Renda Variável",
    "Alavancagem",
    "Waze",
    "Copywriting",
    "Direct Response"
]

primary_metadata = {
    "study_id": 61,
    "source_file": "16. Flash Trader System _ Empiricus.pdf",
    "pages": 29,
    "product": "Flash Trader System®",
    "expert": "Rodolfo Amstalden",
    "original_author": "Rodolfo Amstalden / Empiricus",
    "niche": "Finanças / Investimentos / Opções e Derivativos",
    "category": "Carta de Vendas",
    "item_type": "letter",
    "awareness_level": "Problem / Solution Aware",
    "framework": "Extreme Proof-Mechanism-Waze Metaphor-Risk Qualification",
    "primary_emotion": "Ganância / Curiosidade Extrema / Medo de Ficar de Fora",
    "big_idea": "Você pode aproveitar movimentos rápidos e explosivos do mercado por meio de opções sobre ações, sem precisar comprar as ações diretamente e arriscando quantias muito pequenas — desde que conte com um método e alertas em tempo real que indiquem exatamente quando entrar e sair.",
    "unique_mechanism": "Flash Trader System® — Algoritmo de identificação de volatilidade e assimetria em opções sobre ações, operando tanto na alta quanto na queda com alertas rápidos via e-mail e SMS.",
    "hook": "De R$ 500 para R$ 43.853,08 com apenas 4 operações em 72 dias (+8.670%).",
    "pricing": {
        "promotional": "Desconto especial promocional anunciado na carta",
        "terms": "Acesso anual parcelado em até 12x no cartão de crédito"
    },
    "guarantee": "Reembolso integral de 100% para cancelamentos em até 7 dias da assinatura",
    "deliverables": [
        "Alertas operacionais imediatos de compra e venda por e-mail e SMS",
        "Relatórios semanais de acompanhamento e monitoramento de mercado",
        "Guias práticos para iniciantes e vídeos tutoriais passo a passo",
        "Acesso à comunidade e suporte de dúvidas"
    ]
}

cur.execute("""
    UPDATE library_items
    SET title = %s,
        description = %s,
        body_text = %s,
        category = 'Carta de Vendas',
        tags = %s,
        original_author = 'Rodolfo Amstalden / Empiricus',
        item_type = 'letter',
        is_active = TRUE,
        updated_at = NOW(),
        metadata_json = %s
    WHERE id = 3537;
""", (
    primary_title,
    primary_desc,
    mod1_text,
    json.dumps(primary_tags, ensure_ascii=False),
    json.dumps(primary_metadata, ensure_ascii=False)
))
print("Updated library_items ID 3537 successfully!")

# 3. Insert Study ID 61
study_title = "Estudo 58 — Empiricus: Flash Trader System — Caso Numérico Extremo, Metáfora do Waze, Assimetria de Risco e Auditoria de Consistência"

key_takeaways = [
    "Demonstração Numérica Extrema na Abertura: Colocar o resultado final (+8.670% / R$ 500 para R$ 43.853) antes do mecanismo gera retenção massiva e curiosidade magnética.",
    "Metáfora do 'Waze' Para Curadoria: Diferenciar 'saber dirigir' (educação básica de opções) de 'saber o caminho' (os alertas de timing do Flash Trader) justifica o valor da assinatura recorrente.",
    "Qualificação Psicológica Pelo Risco: Advertir que 'ganhar dinheiro rápido pode ser viciante' e exigir que o cliente comece com pouco (R$ 500) desarma a objeção de golpe e eleva o status de seriedade.",
    "Inconsistências Matemáticas e Cronológicas Identificadas: A auditoria detalhada revela descompasso entre preços de compra/venda, multiplicadores e sobreposição de datas nos Passos 2 e 3, reforçando a importância do rigor documental.",
    "Assimetria e Perda Limitada ao Prêmio: O enquadramento de que o comprador de opções arrisca no máximo 100% do pequeno valor aplicado enquanto tem potencial ilimitado de retorno."
]

actionable_steps = [
    "Ancorar a Promessa em um Caso Concreto com Passos Visíveis: Apresente o mecanismo operacional dividido em etapas claras e gráficos legíveis para dar tangibilidade à transformação.",
    "Separar Capacitação Instrumental de Orientação Tática: Ensine os conceitos básicos gratuitamente ou em guias de boas-vindas, mas cobre pela curadoria contínua de pontos de entrada e saída.",
    "Usar a Inversão do Risco Psicológico como Filtro de Conversão: Estabeleça regras éticas rígidas de alocação de capital para qualificar o prospect e neutralizar o ceticismo contra promessas fáceis.",
    "Auditar Rigorosamente Cálculos e Cronologia Antes da Publicação: Garanta que preços de entrada, saída, corretagens, slippage e datas de liquidação fechem matematicamente sem contradições.",
    "Distinguir Garantia Comercial de Risco de Mercado: Explicite com clareza nos termos de adesão que o reembolso de 7 dias se refere à assinatura do serviço e não cobre perdas operacionais.",
    "Fornecer Canais Ágeis de Entrega de Sinais (SMS/WhatsApp): Para produtos operacionais de curto prazo, garanta redundância de comunicação para mitigar latência de execução."
]

framework_breakdown = {
    "hook": "De R$ 500 para R$ 43.853,08 com apenas 4 operações em 72 dias (+8.670%).",
    "contrast": "Ações convencionais (lentas, exigem muito capital, anos para valorizar) vs. Opções (rápidas, vencimento definido, alta assimetria e baixo desembolso).",
    "metaphor": "A Empiricus ensina a dirigir (guias/vídeos) e o Flash Trader é o seu Waze (o caminho exato com alertas).",
    "four_steps": "Passo 1 (PETRE24 +85%), Passo 2 (PETRF27 +357%), Passo 3 (Petrobras +400%), Passo 4 (BBDCS71 +332%).",
    "qualification": "Regras de sobriedade: ganhar dinheiro vicia, coloque apenas pouco dinheiro (R$ 500), retornos passados não garantem retornos futuros.",
    "offer": "Série Flash Trader System com desconto especial + alertas por e-mail/SMS + guias + vídeos + suporte.",
    "guarantee": "100% de reembolso em até 7 dias úteis da data de assinatura."
}

target_niches = [
    "Casas de Análise e Portais de Educação em Mercados Derivativos e Swing Trade",
    "Plataformas de Sinais Quantitativos, Copy Trading e Automação de Investimentos",
    "Comunidades de Day Trade, Criptoativos e Mercados Futuros de Alta Volatilidade",
    "Empresas de SaaS e Tecnologia B2B que Vendem Alertas Operacionais em Tempo Real",
    "Consultorias de Gestão de Riscos Corporativos, Tesouraria e Hedge Cambial/Commodities"
]

study_metadata = {
    "study_number": 58,
    "letter_number": 30,
    "library_item_id": 3537,
    "author": "Rodolfo Amstalden / Empiricus",
    "product": "Flash Trader System®",
    "pages": 29,
    "framework": "Extreme Proof & Tactical Execution Signaling",
    "source_pdf": "16. Flash Trader System _ Empiricus.pdf"
}

cur.execute("DELETE FROM library_item_studies WHERE id = 61;")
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
    61,
    3537,
    study_title,
    mod2_text,
    mod3_text,
    json.dumps(key_takeaways, ensure_ascii=False),
    json.dumps(actionable_steps, ensure_ascii=False),
    json.dumps(framework_breakdown, ensure_ascii=False),
    json.dumps(target_niches, ensure_ascii=False),
    json.dumps(study_metadata, ensure_ascii=False)
))
print("Inserted library_item_studies ID 61 successfully!")

# 4. Insert 5 Derivatives (IDs 3875..3879)
cur.execute("DELETE FROM library_items WHERE id BETWEEN 3875 AND 3879;")

# Derivado 1: Hook (3875)
hook_body = """# GANCHOS & LINHAS ARGUMENTATIVAS: CHOQUE NUMÉRICO, METÁFORA DO GPS/WAZE E ASSIMETRIA DE RISCO
**Item Derivado de Estudo — Estudo 58 / Carta 30 (Rodolfo Amstalden / Flash Trader System)**
*Diretrizes e Variações de Abertura Persuasiva para Tráfego Direto, Reels/Shorts e Campanhas de E-mail*

---

### VISÃO GERAL DO FRAMEWORK
A Carta 30 estrutura sua retenção através de um **gancho de choque quantitativo** que desafia o bom senso financeiro tradicional (transformar R$ 500 em R$ 43.853 em 72 dias), sustentado pela revelação gradual do mecanismo (opções de ações) e pela metáfora do **GPS / Waze operacional** (ensinar a dirigir vs. dar o caminho exato). Os ganchos abaixo transformam esses pilares em variações prontas para aplicação ética e persuasiva.

---

### GANCHO 1 — Choque de Assimetria e Velocidade
- **Headline / Hook:** *"A maioria das pessoas passa 30 anos investindo de modo convencional para ver o capital dobrar. Mas existe uma classe específica de contratos no mercado financeiro desenhada para produzir em dias o que a renda fixa leva décadas para entregar."*
- **Mecanismo Subjacente:** Exposição da assimetria temporal dos derivativos em oposição à lentidão do modelo bancário tradicional.
- **Nível de Consciência:** Consciência de Problema (Problem Aware).
- **Emoção Primária:** Inquietação com a própria lentidão patrimonial e desejo de aceleração.
- **Aplicação Prática:** Séries de trading, mentorias de mercado de capitais, produtos de arbitragem e derivativos.
- **Variação para Redes Sociais:** *"Se eu te disser que é possível começar uma estratégia no mercado com R$ 500 e buscar valorizações de +300% ou +400% em questão de semanas, você provavelmente acharia exagero. Mas observe o que acontece quando a volatilidade do mercado é usada a seu favor."*

---

### GANCHO 2 — A Metáfora do GPS / Waze (Curadoria de Sinais)
- **Headline / Hook:** *"Aprender as regras do mercado financeiro é como tirar carta de motorista: ensina você a dirigir. O problema é que ninguém chega a lugar nenhum numa cidade desconhecida sem um GPS dizendo exatamente onde virar."*
- **Mecanismo Subjacente:** Diferenciação entre capacitação teórica (commodity) e curadoria de timing em tempo real (alto valor percebido).
- **Nível de Consciência:** Consciência de Solução (Solution Aware).
- **Emoção Primária:** Alívio da sobrecarga cognitiva e confiança na orientação externa.
- **Aplicação Prática:** Softwares de inteligência de mercado, salas de sinais, relatórios de research e alertas táticos.
- **Variação para E-mail:** *"Saber o que é uma ação ou uma opção é fácil. Qualquer vídeo no YouTube te ensina em 10 minutos. O que realmente muda o seu resultado financeiro é saber qual contrato comprar na terça-feira às 11h e exatamente quando sair dele para embolsar o lucro."*

---

### GANCHO 3 — O Paradoxo do Hedge (O Instrumento que os Grandes Usam)
- **Headline / Hook:** *"Disseram a você que o mercado de opções é perigoso demais para investidores comuns. Mas se ele é tão arriscado, por que absolutamente TODA grande tesouraria de banco multinacional usa essa mesma ferramenta todos os dias?"*
- **Mecanismo Subjacente:** Desmistificação do instrumento financeiro e apelo à autoridade institucional com gatilho de segredo revelado.
- **Nível de Consciência:** Inconsciente / Consciência de Problema.
- **Emoção Primária:** Indignação por ter sido excluído e curiosidade pelo acesso democrático.
- **Aplicação Prática:** Fundos quantitativos, educação financeira avançada e desmistificação de derivativos.

---

### GANCHO 4 — Inversão do Risco Psicológico (O Alerta Ético)
- **Headline / Hook:** *"Antes de querer lucrar 400% em uma única operação, você precisa saber de uma verdade incômoda: ver o seu dinheiro se multiplicar tão rápido pode ser perigoso para a sua disciplina emocional."*
- **Mecanismo Subjacente:** Qualificação de público através do falso desincentivo e demonstração de responsabilidade fiduciária.
- **Nível de Consciência:** Mais Consciente (Most Aware).
- **Emoção Primária:** Respeito imediato pela postura madura e atração pela exclusividade do método.
- **Aplicação Prática:** Campanhas de produtos de alto risco, comunidades fechadas de investidores e programas seletivos.

---

### GANCHO 5 — Capital Pequeno, Risco Delimitado
- **Headline / Hook:** *"Você não precisa arriscar o dinheiro do aluguel ou o patrimônio da família para buscar grandes retornos. No mercado de opções, a regra de ouro é exatamente o oposto: aloque quantias pequenas que você possa perder sem dor, para buscar multiplicações que façam a diferença."*
- **Mecanismo Subjacente:** Convexidade talebiana — perda limitada ao prêmio desembolsado com potencial assimétrico de alta.
- **Nível de Consciência:** Consciência de Solução / Produto.
- **Emoção Primária:** Segurança psicológica e entusiasmo pela assimetria favorável."""

# Derivado 2: Carousel (3876)
carousel_body = """# CARROSSEL ESTRATÉGICO DE 12 SLIDES: POR QUE OPÇÕES NÃO SÃO AÇÕES MENORES
**Item Derivado de Estudo — Estudo 58 / Carta 30 (Rodolfo Amstalden / Flash Trader System)**
*Roteiro Visual Completo para Redes Sociais (Instagram / LinkedIn / Threads)*

---

### SLIDE 1 — CAPA (Gancho Visual & Quebra de Padrão)
- **Texto Principal:** Opções não são ações baratas. São contratos com regras completamente diferentes.
- **Subtítulo:** Entender a diferença entre esses dois ativos é a linha divisória entre multiplicar seu capital ou perder tudo por falta de método.
- **Elemento Visual:** Gráfico de divisão em contraste: de um lado a linha azul contínua de uma ação subindo lentamente; do outro lado uma curva verde explosiva com data de expiração destacada em neon.

---

### SLIDE 2 — O MITO DO PREÇO BAIXO
- **Texto Principal:** “Essa opção custa R$ 0,30, então ela está muito barata!”
- **Corpo:** Esse é o erro número um de quem começa. Uma opção que custa centavos não é barata por si só: ela pode estar barata porque a probabilidade de ela expirar valendo zero é gigantesca.
- **Elemento Visual:** Ilustração de uma armadilha financeira com moedas de centavos servindo de isca.

---

### SLIDE 3 — AFINAL, O QUE É UMA OPÇÃO?
- **Texto Principal:** Uma opção é um derivativo com data de validade.
- **Corpo:** Ao comprar uma opção de compra (CALL) ou de venda (PUT), você não se torna sócio da empresa. Você adquire o direito de comprar ou vender aquela ação por um preço pré-determinado (strike) até um dia específico.
- **Elemento Visual:** Desenho conceitual de um contrato com carimbo de preço e um relógio em contagem regressiva.

---

### SLIDE 4 — POR QUE OS RETORNOS SÃO EXPLOSIVOS? (A Alavancagem)
- **Texto Principal:** Uma pequena variação na ação gera uma onda na opção.
- **Corpo:** Se uma ação de R$ 50 sobe R$ 5, ela subiu 10%. Mas uma opção ligada a ela que custava R$ 0,50 pode saltar para R$ 2,50 — uma valorização de +400% no mesmo período.
- **Elemento Visual:** Ilustração de uma alavanca mecânica levantando um peso gigantesco com pouco esforço.

---

### SLIDE 5 — O INIMIGO INVISÍVEL: A PASSAGEM DO TEMPO
- **Texto Principal:** O relógio trabalha contra quem não tem estratégia.
- **Corpo:** Uma ação nunca vence; você pode esperar anos pela recuperação. A opção tem prazo fatal. A cada dia que passa sem o papel andar, ela perde valor pelo efeito do tempo (teta). Por isso, opções exigem velocidade e ponto de saída claro.
- **Elemento Visual:** Ampulheta escorrendo areia rapidamente sobre um gráfico de preços.

---

### SLIDE 6 — COMO OPERAR NA QUEDA DO MERCADO
- **Texto Principal:** A Bolsa despencou? Você também pode lucrar.
- **Corpo:** No modelo convencional de ações, quedas são motivo de pânico. No mercado de opções, a compra de opções de venda (PUTs) permite que você capture valorizações exponenciais justamente quando o mercado sofre quedas abruptas.
- **Elemento Visual:** Gráfico com seta vermelha caindo e indicador de lucro verde subindo em paralelo.

---

### SLIDE 7 — A METÁFORA DO GPS OPERACIONAL
- **Texto Principal:** Saber as regras não basta: você precisa do caminho.
- **Corpo:** Ler livros sobre opções ensina você a operar a plataforma. Mas quem diz qual contrato tem a maior assimetria, qual o momento exato de comprar e quando realizar o lucro? É aí que entra a curadoria especializada.
- **Elemento Visual:** Ícone elegante de mapa digital com rota traçada e alerta de radar em destaque.

---

### SLIDE 8 — A REGRA DA SOBRIEDADE: COLOQUE POUCO DINHEIRO
- **Texto Principal:** Por que você NUNCA deve colocar todo o seu capital em opções?
- **Corpo:** O poder de multiplicação das opções é extraordinário, mas o risco de perder 100% do valor daquela aposta também é real. A única forma matemática de vencer é alocar parcelas pequenas (R$ 300, R$ 500, R$ 1.000) cujo resultado potencial seja transformador, mas cuja perda não afete seu padrão de vida.
- **Elemento Visual:** Gráfico de pizza destacando uma fatia minúscula (1% a 2%) isolada para operações táticas.

---

### SLIDE 9 — O QUE NÃO PODE FALTAR NUMA ANÁLISE SÉRIA
- **Texto Principal:** Os 4 pilares antes de disparar qualquer ordem:
- **Corpo:**
  1. Liquidez suficiente para entrar e sair sem spread abusivo.
  2. Risco máximo pré-definido e perda limitada ao prêmio.
  3. Catalisador claro de volatilidade no curto prazo.
  4. Alvo técnico objetivo para encerramento da operação.
- **Elemento Visual:** Checklist em 4 etapas com ícones de precisão analítica.

---

### SLIDE 10 — O BASTIDOR DE UMA OPERAÇÃO REAL
- **Texto Principal:** Como funciona na prática para o assinante?
- **Corpo:** Você recebe um alerta no celular com o código do contrato, o preço sugerido de entrada e as instruções exatas. Quando o alvo é atingido, um novo alerta indica o momento de venda e realização do ganho.
- **Elemento Visual:** Mockup de notificação de push no smartphone com mensagem de alerta operacional limpa.

---

### SLIDE 11 — CONHEÇA O FLASH TRADER SYSTEM®
- **Texto Principal:** O sistema que transforma volatilidade em oportunidade.
- **Corpo:**
  • Alertas táticos em tempo real via SMS e e-mail.
  • Acompanhamento semanal de mercado e gestão de risco.
  • Guias completos e tutoriais passo a passo para iniciantes.
  • Garantia incondicional de 7 dias com reembolso integral.
- **Elemento Visual:** Visão geral dos entregáveis da série em tela de notebook e smartphone.

---

### SLIDE 12 — CTA & CONSIDERAÇÕES FINAIS
- **Texto Principal:** Pronto para dar o primeiro passo com método e disciplina?
- **Corpo:** Acesse o link da bio para conhecer a série Flash Trader System® e liberar seu acesso com desconto promocional.
- **Elemento Visual:** Botão de chamada para ação com seta indicativa e aviso de responsabilidade."""

# Derivado 3: Ad (3877)
ad_body = """# TEMPLATE DE ANÚNCIO DE RESPOSTA DIRETA: O MERCADO DE OPÇÕES EXIGE MÉTODO, NÃO SORTE
**Item Derivado de Estudo — Estudo 58 / Carta 30 (Rodolfo Amstalden / Flash Trader System)**
*Copy Completa de Alta Conversão para Tráfego Pago (Meta Ads / YouTube / Google Discovery)*

---

### FICHA TÉCNICA DO ANÚNCIO
- **Formato:** Copy Long-Form para Feed e Roteiro de Vídeo com Foco em Gancho de Assimetria
- **Objetivo:** Assinatura de Série Especializada em Opções com Alertas Rápidos (Flash Trader System®)
- **Público-Alvo:** Investidores que já conhecem ações ou renda fixa, interessados em alavancagem inteligente, swing trade e ganhos rápidos com risco controlado
- **Tom:** Direto, analítico, desafiador e fiduciariamente responsável

---

### COPY DO ANÚNCIO (TEXTO PRINCIPAL)

**Headline do Feed:** De R$ 500 para R$ 43.853 em 72 dias? Veja como funciona a matemática por trás das opções.

Se você acompanha o mercado financeiro tradicional, provavelmente se acostumou com a ideia de que investir significa comprar uma ação e esperar pacientemente por anos para ver um retorno de 10% ou 15%.

Não há nada de errado com essa estratégia para a base do seu patrimônio.

Mas o que a maioria dos investidores comuns não sabe é que existe um mercado paralelo — o mercado de opções sobre ações — que não exige que você compre a ação inteira nem que espere anos para saber o resultado.

Pense nisso:

Em maio de 2018, as ações da Petrobras despencaram -15% em um único dia por conta da crise dos combustíveis. Para quem só tinha ações na carteira, foi um dia de prejuízo amargo.

Porém, no mesmo exato momento, investidores que seguiam uma estratégia de opções viram contratos ligados à Petrobras **valorizarem +400% em apenas 48 horas**.

Isso significa multiplicar o capital investido por 5 vezes enquanto o mercado desabava.

E o motivo é simples:

Uma opção custa uma fração minúscula do preço de uma ação. Com R$ 30 ou R$ 50 você já consegue montar uma posição em contratos das maiores companhias do país.

Mas antes de você se empolgar, preciso fazer um alerta muito sério:

**O mercado de opções não perdoa amadores.**

Como os contratos têm data de validade, se você comprar qualquer opção sem entender a volatilidade e o momento gráfico, você pode ver seu investimento virar pó em questão de dias.

É por isso que você não deve operar opções por intuição ou ouvindo dicas soltas na internet.

Você precisa de um método testado. Você precisa de um **GPS operacional** que indique exatamente:
✓ Qual contrato específico comprar;
✓ O preço máximo a pagar para não estragar a assimetria;
✓ E, principalmente, a hora exata de vender para colocar o lucro no bolso.

É exatamente isso que entregamos na série **Flash Trader System®**, liderada por Rodolfo Amstalden.

Nós monitoramos o mercado em tempo real e enviamos alertas instantâneos no seu e-mail e celular com instruções mastigadas de compra e venda.

E para que você teste o sistema com total segurança:
1. Você deve começar com pouco dinheiro (R$ 500 é mais que suficiente para aprender na prática);
2. Você conta com garantia incondicional de 7 dias com 100% de reembolso caso decida que o serviço não é para você.

Pare de depender apenas de investimentos lentos. Descubra como usar a volatilidade do mercado a seu favor.

👉 **Toque no botão abaixo e libere agora o seu acesso ao Flash Trader System com condição especial.**

---
**CTA do Botão:** [Liberar Meu Acesso ao Flash Trader System]"""

# Derivado 4: Letter (3878)
letter_body = """# ARQUITETURA DE CARTA DE VENDAS BASEADA EM DEMONSTRAÇÃO DE 4 PASSOS, CURADORIA 'WAZE' E QUALIFICAÇÃO DE RISCO
**Item Derivado de Estudo — Estudo 58 / Carta 30 (Rodolfo Amstalden / Flash Trader System)**
*Framework Completo de Copywriting para Venda de Sinais Rápidos, Derivativos e Curadoria Recorrente de Alta Volatilidade*

---

### ESTRUTURA SECCIONAL DA CARTA (15 SEÇÕES ESTRATÉGICAS)

#### BLOCO 1: O CHOQUE QUANTITATIVO DE CAPA (RESULTADO PRIMEIRO)
- **A Promessa Impossível à Primeira Vista:** *"De R$ 500 para R$ 43.853,08 com apenas 4 operações em 72 dias (+8.670%)"*.
- **O Efeito Psicológico:** Quebra imediata do padrão mental de rentabilidade. O leitor precisa entender como uma multiplicação dessa magnitude é matematicamente possível.

#### BLOCO 2: A PROVA VISUAL ANTECIPADA (OS 4 GRÁFICOS)
- Apresentação imediata das 4 setas ascendentes antes de qualquer explicação teórica:
  • Passo 1: PETRE24 (+85%)
  • Passo 2: PETRF27 (+357%)
  • Passo 3: PETRR21 (+400%)
  • Passo 4: BBDCS71 (+332%)

#### BLOCO 3: A PROJEÇÃO ESCALAR DE CAPITAL
- Simulação mental de diferentes bolsos para ampliar o apelo do público:
  • R$ 500 -> R$ 43.853,08 (um carro zero)
  • R$ 1.000 -> R$ 87.700,00
  • R$ 5.000 -> R$ 438.530,80 (um bom apartamento)

#### BLOCO 4: O REQUISITO DE ACESSIBILIDADE RADICAL
- Desarmar a objeção clássica de falta de patrimônio: *"Você tem R$ 500 livres para investir? Isso é tudo o que você precisa para começar"*.

#### BLOCO 5: A REVELAÇÃO DO MECANISMO OCULTO (OPÇÕES SOBRE AÇÕES)
- Diferenciação entre comprar ações comuns (lentas, caras, lineares) e negociar opções (rápidas, assimétricas, com data de validade definida).
- Explicação do ganho bidirecional: lucrar na alta e lucrar na queda severa (estudo de caso da Petrobras e da greve dos caminhoneiros).

#### BLOCO 6: AS TRÊS VANTAGENS COMPETITIVAS DO MECANISMO
1. **Maior Potencial de Ganhos:** Variações percentuais de três dígitos decorrentes da alavancagem embutida.
2. **Mais Velocidade nos Resultados:** O vencimento impede o investidor de 'casar' com ativos perdedores por anos.
3. **Valores Iniciais Irrisórios:** Lotes de opções custando centavos contra lotes de milhares de reais em ações.

#### BLOCO 7: O ANTAGONISMO E A QUEBRA DA FALSA DICOTOMIA
- Confrontar o discurso convencional do mercado: *"Dizem que opções são arriscadas porque não querem que você use as ferramentas das tesourarias dos grandes bancos"*.
- O argumento do hedge: o instrumento foi criado historicamente para proteção e gerenciamento de risco institucional.

#### BLOCO 8: PROVA SOCIAL INICIAL (HISTÓRIAS DE INICIANTES)
- Depoimentos de assinantes reais (Leonardo, Guilherme, Marcelo, Conrado) reportando lucros rápidos logo nas primeiras semanas de assinatura.

#### BLOCO 9: A DEMONSTRAÇÃO DETALHADA DA CADEIA DOS 4 PASSOS
- Passo a passo operacional encadeado reconstituindo a jornada do capital de R$ 500 até a marca final de R$ 43 mil.
- Observação ética: identificar o caso como reconstrução histórica hipotética de reinvestimento integral.

#### BLOCO 10: A METÁFORA DO WAZE OPERACIONAL
- A analogia central de conversão:
  • Saber a teoria das opções é como tirar carta de motorista (a Empiricus ensina através de guias e vídeos).
  • Executar com sucesso exige saber o caminho exato em tempo real (a série Flash Trader atua como o Waze).

#### BLOCO 11: A QUALIFICAÇÃO ÉTICA PELO RISCO (O FILTRO DE SOBRIEDADE)
- Os 3 alertas obrigatórios que conferem autoridade moral à cópia:
  1. Ganhar dinheiro rápido pode ser viciante (mantenha a racionalidade);
  2. Coloque apenas pouco dinheiro (risco limitado ao capital alocado);
  3. Retornos passados não garantem lucros futuros (consciência estatística).

#### BLOCO 12: A APRESENTAÇÃO DA AUTORIDADE INSTITUCIONAL
- Rodolfo Amstalden se apresenta como sócio-fundador e CEO da maior publicadora financeira do Brasil, respaldada pelos 40 anos do Grupo Agora Inc.

#### BLOCO 13: A OFERTA DE DEGUSTAÇÃO COM DESCONTO
- Apresentação da assinatura com condição especial de lançamento, acesso imediato aos alertas por SMS/e-mail, guias para iniciantes e vídeos tutoriais.

#### BLOCO 14: SEÇÃO DE PERGUNTAS FREQUENTES (FAQ MATADOR DE OBJEÇÕES)
- Desconstrução direta de crenças: “Isso é marketing ou dinheiro fácil?”, “Qual o mínimo?”, “É arriscado?”, “Posso cancelar?”.

#### BLOCO 15: GARANTIA INCONDICIONAL DE 7 DIAS & FECHAMENTO
- Política clara de 100% de reembolso sem perguntas caso o leitor desista nos primeiros 7 dias da assinatura."""

# Derivado 5: Script (3879)
script_body = """# LINHA EDITORIAL EM 8 PILARES, MATRIZ DE 24 PAUTAS E ROTEIRO AUDIOVISUAL FLASH TRADER SYSTEM
**Item Derivado de Estudo — Estudo 58 / Carta 30 (Rodolfo Amstalden / Flash Trader System)**
*Planejamento Editorial de 24 Dias Úteis e Roteiro de Vídeo para Conversão de Tráfego Direto*

---

## PARTE 1 — MATRIZ EDITORIAL DE 24 DIAS ÚTEIS (8 PILARES ESTRATÉGICOS)

| Dia | Pilar Editorial | Pauta & Tema Específico | Formato Recomendado | Objetivo Estratégico |
| :---: | :--- | :--- | :--- | :--- |
| **01** | 1. Fundamentos de Opções | O que é uma Opção sobre ação e por que ela tem data de validade? | Carrossel Didático | Estabelecer a base conceitual |
| **02** | 1. Fundamentos de Opções | Call vs. Put: como lucrar tanto na subida quanto no desabamento de uma ação | Reel / Shorts Visual | Explicar a bidirecionalidade do derivativo |
| **03** | 1. Fundamentos de Opções | O que significa o Strike (preço de exercício) e como ele afeta seu ganho | Infográfico Explicativo | Desmistificar jargões técnicos |
| **04** | 2. Preço e Volatilidade | Por que uma opção que custa centavos não é necessariamente barata? | Post Estático / Alerta | Quebrar a ilusão do preço nominal |
| **05** | 2. Preço e Volatilidade | O efeito do tempo (Teta): por que o relógio é o maior adversário do comprador | Carrossel Analítico | Educar sobre a urgência temporal |
| **06** | 2. Preço e Volatilidade | Volatilidade Implícita: o combustível secreto que faz opções explodirem | Vídeo Curto / Gráfico | Introduzir o conceito de volatilidade |
| **07** | 3. Gestão de Risco | A matemática da assimetria: por que sua perda máxima na compra é limitada a 100% | Carrossel Comparativo | Transmitir segurança pelo limite de risco |
| **08** | 3. Gestão de Risco | A regra dos R$ 500: por que você NUNCA deve alocar quantias grandes em opções | Post de Posicionamento | Construir autoridade ética e fiduciária |
| **09** | 3. Gestão de Risco | Como dimensionar sua carteira: separando patrimônio de longo prazo de apostas táticas | Gráfico de Alocação | Proteger a saúde financeira do seguidor |
| **10** | 4. Leitura de Operações | Autópsia de um ganho de +400%: o que aconteceu com a Petrobras na greve de 2018 | Estudo de Caso Completo | Provar a viabilidade em cenários de crise |
| **11** | 4. Leitura de Operações | O que analisar num gráfico de 30 minutos antes de disparar uma ordem de opção | Tutorial em Vídeo | Demonstrar rigor técnico analítico |
| **12** | 4. Leitura de Operações | Por que uma operação vencedora isolada não prova a consistência de um método | Post Reflexivo | Desconstruir a mentalidade de cassino |
| **13** | 5. Erros Comuns | Os 3 erros fatais que queimam a conta de 90% dos iniciantes em opções | Carrossel de Erros | Gerar identificação e alívio de dores |
| **14** | 5. Erros Comuns | O perigo do spread: por que tentar operar opções sem liquidez é uma cilada | Reel / Demonstração | Alertar sobre custos invisíveis |
| **15** | 5. Erros Comuns | O erro de não ter stop gain: devolver lucros de +200% por ganância | História / Lição | Ensinar disciplina de realização |
| **16** | 6. Bastidores de Análise | Como a equipe do Flash Trader filtra mais de 500 contratos para achar um único sinal | Vídeo de Bastidores | Valorizar o trabalho pesado da curadoria |
| **17** | 6. Bastidores de Análise | O que faz a nossa equipe cancelar um alerta antes mesmo da abertura do pregão | Post de Transparência | Mostrar controle de risco prévio |
| **18** | 6. Bastidores de Análise | O papel dos grandes institucionais: rastreando o rastro das tesourarias | Carrossel Investigativo | Revelar como os tubarões operam |
| **19** | 7. Educação para Iniciantes | Tirando a carteira de motorista: o guia de sobrevivência em opções para leigos | PDF de Boas-Vindas | Reduzir a barreira de entrada |
| **20** | 7. Educação para Iniciantes | Como enviar uma ordem limitada pelo home broker sem errar o código | Tutorial Passo a Passo | Eliminar o medo operacional do clique |
| **21** | 7. Educação para Iniciantes | O simulador sem dinheiro real: como treinar a leitura antes de colocar R$ 500 | Dica Prática | Estimular a prática responsável |
| **22** | 8. Produto e Oferta | A metáfora do Waze: por que ter o GPS faz toda a diferença nos seus resultados | Post Pitch de Curadoria | Conectar o valor do produto à rotina |
| **23** | 8. Produto e Oferta | Como chegam os alertas no celular e o que fazer assim que a mensagem toca | Demonstração em Vídeo | Apresentar a simplicidade de execução |
| **24** | 8. Produto e Oferta | Garantia de 7 dias e desconto especial: a oportunidade de testar o Flash Trader | Carrossel de Conversão | Fechar as inscrições com urgência ética |

---

## PARTE 2 — ROTEIRO AUDIOVISUAL COMPLETO: VÍDEO DE VENDAS / APRESENTAÇÃO FLASH TRADER

- **Tempo Estimado:** 4 minutos
- **Tom:** Enérgico, instigante, fiduciário e extremamente focado em clareza
- **Cenário:** Escritório moderno com iluminação profissional sóbria, tablet com gráficos na mão e telas de monitoramento ao fundo.

---

### [CENA 1 — A ABERTURA DE IMPACTO (00:00 - 00:45)]
*(Câmera abre em plano médio no apresentador. Expressão direta e firme)*

**Apresentador:**
Começar com R$ 500 e chegar a R$ 43.853 em apenas 72 dias.

Se alguém na rua te dissesse algo assim, a sua primeira reação seria achar essa pessoa completamente maluca.

E você estaria coberto de razão para desconfiar. O mercado financeiro está cheio de promessas mágicas que não param em pé.

Mas o que eu quero te mostrar hoje não tem nada a ver com sorte ou milagre. Tem a ver com pura matemática e uma classe de instrumentos que as maiores tesourarias de bancos do mundo usam todos os dias: as **Opções sobre ações**.

Entre abril e junho de 2018, quatro operações coordenadas em opções permitiram uma valorização acumulada de mais de 8.600%.

Foram quatro passos. E hoje você vai entender exatamente como esse mecanismo funciona e como você pode ter acesso a ele.

---

### [CENA 2 — O CONTRASTE COM AS AÇÕES TRADICIONAIS (00:45 - 01:30)]
*(Gráficos elegantes surgem na lateral da tela ilustrando a comparação)*

**Apresentador:**
Investir em ações convencionais é uma excelente estratégia para o longo prazo. Mas tem três grandes limitações:

Primeiro: exige muito capital. Para comprar um lote de boas ações, você precisa desembolsar R$ 4 mil, R$ 5 mil ou até mais.

Segundo: o retorno é lento. Uma ação precisa de meses ou anos para subir 20% ou 30%.

E terceiro: quando a Bolsa despenca, quem só tem ações vê a carteira sangrar sem ter o que fazer.

Com as opções, o jogo muda de figura:

Uma opção custa centavos. Com R$ 30 ou R$ 50 você já monta uma posição.

E como elas possuem uma data de vencimento definida, a variação de preço é muito mais rápida. Se a ação sobe 10%, a opção pode saltar 200%, 300% ou até 400% em poucos dias.

E mais: se a Bolsa cair, você pode comprar opções de venda (as chamadas PUTs) e lucrar alto exatamente com o pânico do mercado.

---

### [CENA 3 — A METÁFORA DO WAZE (01:30 - 02:25)]
*(Apresentador pega o celular na mão com naturalidade)*

**Apresentador:**
Agora, você pode estar se perguntando: *“Mas eu nunca operei uma opção na vida, como eu vou saber qual contrato comprar entre centenas de opções que existem na Bolsa?”*.

É aqui que nós entramos.

Aprender o que é uma opção é como aprender a dirigir: nossos vídeos e guias práticos ensinam qualquer pessoa a dar os primeiros passos em poucos minutos.

Mas dirigir numa cidade desconhecida sem um GPS é pedir para se perder.

A nossa série **Flash Trader System®** funciona como o seu Waze.

A nossa equipe de analistas passa o dia debruçada sobre os gráficos, acompanhando a volatilidade e rastreando os grandes fluxos institucionais.

Quando uma assimetria clara é detectada, nós disparamos um alerta no seu celular por SMS e por e-mail com as instruções mastigadas: o que comprar, até que preço pagar e a hora exata de vender.

Você só precisa seguir o caminho indicado.

---

### [CENA 4 — A QUALIFICAÇÃO PELO RISCO (02:25 - 03:15)]
*(Apresentador dá um passo à frente, tom sério e olho no olho)*

**Apresentador:**
Mas eu preciso ser 100% transparente com você: esta oportunidade não é para todo mundo.

Ganhar dinheiro rápido tem um poder altamente viciante. E a disciplina precisa vir em primeiro lugar.

Por isso, para fazer parte do Flash Trader System, você precisa concordar com duas regras inegociáveis:

Regra número 1: **Comece com pouco dinheiro.**
Você não precisa e não deve colocar o dinheiro das suas contas. Separe R$ 500 livres para testar a ferramenta. Se a operação der certo, o retorno percentual cuidará de transformar essa quantia em algo relevante. Se der errado, sua perda máxima será apenas o pequeno valor que você colocou, sem machucar o seu patrimônio.

Regra número 2: **Siga rigorosamente as instruções de saída.**
Não deixe a ganância falar mais alto. Quando o alerta de realização tocar, coloque o lucro no bolso.

---

### [CENA 5 — A OFERTA E A GARANTIA INCONDICIONAL (03:15 - 04:00)]
*(Aparece na tela a chamada com selo de garantia de 7 dias)*

**Apresentador:**
Se você concorda com essas condições e quer colocar a volatilidade do mercado para trabalhar a seu favor, nós estamos prontos para te receber.

Hoje você terá acesso ao **Flash Trader System®** com uma condição especial de desconto, incluindo todos os relatórios semanais, guias para iniciantes, vídeos tutoriais e o sistema de alertas em tempo real.

E você conta com a nossa garantia de satisfação: se você entrar na série e, dentro de 7 dias, achar que esse mercado não é para você, basta solicitar o cancelamento e devolveremos 100% do valor pago pela assinatura. Sem perguntas e sem ressentimentos.

O risco de testar fica inteiramente nas nossas costas.

Toque no botão abaixo agora mesmo, libere seu acesso à série e comece a receber os próximos alertas do Flash Trader System.

Te vejo lá dentro."""

derivatives_data = [
    (3875, "hook", "Ganchos & Linhas Argumentativas: Choque Numérico, Metáfora do GPS/Waze e Assimetria de Risco",
     "Coleção de 5 variações de ganchos de alta conversão explorando choque de assimetria (+8.670%), a metáfora do Waze operacional, o paradoxo do hedge bancário, qualificação ética pelo risco e alocação de R$ 500.", hook_body),
    (3876, "carousel", "Carrossel Estratégico de 12 Slides: Por Que Opções Não São Ações Menores",
     "Roteiro visual de 12 slides para redes sociais desmistificando o mercado de opções sobre ações, o efeito do tempo (teta), a alavancagem embutida e a importância da curadoria de timing.", carousel_body),
    (3877, "ad", "Template de Anúncio de Resposta Direta: O Mercado de Opções Exige Método, Não Sorte",
     "Copy completa de alta conversão para tráfego pago (Meta Ads e YouTube) contrastando a lentidão das ações tradicionais com a velocidade e assimetria das opções com alertas do Flash Trader System.", ad_body),
    (3878, "letter", "Arquitetura de Carta de Vendas Baseada em Demonstração de 4 Passos, Curadoria 'Waze' e Qualificação de Risco",
     "Framework de copywriting em 15 blocos com abertura por choque numérico, 4 gráficos em cascata, metáfora do Waze, desmistificação de risco de tesouraria bancária e FAQ matador de objeções.", letter_body),
    (3879, "script", "Linha Editorial em 8 Pilares, Matriz de 24 Pautas e Roteiro Audiovisual Flash Trader System",
     "Planejamento editorial de 24 dias úteis em 8 pilares estratégicos e roteiro audiovisual de 4 minutos com rubricas de cena e teleprompter focado em conversão ética de alta volatilidade.", script_body),
]

for d_id, d_type, d_title, d_desc, d_body in derivatives_data:
    d_tags = [
        "Empiricus", "Rodolfo Amstalden", "Flash Trader", "Flash Trader System", 
        "Derivado", d_type.capitalize(), "Copywriting", "Direct Response"
    ]
    d_metadata = {
        "parent_item_id": 3537,
        "study_id": 61,
        "derivative_type": d_type,
        "source_letter": "Carta 30 — Flash Trader System: De R$ 500 para R$ 43.853,08 com apenas 4 operações (Rodolfo Amstalden)",
        "source_study": "Estudo 58"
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
        ) VALUES (%s, NULL, %s, %s, %s, %s, 'Derivado', %s, 'Orion Copywriting Studio / Rodolfo Amstalden', TRUE, NOW(), NOW(), %s);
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
print("\nAll Database Operations for Study 58 Completed Successfully!")
