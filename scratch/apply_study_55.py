import os
import json
import psycopg2
from dotenv import load_dotenv

load_dotenv()
db_url = os.environ.get('DATABASE_URL')

# 1. Read clean text of Carta 27
with open('scratch/carta_27_clean.txt', 'r', encoding='utf-8') as f:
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

# 2. Update library_items ID 3538
primary_title = "Empiricus: M5M PRO (Retorno Garantido) — Uma Estratégia Para Lucrar em 12 Meses (Roberto Altenhofen)"
primary_desc = (
    "Campanha histórica de resposta direta da Empiricus (10 páginas) apresentando o upgrade para o Mercado em 5 Minutos PRO (M5M PRO), "
    "assinado por Roberto Altenhofen. Constrói um modelo de aquisição de baixíssimo atrito ancorado no hábito da newsletter diária gratuita "
    "(150 mil leitores), combinando curadoria acionável de 3 ideias por dia útil com uma estratégia especial de 5 ideias para 12 meses. "
    "O grande mecanismo de fechamento é a 'Garantia de Retorno Vitalícia': caso a estratégia não entregue lucro no período, o assinante "
    "recebe acesso gratuito ao M5M PRO pelo resto da vida."
)

primary_tags = [
    "Empiricus",
    "Roberto Altenhofen",
    "M5M PRO",
    "Mercado em 5 Minutos",
    "Newsletter Premium",
    "Garantia Vitalícia",
    "Curadoria Financeira",
    "Retorno Garantido",
    "Copywriting",
    "Direct Response"
]

primary_metadata = {
    "study_id": 58,
    "source_file": "12. M5M PRO (RETORNO GARANTIDO) _ Empiricus.pdf",
    "pages": 10,
    "product": "Mercado em 5 Minutos PRO (M5M PRO)",
    "expert": "Roberto Altenhofen",
    "original_author": "Roberto Altenhofen / Empiricus",
    "niche": "Finanças / Investimentos / Newsletter Premium",
    "category": "Carta de Vendas",
    "item_type": "letter",
    "awareness_level": "Most Aware (Leitores da Newsletter Gratuita)",
    "framework": "Freemium Upgrade / Daily Curated Signal / Lifetime Risk Reversal",
    "primary_emotion": "Curiosidade / Segurança com Baixíssimo Atrito de Entrada",
    "big_idea": "Você não precisa passar horas procurando notícias e tentando descobrir o que elas significam: uma curadoria diária, concisa e especializada pode transformar acontecimentos de mercado em ideias práticas e oportunidades acionáveis em apenas 2 minutos adicionais de leitura.",
    "unique_mechanism": "M5M PRO — Curadoria diária de 3 ideias acionáveis no final da newsletter matinal, combinada a uma estratégia de 5 ideias para 12 meses e canal aberto direto de dúvidas.",
    "hook": "Retorno Garantido em 12 Meses ou Assinatura M5M PRO Vitalícia Grátis",
    "pricing": {
        "promotional": "R$ 9,90 por mês na assinatura anual (R$ 118,80 no ano)",
        "cash_discount": "16% de desconto adicional no pagamento à vista"
    },
    "guarantee": {
        "performance_guarantee": "Se a estratégia de 12 meses não produzir lucro, assinatura gratuita do M5M PRO pelo resto da vida",
        "satisfaction_guarantee": "Cancelamento nos primeiros 20 dias com reembolso total (deduzido de 10% de taxa de processamento)"
    },
    "deliverables": [
        "Upgrade para a edição diária do Mercado em 5 Minutos PRO (3 ideias práticas por dia útil)",
        "Estratégia paralela de 5 ideias de investimento para lucrar em 12 meses",
        "Canal direto de envio de dúvidas e sugestões de pautas",
        "Bônus: Minissérie / Curso em vídeo para investidores iniciantes"
    ]
}

cur.execute("""
    UPDATE library_items
    SET title = %s,
        description = %s,
        body_text = %s,
        category = 'Carta de Vendas',
        original_author = 'Roberto Altenhofen / Empiricus',
        tags = %s,
        is_active = TRUE,
        updated_at = NOW(),
        metadata_json = %s
    WHERE id = 3538;
""", (
    primary_title,
    primary_desc,
    mod1_text,
    json.dumps(primary_tags, ensure_ascii=False),
    json.dumps(primary_metadata, ensure_ascii=False)
))
print("Updated library_items ID 3538 successfully!")

# 3. Insert or update library_item_studies ID 58
study_title = "Estudo 55 — Empiricus: M5M PRO (Retorno Garantido) — Conversão Freemium, Curadoria Diária e Garantia Vitalícia"

