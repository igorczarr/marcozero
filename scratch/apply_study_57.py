import os
import json
import psycopg2
from dotenv import load_dotenv

load_dotenv()
db_url = os.environ.get('DATABASE_URL')

# 1. Read clean text of Carta 29
with open('scratch/carta_29_clean.txt', 'r', encoding='utf-8') as f:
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

# 2. Update library_items ID 3536
primary_title = "Empiricus: Você Já Viu Um Investimento em Imóveis Desta Maneira? — Fundos Imobiliários (FIIs Degustação)"
primary_desc = (
    "Campanha clássica de resposta direta da Empiricus (10 páginas) introduzindo a modalidade de Fundos de Investimento Imobiliário (FIIs) para a pessoa física. "
    "A narrativa constrói o contraste entre a compra tradicional de imóvel físico (alto capital, burocracia, imposto de renda e yield líquido de 0,31% a.m.) e o "
    "investimento fracionado em cotas de FIIs (isenção fiscal, liquidez diária, diversificação e yield alegado acima de 0,95% a.m. — 3x superior). "
    "Utiliza a parábola do vizinho Alfredo e a metáfora do 'Banco Imobiliário', estrutura 10 vantagens competitivas, ancora a urgência na inflexão da taxa Selic "
    "e oferece a assinatura da série anual com 50% de desconto por R$ 9,90/mês."
)

primary_tags = [
    "Empiricus",
    "Fundos Imobiliários",
    "FIIs",
    "FIIs Degustação",
    "Renda Imobiliária",
    "Alfredo",
    "Banco Imobiliário",
    "Yield",
    "Curadoria",
    "Copywriting",
    "Direct Response"
]

