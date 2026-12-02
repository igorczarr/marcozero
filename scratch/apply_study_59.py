import os
import json
import psycopg2
from dotenv import load_dotenv

load_dotenv()
db_url = os.environ.get('DATABASE_URL')

# 1. Read clean text of Carta 31
with open('scratch/carta_31_clean.txt', 'r', encoding='utf-8') as f:
    text = f.read()

mod1_pos = text.find("MÓDULO 1 — RECONSTITUIÇÃO TRADUZIDA PÁGINA A PÁGINA")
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

# 2. Update library_items ID 3546
primary_title = "Money Map Press: Desperate for a New Drug — Passport Club & The Tinnitus Biotech Opportunity (Mike Ward)"
primary_desc = (
    "Campanha histórica clássica da Money Map Press (50 páginas, dezembro de 2015) assinada pelo publisher Mike Ward. "
    "Utiliza a dor humana devastadora de 16 milhões de americanos sofrendo de tinnitus (zumbido severo) como porta de entrada emocional "
    "para uma tese de investimento especulativo em uma pequena empresa de biotecnologia em fase final de testes clínicos (Fase 3). "
    "Estrutura uma modelagem econômica agressiva (TAM de US$ 5,25 bilhões e múltiplos farmacêuticos de 6x receita) e conecta essa tese à "
    "venda de um membership vitalício de alto valor: o Passport Club (US$ 7.900), acompanhado por um cheque de incentivo de US$ 2.000, "
    "sorteio de Tesla Model S, Apple Watch como presente garantido e duas garantias (30 dias de satisfação e 70 operações de três dígitos em 2016)."
)

primary_tags = [
    "Money Map Press",
    "Mike Ward",
    "Passport Club",
    "Biotecnologia",
    "Biotech",
    "Tinnitus",
    "High-Ticket",
    "Membership Vitalício",
    "Cheque de Incentivo",
    "Copywriting",
    "Direct Response"
]

primary_metadata = {
    "study_id": 62,
    "source_file": "1. Desperate for New Drug - Passport Club.pdf",
    "pages": 50,
    "product": "Passport Club (Money Map Press)",
    "expert": "Mike Ward, Ernie Tremblay, Tom Gentile, Keith Fitz-Gerald, Shah Gilani, Kent Moors, Michael Robinson",
    "original_author": "Mike Ward / Money Map Press",
    "niche": "Finanças / Biotecnologia / Membership High-Ticket",
    "category": "Carta de Vendas",
    "item_type": "letter",
    "awareness_level": "Problem / Solution Aware",
    "framework": "Human Pain-Biotech Thesis-TAM Multiplier-High Ticket Membership-Check & Luxury Bribes",
    "primary_emotion": "Empatia / Ganância Especulativa / Exclusividade de Clube",
    "big_idea": "Uma pequena empresa desconhecida pode estar prestes a aprovar o primeiro medicamento para uma condição que atinge mais de 50 milhões de pessoas (tinnitus); para se antecipar a essa valorização bilionária e ter acesso aos melhores analistas do mundo para o resto da vida, você precisa se tornar membro do Passport Club.",
    "unique_mechanism": "Passport Club Lifetime Access + Tinnitus Biotech Opportunity — Acesso vitalício a todo o ecossistema de publicações de pesquisa da Money Map Press, com cheque de US$ 2.000 para investimento inicial na microcap de biotecnologia.",
    "hook": "16 milhões de americanos desesperados por um novo medicamento para zumbido / O sofrimento de não conseguir dormir, trabalhar ou viver em silêncio.",
    "pricing": {
        "entry_fee": "US$ 7.900",
        "maintenance_annual": "US$ 199",
        "check_incentive": "US$ 2.000 de volta",
        "net_cost_perceived": "US$ 5.900"
    },
    "guarantees": [
        "Garantia de Satisfação de 30 dias com reembolso de 100%",
        "Garantia de Desempenho de 70 operações com ganhos de 100%+ em 2016"
    ],
    "deliverables": [
        "Acesso vitalício a todos os serviços premium de research da Money Map Press",
        "Relatório de inteligência especial sobre a biotech de tinnitus",
        "Cheque de US$ 2.000 enviado pelos correios",
        "Apple Watch de 42mm enviado gratuitamente",
        "Entrada automática no sorteio do Tesla Model S 85D"
    ]
}

cur.execute("""
    UPDATE library_items
    SET title = %s,
        description = %s,
        body_text = %s,
        category = 'Carta de Vendas',
        tags = %s,
        original_author = 'Mike Ward / Money Map Press',
        item_type = 'letter',
        is_active = TRUE,
        updated_at = NOW(),
        metadata_json = %s
    WHERE id = 3546;
""", (
    primary_title,
    primary_desc,
    mod1_text,
    json.dumps(primary_tags, ensure_ascii=False),
    json.dumps(primary_metadata, ensure_ascii=False)
))
print("Updated library_items ID 3546 successfully!")

# 3. Insert Study ID 62
study_title = "Estudo 59 — Money Map Press: Desperate for a New Drug — Dor Humana, Modelagem TAM x Múltiplos, Membership High-Ticket e Cheque de Buy-In"

key_takeaways = [
    "Transição da Dor Humana Para a Tese de Investimento: A carta inicia com a aflição devastadora do tinnitus (insônia, desespero, pensamentos suicidas) criando empatia profunda e conferindo justificativa moral à oportunidade de lucro.",
    "Modelagem TAM x Múltiplo Farmacêutico: A simplificação visual da matemática (prevalência x taxa de adoção de 5% x US$ 2.500 por tratamento x 6x receita) gera projeções de capitalização de bilhões de dólares a partir de uma microcap de US$ 3.",
    "O Cheque de Incentivo de US$ 2.000 Como Redutor de Fricção: Devolver US$ 2.000 do valor pago de US$ 7.900 sob o pretexto de 'financiar a compra das ações por nossa conta' tangibiliza a oferta e cria a ilusão de investimento sem risco próprio.",
    "Empilhamento Maciço de Valor de Assinaturas (US$ 39.800/ano): A ancoragem de dezenas de publicações de especialistas (energia, tecnologia, opções, trading, short selling) faz com que a taxa única vitalícia pareça uma pechincha matemática.",
    "Auditoria de Risco Clínico e Regulatório: A análise externa comprova que resultados de Fase 3 não garantem aprovação (a FDA até hoje não possui droga específica aprovada para tinnitus), evidenciando a fragilidade ética de prometer certezas médicas."
]