key_takeaways = [
    "A Força da Conversão Freemium de Baixo Atrito: A carta não precisa criar a demanda do zero; ela se apoia no hábito diário pré-existente de mais de 150 mil leitores da newsletter gratuita, oferecendo um upgrade natural por apenas 2 minutos a mais de leitura diária.",
    "A Ancoragem Extrema do Preço de Entrada: Contrastar relatórios de research institucional internacional (US$ 400 a US$ 1.000 mensais) com a assinatura de R$ 9,90 por mês faz com que a decisão de compra pareça financeiramente insignificante.",
    "O Mecanismo da Garantia de Continuidade Vitalícia: A audaciosa promessa de 'Retorno Garantido' é elegantemente estruturada como uma aposta de continuidade: caso a carteira de 5 ideias não dê lucro em 12 meses, o assinante recebe o produto de graça pelo resto da vida.",
    "A Multiplicação de Valor Pelo Volume Anual (Mais de 750 Ideias): A matemática simples (250 dias úteis x 3 ideias por dia) projeta uma percepção avassaladora de valor acumulado para uma assinatura de custo nominal mínimo.",
    "Prova Social Estratégica em Quatro Ângulos Distintos: Os depoimentos da página 2 não são genéricos; cada um valida um pilar específico da oferta: ganho financeiro prático, desmistificação do economês, independência editorial e valor para não-investidores."
]

actionable_steps = [
    "Estruturar uma Camada Paga de Baixo Atrito Sobre um Ativo Gratuito Existente: Se a sua marca já possui uma newsletter, podcast ou comunidade aberta engajada, crie uma versão 'PRO' que entregue o próximo passo acionável em vez de tentar vender um curso complexo.",
    "Quantificar o Volume Acumulado de Entregas no Ano: Transforme entregas pequenas e frequentes (dicas, modelos, auditorias) em um número anual impactante (ex: 'mais de 300 templates validados no ano'), elevando a percepção de custo-benefício.",
    "Utilizar Prova Social Multifacetada para Quebrar Diversas Objeções: Selecione depoimentos que respondam a dúvidas de perfis diferentes (o pragmático que quer ROI, o iniciante que tem medo do jargão e o cético que busca independência).",
    "Adotar Garantia de Continuidade de Serviço para Desarmar Ceticismo: Em vez de prometer devoluções financeiras arriscadas, ofereça acesso prolongado ou vitalício ao seu serviço caso uma meta acordada de processo ou entrega não seja cumprida.",
    "Ancorar a Oferta Frente a Soluções Corporativas Caras: Compare o valor da sua assinatura de entrada com os custos proibitivos de contratar consultorias de prateleira ou ferramentas enterprise, tornando o preço de compra uma pechincha óbvia.",
    "Manter Linha Editorial em 8 Pilares de Curadoria: Alimente a audiência alternando notícias de última hora, desdobramentos de negócios, alertas contra armadilhas populares, bastidores de análise e convites promocionais."
]

framework_breakdown = {
    "hook": "Promessa de uma estratégia de baixo risco e alto retorno em 12 meses, sob garantia de assinatura vitalícia gratuita caso não haja lucro.",
    "antagonist": "O 'economês' complicado dos telejornais, o tempo perdido procurando notícias fragmentadas e os relatórios de corretoras enviesados por conflitos de interesse.",
    "authority": "Roberto Altenhofen e equipe de research da Empiricus (modelo independente sem taxa de corretagem ou comissão de distribuição).",
    "mechanism": "M5M PRO — Seleção diária de 3 ideias mastigadas no final da newsletter matinal, combinada à estratégia paralela de 5 ideias para 12 meses.",
    "offer_stack": "M5M PRO diário + Estratégia de 5 Ideias de Retorno Garantido + Minissérie em vídeo para iniciantes + Canal aberto de dúvidas.",
    "risk_reversal": "Assinatura gratuita para o resto da vida se a estratégia não der lucro em 12 meses + cancelamento em 20 dias com reembolso (taxa 10%)."
}

target_niches = [
    "Newsletters de Curadoria de Negócios, Economia, Tecnologia e Marketing",
    "Serviços de Assinatura de Educação Financeira e Inteligência de Mercado",
    "Consultorias de Comunicação, Síntese de Notícias e Clipping Estratégico",
    "Clubes de Leitura Executiva, Resumos de Livros e Aprendizado Contínuo",
    "Comunidades Pagas B2B e Assinaturas de Micro-Conteúdo Diário"
]

study_metadata = {
    "study_number": 55,
    "letter_number": 27,
    "library_item_id": 3538,
    "author": "Roberto Altenhofen / Empiricus",
    "product": "Mercado em 5 Minutos PRO (M5M PRO)",
    "pages": 10,
    "framework": "Freemium Upgrade & Lifetime Risk Reversal",
    "source_pdf": "12. M5M PRO (RETORNO GARANTIDO) _ Empiricus.pdf"
}

# Delete study 58 if exists, then insert
cur.execute("DELETE FROM library_item_studies WHERE id = 58;")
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
    58,
    3538,
    study_title,
    mod2_text,
    mod3_text,
    json.dumps(key_takeaways, ensure_ascii=False),
    json.dumps(actionable_steps, ensure_ascii=False),
    json.dumps(framework_breakdown, ensure_ascii=False),
    json.dumps(target_niches, ensure_ascii=False),
    json.dumps(study_metadata, ensure_ascii=False)
))
print("Inserted library_item_studies ID 58 successfully!")

# 4. Derivatives 3860 to 3864
cur.execute("DELETE FROM library_items WHERE id BETWEEN 3860 AND 3864;")