primary_metadata = {
    "study_id": 60,
    "source_file": "14. Fiis Degustação _ Empiricus.pdf",
    "pages": 10,
    "product": "Série Fundos Imobiliários Empiricus",
    "original_author": "Empiricus",
    "niche": "Finanças / Investimentos / Fundos Imobiliários (FIIs)",
    "category": "Carta de Vendas",
    "item_type": "letter",
    "awareness_level": "Problem / Solution Aware",
    "framework": "Story-Contrast-10-Benefits-Curatorship",
    "primary_emotion": "Esperança / Curiosidade / Desejo de Renda Passiva",
    "big_idea": "Você não precisa ter o dinheiro para comprar um apartamento inteiro para viver de renda imobiliária: com cotas fracionadas de FIIs, você adquire participação nos melhores empreendimentos do país, recebe aluguéis mensais isentos de IR e potencializa seu retorno com gestão profissional e diversificação.",
    "unique_mechanism": "Fundos de Investimento Imobiliário (FIIs) & Curadoria Especializada — Aquisição fracionada de portfólio imobiliário institucional com liquidez diária e monitoramento contínuo de vacância, contratos e ciclos de juros.",
    "hook": "Você já viu um investimento em imóveis desta maneira? / A grama do vizinho / Alfredo e os 10 mil reais.",
    "pricing": {
        "promotional": "R$ 9,90 ao mês",
        "regular": "R$ 19,90 ao mês",
        "discount": "50%"
    },
    "deliverables": [
        "1 ano de relatórios e acompanhamento semanal da carteira de Fundos Imobiliários",
        "Monitoramento contínuo de vacância, contratos, preços de cotas e absorção imobiliária",
        "Recomendações periódicas de compra e venda de cotas",
        "Acesso à área de membros exclusiva da Empiricus"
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
    WHERE id = 3536;
""", (
    primary_title,
    primary_desc,
    mod1_text,
    json.dumps(primary_tags, ensure_ascii=False),
    json.dumps(primary_metadata, ensure_ascii=False)
))
print("Updated library_items ID 3536 successfully!")

# 3. Insert Study ID 60
study_title = "Estudo 57 — Empiricus: FIIs Degustação — Parábola de Comparação Social, Metáfora do Banco Imobiliário, 10 Vantagens e Curadoria Recorrente"

key_takeaways = [
    "Parábola do Vizinho e Comparação Social: A história de Alfredo e o vizinho que comprou carro novo ancora o desejo humano de progresso patrimonial sem recorrer a jargões técnicos antecipados.",
    "Metáfora do Banco Imobiliário: Ter uma casinha em cada bairro do tabuleiro traduz visualmente o conceito abstrato de diversificação fracionada e redução de risco para o investidor leigo.",
    "Contraste Numérico de Rendimento (0,31% vs. 0,95%): A proporção de 3x mais renda mensal simplifica a tomada de decisão contra a ineficiência e o custo de vacância do aluguel físico tradicional.",
    "Curadoria Como Objeção Resolvida: Se há mais de 100 fundos na Bolsa, o valor da assinatura deixa de ser 'o que é FII' e passa a ser o acompanhamento contínuo dos melhores analistas.",
    "Timing Macroeconômico com a Curva da Selic: A analogia do terreno baldio (shopping vs. cemitério) conecta a política monetária diretamente à valorização imobiliária futura."
]

actionable_steps = [
    "Utilizar Analogias Lúdicas para Conceitos Complexos: Traduza investimentos ou serviços sofisticados em metáforas conhecidas do cotidiano (como jogos de tabuleiro ou comparações de vizinhança).",
    "Não Destruir o Mercado Tradicional (Fazer a Concessão): Valide a modalidade clássica ('comprar imóveis continua válido') antes de apresentar a alternativa mais eficiente, desarmando o ceticismo.",
    "Organizar a Argumentação em Lista Estruturada de Vantagens: Apresente 10 benefícios claros (acessibilidade, liquidez, gestão, diversificação) cobrindo todas as frentes de atrito.",
    "Posicionar o Excesso de Opções Como Justificativa da Assinatura: Mostre que o universo de produtos é amplo demais para navegar sozinho, transferindo o valor para a curadoria semanal.",
    "Vincular o Ciclo Econômico a um Gatilho de Urgência: Explique como a reversão de juros ou ciclos de mercado premia quem se posiciona antes do consenso.",
    "Preservar a Fidelidade Documental em Lacunas de Garantia: Não inventar cláusulas contratuais inexistentes ou ilegíveis, mantendo rigor analítico de compliance."
]

framework_breakdown = {
    "hook": "Você já viu um investimento em imóveis desta maneira? / A história de Alfredo e o vizinho com carro novo.",
    "contrast": "Opção A (Imóvel tradicional com 0,31% líquido e burocracia) vs. Opção B (FIIs com rendimento mensal 3x superior, isento de IR e liquidez diária).",
    "metaphor": "O tabuleiro do Banco Imobiliário: ter uma casinha em cada bairro ao mesmo tempo.",
    "ten_advantages": "Acessibilidade, Isenção Fiscal, Menor Risco, Menos Burocracia, Liquidez, Custo Baixo, Gestão Profissional, Qualidade dos Imóveis, Proteção Inflacionária, Rentabilidade.",
    "curatorship": "Mais de 100 fundos na Bolsa: a complexidade de selecionar e acompanhar vacância e contratos transforma a curadoria na razão da compra.",
    "macro_urgency": "Ciclo da Selic: analogia do terreno (shopping vs. cemitério) estimulando entrada antes do corte de juros.",
    "offer": "Série Fundos Imobiliários por R$ 9,90/mês (50% de desconto sobre R$ 19,90) para 1 ano de relatórios e acompanhamento de carteira."
}

target_niches = [
    "Casas de Análise, Research Financeiro e Portais de Educação em Investimentos",
    "Plataformas de Crowdfunding Imobiliário, Securitizadoras e Tokenização de Ativos",
    "Clubes de Compra Coletiva, Franquias Compartilhadas e Investimentos Fracionados",
    "Consultorias de Planejamento Patrimonial e Gestão de Portfólio para Pessoa Física",
    "Empresas de Tecnologia B2B que Vendem Curadoria e Seleção de Ferramentas Complexas"
]

study_metadata = {
    "study_number": 57,
    "letter_number": 29,
    "library_item_id": 3536,
    "author": "Empiricus",
    "product": "Série Fundos Imobiliários",
    "pages": 10,
    "framework": "Fractional Ownership & Curatorship Subscription",
    "source_pdf": "14. Fiis Degustação _ Empiricus.pdf"
}

cur.execute("DELETE FROM library_item_studies WHERE id = 60;")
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
    60,
    3536,
    study_title,
    mod2_text,
    mod3_text,
    json.dumps(key_takeaways, ensure_ascii=False),
    json.dumps(actionable_steps, ensure_ascii=False),
    json.dumps(framework_breakdown, ensure_ascii=False),
    json.dumps(target_niches, ensure_ascii=False),
    json.dumps(study_metadata, ensure_ascii=False)
))
print("Inserted library_item_studies ID 60 successfully!")

# 4. Insert 5 Derivatives (IDs 3870..3874)
cur.execute("DELETE FROM library_items WHERE id BETWEEN 3870 AND 3874;")

# Derivado 1: Hook (3870)
hook_body = """# GANCHOS & LINHAS ARGUMENTATIVAS: QUEBRA DE BARREIRA, COMPARAÇÃO SOCIAL E A METÁFORA DO BANCO IMOBILIÁRIO
**Item Derivado de Estudo — Estudo 57 / Carta 29 (Empiricus / FIIs Degustação)**
*Diretrizes e Variações de Entrada Persuasiva para Tráfego Direto, Vídeos Curtos e E-mails*

---

### VISÃO GERAL DO FRAMEWORK
A Carta 29 opera sobre um mecanismo duplo de alta eficácia psicológica: a **quebra de crença limitante de capital** (não é preciso comprar uma propriedade inteira) combinada com a **comparação social cotidiana** (a história do vizinho Alfredo que comprou carro novo investindo no mercado imobiliário com pouco capital). Os ganchos abaixo adaptam esses princípios para produtos de investimento, educação, plataformas coletivas e serviços B2B de curadoria.

---

### GANCHO 1 — Quebra de Barreira de Capital (Acessibilidade)
- **Headline / Hook:** *"Você acredita que investir no mercado imobiliário exige ter R$ 200 mil ou R$ 500 mil à vista na conta bancária? Existe uma forma de ser dono dos melhores prédios do país com menos de R$ 100."*
- **Mecanismo Subjacente:** Eliminação imediata do maior atrito de entrada da categoria (exigência de grande volume de capital acumulado).
- **Nível de Consciência:** Consciência de Problema (Problem Aware).
- **Emoção Primária:** Alívio, curiosidade e empoderamento financeiro.
- **Aplicação Prática:** Research de fundos imobiliários, plataformas de equity crowdfunding e investimentos fracionados.
- **Variação para Redes Sociais:** *"Muita gente passa a vida sonhando em viver de aluguel, mas desiste achando que precisa comprar um apartamento inteiro. O que quase ninguém te conta é que você pode receber aluguéis mensais direto na sua conta começando com o valor de uma pizza."*

---

### GANCHO 2 — A Comparação Social e a Parábola do Vizinho
- **Headline / Hook:** *"Sabe aquela história de que a grama do vizinho sempre parece mais verde? Às vezes não é sorte nem loteria: ele apenas descobriu um caminho financeiro mais inteligente que o seu."*
- **Mecanismo Subjacente:** Gatilho da curiosidade e inveja produtiva canalizada para a busca de conhecimento.
- **Nível de Consciência:** Inconsciente / Consciência de Problema.
- **Emoção Primária:** Inquietação social, desejo de equiparação de padrão de vida.
- **Aplicação Prática:** Newsletters de finanças pessoais, mentorias de negócios e assinaturas de investimento.
- **Variação para E-mail:** *"Quando Alfredo viu o carro novo na garagem do vizinho, pensou logo em promoção ou herança. Quando descobriu que o vizinho estava comprando imóveis pelo Brasil inteiro com R$ 10 mil, a ficha dele caiu. Veja o que ele descobriu."*

---

### GANCHO 3 — A Metáfora do Banco Imobiliário (Diversificação sem Complicação)
- **Headline / Hook:** *"E se em vez de apostar todas as suas economias em um único imóvel físico, você pudesse colocar uma casinha em cada bairro do tabuleiro do Banco Imobiliário?"*
- **Mecanismo Subjacente:** Tradução lúdica e visual do conceito financeiro de diversificação de risco entre múltiplos ativos.
- **Nível de Consciência:** Consciência de Solução (Solution Aware).
- **Emoção Primária:** Segurança psicológica e entusiasmo pela diversificação tangível.
- **Aplicação Prática:** Gestão patrimonial, fundos imobiliários, marketplaces de ativos alternativos.

---

### GANCHO 4 — O Contraste Brutal de Eficiência (0,31% Líquido vs. 0,95% Isento)
- **Headline / Hook:** *"Por que a maioria das pessoas insiste em comprar apartamentos para alugar e amargar 0,3% ao mês após pagar imposto e condomínio, quando existem ativos pagando o triplo sem desconto de IR?"*
- **Mecanismo Subjacente:** Constraste matemático irrevogável que expõe o custo de oportunidade da opção tradicional.
- **Nível de Consciência:** Consciência de Solução / Mais Consciente.
- **Emoção Primária:** Indignação com a ineficiência passada e avidez por maior rentabilidade líquida.
- **Aplicação Prática:** Campanhas comparativas diretas, consultoria tributária e planejamento de renda passiva.

---

### GANCHO 5 — O Filtro da Curadoria (A Cura do Excesso de Informação)
- **Headline / Hook:** *"O difícil no mercado hoje não é encontrar onde investir; é saber qual escolher entre mais de 100 opções disponíveis sem cair em armadilhas de yield falso."*
- **Mecanismo Subjacente:** Posicionamento da curadoria profissional como o único ativo de real valor em mercados saturados.
- **Nível de Consciência:** Consciência de Produto (Product Aware).
- **Emoção Primária:** Busca por clareza, proteção contra fraudes e economia de tempo."""

# Derivado 2: Carousel (3871)
carousel_body = """# CARROSSEL ESTRATÉGICO DE 12 SLIDES: VOCÊ PRECISA COMPRAR UM IMÓVEL INTEIRO PARA VIVER DE RENDA?
**Item Derivado de Estudo — Estudo 57 / Carta 29 (Empiricus / FIIs Degustação)**
*Roteiro Visual Completo para Redes Sociais (Instagram / LinkedIn / Threads)*

---

### SLIDE 1 — CAPA (Gancho Visual & Quebra de Padrão)
- **Texto Principal:** Você realmente precisa comprar um imóvel inteiro para viver de renda?
- **Subtítulo:** A maioria das pessoas passa décadas juntando dinheiro para o modelo tradicional... sem saber que existe um caminho muito mais eficiente.
- **Elemento Visual:** Imagem dividida ao meio: de um lado, a planta pesada de um prédio com um cadeado e cifrão gigante; do outro lado, um smartphone exibindo notificações de rendimentos pingando na conta.

---

### SLIDE 2 — O SONHO TRADICIONAL (A Opção A)
- **Texto Principal:** O sonho de viver de aluguel é antigo e legítimo.
- **Corpo:** Comprar uma casa ou apartamento, alugar para um inquilino e ver o dinheiro cair todo mês na conta. Gerações inteiras construíram patrimônio assim.
- **Elemento Visual:** Ilustração clássica de uma casa de tijolos com placa de "Aluga-se".

---

### SLIDE 3 — A REALIDADE DA OPÇÃO A (Os Atritos Invisíveis)
- **Texto Principal:** Mas você já colocou a ponta do lápis na prática?
- **Corpo:**
  • Exige um capital enorme (R$ 200 mil a R$ 500 mil para começar).
  • Se o inquilino sair, a vacância é de 100% (o IPTU e condomínio saem do seu bolso).
  • Burocracia de cartório, escritura, reformas e imobiliária.
  • Rendimento líquido real muitas vezes não passa de 0,3% ao mês após o Imposto de Renda.
- **Elemento Visual:** Ícones de calculadora, boleto de imposto vencido e chaves antigas.

---

### SLIDE 4 — O SEGREDO DO VIZINHO (Apresentação da Alternativa)
- **Texto Principal:** E se houvesse uma Opção B?
- **Corpo:** Da mesma natureza dos imóveis, mas que permite ser dono de fatias dos maiores galpões logísticos, hospitais e edifícios corporativos do país com pouco capital.
- **Elemento Visual:** Gráfico simples mostrando uma cota fracionada de um grande arranha-céu moderno.

---

### SLIDE 5 — COMO FUNCIONAM OS FIIs (O Mecanismo)
- **Texto Principal:** Fundos de Investimento Imobiliário (FIIs).
- **Corpo:** São condomínios fechados que captam recursos para comprar grandes empreendimentos imobiliários. Ao comprar cotas na Bolsa, você se torna co-proprietário e tem direito a receber o lucro dos aluguéis mensalmente.
- **Elemento Visual:** Diagrama mostrando: Cotistas -> Fundo Coletor -> Grandes Empreendimentos -> Aluguéis Mensais Distribuídos.

---

### SLIDE 6 — A METÁFORA DO BANCO IMOBILIÁRIO (Diversificação Tangível)
- **Texto Principal:** Como jogar Banco Imobiliário na vida real.
- **Corpo:** Em vez de concentrar todo o seu dinheiro em um único apartamento na sua rua, você pode ter uma 'casinha' em cada bairro nobre do país: shoppings em São Paulo, galpões no Rio, lajes em Brasília.
- **Elemento Visual:** Tabuleiro estilizado de Banco Imobiliário com pequenas casas coloridas distribuídas em diferentes capitais.

---

### SLIDE 7 — AS VANTAGENS QUE FAZEM A DIFERENÇA
- **Texto Principal:** Por que milhares de investidores migraram para as cotas?
- **Corpo:**
  1. Acessível: comece com R$ 10, R$ 50 ou R$ 100.
  2. Isenção Fiscal: rendimentos mensais livres de IR para pessoas físicas.
  3. Liquidez: precisa do dinheiro? Venda suas cotas com um clique pelo celular.
  4. Gestão Profissional: especialistas negociam contratos e cuidam da manutenção.
- **Elemento Visual:** Lista em cards estilizados com ícones verdes de checagem.

---

### SLIDE 8 — A REGRA DE OURO: NÃO OLHE APENAS O YIELD
- **Texto Principal:** Mas atenção: nem todo fundo imobiliário é bom negócio!
- **Corpo:** Um fundo pagar um dividendo alto no mês passado não significa que ele continuará pagando. Pode haver inquilinos inadimplentes prestes a sair, contratos vencendo ou prédios mal localizados.
- **Elemento Visual:** Alerta visual amarelo com gráfico de rendimento que desaba após um pico ilusório.

---

### SLIDE 9 — O TRABALHO PESADO DA ESCOLHA (O Dilema dos +100 Fundos)
- **Texto Principal:** São mais de 100 fundos listados no mercado brasileiro.
- **Corpo:** Como saber qual deles tem contratos atípicos de longo prazo, taxas de vacância seguras e inquilinos de primeira linha como gigantes do e-commerce e multinacionais?
- **Elemento Visual:** Nuvem de códigos de ativos (tickers) e gráficos complexos sugerindo a barreira de análise.

---

### SLIDE 10 — A SOLUÇÃO: CURADORIA ESPECIALIZADA
- **Texto Principal:** Você não precisa virar um analista imobiliário de tempo integral.
- **Corpo:** Uma equipe de especialistas visita os empreendimentos, lê contratos detalhados, analisa a saúde financeira dos locatários e entrega a carteira recomendada pronta para você.
- **Elemento Visual:** Foto de prancheta de auditoria, planta baixa e relatório executivo elegante.

---

### SLIDE 11 — CONHEÇA A SÉRIE FUNDOS IMOBILIÁRIOS
- **Texto Principal:** Tudo o que você precisa para receber seus primeiros proventos este mês.
- **Corpo:**
  • Carteira recomendada com os fundos mais sólidos e promissores do mercado.
  • Relatórios semanais de acompanhamento e alertas em tempo real.
  • Guia passo a passo para abrir conta e comprar cotas pelo celular.
  • Condição especial de degustação com 50% de desconto.
- **Elemento Visual:** Mockup digital do relatório da série no tablet e no celular.

---

### SLIDE 12 — CTA & FECHAMENTO
- **Texto Principal:** Pronto para colocar os maiores empreendimentos do Brasil para trabalhar para você?
- **Corpo:** Clique no link da bio e acesse a série completa com a carteira recomendada de FIIs por apenas R$ 9,90/mês.
- **Elemento Visual:** Botão chamativo de ação com indicação de clique no perfil."""

# Derivado 3: Ad (3872)
ad_body = """# TEMPLATE DE ANÚNCIO DE RESPOSTA DIRETA: DA CASA FÍSICA À CARTEIRA DE IMÓVEIS
**Item Derivado de Estudo — Estudo 57 / Carta 29 (Empiricus / FIIs Degustação)**
*Copy Completa de Alta Conversão para Tráfego Pago (Meta Ads / Google Discovery / YouTube)*

---

### FICHA TÉCNICA DO ANÚNCIO
- **Formato:** Copy de Anúncio Long-Form para Feed / Anúncio em Vídeo com Legendas Dinâmicas
- **Objetivo:** Assinatura Front-End de Série Recorrente de Baixo Valor (R$ 9,90/mês)
- **Público-Alvo:** Homens e mulheres de 30 a 65 anos interessados em aposentadoria, imóveis, poupança, aluguel e renda passiva
- **Ângulo Central:** Quebra da ilusão do imóvel físico tradicional vs. a eficiência dos Fundos Imobiliários

---

### COPY DO ANÚNCIO (TEXTO PRINCIPAL)

**Headline do Feed:** Você já viu um investimento em imóveis desta maneira? (Comece com menos de R$ 100)

Você provavelmente cresceu ouvindo que o melhor investimento do mundo é comprar uma casa ou um apartamento para colocar para alugar.

E faz sentido. Ver os aluguéis caindo religiosamente todo mês na conta traz uma sensação incomparável de segurança para os estudos dos filhos e para uma aposentadoria tranquila.

Só que tem um grande problema:

Para comprar um imóvel razoável hoje, você precisa desembolsar R$ 300 mil, R$ 500 mil ou entrar em um financiamento de 30 anos que vai devorar boa parte do seu salário em juros.

E quando você finalmente consegue comprar o imóvel?

Você descobre que a dor de cabeça está apenas começando:
• Inquilino que atrasa o pagamento ou estraga o imóvel;
• Períodos de vacância em que o IPTU e o condomínio saem direto do seu bolso;
• Custos de transferência, taxas de cartório e reformas intermináveis;
• E a mordida voraz do Imposto de Renda no final de todo mês, reduzindo seu ganho real a míseros 0,3% a.m.

Felizmente, existe uma alternativa que os investidores mais inteligentes do mercado utilizam há anos:

**A Opção B: Os Fundos de Investimento Imobiliário (FIIs).**

Pense nisso como um tabuleiro de Banco Imobiliário.

Em vez de amarrar todo o seu dinheiro em quatro paredes em um único endereço, você pode adquirir pequenas fatias (cotas) dos maiores e melhores empreendimentos imobiliários do país:

• Galpões logísticos alugados para gigantes do e-commerce mundial;
• Hospitais e clínicas de primeira linha;
• Shoppings centers lotados nas principais capitais;
• Prédios corporativos de alto padrão na Faria Lima.

**O que muda na sua vida prática?**

1. **Acessibilidade total:** Você não precisa de meio milhão de reais. Com R$ 100 você já compra suas primeiras cotas.
2. **Renda mensal no seu bolso:** Os rendimentos são depositados mensalmente na sua conta da corretora.
3. **Isenção de Imposto de Renda:** Para pessoas físicas, os proventos mensais são 100% isentos de IR.
4. **Zero dor de cabeça operacional:** Você não atende telefone de inquilino pedindo conserto de torneira; gestores profissionais cuidam de toda a burocracia.
5. **Liquidez diária:** Se você precisar do dinheiro, vende suas cotas pelo aplicativo em segundos, sem esperar meses para fechar negócio.

*“Mas como saber em quais fundos investir entre mais de 100 opções na Bolsa?”*

Essa é exatamente a nossa função.

Nossa equipe de analistas especializados analisa semanalmente taxas de vacância, solidez dos contratos, localização dos ativos e capacidade de pagamento dos locatários.

Nós separamos o joio do trigo e entregamos para você a **Carteira Recomendada de Fundos Imobiliários** pronta para seguir.

Um ano inteiro de relatórios e acompanhamento custaria normalmente R$ 19,90 ao mês.

Mas, nesta condição especial de degustação, você pode ter acesso imediato a todas as recomendações por **APENAS R$ 9,90 ao mês** (50% de desconto).

É menos que o valor de um cafezinho por semana para ter o respaldo dos melhores analistas cuidando da sua renda imobiliária.

👉 **Clique no botão abaixo, conheça a carteira recomendada e comece a receber seus primeiros aluguéis ainda este mês.**

---
**CTA do Botão:** [Quero Conhecer a Carteira de FIIs — 50% OFF]"""

# Derivado 4: Letter (3873)
letter_body = """# ARQUITETURA DE CARTA DE VENDAS BASEADA EM MODELO A/B, 10 BENEFÍCIOS E ASSINATURA DE CURADORIA
**Item Derivado de Estudo — Estudo 57 / Carta 29 (Empiricus / FIIs Degustação)**
*Framework Completo de Copywriting para Venda de Assinaturas de Research, Curadoria B2B e Modelos Fracionados*

---

### ESTRUTURA SECCIONAL DA CARTA (14 BLOCOS ESTRATÉGICOS)

#### BLOCO 1: O GANCHO DE CONTRASTE E A PARÁBOLA COTIDIANA
- **Abertura:** Interrogação desafiadora que questiona o senso comum da categoria (*"Você já viu um investimento em imóveis desta maneira?"*).
- **Narrativa de Identificação:** Introdução de um personagem comum (Alfredo) enfrentando a limitação real do leitor (quer ter renda passiva e segurança para a família, mas só possui R$ 10.000).
- **O Incidente Desencadeador:** O vizinho com carro novo revela que está investindo em múltiplos empreendimentos pelo país com pouco dinheiro.

#### BLOCO 2: A OPOSIÇÃO BINÁRIA (OPÇÃO A vs. OPÇÃO B)
- **A Opção A (O Caminho Tradicional):** Comprar o imóvel físico inteiro. A carta faz uma concessão honesta: *"Não vamos negar esta modalidade, muita gente enriqueceu com ela"*. Isso desarma o ceticismo imediato.
- **A Barreira da Opção A:** Capital proibitivo, burocracia, liquidez zero, vacância integral e rendimento líquido comprimido (0,31% a.m.).
- **A Opção B (O Caminho Mais Eficiente):** Participação fracionada em múltiplos ativos da mesma natureza com rendimento significativamente superior e menor risco.

#### BLOCO 3: A METÁFORA CENTRAL VISUAL
- **O Banco Imobiliário:** Traduzir um conceito abstrato (securitização e cotas de fundos) em uma imagem universal: *"Que tal ter uma casinha em cada bairro do tabuleiro do Banco Imobiliário?"*.

#### BLOCO 4: O CONTRASTE NUMÉRICO IRREVOGÁVEL
- Comparação matemática direta entre duas taxas: 0,31% líquido contra 0,95% isento de IR.
- Proclamação da grande promessa fundamentada: **3x superior** à média do aluguel comum.

#### BLOCO 5: O DECALOGO DE VANTAGENS COMPETITIVAS (AS 10 PROVAS)
Apresentação em tópicos numerados de alta digestibilidade:
1. Mais Acessível (entrada com frações mínimas de capital);
2. Isenção Fiscal (vantagem tributária líquida);
3. Menor Risco (diversificação por múltiplos imóveis, inquilinos e regiões);
4. Menos Burocracia (gestão de contratos e papelada terceirizada);
5. Liquidez Diária (negociação imediata em Bolsa via home broker);
6. Custo Baixo de Transação (corretagens irrisórias comparadas aos 6% de corretagem tradicional);
7. Gestão Profissional (especialistas dedicados à administração dos ativos);
8. Qualidade dos Imóveis (acesso a empreendimentos 'Triple A' fora do alcance da pessoa física);
9. Proteção Inflacionária (contratos corrigidos por IPCA/IGP-M);
10. Rentabilidade Superior (histórico de distribuição superior à média física).

#### BLOCO 6: A INTRODUÇÃO DA GRANDE OBJEÇÃO (O PROBLEMA DO EXCESSO)
- Se os FIIs são tão incríveis, por que o leitor não faz tudo sozinho?
- Revelação da complexidade: existem mais de 100 fundos listados na Bovespa. A rentabilidade passada (dividend yield isolado) é uma armadilha.

#### BLOCO 7: O TRABALHO INVISÍVEL DOS ANALISTAS (A CURADORIA)
- Explicar os bastidores da análise: visitas presenciais aos prédios, conversas com executivos do setor, monitoramento de índices de vacância, estudo de zoneamento urbano e absorção de mercado.
- A tese de posicionamento: o valor do serviço não é a informação pura, mas a **curadoria filtrada**.

#### BLOCO 8: A TESE MACROECONÔMICA E O GATILHO DE TIMING
- Conectar a oferta ao ciclo econômico mais amplo: o ciclo da taxa Selic.
- A analogia do terreno ao lado de casa: o anúncio de um shopping dispara o valor do imóvel; o anúncio de um cemitério derruba.
- O argumento de urgência: comprar cotas baratas antes que o Banco Central encerre o ciclo de alta e inicie os cortes de juros.

#### BLOCO 9: A ANCORAGEM DE PREÇO E A OFERTA DE DEGUSTAÇÃO
- Preço de referência ancorado: R$ 19,90 ao mês.
- Oferta irresistível de entrada com 50% de desconto: **R$ 9,90 ao mês**.
- Redução radical de atrito para decisão por impulso lógico.

#### BLOCO 10: O FECHAMENTO NARRATIVO CIRCULAR
- Retorno ao personagem inicial (Alfredo): ele agora tem a vida tranquila que desejava, aproveita os mesmos benefícios do vizinho e sua própria grama está mais verde.
- O leitor é convidado a ter o mesmo destino.

#### BLOCO 11: CALL TO ACTION (CHAMADA DIRETA PARA AÇÃO)
- Botão direto de checkout e múltiplos canais de suporte (WhatsApp, telefone fixo e e-mail).

#### BLOCO 12: DECLARAÇÃO DE CONFIANÇA & TRANSPARÊNCIA
- Redução de risco com mensagem de apoio e termos formais de compliance institucional."""

# Derivado 5: Script (3874)
script_body = """# LINHA EDITORIAL EM 8 PILARES, MATRIZ DE 24 PAUTAS E ROTEIRO AUDIOVISUAL FIIs DEGUSTAÇÃO
**Item Derivado de Estudo — Estudo 57 / Carta 29 (Empiricus / FIIs Degustação)**
*Planejamento de Conteúdo de 24 Dias Úteis e Roteiro de Vídeo para Conversão Front-End*

---

## PARTE 1 — MATRIZ EDITORIAL DE 24 DIAS ÚTEIS (8 PILARES ESTRATÉGICOS)

| Dia | Pilar Editorial | Pauta & Tema Específico | Formato Recomendado | Objetivo Estratégico |
| :---: | :--- | :--- | :--- | :--- |
| **01** | 1. Entenda os FIIs | O que você realmente compra quando adquire uma cota de FII? | Carrossel Educativo | Desmistificar a natureza do ativo |
| **02** | 1. Entenda os FIIs | A diferença prática entre Fundos de Tijolo e Fundos de Papel | Reel / Shorts Didático | Construir taxonomia básica |
| **03** | 1. Entenda os FIIs | O passo a passo técnico: como abrir conta e achar um FII no aplicativo | Tutorial em Vídeo | Reduzir a barreira tecnológica |
| **04** | 2. Renda e Proventos | A verdade sobre o Dividend Yield: o que o número alto pode estar escondendo | Post Estático / Gráfico | Alertar sobre armadilhas de rendimento |
| **05** | 2. Renda e Proventos | Rendimento mensal vs. Retorno Total: por que não focar apenas no 'pinga-pinga' | Carrossel Analítico | Elevar a maturidade do investidor |
| **06** | 2. Renda e Proventos | Como a isenção de Imposto de Renda turbina seus ganhos no longo prazo | Infográfico Comparativo | Evidenciar a vantagem tributária |
| **07** | 3. Qualidade dos Ativos | Taxa de Vacância: quando um prédio vazio é oportunidade e quando é cilada | Post Texto / Thread | Demonstrar profundidade analítica |
| **08** | 3. Qualidade dos Ativos | O que os contratos típicos e atípicos revelam sobre o seu risco | Reel Explicativo | Traduzir jargão jurídico-imobiliário |
| **09** | 3. Qualidade dos Ativos | Concentração de Inquilinos: o perigo de depender de um único locatário | Carrossel de Estudo de Caso | Provar a necessidade de diversificação |
| **10** | 4. Gestão e Governança | O que faz exatamente o gestor do seu fundo (e por que ele ganha taxa de gestão) | Vídeo / Depoimento | Valorizar a gestão profissional |
| **11** | 4. Gestão e Governança | Como decifrar um Relatório Gerencial em menos de 10 minutos | Guia em PDF / Carrossel | Ensinar leitura de documentos |
| **12** | 4. Gestão e Governança | O que observar quando sai um Fato Relevante no mercado | Post de Alerta Rápido | Demonstrar velocidade de cobertura |
| **13** | 5. Risco e Liquidez | Por que uma cota de FII oscila todo dia na Bolsa se o prédio continua parado? | Reel Filosófico / Mercado | Eliminar o susto da volatilidade |
| **14** | 5. Risco e Liquidez | Liquidez de mercado: a facilidade de resgatar seu dinheiro em 2 dias úteis | Comparativo Visual | Contrastar com meses de venda física |
| **15** | 5. Risco e Liquidez | 5 riscos que o corretor de imóveis tradicional nunca te contou | Carrossel Polêmico | Desconstruir crenças tradicionais |
| **16** | 6. Juros e Macroeconomia | A Curva da Selic explicada com a metáfora do terreno baldio e o shopping | Vídeo de Animação | Tornar a macroeconomia fascinante |
| **17** | 6. Juros e Macroeconomia | Inflação alta protege ou corrói seus fundos imobiliários? | Infográfico de Indicadores | Explicar repasse de IPCA/IGP-M |
| **18** | 6. Juros e Macroeconomia | Por que quem espera o Banco Central cortar os juros perde a maior valorização | Post de Timing de Mercado | Criar senso de urgência macro |
| **19** | 7. Estudos de Caso | Por dentro de um galpão logístico gigante: como a Empiricus analisa um ativo | Vídeo de Visita Técnica | Construir autoridade presencial |
| **20** | 7. Estudos de Caso | Comparando dois fundos do mesmo setor: por que um vale o risco e o outro não | Carrossel Comparativo A vs B | Demonstrar o método de seleção |
| **21** | 7. Estudos de Caso | O que fizemos quando um fundo da nossa carteira perdeu o maior inquilino | História de Bastidores | Provar transparência e manejo de risco |
| **22** | 8. Produto e Oferta | Como funciona a série Fundos Imobiliários e o que você recebe toda semana | Unboxing Digital / Demonstração | Apresentar entregáveis da assinatura |
| **23** | 8. Produto e Oferta | A história de quem começou com R$ 100 e hoje recebe aluguéis de dezenas de cotas | Prova Social / Depoimento | Inspirar e comprovar viabilidade |
| **24** | 8. Produto e Oferta | Acesso com 50% de desconto: por que R$ 9,90/mês é a melhor decisão para sua renda | Post Pitch Direto | Fechar conversão do ciclo mensal |

---

## PARTE 2 — ROTEIRO AUDIOVISUAL COMPLETO: VÍDEO DE VENDAS / APRESENTAÇÃO FIIs

- **Tempo Estimado:** 3 minutos e 30 segundos
- **Tom:** Didático, intimista, revelador e inspirador
- **Cenário:** Estúdio minimalista e aconchegante com uma maquete elegante de edifício corporativo na mesa lateral e gráficos limpos em tela.

---

### [CENA 1 — A ABERTURA NARRATIVA (00:00 - 00:35)]
*(Câmera fecha no apresentador, expressão acolhedora e curiosa)*

**Apresentador:**
Você já reparou como a grama do vizinho parece sempre mais verde?

*(Sorriso leve)*

A gente vê alguém próximo trocando de carro, reformando a casa ou viajando com a família e a primeira coisa que pensa é: “Puxa, será que ganhou na loteria? Será que foi promovido?”.

Foi exatamente isso que aconteceu com o Alfredo.

Ele passava os dias trabalhando duro, sonhando em ter uma renda mensal garantida de aluguéis para pagar a faculdade dos filhos e ter uma aposentadoria tranquila. Mas ele olhava para o extrato da poupança e via apenas 10 mil reais.

Quem consegue comprar um imóvel com 10 mil reais hoje em dia?

*(Câmera se aproxima em plano fechado)*

Foi quando ele conversou com o vizinho... e descobriu um segredo que mudou tudo.

---

### [CENA 2 — O CONTRASTE DAS DUAS OPÇÕES (00:35 - 01:15)]
*(Na tela divide-se: de um lado um bloco cinza 'Opção A', do outro um moderno 'Opção B')*

**Apresentador:**
O vizinho do Alfredo não comprou um apartamento. Ele comprou cotas de dezenas de empreendimentos pelo país inteiro.

Veja bem: existem duas opções para investir em imóveis.

A Opção A é a que 99% das pessoas conhecem: juntar centenas de milhares de reais, comprar uma casa de tijolos, procurar inquilino, pagar cartório, arcar com o condomínio quando ficar vazio e ainda entregar até 27,5% do aluguel para o Imposto de Renda. No final, sobra para você algo em torno de 0,3% líquido ao mês.

É pouco. E dá trabalho demais.

Mas existe a Opção B.

---

### [CENA 3 — A METÁFORA DO BANCO IMOBILIÁRIO (01:15 - 01:55)]
*(Apresentador pega uma casinha de maquete na mão com leveza)*

**Apresentador:**
Lembra do jogo Banco Imobiliário?

Que tal ter uma casinha em cada bairro nobre do país?

Com os Fundos de Investimento Imobiliário, você pode comprar frações dos melhores prédios corporativos da Faria Lima, de galpões alugados para gigantes do comércio eletrônico e de shoppings centers movimentados.

Você não precisa de 500 mil reais. Com 100 reais, ou até com 10 reais, você já se torna co-proprietário.

E o melhor: todo mês, o aluguel proporcional ao seu número de cotas cai direto na sua conta bancária. Livre de Imposto de Renda para pessoa física.

Nos fundos recomendados pela nossa equipe, esse rendimento mensal chega a ser até três vezes superior à média do aluguel comum.

---

### [CENA 4 — A BARREIRA DA CURADORIA (01:55 - 02:40)]
*(O apresentador fica sério, postura de autoridade consultiva)*

**Apresentador:**
Mas aqui entra o detalhe que ninguém te avisa na internet:

Existem mais de 100 fundos imobiliários negociados na Bolsa brasileira.

Se você escolher apenas aquele que pagou o dividendo mais alto no mês passado, pode cair numa grande armadilha. Prédios antigos, contratos prestes a vencer e inquilinos que estão saindo podem arruinar seu resultado.

É exatamente por isso que nós existimos.

A equipe da Empiricus não se limita a olhar planilhas. Nossos analistas visitam os empreendimentos, conversam com gestores, analisam a taxa de vacância e o zoneamento das cidades.

Nós fazemos todo o trabalho pesado de garimpo para entregar a você, toda semana, a lista exata dos fundos mais seguros e rentáveis do mercado.

---

### [CENA 5 — A OFERTA IRRESISTÍVEL DE DEGUSTAÇÃO (02:40 - 03:30)]
*(Aparece na tela a assinatura com selo promocional de 50% OFF)*

**Apresentador:**
E para que você não tenha desculpa para continuar adiando a construção da sua renda imobiliária, preparamos uma condição única de degustação.

Um ano inteiro de acompanhamento e relatórios da série **Fundos Imobiliários** custaria normalmente 19 reais e 90 centavos ao mês.

Mas hoje, clicando no botão abaixo deste vídeo, você vai garantir o acesso completo por **APENAS 9 reais e 90 centavos ao mês**.

São 50% de desconto. Menos que o valor de um refrigerante na padaria para ter os melhores analistas do país monitorando seus investimentos imobiliários.

Dê ao seu dinheiro a chance de render com solidez e proteção contra a inflação.

Clique no botão abaixo agora mesmo e comece a ver os seus primeiros aluguéis caírem na conta.

A gente se vê do outro lado."""

derivatives_data = [
    (3870, "hook", "Ganchos & Linhas Argumentativas: Quebra de Barreira, Comparação Social e a Metáfora do Banco Imobiliário",
     "Coleção de 5 variações de ganchos de alta conversão explorando quebra de barreira de capital, a história do vizinho Alfredo, metáfora de Banco Imobiliário, contraste 3x de rentabilidade e curadoria.", hook_body),
    (3871, "carousel", "Carrossel Estratégico de 12 Slides: Você Precisa Comprar um Imóvel Inteiro Para Viver de Renda?",
     "Roteiro visual de 12 slides para redes sociais desconstruindo o modelo tradicional de comprar apartamento físico e apresentando as 10 vantagens do investimento fracionado em FIIs.", carousel_body),
    (3872, "ad", "Template de Anúncio de Resposta Direta: Da Casa Física à Carteira de Imóveis",
     "Copy completa de alta conversão para tráfego pago (Meta Ads e YouTube) contrastando a dor de cabeça com inquilino e IR com a renda mensal isenta dos Fundos Imobiliários.", ad_body),
    (3873, "letter", "Arquitetura de Carta de Vendas Baseada em Modelo A/B, 10 Benefícios e Assinatura de Curadoria",
     "Framework de copywriting em 12 blocos com modelo binário (Opção A vs. Opção B), metáfora central lúdica, decalogo de vantagens competitivas e oferta de baixo atrito.", letter_body),
    (3874, "script", "Linha Editorial em 8 Pilares, Matriz de 24 Pautas e Roteiro Audiovisual FIIs Degustação",
     "Planejamento editorial de 24 dias úteis em 8 pilares estratégicos e roteiro audiovisual de 3min30s com rubricas de cena e teleprompter para conversão front-end de FIIs.", script_body),
]

for d_id, d_type, d_title, d_desc, d_body in derivatives_data:
    d_tags = [
        "Empiricus", "Fundos Imobiliários", "FIIs", "FIIs Degustação", 
        "Derivado", d_type.capitalize(), "Copywriting", "Direct Response"
    ]
    d_metadata = {
        "parent_item_id": 3536,
        "study_id": 60,
        "derivative_type": d_type,
        "source_letter": "Carta 29 — FIIs Degustação: Você já viu um investimento em imóveis desta maneira? (Empiricus)",
        "source_study": "Estudo 57"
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
print("\nAll Database Operations for Study 57 Completed Successfully!")