actionable_steps = [
    "Construir Empatia Sem Explorar Sofrimento Clínico: Utilize histórias humanas concretas para explicar necessidades de mercado, mas mantenha limites éticos sem induzir decisões financeiras pelo desespero emocional.",
    "Exibir Premissas Explícitas em Modelagens de Mercado: Ao estimar receitas futuras, apresente cenários conservadores, base e otimistas, incluindo taxas de falha clínica, concorrência e diluição acionária.",
    "Estruturar Incentivos de 'Buy-In' Financeiro com Transparência: Se oferecer créditos, cashback ou cheques de incentivo, deixe claro que o benefício reduz o custo da taxa de entrada, mas não elimina o risco do ativo investido.",
    "Desmembrar Associações Vitalícias de Serviços de Elite: Crie ofertas high-ticket empilhando todo o ecossistema de soluções da empresa, com taxa anual simbólica de manutenção para cobrir custos operacionais.",
    "Separar Garantia Comercial de Resultados de Mercado: Estruture períodos de satisfação (30 a 60 dias) para a entrega dos relatórios, deixando explícito que perdas de capital próprio não são cobertas.",
    "Utilizar Brindes Físicos de Alto Status para Materializar Serviços Digitais: Presentes tangíveis de tecnologia ou itens de luxo enviados pelo correio aumentam a taxa de retenção e diminuem pedidos de reembolso."
]

framework_breakdown = {
    "hook": "16 milhões de americanos desesperados por um novo medicamento para zumbido.",
    "clinical_mechanism": "Antagonista de receptores de glutamato para bloquear disparos espontâneos no nervo auditivo causados por trauma acústico.",
    "financial_mechanism": "TAM de 16M (EUA) + 26M (Europa) a 5% de penetração x US$ 2.500 x 6x múltiplo = US$ 12B a US$ 31B de valuation projetado.",
    "low_liquidity_urgency": "Apenas 20 mil ações negociadas por dia e 17M retidas por fundos: a escassez de ações é usada para justificar o fechamento rápido das vagas do clube.",
    "high_ticket_offer": "Passport Club por US$ 7.900 vitalício (mais US$ 199/ano de manutenção) dando acesso a mais de US$ 39.800/ano em pesquisas financeiras.",
    "tangible_bribes": "Cheque de US$ 2.000 para compra das ações + Apple Watch garantido + Sorteio de Tesla Model S 85D de US$ 85 mil.",
    "guarantees": "Garantia de 30 dias de satisfação total + Garantia de 70 operações com ganhos de 100%+ em 2016."
}

target_niches = [
    "Publicadoras de Research Financeiro, Newsletters de Investimento e Clubes de Assinatura High-Ticket",
    "Fundos de Investimento em Biotecnologia, Saúde e Ativos Inovadores de Longo Prazo",
    "Comunidades de Investidores Anjo, Venture Capital e Rodadas Pré-IPO de Empresas Privadas",
    "Programas de Educação Médica Continuada e Associações Profissionais de Saúde e Tecnologia",
    "Empresas de SaaS B2B com Pacotes All-Access Vitalícios e Clubes de Clientes Fundadores"
]

study_metadata = {
    "study_number": 59,
    "letter_number": 31,
    "library_item_id": 3546,
    "author": "Mike Ward / Money Map Press",
    "product": "Passport Club (Money Map Press)",
    "pages": 50,
    "framework": "Human Pain, Biotech Valuation & High-Ticket Membership Stacking",
    "source_pdf": "1. Desperate for New Drug - Passport Club.pdf"
}

cur.execute("DELETE FROM library_item_studies WHERE id = 62;")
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
    62,
    3546,
    study_title,
    mod2_text,
    mod3_text,
    json.dumps(key_takeaways, ensure_ascii=False),
    json.dumps(actionable_steps, ensure_ascii=False),
    json.dumps(framework_breakdown, ensure_ascii=False),
    json.dumps(target_niches, ensure_ascii=False),
    json.dumps(study_metadata, ensure_ascii=False)
))
print("Inserted library_item_studies ID 62 successfully!")

# 4. Insert 5 Derivatives (IDs 3880..3884)
cur.execute("DELETE FROM library_items WHERE id BETWEEN 3880 AND 3884;")