# Derivado 1: Hook (3860)
hook_body = """# GANCHOS E LINHAS ARGUMENTATIVAS: CURADORIA EFICIENTE, MENOS PESQUISA E GARANTIA DE CONTINUIDADE
**Item Derivado de Estudo — Estudo 55 / Carta 27 (Roberto Altenhofen / M5M PRO — Retorno Garantido)**
*Coleção Estruturada para Aberturas de Vídeos, E-mails de Resposta Direta e Anúncios de Aquisição*

---

### GANCHO 1 — Menos Pesquisa, Mais Clareza (Venda de Tempo)
- **Headline / Hook:** *"Você não precisa passar a manhã inteira lendo jornais e relatórios para tomar boas decisões. Você só precisa saber exatamente quais duas ou três informações realmente movem o seu dinheiro."*
- **Mecanismo Subjacente:** Economia de esforço cognitivo: trocar o ruído de centenas de manchetes por curadoria mastigada e acionável.
- **Nível de Consciência:** Consciência de Problema (Problem Aware).
- **Emoção Primária:** Alívio de sobrecarga mental e sensação de eficiência.
- **Aplicação Prática:** Assinaturas de inteligência de negócios, curadorias executivas e resumos de mercado.
- **Variação para Abertura de Vídeo:** *"A maioria dos profissionais gasta uma hora por dia tentando ligar os pontos entre inflação, dólar e política. O resultado? Mais confusão e paralisia. Deixa eu te mostrar como nossos assinantes recebem tudo mastigado em apenas dois minutos todas as manhãs."*

---

### GANCHO 2 — A Notícia Não Basta (O Foco nos Desdobramentos)
- **Headline / Hook:** *"Saber o que aconteceu no mercado é fácil; está na capa de qualquer portal gratuito. O que verdadeiramente enriquece é entender o que aquela notícia muda no seu bolso hoje à tarde."*
- **Mecanismo Subjacente:** Diferenciação entre informação commodity e inteligência proprietária de desdobramento.
- **Nível de Consciência:** Consciência de Solução (Solution Aware).
- **Emoção Primária:** Desejo de vantagem competitiva e antecipação.
- **Aplicação Prática:** Newsletters financeiras, consultorias regulatórias e relatórios setoriais.
- **Variação para E-mail:** *"Quando a taxa de juros sobe, a notícia é pública. Mas quais três setores da economia vão sofrer e qual ação específica vai multiplicar a margem de lucro com essa alta? É exatamente isso que entregamos na versão PRO."*

---

### GANCHO 3 — O Custo Invisível de Ligar os Pontos Sozinho
- **Headline / Hook:** *"Enquanto você gasta horas do seu dia tentando decifrar o 'economês' dos especialistas, você está deixando de focar no seu trabalho e na sua família. Ter uma equipe dedicada mastigando tudo não é luxo; é inteligência."*
- **Mecanismo Subjacente:** Tradução didática de jargões técnicos para tomadas de decisão imediatas.
- **Nível de Consciência:** Inconsciente / Consciência de Problema.
- **Emoção Primária:** Frustração com a complexidade superada pela promessa de simplicidade.
- **Aplicação Prática:** B2B SaaS de dados, serviços de contabilidade gerencial e consultorias tributárias.

---

### GANCHO 4 — Informação Que Cabe na Sua Rotina Matinal
- **Headline / Hook:** *"E se o upgrade mais rentável do seu ano custasse menos do que um cafezinho por mês e levasse apenas 2 minutos a mais na sua leitura matinal?"*
- **Mecanismo Subjacente:** Ancoragem dupla de micro-preço (R$ 9,90) e micro-tempo (2 minutos adicionais).
- **Nível de Consciência:** Mais Consciente (Most Aware).
- **Emoção Primária:** Impulso de compra irresistível por baixíssimo atrito.
- **Aplicação Prática:** Upgrades freemium, produtos de micro-assinatura e comunidades pagas.

---

### GANCHO 5 — A Garantia Ousada de Continuidade Vitalícia
- **Headline / Hook:** *"Nós temos tanta convicção no valor da nossa curadoria que fizemos uma aposta: ou a nossa estratégia gera lucro para você em 12 meses, ou você terá a nossa assinatura pelo resto da vida, de graça."*
- **Mecanismo Subjacente:** Risco reverso extremo baseado em continuidade de acesso, eliminando o medo da inação.
- **Nível de Consciência:** Consciência de Produto e Oferta.
- **Emoção Primária:** Segurança institucional inabalável e curiosidade sobre o método."""

# Derivado 2: Carousel (3861)
carousel_body = """# CARROSSEL ESTRATÉGICO DE 12 SLIDES: INFORMAÇÃO NÃO É O MESMO QUE CLAREZA
**Item Derivado de Estudo — Estudo 55 / Carta 27 (Roberto Altenhofen / M5M PRO — Retorno Garantido)**
*Roteiro Visual Completo para Redes Sociais (Instagram / LinkedIn / Threads)*

---

### DIREÇÃO VISUAL E IDENTIDADE DE ARTE
- **Paleta de Cores:** Fundo papel jornal digital / bege quente (#F4F4F0) com grafite escuro (#1C1917) para texto editorial, contrastes em laranja queimado (#EA580C) para a marca PRO e verde floresta (#15803D) para validações de lucro e segurança.
- **Estilo:** Visual limpo, tipografia serifada contemporânea mesclada com sans-serif legível, remetendo a newsletters de prestígio global.

---

### ROTEIRO SLIDE A SLIDE

**SLIDE 1 — CAPA (Quebra de Padrão e Provocação)**
- *Texto Principal:* VOCÊ NÃO PRECISA DE MAIS INFORMAÇÃO. PRECISA SABER O QUE REALMENTE IMPORTA.
- *Subtexto:* Por que tentar acompanhar tudo sozinho está custando o seu tempo e o seu dinheiro.
- *Visual:* Grafismo minimalista de uma pilha caótica de jornais cinzas contraposta a uma xícara de café com um smartphone exibindo 3 pontos dourados.

**SLIDE 2 — A ILUSÃO DO CONSUMO DE NOTÍCIAS**
- *Texto Principal:* O bombardeio diário.
- *Corpo:* Todos os dias você é inundado por notificações, manchetes sensacionalistas e opiniões conflitantes sobre economia, política e investimentos.
- *Destaque:* Consumir mais notícias não significa tomar decisões melhores. Muitas vezes, gera apenas ansiedade.
- *Visual:* Nuvem de palavras com jargões econômicos confusos em tons desbotados.

**SLIDE 3 — O VERDADEIRO PROBLEMA: A FALTA DE FILTRO**
- *Texto Principal:* O trabalho que ninguém quer fazer.
- *Corpo:* O problema não é a falta de dados; é o esforço mental de filtrar o ruído, traduzir o "economês" e descobrir: "O que isso muda na prática para o meu bolso?".
- *Visual:* Ilustração de um funil de inteligência destilando centenas de notícias em insights claros.

**SLIDE 4 — A DIFERENÇA DO MERCADO EM 5 MINUTOS**
- *Texto Principal:* Informação que cabe no seu café da manhã.
- *Corpo:* Criamos uma newsletter que não toma mais de 5 minutos do seu dia. Direta, bem-humorada e focada no que é essencial.
- *Destaque:* Mais de 150 mil leitores começam o dia com a nossa leitura.
- *Visual:* Mockup elegante de um e-mail matinal limpo e perfeitamente diagramado.

**SLIDE 5 — POR QUE NASCEU O M5M PRO?**
- *Texto Principal:* O próximo passo lógico.
- *Corpo:* Os leitores pediram: "Além de saber o que acontece, onde eu coloco o meu dinheiro hoje?". O M5M PRO é a resposta: ao final de cada edição, entregamos 3 ideias práticas de investimento.
- *Destaque:* Leva apenas cerca de 2 minutos a mais para você consumir.
- *Visual:* Comparativo visual mostrando a seção adicional exclusiva destacada em laranja.

**SLIDE 6 — PROVA COM HISTÓRICO: ANTECIPANDO O MERCADO**
- *Texto Principal:* Quando a curadoria evita desastres:
  - Alerta de saída em Brasil Insurance antes do papel despencar mais de 60%.
  - Recomendação fora do radar em Kepler Weber (+130% de ganho).
  - Alerta de compra de dólar quando a moeda ainda negociava abaixo de R$ 2,00.
- *Visual:* Gráficos limpos demonstrando a antecipação de tendências macroeconômicas.

**SLIDE 7 — A MATEMÁTICA DO VALOR ACUMULADO**
- *Texto Principal:* Mais de 750 ideias por ano.
- *Corpo:* São pouco mais de 250 dias úteis no ano. Recebendo 3 ideias exclusivas a cada manhã, você terá acesso a um fluxo ininterrupto de oportunidades rigorosamente pesquisadas por especialistas.
- *Visual:* Contador estilizado marcando 750 ideias / 365 dias.

**SLIDE 8 — CANAL ABERTO DIRETO DE DÚVIDAS**
- *Texto Principal:* Você nunca fica falando sozinho.
- *Corpo:* Assinantes PRO têm canal exclusivo para enviar perguntas sobre os ativos abordados e sugerir temas para as próximas edições da newsletter.
- *Visual:* Ícone de balão de mensagem com selo de resposta prioritária.

**SLIDE 9 — A ESTRATÉGIA PARALELA DE 12 MESES**
- *Texto Principal:* Um plano fechado para o seu ano.
- *Corpo:* Além da curadoria diária, você recebe um material especial com 5 ideias de investimento combinadas para buscar lucro em 12 meses com risco controlado.
- *Visual:* Mockup de um dossiê especial encadernado em formato digital.

**SLIDE 10 — A GARANTIA MAIS OUSADA DA NOSSA HISTÓRIA**
- *Texto Principal:* Risco 100% transferido para a casa:
  - Ou a estratégia de 12 meses gera lucro real para você...
  - Ou a sua assinatura do **M5M PRO será inteiramente GRATUITA pelo resto da sua vida**.
- *Visual:* Selo gráfico dourado com o termo "Garantia Vitalícia de Retorno".

**SLIDE 11 — ANCORAGEM DE PREÇO: MENOS QUE UM CAFÉ**
- *Texto Principal:* Uma pechincha contra o mercado profissional.
- *Corpo:* Relatórios internacionais independentes custam mais de US$ 400 a US$ 1.000 mensais. O M5M PRO custa apenas **R$ 9,90 por mês** (com 16% de desconto à vista).
- *Visual:* Comparativo de preço: US$ 400/mês vs. R$ 9,90/mês.

**SLIDE 12 — CTA FINAL**
- *Texto Principal:* Comece suas manhãs com inteligência acionável.
- *Corpo:* Salve este post e comente **M5M** para fazer o upgrade para a versão PRO com a garantia vitalícia e o bônus para investidores iniciantes.
- *Visual:* Botão de ação destacado e indicação para salvar e compartilhar."""