# Derivado 1: Hook (3880)
hook_body = """# GANCHOS & LINHAS ARGUMENTATIVAS: A DISTÂNCIA ENTRE DESCOBERTA E MERCADO, DOR HUMANA E A PROVA DE MÚLTIPLOS
**Item Derivado de Estudo — Estudo 59 / Carta 31 (Mike Ward / Passport Club & Biotech Tinnitus)**
*Diretrizes e Variações de Abertura Persuasiva para Tráfego Direto, E-mails de Aquisição e Reels/Shorts*

---

### VISÃO GERAL DO FRAMEWORK
A Carta 31 utiliza uma das arquiteturas mais complexas e sofisticadas do copywriting financeiro mundial: ela conecta um **problema humano de escala epidêmica** (o sofrimento silencioso do tinnitus que afeta dezenas de milhões de pessoas) a uma **tese técnica de biotecnologia** (bloqueio de glutamato no nervo auditivo), transforma essa ciência em uma **modelagem de TAM agressiva** e converte o desejo em um **membership vitalício high-ticket (Passport Club de US$ 7.900)** com **incentivo de cheque físico de US$ 2.000**. Os ganchos abaixo adaptam esses princípios com rigor técnico e ético.

---

### GANCHO 1 — A Distância Entre Descoberta Científica e Mercado
- **Headline / Hook:** *"Uma descoberta em laboratório pode parecer revolucionária no papel. Mas você sabe exatamente o que precisa acontecer entre um ensaio clínico de Fase 3 e o faturamento real antes de colocar um único centavo nessa ação?"*
- **Mecanismo Subjacente:** Quebra da ingenuidade de investimento científico; posicionamento da curadoria especializada como filtro de sobrevivência.
- **Nível de Consciência:** Consciência de Problema (Problem Aware).
- **Emoção Primária:** Prudência analítica, curiosidade intelectual e aversão ao erro cego.
- **Aplicação Prática:** Research de biotecnologia, fundos de venture capital, análise de healthtechs e inovação farmacêutica.
- **Variação para Redes Sociais:** *"Mais de 90% das pessoas que investem em ações de saúde perdem dinheiro porque compram a manchete da cura em vez de analisar os endpoints do ensaio clínico. Veja o checklist de 5 etapas que nós usamos antes de avaliar qualquer biotech."*

---

### GANCHO 2 — A Dor Humana Transformada em Necessidade de Mercado
- **Headline / Hook:** *"Imagine passar 24 horas por dia com um apito ensurdecedor dentro do ouvido, sem conseguir dormir, trabalhar ou conversar em paz. Agora imagine o tamanho da oportunidade para a primeira empresa que levar uma solução aprovada a 50 milhões de pessoas nessa situação."*
- **Mecanismo Subjacente:** Conexão entre empatia humana profunda e o conceito econômico de mercado endereçável total (TAM) não atendido.
- **Nível de Consciência:** Inconsciente / Consciência de Problema.
- **Emoção Primária:** Empatia moral somada à percepção de assimetria de mercado.
- **Aplicação Prática:** Campanhas de investimento temático, private equity em saúde e captação para soluções médicas pioneiras.

---

### GANCHO 3 — O Mecanismo do Cheque de Adesão (Incentivo de Buy-In)
- **Headline / Hook:** *"E se a própria casa de análise colocasse um cheque de R$ 5.000 nas suas mãos para você montar sua primeira posição recomendada, cobrindo seu pontapé inicial na estratégia?"*
- **Mecanismo Subjacente:** Redução radical do atrito financeiro de entrada através de benefício tangível de co-financiamento / buy-in.
- **Nível de Consciência:** Consciência de Solução (Solution Aware).
- **Emoção Primária:** Alívio financeiro, sensação de ganho antecipado e reciprocidade instantânea.
- **Aplicação Prática:** Venda de produtos high-ticket, associações executivas, consultorias corporativas com aporte inicial subsidiado.

---

### GANCHO 4 — O Empilhamento de Valor Vitalício (A Desconstrução da Assinatura Anual)
- **Headline / Hook:** *"Se você somar o custo de contratar separadamente relatórios de tecnologia, energia, trading e ações globais, gastaria mais de R$ 40 mil por ano. Por que continuar pagando renovações eternas quando você pode travar acesso vitalício a todo o ecossistema por uma fração desse valor?"*
- **Mecanismo Subjacente:** Ancoragem extrema de preço de tabela contrastada com a taxa única de membership fundador.
- **Nível de Consciência:** Mais Consciente (Most Aware).
- **Emoção Primária:** Ambição racional, senso de oportunidade econômica irrevogável.
- **Aplicação Prática:** Lançamentos de planos Lifetime, comunidades de investidores e pacotes corporativos All-Access.

---

### GANCHO 5 — O Paradoxo da Baixa Liquidez (A Faca de Dois Gumes)
- **Headline / Hook:** *"Quando uma empresa negocia apenas 20 mil ações por dia, uma onda repentina de investidores pode fazer a cotação explodir — mas também pode travar a sua saída na hora de realizar o lucro. Você sabe como operar microcaps sem virar refém da falta de liquidez?"*
- **Mecanismo Subjacente:** Revelação de risco oculto de microcaps transformado em prova de autoridade e necessidade de acompanhamento técnico.
- **Nível de Consciência:** Consciência de Produto.
- **Emoção Primária:** Respeito pela transparência técnica e desejo de proteção de capital."""