# Derivado 3: Ad (3862)
ad_body = """# TEMPLATE DE ANÚNCIO DE RESPOSTA DIRETA: CURADORIA QUE TRANSFORMA NOTÍCIA EM DECISÃO
**Item Derivado de Estudo — Estudo 55 / Carta 27 (Roberto Altenhofen / M5M PRO — Retorno Garantido)**
*Copy Modular para Tráfego Pago (Meta Ads, Google Discovery, YouTube Ads e Native Ads)*

---

### HEADLINE PRINCIPAL
**Você recebe notícias o tempo todo. Mas será que está recebendo as informações certas, mastigadas para ajudar nas suas decisões?**

---

### ESTRUTURA MODULAR EM 10 BLOCOS

#### Bloco 1 — Gancho e Identificação de Rotina
Todos os dias você acorda, abre o celular e é bombardeado por dezenas de manchetes sobre juros, dólar, inflação e Bolsa. Mas depois de ler tudo aquilo, a pergunta continua a mesma: o que isso muda na prática para o meu patrimônio hoje?

#### Bloco 2 — O Problema do Excesso de Informação
A verdade é que acompanhar os mercados sozinho virou praticamente um segundo emprego. Tentar decifrar o "economês" dos analistas e ligar os pontos entre as notícias toma horas do seu dia e quase sempre resulta em paralisia ou decisões precipitadas.

#### Bloco 3 — A Solução: Curadoria Acionável em 2 Minutos
O **Mercado em 5 Minutos PRO** foi criado para resolver exatamente isso. Todas as manhãs, você recebe a síntese do que realmente importa e, no final da leitura, destrava **3 ideias práticas e imediatas de investimento** — tudo mastigado em apenas dois minutos adicionais.

#### Bloco 4 — Prova de Antecipação de Tendências
Em menos de um ano, nossos leitores foram alertados sobre a alta do dólar quando ele ainda valia menos de R$ 2,00, a disparada da Selic para 11%, além de capturarem +130% em menos de 9 meses com Kepler Weber e evitarem o colapso de mais de 60% nas ações da Brasil Insurance. *(Retornos passados não garantem rentabilidade futura).*

#### Bloco 5 — Mais de 750 Oportunidades no Seu Ano
Com pouco mais de 250 dias úteis no ano e 3 ideias por edição, o M5M PRO coloca no seu radar mais de 750 oportunidades de investimento em renda fixa, ações, fundos imobiliários e moedas. Você não fica refém de uma única aposta.

#### Bloco 6 — O Bônus Para Iniciantes e Canal Aberto
Você está começando agora? Sem problemas: sua assinatura inclui uma minissérie em vídeo voltada para quem nunca investiu, além de um canal direto aberto para enviar dúvidas e sugerir temas para os editores.

#### Bloco 7 — A Estratégia de 5 Ideias Para 12 Meses
Além do fluxo diário, você destrava imediatamente um material exclusivo com 5 ideias de investimento combinadas para buscar lucro com risco controlado ao longo dos próximos doze meses.

#### Bloco 8 — A Garantia Vitalícia Inédita
Nós assumimos todo o risco da sua decisão: ou essa estratégia de 12 meses cumpre a promessa de lucro, ou **a sua assinatura do M5M PRO será totalmente GRATUITA pelo resto da sua vida**. Além disso, você tem 20 dias para testar tudo com reembolso garantido.

#### Bloco 9 — Preço Simbólico: R$ 9,90 por Mês
Enquanto relatórios de research institucional chegam a custar mais de 400 dólares mensais, o M5M PRO sai por apenas **R$ 9,90 por mês** no plano anual (com **16% de desconto à vista**). Menos do que o valor de um cafezinho na padaria.

#### Bloco 10 — Chamada para Ação (CTA)
Pare de perder tempo tentando decifrar o mercado sozinho.
👉 **Clique no botão abaixo, faça seu upgrade para o M5M PRO e garanta a sua assinatura com a garantia vitalícia de retorno.**"""

# Derivado 4: Letter (3863)
letter_body = """# ARQUITETURA DE CARTA DE CONVERSÃO FREEMIUM E UPGRADE PARA CAMADA PREMIUM
**Item Derivado de Estudo — Estudo 55 / Carta 27 (Roberto Altenhofen / M5M PRO — Retorno Garantido)**
*Framework Completo de Copywriting para Venda de Assinaturas Recorrentes, Newsletters Pagas e Comunidades Exclusivas*

---

### ANATOMIA ESTRUTURAL DA CARTA MODELAR

```
1. HEADLINE DE APOSTA EXTREMA ("Uma estratégia para lucrar em 12 meses... ou assinatura grátis pelo resto da vida")
2. PRESTAÇÃO DE CONTAS DO HISTÓRICO RECENTE (+46%, +33%, +31%, +27%)
3. PROVA SOCIAL MULTIFACETADA (Retorno prático, tradução de economês, independência e valor para iniciantes)
4. A OFERTA FREEMIUM UPGRADE (A newsletter aberta que você já ama + 3 ideias acionáveis diárias)
5. A PROMESSA DE MICRO-TEMPO (Apenas 2 minutos adicionais na sua rotina matinal)
6. CASOS DE ANTECIPAÇÃO MACRO (Dólar abaixo de R$ 2,00, Selic a 11%)
7. O PAR DE ESTUDOS DE CASO EMBLEMÁTICO:
   - Kepler Weber (+130% em menos de 9 meses: a importância de não realizar cedo demais)
   - Brasil Insurance (Queda de 60%: o valor vital de evitar uma catástrofe de patrimônio)
8. A PROJEÇÃO DO VOLUME ANUAL (250 dias úteis x 3 ideias = mais de 750 oportunidades/ano)
9. ANCORAGEM DE MERCADO GLOBAL (BCA Research e relatórios internacionais de US$ 400 a US$ 1.000/mês)
10. APRESENTAÇÃO DO PREÇO NOMINAL MÍNIMO (R$ 9,90 por mês com 16% de desconto à vista)
11. BÔNUS EDUCACIONAL (Minissérie / Curso em vídeo para investidores iniciantes)
12. O DUPLO MECANISMO DE GARANTIA:
   - Garantia de Retorno de 12 Meses (Acesso vitalício gratuito se a carteira não der lucro)
   - Garantia de Satisfação de 20 Dias (Reembolso integral deduzido da taxa de processamento)
13. ORIENTAÇÃO EXPRESSA PARA MIGRAÇÃO DE ASSINANTES DA BASE
14. FECHAMENTO AFETIVO ("À sua saúde financeira, Roberto") E CANAIS DE CONTATO
15. AVISO LEGAL RIGOROSO E IDENTIFICAÇÃO INSTITUCIONAL AGORA INC.
```

---

### MODELO DE APLICAÇÃO: UPGRADE PARA NEWSLETTER PREMIUM DE INTELIGÊNCIA B2B

#### 1. Abertura: A Evolução Natural da Leitura Gratuita
*"Você já acompanha a nossa análise semanal gratuita há meses e sabe o quanto ela ajuda a filtrar o ruído do setor. Hoje, estamos abrindo as portas para quem deseja dar o próximo passo: transformar esse diagnóstico em decisões práticas de contratação e crescimento."*

#### 2. O Valor Adicional em Micro-Tempo
Mostre que a versão PRO não vai sobrecarregar a caixa de entrada do assinante:
- *O Que Permanece:* A síntese clara e objetiva de 5 minutos.
- *O Que Muda:* Uma seção exclusiva de 2 minutos no final com 3 recomendações diretas de ferramentas, fornecedores e táticas de conversão testadas na semana.

#### 3. A Garantia de Continuidade de Serviço
> *"Nós temos certeza de que a nossa curadoria vai economizar dezenas de horas da sua equipe. Por isso, assumimos o risco: se ao longo dos próximos 12 meses o nosso compilado não ajudar sua empresa a validar pelo menos 5 otimizações documentadas, você terá acesso à versão PRO gratuitamente pelo resto da vida."*

Esse modelo reduz a barreira de entrada a zero, fideliza a base de clientes existente e constrói um fluxo de receita recorrente altamente previsível."""