# Derivado 2: Carousel (3881)
carousel_body = """# CARROSSEL ESTRATÉGICO DE 12 SLIDES: DA DESCOBERTA CIENTÍFICA À TESE DE INVESTIMENTO
**Item Derivado de Estudo — Estudo 59 / Carta 31 (Mike Ward / Passport Club & Biotech Tinnitus)**
*Roteiro Visual Completo para Redes Sociais (Instagram / LinkedIn / Threads)*

---

### SLIDE 1 — CAPA (Gancho Visual & Quebra de Padrão)
- **Texto Principal:** Uma descoberta médica incrível não vira um bom investimento automaticamente.
- **Subtítulo:** Antes de se empolgar com uma manchete sobre um 'novo medicamento milagroso', existem 5 filtros que você precisa checar.
- **Elemento Visual:** Imagem estilizada dividida: de um lado um tubo de ensaio brilhante de laboratório; do outro uma planilha financeira com gráfico de risco e pontos de interrogação.

---

### SLIDE 2 — O ERRO MAIS COMUM: COMPRAR A MANCHETE
- **Texto Principal:** A armadilha do mercado endereçável gigante.
- **Corpo:** 'Existem 50 milhões de pessoas sofrendo dessa condição no mundo! Se a empresa vender para 5%, ela vai valer bilhões!'. Quem nunca ouviu esse argumento? No papel a conta fecha em segundos, mas na prática farmacêutica a realidade é outra.
- **Elemento Visual:** Ilustração de uma multidão de silhuetas com uma calculadora brilhando ao centro.

---

### SLIDE 3 — FILTRO 1: O QUE OS ENSAIOS REALMENTE MOSTRARAM?
- **Texto Principal:** Nem toda melhora é clinicamente relevante.
- **Corpo:**
  • O estudo foi feito contra placebo com duplo-cego?
  • O tamanho da amostra foi estatisticamente representativo?
  • O 'endpoint primário' foi atingido com significância ou a empresa mudou o critério no meio do caminho?
- **Elemento Visual:** Prancheta de auditoria clínica com carimbo de verificação científica.

---

### SLIDE 4 — FILTRO 2: FASE 3 NÃO É APROVAÇÃO
- **Texto Principal:** A distância entre o teste final e a prateleira.
- **Corpo:** Muitas biotechs chegam à Fase 3 e naufragam na revisão das agências regulatórias (como FDA e Anvisa). As agências podem exigir novos ensaios, restringir a bula a um grupo mínimo ou rejeitar a droga por efeitos colaterais ocultos.
- **Elemento Visual:** Diagrama das fases clínicas (Fase 1 -> Fase 2 -> Fase 3 -> Barreira Regulatória da FDA).

---

### SLIDE 5 — FILTRO 3: QUEM VAI PAGAR A CONTA? (O Reembolso)
- **Texto Principal:** Ter o remédio aprovado não garante receita imediata.
- **Corpo:** Quem pagará os US$ 2.500 por tratamento? Os planos de saúde e governos aceitarão cobrir o custo? Se as seguradoras considerarem a terapia opcional ou experimental, a adesão cai drasticamente.
- **Elemento Visual:** Ícones de apólice de seguro de saúde, carimbo de 'cobertura negada' e fatura hospitalar.

---

### SLIDE 6 — FILTRO 4: O PERIGO SILENCIOSO DA DILUIÇÃO
- **Texto Principal:** A empresa tem dinheiro em caixa para chegar lá?
- **Corpo:** Desenvolver medicamentos consome centenas de milhões de dólares. Pequenas empresas frequentemente emitem novas ações para pagar os estudos, diluindo impiedosamente os investidores antigos antes de qualquer lucro aparecer.
- **Elemento Visual:** Gráfico de pizza de ações sendo fatiado repetidamente em pedaços cada vez menores.

---

### SLIDE 7 — FILTRO 5: O RISCO DE LIQUIDEZ EM MICROCAPS
- **Texto Principal:** Comprar é fácil; vender pode ser um pesadelo.
- **Corpo:** Muitas biotechs negociam volumes irrisórios por dia. Se sair uma notícia ruim e você quiser resgatar seu dinheiro, a falta de compradores pode fazer o preço desabar 50% ou 70% num piscar de olhos.
- **Elemento Visual:** Alerta vermelho com funil estreito de ordens de venda sem contraparte.

---

### SLIDE 8 — MODELAGEM REAL: TRÊS CENÁRIOS, NÃO UM
- **Texto Principal:** Como analistas profissionais calculam valuation:
- **Corpo:**
  • Cenário Conservador: atrasos regulatórios, menor preço e penetração de 1%.
  • Cenário Base: aprovação gradual com cobertura parcial de seguradoras.
  • Cenário Otimista: aprovação rápida e liderança de mercado com exclusividade.
- **Elemento Visual:** Tabela limpa com três colunas de projeções e faixas de preço-alvo.

---

### SLIDE 9 — O VALOR DA PESQUISA INDEPENDENTE
- **Texto Principal:** Você não precisa analisar ensaios médicos de 300 páginas sozinho.
- **Corpo:** Uma equipe especializada de médicos, cientistas e analistas de mercado financeiro rastreia registros clínicos, analisa patentes e monitora os bastidores regulatórios para você.
- **Elemento Visual:** Foto de equipe multidisciplinar em sala de pesquisa com telas de dados.

---

### SLIDE 10 — O ECOSSISTEMA PASSPORT CLUB
- **Texto Principal:** Mais do que uma tese única: uma visão completa de mercado.
- **Corpo:**
  • Acesso vitalício a relatórios de biotecnologia, energia e inovação.
  • Alertas em tempo real de catalisadores clínicos e regulatórios.
  • Acompanhamento contínuo de riscos, diluição e liquidez.
  • Análises assinadas pelos maiores especialistas internacionais.
- **Elemento Visual:** Card elegante com visual de passaporte dourado e selos de cobertura global.

---

### SLIDE 11 — A ARQUITETURA DO CHEQUE DE BUY-IN
- **Texto Principal:** Um compromisso real com a sua jornada:
- **Corpo:** Ao se tornar membro do clube, você recebe um incentivo financeiro para alocar na sua primeira tese recomendada, além de contar com 30 dias de garantia incondicional de satisfação para testar o serviço.
- **Elemento Visual:** Ilustração elegante de um cheque de incentivo ao lado de relatórios executivos.

---

### SLIDE 12 — CTA & FECHAMENTO
- **Texto Principal:** Pare de depender de palpites na área de saúde e inovação.
- **Corpo:** Conheça a pesquisa completa e os cenários detalhados da nossa carteira de biotecnologia. Clique no link da bio e acesse agora.
- **Elemento Visual:** Botão de chamada para ação com indicação visual para o link da bio."""

# Derivado 3: Ad (3882)
ad_body = """# TEMPLATE DE ANÚNCIO DE RESPOSTA DIRETA: O MERCADO DE BIOTECNOLOGIA EXIGE CIÊNCIA, NÃO BOATOS
**Item Derivado de Estudo — Estudo 59 / Carta 31 (Mike Ward / Passport Club & Biotech Tinnitus)**
*Copy Completa de Alta Conversão para Tráfego Pago (Meta Ads / YouTube / Google Discovery)*

---

### FICHA TÉCNICA DO ANÚNCIO
- **Formato:** Copy Long-Form para Feed e Roteiro de Vídeo com Foco em Quebra de Ceticismo Científico
- **Objetivo:** Inscrição em Apresentação / Aplicação para o Membership de Research High-Ticket (Passport Club)
- **Público-Alvo:** Investidores qualificados de 35 a 65 anos interessados em ações globais, inovação farmacêutica, tecnologia médica e carteiras de longo prazo
- **Tom:** Sóbrío, científico, revelador, fiduciário e intelectualmente estimulante

---

### COPY DO ANÚNCIO (TEXTO PRINCIPAL)

**Headline do Feed:** 16 milhões de pessoas desesperadas por uma cura. Uma microcap de US$ 3. Mas o que a ciência realmente diz?

Se você já acompanhou o mercado de ações americano por algum tempo, já deve ter visto esse filme:

Uma pequena empresa de biotecnologia anuncia que está desenvolvendo a primeira solução do mundo para um problema de saúde grave que atinge mais de 50 milhões de pessoas — como o tinnitus (zumbido no ouvido).

Os números impressionam qualquer um:
Se apenas 5% dos pacientes mais severos utilizarem o tratamento a US$ 2.500 cada, a empresa geraria mais de US$ 2 bilhões em receita anual.

Para uma empresa que hoje vale menos de US$ 150 milhões na Bolsa, isso representaria uma multiplicação teórica de 20, 40 ou até 80 vezes o valor das ações.

Mas é exatamente aqui que a maioria dos investidores pessoas físicas perde dinheiro.

Eles olham para a promessa, compram a ação por impulso e esquecem de fazer as quatro perguntas que todo cientista e analista profissional faz:

1. **Os ensaios clínicos realmente provaram eficácia estatística contra placebo?**
2. **A agência regulatória (FDA) vai aprovar o medicamento sem exigir novos testes caros?**
3. **Os planos de saúde e seguradoras concordarão em pagar US$ 2.500 pelo procedimento?**
4. **A empresa tem caixa suficiente para fabricar o remédio ou vai emitir milhões de ações novas e diluir quem comprou cedo?**

No mercado de biotecnologia, a distância entre uma grande descoberta científica e um investimento lucrativo é enorme.

É por isso que nós não compramos manchetes. Nós lemos os ensaios clínicos na íntegra.

Nossa equipe médica e financeira, liderada por pesquisadores com mais de 25 anos de experiência clínica, passou os últimos meses dissecando os dados brutos dessa pequena companhia.

Nós mapeamos três cenários detalhados de valuation: do mais conservador ao mais otimista, listando todos os catalisadores de curto prazo e, principalmente, todos os riscos de perda.

E nós reunimos esse dossiê completo em um relatório especial exclusivo para os membros do **Passport Club** — o nosso círculo fechado de pesquisa que garante acesso vitalício a todo o ecossistema de publicações de tecnologia, energia, ações globais e biotecnologia da Money Map Press.

Mais do que isso: para que os novos membros selecionados possam colocar essa tese em prática sem hesitação, nós estruturamos um incentivo financeiro que coloca um **cheque de US$ 2.000 diretamente nas suas mãos**, para cobrir o seu investimento inicial na companhia.

E você conta com 30 dias de garantia incondicional de satisfação para auditar nossos relatórios.

O mercado de biotecnologia não perdoa palpites. Ele exige método, rigor e transparência.

👉 **Toque no botão abaixo, assista à nossa apresentação executiva completa e descubra como solicitar seu acesso ao Passport Club.**

---
**CTA do Botão:** [Acessar a Tese de Biotecnologia & Passport Club]"""

# Derivado 4: Letter (3883)
letter_body = """# ARQUITETURA DE CARTA DE VENDAS HIGH-TICKET BASEADA EM EVENTO CLÍNICO ÂNCORA, EMPILHAMENTO DE RESEARCH E CHEQUE DE ADESÃO
**Item Derivado de Estudo — Estudo 59 / Carta 31 (Mike Ward / Passport Club & Biotech Tinnitus)**
*Framework Completo de Copywriting para Venda de Memberships Vitalícios de Alto Valor, Associações de Elite e Teses de Inovação*

---

### ESTRUTURA SECCIONAL DA CARTA (16 BLOCOS ESTRATÉGICOS)

#### BLOCO 1: ABERTURA POR PROBLEMA HUMANO EM ESCALA EPIDÊMICA
- **Gancho Emocional de Dor Intensa:** Descrever uma aflição humana real e tangível (o zumbido constante do tinnitus, insônia, perda de foco, irritabilidade, pensamentos depressivos) através da história de uma pessoa próxima.
- **A Escala Estatística:** Transição do indivíduo para a população: 50 milhões de americanos afetados em algum grau, 16 milhões com sintomas severos e incapacitantes.
- **A Ausência de Solução Histórica:** A grande indústria farmacêutica ignorou a aflição por décadas; não existe nenhum medicamento aprovado especificamente para o problema.

#### BLOCO 2: A APRESENTAÇÃO DO EVENTO-ÂNCORA (A PEQUENA BIOTECH)
- Uma empresa desconhecida de US$ 3 na Bolsa está prestes a concluir a Fase 3 do primeiro medicamento com mecanismo biológico específico (bloqueador de receptores de glutamato para conter disparos dos nervos auditivos).
- Resultados clínicos preliminares sugerem alta taxa de alívio com excelente perfil de segurança.

#### BLOCO 3: A MODELAGEM MATEMÁTICA DE MERCADO (O TAM)
- Transformação da dor médica em projeção comercial estruturada:
  • 16 milhões de pacientes severos nos EUA -> 5% de adoção = 800 mil pacientes.
  • Preço do tratamento = US$ 2.500 -> Receita projetada = US$ 2 bilhões.
  • Múltiplo farmacêutico conservador de 6x receita = Capitalização implícita de US$ 12 bilhões.
  • Comparação com a capitalização atual de apenas US$ 120 milhões (potencial teórico de valorização de 100x).

#### BLOCO 4: A EXPANSÃO GLOBAL E O SEGUNDO CATALISADOR
- Inclusão do mercado europeu (mais 26 milhões de pacientes) elevando a receita potencial para mais de US$ 5 bilhões.
- Introdução de uma segunda droga em pipeline para perda auditiva súbita com designação de medicamento órfão (mercado adicional de US$ 500 milhões).

#### BLOCO 5: O GATILHO DE ESCASSEZ POR BAIXA LIQUIDEZ (FREE FLOAT RESTRITO)
- A empresa possui apenas 34 milhões de ações, 17 milhões retidas por fundos e míseras 20 mil ações negociadas por dia.
- O argumento persuasivo: uma oportunidade desse tamanho não suporta entrada em massa de pequenos investidores sem explodir a cotação. É necessário restringir o acesso a um clube seleto.

#### BLOCO 6: A APRESENTAÇÃO DA OFERTA PRINCIPAL (O PASSPORT CLUB)
- Revelação da verdadeira oferta: o **Passport Club**, um membership vitalício reservado aos leitores mais fiéis da publicadora.
- Não é uma assinatura anual com renovações chatas: é uma adesão vitalícia definitiva com acesso a todos os serviços premium atuais e futuros.

#### BLOCO 7: O INCENTIVO DE TANGIBILIDADE — O CHEQUE DE US$ 2.000
- A proposta mais sedutora da carta: a publicadora envia um **cheque nominal de US$ 2.000** pelos correios para o novo membro usar na compra inicial das ações da biotech.
- Enquadramento psicológico: *"Os primeiros US$ 2.000 investidos nessa oportunidade são por nossa conta"*.

#### BLOCO 8: O EMPILHAMENTO DE RESEARCH DE ELITE (US$ 39.800/ANO)
Apresentação detalhada de cada especialista e serviço incluído no clube vitalício:
1. Tom Gentile (Money Calendar Alert — padrões gráficos recorrentes e opções de curto prazo);
2. D. R. Barton (Stealth Profits Trader — momentum e redução de risco);
3. Sid Riggs (Small-Cap Rocket Alert — rastreamento de 'faíscas' fundamentais e institucionais);
4. Keith Fitz-Gerald (High Velocity Profits — padrão gráfico em X);
5. Michael Robinson (Radical Technology Profits — venture capital e pré-IPOs);
6. Shah Gilani (Short-Side Fortunes & CapitalWave — lucrar com quedas e fluxo inteligente);
7. Kent Moors (Energy Inner Circle — geopolítica e transição energética global);
8. Ernie Tremblay (Biotech Insider Alert — análise científica de fármacos).

#### BLOCO 9: A ANCORAGEM DE PREÇO E A OFERTA VITALÍCIA
- Valor anual de tabela de todos os serviços somados: mais de **US$ 39.800 por ano**.
- Taxa única de adesão vitalícia ao Passport Club com 80% de desconto: **US$ 7.900** (mais taxa anual simbólica de manutenção de US$ 199).
- Desembolso líquido percebido com o cheque de US$ 2.000 de volta: **US$ 5.900**.

#### BLOCO 10: O EMPILHAMENTO DE BRINDES DE ALTO STATUS
- **Brinde Físico Garantido:** Apple Watch de 42mm enviado gratuitamente para casa (o cliente fica com ele mesmo se cancelar).
- **Grande Prêmio de Celebração:** Entrada automática no sorteio de um **Tesla Model S 85D** avaliado em mais de US$ 85 mil em celebração ao marco de 1 milhão de leitores.

#### BLOCO 11: A DUPLA GARANTIA CONTRATUAL
- **Garantia 1 (Satisfação):** 30 dias para testar todo o conteúdo com reembolso de 100% da adesão.
- **Garantia 2 (Desempenho da Equipe):** Se os serviços de pesquisa não entregarem ao menos 70 operações com ganhos de 100%+ em 2016, o cliente pode solicitar reembolso integral e continuar como membro vitalício.

#### BLOCO 12: LIMITAÇÃO DE VAGAS E ESVAZIAMENTO DA OFERTA
- Justificativa de encerramento: quota rigorosamente limitada para não saturar a liquidez das microcaps recomendadas.

#### BLOCO 13: CALL TO ACTION DIRETO E MÚLTIPLOS CANAIS
- Formulário prioritário de inscrição, telefone 0800 dedicado e código de atendimento exclusivo.

#### BLOCO 14: SEÇÃO DE COMPLIANCE E AVISO LEGAL
- Separação expressa entre tese de pesquisa editorial e recomendação personalizada de investimento, com aviso sobre volatilidade e riscos de mercado."""