# Derivado 5: Script (3864)
script_body = """# LINHA EDITORIAL EM 8 PILARES, MATRIZ DE 24 PAUTAS E ROTEIRO AUDIOVISUAL M5M PRO
**Item Derivado de Estudo — Estudo 55 / Carta 27 (Roberto Altenhofen / M5M PRO — Retorno Garantido)**
*Planejamento Estratégico de Conteúdo e Roteiro Audiovisual Completo para Gravação*

---

### MATRIZ EDITORIAL EM 8 PILARES ESTRATÉGICOS

1. **Pilar 1 — O Que Mudou Hoje:** Contextualizar os principais fatos econômicos da manhã em linguagem acessível e descontraída.
2. **Pilar 2 — O Que Isso Significa na Prática:** Explicar os desdobramentos reais das notícias para o bolso do cidadão comum e do investidor.
3. **Pilar 3 — Erros Comuns de Interpretação:** Combater armadilhas populares (ex: achar que ação que caiu 50% está barata por definição).
4. **Pilar 4 — Estudos de Caso Reais:** Discutir recomendações históricas bem-sucedidas e os alertas que protegeram os assinantes de quedas graves.
5. **Pilar 5 — O Método de Curadoria e Filtragem:** Revelar os bastidores de como a equipe filtra centenas de notícias para escolher apenas 3 ideias por dia.
6. **Pilar 6 — Bastidores e Equipe:** Mostrar os debates matinais de pauta, reuniões de editores e a rotina de redação antes da abertura dos mercados.
7. **Pilar 7 — Educação Descomplicada:** Traduzir termos do "economês" (Selic, CDI, dividend yield, IPO) em exemplos claros do cotidiano.
8. **Pilar 8 — Oferta e Upgrade PRO:** Apresentar os benefícios da versão PRO, o canal aberto de dúvidas e a garantia vitalícia de retorno.

---

### CALENDÁRIO EDITORIAL — 24 DIAS ÚTEIS DE PUBLICAÇÃO

| Dia | Pilar | Tema / Título do Conteúdo | Formato Sugerido |
| :--- | :--- | :--- | :--- |
| **D1** | Mudou | *3 coisas que aconteceram nesta manhã e que vão impactar seus investimentos.* | Carrossel Matinal |
| **D2** | Significa | *Dólar subindo: quem realmente ganha e quem perde com a moeda alta?* | Vídeo Curto / Reels |
| **D3** | Erros | *A armadilha da faca caindo: por que comprar ação em queda livre pode ser fatal.* | Post de Quebra de Crença |
| **D4** | Casos | *Caso Kepler Weber: como capturamos +130% segurando uma ação fora do radar.* | Estudo de Caso Narrativo |
| **D5** | Método | *Como filtramos 500 notícias por dia para entregar apenas o que importa em 5 min.* | Infográfico de Bastidor |
| **D6** | Educação | *Glossário sem economês: o que é Selic e por que ela afeta a sua vida.* | Carrossel Educativo |
| **D7** | Bastidores | *Mesa de redação: como preparamos a newsletter antes do pregão abrir.* | Stories / Thread |
| **D8** | Oferta | *O que muda da newsletter gratuita para a versão PRO?* | Vídeo Comparativo |
| **D9** | Mudou | *A decisão do Banco Central explicada em 3 minutos para quem tem pressa.* | Carrossel Explicativo |
| **D10** | Significa | *Inflação persistente: onde encontrar ativos que protegem seu poder de compra.* | Post Analítico |
| **D11** | Erros | *O perigo de investir seguindo a dica quente do grupo de amigos.* | Vídeo de Humor / Alerta |
| **D12** | Casos | *Caso Brasil Insurance: o alerta que evitou uma perda de 60% para os assinantes.* | Gráfico Comentado |
| **D13** | Método | *Por que entregamos 3 ideias práticas por dia e como escolher as suas.* | Carrossel Metodológico |
| **D14** | Educação | *Renda fixa com mais de 100% do CDI: mito ou oportunidade real?* | Post Educativo |
| **D15** | Bastidores | *Respondendo dúvidas de assinantes: o canal aberto do M5M PRO na prática.* | Vídeo de Q&A |
| **D16** | Oferta | *Nossa Garantia Vitalícia: por que você terá a assinatura grátis se errarmos.* | Post de Transparência e Risco |
| **D17** | Mudou | *Temporada de balanços: quais empresas surpreenderam o mercado esta semana.* | Carrossel Resumo |
| **D18** | Significa | *Queda nos juros imobiliários: hora de comprar imóveis ou fundos imobiliários?* | Análise de Cenário |
| **D19** | Erros | *O erro clássico de realizar um lucro de 10% e perder uma alta de 100%.* | Reflexão Psicológica |
| **D20** | Casos | *Histórias de leitores: como o Victor e o Ramiro usam o PRO na rotina.* | Post de Depoimento |
| **D21** | Educação | *Minissérie para iniciantes: o passo a passo para quem nunca comprou uma ação.* | Pílula de Bônus |
| **D22** | Bastidores | *Independência editorial: por que não ganhamos comissão de bancos e corretoras.* | Artigo Institucional |
| **D23** | Oferta | *R$ 9,90 por mês: o valor de um cafezinho pelo acompanhamento do seu ano.* | Post de Oferta / Ancoragem |
| **D24** | Fechamento | *Garanta sua vaga na turma com garantia vitalícia antes do fechamento.* | Convite Direto para Upgrade |

---

### ROTEIRO AUDIOVISUAL COMPLETO PARA GRAVAÇÃO (VÍDEO DE VENDAS / UPGRADE COM ROBERTO ALTENHOFEN)

**[CENA 1 — PLANO MÉDIO / ROBERTO ALTENHOFEN COM UMA XÍCARA DE CAFÉ]**
- *Cenário:* Estúdio moderno de gravação com estética de jornalismo premium, tons sóbrios e tela ao fundo exibindo a newsletter matinal.
- *Roberto Altenhofen (tom amigável, direto e confiante):*
  "Se você já faz parte dos mais de cento e cinquenta mil brasileiros que leem o Mercado em 5 Minutos todas as manhãs, você já sabe: informação de qualidade não precisa ser chata, prolixa e nem cheia de economês complicado.
  Mas tem uma pergunta que eu recebo todos os dias na minha caixa de entrada:
  'Roberto, eu já entendi o que está acontecendo no mundo... mas onde exatamente eu coloco o meu dinheiro agora?'"

**[CENA 2 — A APRESENTAÇÃO DO M5M PRO / CORTE PARA PLANO FECHADO]**
- *Roberto Altenhofen:*
  "Foi exatamente para responder a essa pergunta que nós criamos o **Mercado em 5 Minutos PRO**.
  A versão PRO traz tudo o que você já ama na newsletter gratuita, com um acréscimo decisivo no final: todos os dias úteis, nós entregamos três ideias práticas e diretas de investimento.
  São recomendações mastigadas em ações, renda fixa, moedas e fundos, que levam apenas dois minutos adicionais de leitura para você digerir antes de começar o seu dia."

**[CENA 3 — PROVAS DE ANTECIPAÇÃO E PROTEÇÃO DE PATRIMÔNIO]**
- *Roberto Altenhofen:*
  "E isso faz toda a diferença. Foi no PRO que nós alertamos para a alta do dólar abaixo de R$ 2,00, a Selic a 11%, capturamos mais de 130% com Kepler Weber e — talvez o mais importante — emitimos um alerta urgente que salvou nossos assinantes de uma queda de mais de 60% nas ações da Brasil Insurance.
  Ao longo de um ano, são mais de 750 ideias exclusivas no seu radar."

**[CENA 4 — A ESTRATÉGIA DE 12 MESES E A GARANTIA VITALÍCIA]**
- *Roberto Altenhofen:*
  "E para celebrar este momento, eu preparei uma condição que nunca foi feita antes na história da Empiricus.
  Ao fazer o seu upgrade para o PRO hoje, você recebe uma estratégia especial com cinco ideias combinadas para lucrar em 12 meses com risco controlado.
  E nós assumimos todo o risco: se essa estratégia não trouxer lucro ao final de doze meses, **a sua assinatura do M5M PRO será totalmente GRATUITA pelo resto da sua vida**.
  Ou você lucra, ou nunca mais paga um centavo sequer pelo PRO."

**[CENA 5 — PREÇO E CHAMADA PARA AÇÃO]**
- *Roberto Altenhofen:*
  "Tudo isso custa apenas **R$ 9,90 por mês** no plano anual, com dezesseis por cento de desconto adicional se você optar pelo pagamento à vista. Menos do que um cafezinho por mês.
  Acesse o link logo abaixo deste vídeo, faça o seu upgrade e comece a receber as três ideias do PRO já na edição de amanhã de manhã.
  À sua saúde financeira, te vejo do outro lado."
- *(Grafismo final elegante com os detalhes da oferta, selo de garantia vitalícia e botão de acesso).*"""