# Derivado 5: Script (3884)
script_body = """# LINHA EDITORIAL EM 8 PILARES, MATRIZ DE 24 PAUTAS E ROTEIRO AUDIOVISUAL DESPERATE FOR A NEW DRUG / PASSPORT CLUB
**Item Derivado de Estudo — Estudo 59 / Carta 31 (Mike Ward / Passport Club & Biotech Tinnitus)**
*Planejamento Editorial de 24 Dias Úteis e Roteiro de Apresentação High-Ticket para Vídeo de Vendas*

---

## PARTE 1 — MATRIZ EDITORIAL DE 24 DIAS ÚTEIS (8 PILARES ESTRATÉGICOS)

| Dia | Pilar Editorial | Pauta & Tema Específico | Formato Recomendado | Objetivo Estratégico |
| :---: | :--- | :--- | :--- | :--- |
| **01** | 1. Ciência Sem Exagero | As 3 fases de um ensaio clínico: por que passar da Fase 2 não garante a Fase 3 | Carrossel Educativo | Nivelar o conhecimento científico |
| **02** | 1. Ciência Sem Exagero | O que é um 'Endpoint Primário' e por que você deve fugir de quem não o divulga | Reel / Shorts Didático | Construir autoridade técnica |
| **03** | 1. Ciência Sem Exagero | Placebo e significância estatística (p-value): como separar sorte de eficácia | Infográfico Comparativo | Explicar validação médica |
| **04** | 2. Caminho Regulatório | O que acontece depois do fim do ensaio: a maratona de submissão na FDA e Anvisa | Carrossel de Linha do Tempo | Mostrar o cronograma real |
| **05** | 2. Caminho Regulatório | Designação de Medicamento Órfão: quais as reais vantagens tributárias e de patente | Post Estático / Dados | Esclarecer benefícios de exclusividade |
| **06** | 2. Caminho Regulatório | O que é uma 'Carta de Resposta Completa' (CRL) e como ela derruba ações em 80% | Alerta de Risco Regulatório | Demonstrar controle de riscos |
| **07** | 3. Mercado Endereçável | Mercado Potencial vs. Mercado Real: por que multiplicar doentes por preço é um erro | Carrossel Analítico | Desconstruir modelagens amadoras |
| **08** | 3. Mercado Endereçável | O mistério do reembolso: por que seguradoras recusam tratamentos caros | Post de Bastidores | Ensinar a economia da saúde |
| **09** | 3. Mercado Endereçável | Curva de Adoção Médica: quanto tempo os médicos demoram para prescrever novidades | Gráfico de Difusão | Ajustar expectativas temporais |
| **10** | 4. Valuation por Cenários | Modelando uma Biotech: por que múltiplos de grandes farmacêuticas não servem | Estudo de Caso Financeiro | Demonstrar metodologia própria |
| **11** | 4. Valuation por Cenários | A ameaça da diluição: como empresas pré-receita queimam caixa e emitem ações | Carrossel Explicativo | Proteger o patrimônio do leitor |
| **12** | 4. Valuation por Cenários | A técnica dos 3 cenários: pessimista, base e otimista para calcular o preço justo | Planilha / Vídeo Tutorial | Tangibilizar o valor da pesquisa |
| **13** | 5. Microcaps e Liquidez | O perigo de comprar ações de 20 mil dólares de volume diário: o risco da porta estreita | Reel de Alerta Tático | Evitar armadilhas de baixa liquidez |
| **14** | 5. Microcaps e Liquidez | Spread de compra e venda: o imposto invisível que corrói seu lucro na largada | Comparativo Visual | Ensinar execução profissional |
| **15** | 5. Microcaps e Liquidez | Por que grandes fundos institucionais são proibidos de comprar ações de US$ 3 | Post de Oportunidade Oculta | Explicar assimetrias fora do radar |
| **16** | 6. Método de Pesquisa | Como a nossa equipe científica lê relatórios de ensaios clínicos de 400 páginas | Vídeo de Bastidores | Valorizar o trabalho do time |
| **17** | 6. Método de Pesquisa | Entrevistando cirurgiões e especialistas: o que os dados públicos não contam | História de Apuração | Construir autoridade investigativa |
| **18** | 6. Método de Pesquisa | O checklist de descarte: 5 sinais que nos fazem abandonar uma tese na hora | Carrossel Prático | Demonstrar rigor e disciplina |
| **19** | 7. Estudos e Pós-Mortem | Caso Novavax e Aegerion: a anatomia completa de multiplicações históricas | Estudo de Caso Histórico | Comprovar o método na prática |
| **20** | 7. Estudos e Pós-Mortem | Quando a ciência falha: o que fizemos quando um estudo clínico não bateu a meta | Post de Transparência Total | Fortalecer a confiança do cliente |
| **21** | 7. Estudos e Pós-Mortem | O dia seguinte a uma aprovação regulatória: realizar o lucro ou segurar o papel? | Guia Tático de Saída | Ensinar disciplina de realização |
| **22** | 8. Produto e Membership | Por que criamos o Passport Club: a diferença entre assinar newsletters e ter um clube | Post de Posicionamento | Apresentar o conceito de membership |
| **23** | 8. Produto e Membership | O que está incluído no pacote All-Access e por que o acesso vitalício é mais barato | Comparativo de Custos Anuais | Ancorar o valor da taxa única |
| **24** | 8. Produto e Membership | Como funciona o cheque de incentivo de adesão e a garantia incondicional de 30 dias | Carrossel de Conversão Final | Fechar adesões com urgência ética |

---

## PARTE 2 — ROTEIRO AUDIOVISUAL COMPLETO: VÍDEO DE APRESENTAÇÃO HIGH-TICKET PASSPORT CLUB

- **Tempo Estimado:** 5 minutos
- **Tom:** Grave, fascinante, profundamente fundamentado, fiduciário e exclusivo
- **Cenário:** Biblioteca executiva ou sala de reuniões de research com livros de medicina e gráficos financeiros discretos ao fundo.

---

### [CENA 1 — A ABERTURA DE IMPACTO HUMANO (00:00 - 00:50)]
*(Câmera abre em plano fechado no apresentador. Expressão reflexiva e séria)*

**Apresentador:**
Imagine que você está deitado na sua cama, no silêncio da madrugada. O quarto está escuro, mas dentro da sua cabeça existe uma sirene ligada. Um ruído agudo, constante e ensurdecedor que nunca para.

Você tenta ler, mas não consegue se concentrar. Tenta conversar, mas o som atrapalha. Passa a noite em claro tomando remédios para dormir, e acorda com o mesmo apito zumbindo no ouvido.

Essa é a realidade de mais de 50 milhões de pessoas só nos Estados Unidos que sofrem de **tinnitus** — e cerca de 16 milhões delas convivem com sintomas severos e incapacitantes.

Durante décadas, a grande indústria farmacêutica deu as costas para essas pessoas. Não existe, até hoje, nenhum medicamento aprovado especificamente para curar o zumbido crônico.

Mas nos últimos meses, algo extraordinário começou a acontecer nos laboratórios de uma pequena empresa de biotecnologia.

---

### [CENA 2 — A TESE CIENTÍFICA E A ESCALA DE MERCADO (00:50 - 01:50)]
*(Gráficos visuais discretos surgem na tela mostrando a cadeia de raciocínio)*

**Apresentador:**
Essa pequena companhia, que negocia por cerca de 3 dólares na Bolsa, está em fase final de testes clínicos com um tratamento pioneiro que atua diretamente nos receptores de glutamato do ouvido interno, bloqueando os sinais elétricos espontâneos que o cérebro interpreta como ruído.

Nos ensaios realizados, mais de 60% dos pacientes relataram alívio significativo.

Agora, pare e faça as contas comigo:

Se apenas 5% desses 16 milhões de pacientes mais desesperados receberem o tratamento, a um custo estimado de 2.500 dólares por ciclo, nós estamos falando de mais de **2 bilhões de dólares em faturamento anual**.

Aplicando o múltiplo médio que o mercado paga para empresas farmacêuticas consolidadas, nós estamos falando de uma capitalização potencial de mais de 12 bilhões de dólares.

Para uma empresa que hoje vale cerca de 120 milhões na Bolsa, isso representaria uma assimetria teórica de quase cem vezes o valor das ações.

---

### [CENA 3 — A REALIDADE DO RISCO BIOTECH (01:50 - 02:45)]
*(O apresentador cruza os braços, postura de autoridade consultiva e olho no olho)*

**Apresentador:**
Mas eu preciso fazer um alerta que a maioria dos analistas amadores esconde de você:

O mercado de biotecnologia é impiedoso.

Resultados promissores de Fase 3 não significam aprovação automática da FDA. As agências podem pedir novos estudos, os planos de saúde podem demorar para cobrir os custos e a empresa pode precisar emitir novas ações para financiar a produção, diluindo os investidores.

E tem outro detalhe crucial: as ações dessa companhia negociam um volume muito baixo por dia. Se milhares de investidores correrem ao mesmo tempo para comprar essas ações, a cotação vai disparar antes da hora e travar a saída de quem chegar por último.

É por isso que essa não é uma oportunidade para ser divulgada abertamente na internet.

Você não precisa apenas de uma dica de ação. Você precisa de uma equipe científica e financeira acompanhando cada passo do processo regulatório em tempo real.

---

### [CENA 4 — A APRESENTAÇÃO DO PASSPORT CLUB & O CHEQUE DE US$ 2.000 (02:45 - 03:55)]
*(Apresentador segura uma pasta executiva preta elegante e um documento lacrado)*

**Apresentador:**
É exatamente por essa razão que nós criamos o **Passport Club**.

O Passport Club não é uma assinatura comum. É o nosso círculo mais fechado de inteligência financeira, reservado a um grupo seleto de membros vitalícios.

Ao se tornar membro do Passport Club, você garante acesso definitivo a todas as publicações premium de pesquisa da Money Map Press: biotecnologia, tecnologia disruptiva, energia global, mercado de opções, estratégias vendidas e small caps fora do radar.

Se você contratasse cada uma dessas publicações individualmente todo ano, o custo ultrapassaria 39 mil dólares anuais. No Passport Club, você faz uma única adesão vitalícia com mais de 80% de desconto.

E mais: nós queremos que você teste a nossa convicção na prática.

Assim que a sua adesão ao Passport Club for confirmada, nós enviaremos pelos correios um **cheque de 2.000 dólares emitido em seu nome**, para que você possa utilizá-lo como quiser — inclusive para montar a sua primeira posição recomendada nessa pequena companhia de biotecnologia.

Nós estamos literalmente co-financiando a sua entrada nessa tese.

---

### [CENA 5 — A GARANTIA DUPLA E O FECHAMENTO (03:55 - 05:00)]
*(Aparece na tela o resumo dos entregáveis com os selos de garantia)*

**Apresentador:**
Além de receber o nosso relatório confidencial sobre a empresa e o cheque de 2.000 dólares, você receberá gratuitamente na sua casa um Apple Watch de presente garantido e participará automaticamente do sorteio do nosso Tesla Model S.

E você conta com duas garantias inegociáveis:
Primeiro: **30 dias de satisfação total.** Se você entrar no clube e achar que o conteúdo não é para você, basta nos avisar e devolveremos 100% da sua taxa de adesão.
Segundo: **Nossa garantia de desempenho.** Se a nossa equipe não entregar ao menos 70 operações com ganhos de três dígitos ao longo dos próximos 12 meses, você tem o direito de pedir todo o seu dinheiro de volta e continuar como membro do clube.

O risco fica inteiramente nas nossas costas.

Mas devido ao volume limitado de ações da companhia no mercado, as vagas para o Passport Club serão preenchidas por ordem rigorosa de chegada.

Toque no botão abaixo agora mesmo, preencha o seu formulário prioritário de inscrição e garanta o seu lugar no Passport Club antes que as vagas sejam encerradas.

Esperamos você do outro lado."""