derivatives_data = [
    (3860, "hook", "Ganchos & Linhas Argumentativas: Curadoria Eficiente, Menos Pesquisa e Garantia de Continuidade",
     "Coleção estruturada de 5 ganchos estratégicos com formulações de copy, níveis de consciência, emoções primárias e variações para campanhas de performance B2B e B2C.", hook_body),
    (3861, "carousel", "Carrossel Estratégico de 12 Slides: Informação Não é o Mesmo Que Clareza",
     "Roteiro visual slide a slide (1 a 12) com direção de arte editorial, desmistificação do economês e copy de conversão para redes sociais.", carousel_body),
    (3862, "ad", "Template de Anúncio de Resposta Direta: Curadoria Que Transforma Notícia em Decisão",
     "Script modular de 10 blocos de alta conversão para tráfego pago (Meta Ads, Google, YouTube), explorando economia de tempo, prova de antecipação e garantia vitalícia.", ad_body),
    (3863, "letter", "Arquitetura de Carta de Conversão Freemium e Upgrade Para Camada Premium",
     "Framework de carta de vendas com 15 seções persuasivas, modelando a transição de newsletter aberta para camada paga com micro-preço e risco reverso de longo prazo.", letter_body),
    (3864, "script", "Linha Editorial em 8 Pilares, Matriz de 24 Pautas e Roteiro Audiovisual M5M PRO",
     "Planejamento editorial de 24 dias úteis distribuídos em 8 pilares e roteiro audiovisual completo de vídeo de vendas/apresentação com rubricas de cena e teleprompter com Roberto Altenhofen.", script_body),
]

for d_id, d_type, d_title, d_desc, d_body in derivatives_data:
    d_tags = [
        "Empiricus", "Roberto Altenhofen", "M5M PRO", "Mercado em 5 Minutos", 
        "Derivado", d_type.capitalize(), "Copywriting", "Direct Response"
    ]
    d_metadata = {
        "parent_item_id": 3538,
        "study_id": 58,
        "derivative_type": d_type,
        "source_letter": "Carta 27 — M5M PRO: Retorno Garantido (Roberto Altenhofen / Empiricus)",
        "source_study": "Estudo 55"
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
        ) VALUES (%s, NULL, %s, %s, %s, %s, 'Derivado', %s, 'Orion Copywriting Studio / Roberto Altenhofen', TRUE, NOW(), NOW(), %s);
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
print("\nAll Database Operations for Study 55 Completed Successfully!")