derivatives_data = [
    (3880, "hook", "Ganchos & Linhas Argumentativas: A Distância Entre Descoberta e Mercado, Dor Humana e a Prova de Múltiplos",
     "Coleção de 5 variações de ganchos de alta conversão explorando a lacuna entre ciência e mercado, a dor humana do tinnitus, o mecanismo do cheque de buy-in, ancoragem vitalícia de US$ 39.800 e risco de liquidez.", hook_body),
    (3881, "carousel", "Carrossel Estratégico de 12 Slides: Da Descoberta Científica à Tese de Investimento",
     "Roteiro visual de 12 slides para redes sociais desmistificando investimentos em biotecnologia, fases clínicas, barreira regulatória da FDA, risco de diluição acionária e a proposta do Passport Club.", carousel_body),
    (3882, "ad", "Template de Anúncio de Resposta Direta: O Mercado de Biotecnologia Exige Ciência, Não Boatos",
     "Copy completa de alta conversão para tráfego pago contrastando promessas milagrosas em saúde com análise profunda de ensaios clínicos, valuation em 3 cenários e oferta de adesão ao Passport Club.", ad_body),
    (3883, "letter", "Arquitetura de Carta de Vendas High-Ticket Baseada em Evento Clínico Âncora, Empilhamento de Research e Cheque de Adesão",
     "Framework de copywriting em 16 blocos articulando dor humana, modelagem TAM x múltiplos, baixa liquidez como escassez, empilhamento de US$ 39.800 de valor e cheque de US$ 2.000 de co-financiamento.", letter_body),
    (3884, "script", "Linha Editorial em 8 Pilares, Matriz de 24 Pautas e Roteiro Audiovisual Desperate for a New Drug / Passport Club",
     "Planejamento editorial de 24 dias úteis em 8 pilares estratégicos e roteiro audiovisual de 5 minutos com rubricas de cena e teleprompter para apresentação executiva de membership high-ticket.", script_body),
]

for d_id, d_type, d_title, d_desc, d_body in derivatives_data:
    d_tags = [
        "Money Map Press", "Mike Ward", "Passport Club", "Biotecnologia", 
        "Derivado", d_type.capitalize(), "Copywriting", "Direct Response"
    ]
    d_metadata = {
        "parent_item_id": 3546,
        "study_id": 62,
        "derivative_type": d_type,
        "source_letter": "Carta 31 — Desperate for a New Drug: Passport Club & Tinnitus Biotech Opportunity (Mike Ward / Money Map Press)",
        "source_study": "Estudo 59"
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
        ) VALUES (%s, NULL, %s, %s, %s, %s, 'Derivado', %s, 'Orion Copywriting Studio / Mike Ward', TRUE, NOW(), NOW(), %s);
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
print("\nAll Database Operations for Study 59 Completed Successfully!")
