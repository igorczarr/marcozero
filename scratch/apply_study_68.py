import json
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()
db_url = os.environ.get('DATABASE_URL')

with open('scratch/carta_41_clean.txt', 'r', encoding='utf-8') as f:
    text = f.read()

m1_idx = text.find('MÓDULO 1 — TRANSCRIÇÃO INTEGRAL')
m2_idx = text.find('MÓDULO 2 — DEBRIEFING ESTRATÉGICO')
m3_idx = text.find('MÓDULO 3 — TEMPLATES E APLICAÇÃO PRÁTICA')
if m3_idx == -1:
    m3_idx = text.find('MÓDULO 3 —')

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

# 1. Update Primary Item 3484
p_body = header + "\n\n" + m1_text
p_title = "Empiricus: O Código Secreto da Multiplicação de Capital — Empiricus Insider (Ações Fora do Radar e Situações Especiais)"
p_desc = "Carta de vendas clássica da Empiricus em 13 páginas promovendo a série Empiricus Insider. Apresenta a tese contrarian de buscar lucros explosivos em ações esquecidas, em crise ou em situação especial (a metáfora da Cinderella vs. Rainha), ilustrada pela simulação histórica de quatro movimentos sucessivos (R$ 2 mil para R$ 144 mil em 45 dias) e ancoragem em relatórios de R$ 20 mil por R$ 290/mês com garantia de 20 dias em cartório."
p_tags = [
    "Empiricus",
    "Empiricus Insider",
    "Código Secreto",
    "Multiplicação de Capital",
    "Ações Fora do Radar",
    "Situações Especiais",
    "Metáfora da Cinderella",
    "Microcaps",
    "Turnaround",
    "Copywriting",
    "Direct Response"
]
p_meta = {
    "study_id": 70,
    "parent_item_id": None,
    "source_file": "2. O Código secreto da multiplicação de capital.pdf",
    "author": "Empiricus Research / Empiricus Insider",
    "original_author": "Empiricus Research / Empiricus Insider",
    "niche": "Finanças Pessoais / Mercado de Ações / Situações Especiais & Turnarounds",
    "product_type": "Assinatura de Análise Financeira Premium (Empiricus Insider)",
    "offer_type": "Premium Back-End / Assinatura Anual",
    "awareness_level": "Problem Aware / Solution Aware",
    "framework": "Promessa Paradoxal (Código Secreto) + Metáfora da Cinderella (Gata Borralheira vs. Rainha) + Encadeamento Composto Retrospectivo + Escassez Operacional por Iliquidez",
    "primary_emotion": "Ganância / Ambição de Multiplicação Rápida / Curiosidade Exclusiva",
    "big_idea": "Enquanto a maioria disputa as grandes e consagradas ações da Bolsa, as multiplicações mais explosivas de capital ocorrem em empresas esquecidas, em crise temporária ou reestruturação ('Cinderellas fora do radar') que podem ser garimpadas por uma equipe de investigação especializada.",
    "unique_mechanism": "O Código Secreto da Multiplicação de Capital (Curadoria de Situações Especiais e Eventos de Reprecificação Extrema no Empiricus Insider)",
    "unique_mechanism_type": "Mecanismo de Descoberta e Arbitragem Informacional de Situações Especiais",
    "key_lessons": [
        "Metáfora da Cinderella vs. Rainha: contrastar os líderes consolidados de mercado com empresas negligenciadas para redirecionar o apetite do investidor para ativos fora do radar.",
        "Sequenciamento Composto Retrospectivo: demonstrar a aceleração geométrica de capital através do encadeamento de 4 operações sucessivas (R$ 2 mil para R$ 144 mil), preservando o principal aportado para criar a ilusão de 'risco zero'.",
        "Escassez Operacional por Microestrutura: justificar o número restrito de assinantes pelo risco de impacto de mercado e distorção de cotações em ativos de baixa liquidez (Caso Schulz).",
        "Auditoria Crítica de Viés de Sobrevivência: identificar que a seleção exclusiva de vencedores históricos desconsidera a taxa de mortalidade de empresas em situação pré-falimentar.",
        "Arquitetura de Assinatura Premium com Ancoragem: preço de R$ 290/mês (R$ 3.480/ano) ancorado em relatórios institucionais de R$ 20 mil com garantia de 20 dias em cartório."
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
    WHERE id = 3484;
""", (
    p_title,
    p_desc,
    "Finanças Pessoais / Mercado de Ações",
    "Empiricus Research / Empiricus Insider",
    "letter",
    p_body,
    json.dumps(p_tags),
    json.dumps(p_meta)
))
print("Updated library_items ID 3484 successfully!")

# 2. Insert or Update Study ID 70
s_title = "Estudo 68 — Empiricus: O Código Secreto da Multiplicação de Capital — Empiricus Insider (Ações Fora do Radar, Metáfora da Cinderella e Auditoria de Encadeamento)"
s_takeaways = [
    "Poder da Metáfora da Cinderella: A copy utiliza a imagem da 'gata borralheira que vira princesa' para converter o estigma de empresas em crise ou pré-recuperação judicial em uma virtude especulativa altamente desejável.",
    "Auditoria Matemática do Encadeamento Composto: A progressão de R$ 2.000 para R$ 144.653 em 45 dias através de 4 operações (Oi +305%, JHSF +50%, Lupatech +430% implícito e Vulcabras +196%) fecha aritmeticamente com os valores arredondados, mas é fruto de viés retrospectivo extremo (cherry-picking) que desconsidera slippage, liquidez e a probabilidade real de encadear 4 picos históricos consecutivos.",
    "Desconstrução do 'Potencialmente Livre de Perdas': A narrativa de retirar os R$ 2 mil iniciais no primeiro passo e 'jogar apenas com o lucro' gera a falsa percepção psicológica de ausência de risco, ignorando que o lucro acumulado é capital real exposto a perda total em papéis ilíquidos.",
    "Justificativa Econômica de Escassez Real: O uso do caso Schulz (SHUL4), onde o relatório fez o volume diário saltar de R$ 93 mil para R$ 774 mil (+832%), serve tanto como prova de impacto e poder da casa quanto como argumento econômico legítimo para fechar vagas.",
    "Oferta Premium Ancorada em Relatório de R$ 20 mil: A assinatura do Empiricus Insider é comercializada por 12x de R$ 290 (R$ 3.480 anuais) ancorada contra o valor de supostos relatórios institucionais de R$ 20 mil, protegida por garantia de 20 dias em cartório."
]
s_actionable_steps = [
    "Passo 1: Identificar o segmento ou categoria 'fora do radar' do seu mercado (ativos negligenciados, nichos subavaliados ou gargalos operacionais esquecidos pela concorrência).",
    "Passo 2: Construir uma metáfora contrastante poderosa (como 'Cinderella vs. Rainha' ou 'Davi vs. Golias') que legitime a escolha da alternativa não convencional.",
    "Passo 3: Demonstrar o mecanismo através de um caso com começo, meio e fim, detalhando as variáveis econômicas que provocaram a reprecificação do ativo.",
    "Passo 4: Manter rigor ético e integridade matemática, explicitando custos de transação, liquidez de saída e a taxa de insucesso de teses semelhantes para mitigar o viés de sobrevivência.",
    "Passo 5: Provar escassez com argumentos operacionais concretos (capacidade de atendimento, limite de liquidez ou preservação de qualidade da entrega).",
    "Passo 6: Estruturar a oferta de acompanhamento em múltiplos entregáveis (relatório de tese profunda + boletim diário de mercado + alertas em tempo real + garantia estendida de satisfação)."
]
s_framework = {
    "nome": "Curadoria Contrarian, Metáfora da Cinderella & Escassez por Microestrutura",
    "pilar_1": "Inversão de Território de Busca (Foco em ativos esquecidos e situações especiais em vez de blue chips)",
    "pilar_2": "Metáfora Narrativa da Cinderella (Reprecificação de ativos estigmatizados com valor oculto)",
    "pilar_3": "Escassez Operacional Genuína (Capacidade de absorção de mercado e risco de distorção de preços)",
    "mecanismo_conversao": "Assinatura premium Empiricus Insider a R$ 290/mês (10% off à vista) ancorada em relatórios de R$ 20 mil",
    "arquitetura_garantias": "Garantia incondicional de 20 dias com reembolso integral registrado em cartório"
}
s_niches = [
    "Casas de Análise e Research Financeiro focadas em Small Caps, Microcaps e Turnarounds",
    "Fundos de Investimento e Clubes de Ações Focados em Special Situations e Ativos Estressados",
    "Consultorias de Fusões, Aquisições e Reestruturação Empresarial (M&A)",
    "Plataformas de Inteligência de Mercado e Arbitragem Comercial B2B",
    "Educadores e Mentores de Investimentos em Ações e Alavancagem Assimétrica"
]
s_meta = {
    "study_number": 68,
    "letter_number": 41,
    "source_pdf": "2. O Código secreto da multiplicação de capital.pdf",
    "author": "Empiricus Research / Empiricus Insider",
    "original_product": "Empiricus Insider"
}

cur.execute("DELETE FROM library_item_studies WHERE id = 70;")
cur.execute("""
    INSERT INTO library_item_studies (
        id, library_item_id, title, study_text, practical_implementation,
        key_takeaways, actionable_steps, framework_breakdown, target_niches,
        metadata_json, created_at, updated_at
    ) VALUES (
        70, 3484, %s, %s, %s,
        %s, %s, %s, %s,
        %s, NOW(), NOW()
    );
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
print("Inserted library_item_studies ID 70 successfully!")

# 3. Insert 5 Derivative Items (IDs 3920 to 3924)
derivatives = [
    {
        "id": 3920,
        "item_type": "hook",
        "title": "Ganchos & Linhas Argumentativas: Oportunidades Fora do Radar, Metáfora da Cinderella e Desmistificação de 'Ganhos Infinitos'",
        "description": "Banco de 5 ganchos estratégicos de alta retenção e matriz de 6 linhas argumentativas baseadas na busca de valor em situações especiais, oposição ao consenso e microestrutura de mercado.",
        "category": "Finanças Pessoais / Mercado de Ações",
        "tags": ["Ganchos", "Hooks", "Linhas Argumentativas", "Ações Fora do Radar", "Empiricus Insider", "Cinderella", "Microcaps", "Copywriting"],
        "body_text": """# Ganchos Estratégicos & Linhas Argumentativas: O Valor Fora do Radar

Dossiê de extração prática derivado da **Carta 41: O Código Secreto da Multiplicação de Capital** (Empiricus Insider).

---

## 1. Princípio Fundamental de Posicionamento

A maioria dos investidores concentra 90% da sua atenção nas empresas mais famosas, consolidadas e noticiadas da Bolsa (as 'Rainhas').
A genialidade da Carta 41 está em demonstrar que é exatamente onde todos estão olhando que as margens de lucro são menores e a precificação é mais eficiente:
* Em vez de vender: *"Mais uma análise sobre Petrobras, Vale ou Itaú."*
* Ela vende: *"Uma rota de investigação especializada para encontrar a 'Cinderella' — a empresa ignorada ou em crise temporária que pode multiplicar seu valor com a menor faísca de recuperação."*

A copy inverte o estigma da crise: o problema temporário vira a oportunidade de assimetria que gera multiplicações extraordinárias.

---

## 2. As Cinco Variações de Ganchos de Alta Conversão

### Gancho 1 — A Oposição ao Consenso (Cinderella vs. Rainha)
> *"Enquanto todo mundo disputa as mesmas ações gigantescas da Bolsa brigando por 2% ou 3% de alta... as verdadeiras multiplicações estão acontecendo onde ninguém está olhando.*  
> *Descubra por que apostar na 'Cinderella' que o mercado despreza pode transformar centenas de reais em dezenas de milhares com muito mais rapidez."*
* **Mecanismo:** Deslocamento do foco de atenção e metáfora visual memorável.
* **Aplicação:** Topo de funil para investidores cansados da lentidão das blue chips.

### Gancho 2 — O Encadeamento de Pequenos Aportes
> *"Você não precisa de R$ 50 mil ou R$ 100 mil para buscar resultados transformadores na Bolsa.*  
> *Quando você aprende a encadear movimentos em situações especiais, uma quantia modesta de R$ 2 mil pode acelerar o patrimônio sem colocar suas economias em risco."*
* **Mecanismo:** Remoção da objeção de capital inicial e ambição geométrica.
* **Aplicação:** Campanhas de aquisição de novos assinantes para relatórios de microcaps e turnarounds.

### Gancho 3 — O Segredo da Assimetria de Centavos
> *"Você já se perguntou por que algumas ações pouco conhecidas sobem 100%, 200% ou 300% em questão de semanas?*  
> *A resposta está na liquidez restrita e no valor escondido: quando uma ação custa centavos, qualquer sinal de recuperação dos negócios provoca uma disparada astronômica."*
* **Mecanismo:** Revelação de lógica de microestrutura e atratividade matemática.
* **Aplicação:** Anúncios em vídeo e criativos de resposta direta.

### Gancho 4 — A Educação Honesta sobre Riscos Extremos
> *"Cuidado: uma empresa esquecida e barata não é automaticamente uma oportunidade. Na maioria das vezes, ela é apenas uma péssima empresa prestes a quebrar.*  
> *Veja os quatro filtros obrigatórios que a nossa equipe de análise utiliza para separar uma recuperação real de uma armadilha fatal."*
* **Mecanismo:** Autoridade por integridade técnica e quebra do ceticismo.
* **Aplicação:** Meio de funil para investidores que já se machucaram com micos da Bolsa.

### Gancho 5 — A Escassez por Limite de Liquidez
> *"Não podemos abrir esta recomendação para milhares de pessoas. Se um grupo muito grande tentar comprar esta ação amanhã, o próprio fluxo de ordens inflará o preço artificialmente.*  
> *É por isso que as vagas na série Empiricus Insider são estritamente limitadas por capacidade de absorção do mercado."*
* **Mecanismo:** Escassez operacional genuína ancorada em microestrutura de mercado.
* **Aplicação:** E-mails de fechamento de carrinho e anúncios de prazo fatal.

---

## 3. Matriz de 6 Linhas Argumentativas Estratégicas

| Linha Argumentativa | Pergunta Central que Responde | Estrutura de Condução |
| :--- | :--- | :--- |
| **1. Inversão do Radar** | *Por que não focar nas ações mais conhecidas?* | Demonstrar que grandes empresas já possuem precificação eficiente e dificilmente multiplicam por 5x ou 10x no curto prazo. |
| **2. A Metáfora da Transformação** | *Como uma empresa com problemas pode render tanto?* | Explicar que toda grande multinacional já enfrentou percalços e que o mercado compra o risco de reprecificação quando a rota é ajustada. |
| **3. A Técnica do Lucro Preservado** | *Como operar ativos de risco sem perder o patrimônio?* | Explicar a estratégia de retirar o capital inicial aportado logo após a primeira alta expressiva, reinvestindo apenas os lucros acumulados. |
| **4. O Filtro contra Armadilhas** | *Como não cair em empresas em falência irreversível?* | Apresentar o trabalho de campo da equipe de research: visitas presenciais, auditoria de caixa livre, cronograma de dívidas e contato com executivos. |
| **5. Escassez Operacional de Mercado** | *Por que poucas pessoas podem assinar?* | Provar pelo caso Schulz que o volume negociado em ativos ilíquidos pode explodir com excesso de compradores, exigindo turmas fechadas. |
| **6. Blindagem da Decisão por Cartório** | *E se eu assinar e não gostar das análises?* | Destacar o Compromisso Registrado em Cartório com 20 dias de teste incondicional e reembolso total de 100%. |
"""
    },
    {
        "id": 3921,
        "item_type": "carousel",
        "title": "Carrossel Estratégico de 12 Slides: Ações Fora do Radar — Como Encontrar Valor Onde Ninguém Está Olhando",
        "description": "Roteiro visual de 12 lâminas para redes sociais dissecando o conceito de situações especiais na Bolsa: como analisar empresas esquecidas, evitar armadilhas e gerenciar riscos.",
        "category": "Finanças Pessoais / Mercado de Ações",
        "tags": ["Carrossel", "Instagram", "LinkedIn", "Ações Fora do Radar", "Situações Especiais", "Turnaround", "Visual Copy", "Educação Financeira"],
        "body_text": """# Carrossel Estratégico de 12 Slides: Ações Fora do Radar

Roteiro visual e textual estruturado para Instagram e LinkedIn. Baseado nos princípios da Carta 41 (*O Código Secreto da Multiplicação de Capital*).

---

### Slide 01 — Capa (Gancho Visual)
* **Texto Principal:** As maiores oportunidades da Bolsa nem sempre estão onde todo mundo está olhando.
* **Subtítulo:** Por que empresas esquecidas e fora do radar podem entregar multiplicações que as gigantes nunca alcançarão.
* **Direção Visual:** Imagem sóbria de um radar com dezenas de pontos iluminados no centro e um único ponto brilhante e isolado na extremidade. Estética verde-oliva e preta minimalista.

---

### Slide 02 — A Armadilha do Óbvio
* **Título:** O Consenso Não Deixa Ninguém Rico
* **Texto:** A maioria dos investidores passa o dia analisando as 5 ações mais faladas do noticiário.
* **O Problema:** Como milhares de analistas e bancos já acompanham essas empresas segundo a segundo, o preço delas já reflete quase tudo o que se sabe. As margens para surpresas positivas são estreitas.

---

### Slide 03 — A Metáfora da Cinderella
* **Título:** Rainhas vs. Cinderellas
* **As Rainhas:** Empresas consolidadas, maduras e caras. Dão estabilidade, mas não multiplicam patrimônio rápido.
* **As Cinderellas:** Empresas esquecidas pelo mercado, enfrentando problemas temporários, mas que guardam valor oculto esperando o momento certo de reprecificação.

---

### Slide 04 — O Que é uma Situação Especial?
* **Título:** Eventos que Mudam o Jogo
* **Os Quatro Gatilhos:**
  1. *Turnaround Operacional:* Troca de gestão e corte drástico de custos.
  2. *Desalavancagem:* Venda de ativos não estratégicos para quitar dívidas.
  3. *Entrada de Novo Controlador:* Acionistas de peso injetando capital e credibilidade.
  4. *Assimetria de Centavos:* Ações tão depreciadas que pequenas notícias dobram o preço.

---

### Slide 05 — O Perigo da Ilusão do Preço Baixo
* **Título:** Cuidado: Ação Barata Pode Virar Pó
* **Alerta Fundamental:** Uma empresa que custa R$ 0,50 não está barata apenas porque é barata. Se ela continuar queimando caixa sem solução, ela pode ser liquidada.
* **A Regra:** Nunca compre uma ação apenas pela cotação baixa sem auditar a estrutura do passivo.

---

### Slide 06 — O Checklist de 4 Filtros
* **O Que Avaliamos Antes de Indicar:**
  - [ ] A empresa gera caixa operacional ou consome recursos todos os meses?
  - [ ] A dívida de curto prazo está equacionada com os credores?
  - [ ] Existe um catalisador claro de reprecificação nos próximos 6 a 12 meses?
  - [ ] Há liquidez suficiente para o investidor entrar e sair sem distorcer o preço?

---

### Slide 07 — A Estratégia do Capital Preservado
* **Título:** Protegendo o Principal
* **Como Operar Ativos Assimétricos:**
  - Entre com um aporte pequeno que você não precise para o dia a dia.
  - Ao atingir uma multiplicação expressiva no primeiro movimento, retire 100% do seu capital original.
  - Siga a estratégia reinvestindo exclusivamente o lucro acumulado.

---

### Slide 08 — A Questão da Microestrutura
* **Título:** O Fator Liquidez Importa
* **A Realidade:** Ações fora do radar têm baixo volume diário de negociação.
* **O Impacto:** Se muitos investidores tentarem comprar ao mesmo tempo, as cotações sobem artificialmente antes que todos entrem. Por isso, a execução precisa ser disciplinada e calma.

---

### Slide 09 — A Importância do Research de Campo
* **Título:** Não Dá Para Fazer Olhando a Tela
* **Nos Bastidores:** Para garimpar situações especiais, nossa equipe viaja, visita fábricas, conversa com fornecedores e audita balanços linha por linha.
* **Diferencial:** Informação independente, sem conflito de interesse com bancos de investimento.

---

### Slide 10 — Para Quem é Esse Tipo de Estratégia?
* **Perfil Adequado:** Investidores que entendem que retorno assimétrico exige tolerância a volatilidade e paciência para aguardar o catalisador.
* **Perfil Inadequado:** Quem precisa do dinheiro no mês que vem ou quem se desespera com oscilações bruscas no curto prazo.

---

### Slide 11 — A Série Empiricus Insider
* **Título:** Investigação de Situações Especiais
* **O Que Você Recebe:**
  - Relatório semanal com as teses de reprecificação mais quentes da Bolsa.
  - Alertas cirúrgicos avisando o momento exato de realizar os lucros.
  - Boletim matinal DailyPRO com o panorama geral dos mercados.
  - Garantia de 20 dias com compromisso registrado em cartório.

---

### Slide 12 — Chamada para Ação (CTA)
* **Texto:** Olhe onde a multidão não está olhando e encontre as verdadeiras assimetrias da Bolsa.
* **Instrução:** Salve este post para consultar seu checklist de análise e comente **INSIDER** para conhecer a série completa.
"""
    },
    {
        "id": 3922,
        "item_type": "ad",
        "title": "Template de Anúncio de Resposta Direta: As Maiores Oportunidades da Bolsa Não Estão nas Ações Famosas",
        "description": "Script de resposta direta em 11 blocos sequenciais para tráfego pago (Meta Ads e YouTube), focado na oposição entre as ações consagradas e as oportunidades fora do radar.",
        "category": "Finanças Pessoais / Mercado de Ações",
        "tags": ["Anúncio", "Meta Ads", "YouTube Ads", "Resposta Direta", "Ações Fora do Radar", "Empiricus Insider", "Cinderella", "Tráfego Pago"],
        "body_text": """# Script de Anúncio de Resposta Direta: Fora do Radar da Bolsa

Roteiro de vídeo de resposta direta em 11 blocos sequenciais para Meta Ads e YouTube.

---

### Bloco 1 — Gancho de Oposição (0:00 - 0:15)
*(Especialista apontando para um gráfico de uma grande ação estagnada e depois para o gráfico de uma empresa fora do radar em disparada)*  
*"Se você passa o dia acompanhando as mesmas ações que todo mundo fala no noticiário... tenho uma notícia desconfortável para você:*  
*As verdadeiras multiplicações de capital na Bolsa não estão acontecendo nas ações mais famosas."*

---

### Bloco 2 — Desconstrução do Senso Comum (0:15 - 0:30)
*"Petrobras, Vale e os grandes bancos já foram coroados há muito tempo. Eles são gigantescos, maduros e seguidos por centenas de analistas.*  
*Você pode até ganhar 5% ou 10% no ano com eles... mas dificilmente verá seu dinheiro multiplicar por 3, 5 ou 10 vezes."*

---

### Bloco 3 — A Metáfora da Cinderella (0:30 - 0:50)
*"Para buscar ganhos extraordinários, você precisa olhar para a 'Cinderella':*  
*Aquelas empresas que enfrentaram percalços temporários, foram esquecidas pelo mercado e estão sendo negociadas a preços irrisórios... mas que possuem planos sólidos de recuperação engatilhados."*

---

### Bloco 4 — O Efeito da Assimetria Extrema (0:50 - 1:10)
*"Quando uma empresa dessas acerta a sua rota ou vende um ativo para quitar suas dívidas, o mercado é pego de surpresa.*  
*E como a ação custava centavos ou poucos reais, qualquer fagulha de boas notícias provoca uma reprecificação explosiva."*

---

### Bloco 5 — Casos Históricos Reais (1:10 - 1:30)
*"Foi exatamente isso o que aconteceu no passado com empresas como Kroton, Hering e Restoque — negócios que muitos consideravam acabados e que multiplicaram o dinheiro de quem soube se posicionar na hora certa."*

---

### Bloco 6 — Apresentação da Equipe e Diferencial (1:30 - 1:45)
*"Na Empiricus, nós criamos o **Empiricus Insider**: uma equipe especializada que não fica presa no ar-condicionado olhando gráficos. Nós viajamos, visitamos empresas e auditamos balanços para encontrar essas situações especiais antes que virem manchete."*

---

### Bloco 7 — Alerta Ético de Responsabilidade (1:45 - 2:05)
*"Mas deixe-me ser muito claro com você: essa estratégia envolve risco. Ações esquecidas têm baixa liquidez e você NUNCA deve colocar um dinheiro que possa comprometer seu patrimônio.*  
*O objetivo é entrar com pouco e buscar multiplicações expressivas."*

---

### Bloco 8 — A Escassez Operacional Genuína (2:05 - 2:25)
*"E por se tratar de empresas fora do radar, nós simplesmente não podemos abrir essa série para todo mundo.*  
*Se milhares de investidores comprarem o mesmo papel no mesmo dia, o preço sobe artificialmente. Por isso, as vagas são estritamente limitadas."*

---

### Bloco 9 — Ancoragem da Oferta (2:25 - 2:40)
*"Relatórios de inteligência de situações especiais costumam custar até R$ 20 mil no mercado financeiro institucional.*  
*Mas você terá acesso ao Empiricus Insider por apenas **R$ 290 por mês**, com 10% de desconto adicional no pagamento à vista."*

---

### Bloco 10 — Reversão Total de Risco (2:40 - 2:55)
*"E você conta com o Compromisso Empiricus Registrado em Cartório: 20 dias para testar, ler os relatórios e receber os primeiros alertas.*  
*Se não gostar, você pede o cancelamento com um simples e-mail e recebe 100% do seu dinheiro de volta."*

---

### Bloco 11 — Chamada para Ação Final (2:55 - 3:10)
*"O próximo alerta de situação especial pode sair a qualquer momento.*  
*Toque no botão abaixo agora mesmo, garanta a sua vaga antes que o grupo seja fechado e destrave o seu acesso ao Empiricus Insider."*
"""
    },
    {
        "id": 3923,
        "item_type": "letter",
        "title": "Arquitetura de Oferta: A Engenharia do Empiricus Insider, Escassez Operacional e Ancoragem Institucional",
        "description": "Blueprint estratégico dissecando a arquitetura persuasiva da Carta 41: gancho de oposição ao consenso, ancoragem de R$ 20 mil por R$ 290/mês e justificativa de escassez por microestrutura.",
        "category": "Finanças Pessoais / Mercado de Ações",
        "tags": ["Oferta", "Arquitetura de Conversão", "Empiricus Insider", "Escassez Operacional", "Ancoragem", "Copywriting", "Garantia"],
        "body_text": """# Arquitetura de Conversão: O Modelo Empiricus Insider

Estudo estrutural da engenharia de copy e proposta de valor da **Carta 41** (*O Código Secreto da Multiplicação de Capital*).

---

## 1. O Fluxo de Persuasão em Sete Estágios

A Carta 41 estrutura sua tese em torno de uma assimetria informacional que justifica uma assinatura de pesquisa de alto ticket:

```
[ 1. Alerta Paradoxal & Qualificação ]
   --> Lucros gigantescos exigem consciência de risco; aceite 3 perguntas antes de prosseguir.
         │
         ▼
[ 2. A Metáfora Contrarian da Cinderella ]
   --> Não aposte na 'Rainha' consagrada; busque a 'Gata Borralheira' que guarda valor escondido.
         │
         ▼
[ 3. Demonstração Numérica Composta ]
   --> Quatro movimentos rápidos transformando R$ 2k em R$ 144k com o capital original preservado.
         │
         ▼
[ 4. A Lógica da Reprecificação de Centavos ]
   --> Baixa liquidez + preço depreciado = qualquer melhora operacional vira multiplicação expressiva.
         │
         ▼
[ 5. Autoridade por Investigação de Campo ]
   --> Equipe independente dedicada a visitar empresas e conversar com executivos fora do radar bancário.
         │
         ▼
[ 6. Escassez Operacional Justificada ]
   --> Prova do caso Schulz (volume saltando 8x): vagas restritas para não distorcer o mercado.
         │
         ▼
[ 7. Ancoragem de R$ 20 mil & Garantia em Cartório ]
   --> Oferta de R$ 290/mês contra R$ 20 mil institucionais + 20 dias de teste incondicional.
```

---

## 2. A Composição da Entrega do Empiricus Insider

| Componente | Frequência / Formato | Função Estratégica no Ciclo de Vida do Cliente |
| :--- | :--- | :--- |
| **Relatório Empiricus Insider** | Semanal / PDF investigativo | Apresenta a tese profunda de situação especial: balanço, catalisador, gatilhos e pontos de entrada. |
| **Alertas de Realização** | Conforme o mercado / SMS & E-mail | Avisa o momento exato de liquidar a posição e embolsar o lucro quando a reprecificação ocorre. |
| **Boletim DailyPRO** | Diário (matinal) / E-mail | Mantém o hábito de consumo diário, cobrindo o resumo macroeconômico antes da abertura da B3. |
| **Suporte e Governança** | Contínuo / E-mail | Esclarecimento de dúvidas sobre a leitura dos relatórios e alocação de posições. |

---

## 3. A Engenharia de Precificação e Ancoragem Institucional

* **A Âncora Institucional:** A carta afirma que relatórios de inteligência semelhantes são comercializados para mesas institucionais e bancos por cerca de **R$ 20.000,00**.
* **Preço do Empiricus Insider:** **12x de R$ 290,00** por mês (total nominal de R$ 3.480,00 anuais).
* **Desconto à Vista:** 10% no pagamento único (reduzindo para R$ 3.132,00).
* **Percepção de Valor:** O assinante sente que está contratando um serviço de inteligência corporativa de 5 dígitos por uma fração modesta do preço de atacado.
* **Justificativa de Preço:** O preço mais elevado filtra investidores casuais e seleciona clientes com capital e maturidade para seguir recomendações sofisticadas.

---

## 4. A Escassez Operacional Baseada em Microestrutura

Ao contrário de cartas que utilizam escassez genérica (*"apenas hoje"* ou *"últimas vagas"*), a Carta 41 utiliza uma das justificativas mais elegantes do copywriting financeiro:
1. **O Risco de Impacto:** Ações de microcapitalização têm giro diário pequeno.
2. **A Prova Documentada:** No caso de Schulz (SHUL4), o envio do alerta gerou volume atípico de R$ 774 mil em um único dia contra R$ 93 mil de média anterior.
3. **A Consequência Lógica:** Se o grupo de assinantes for muito amplo, a própria massa de compradores encarecerá a ação antes que todos consigam montar a posição, destruindo a tese de investimento.
4. **O Efeito Persuasivo:** A escassez deixa de parecer uma tática de venda e passa a ser vista como uma **medida de proteção ao patrimônio do próprio leitor**.
"""
    },
    {
        "id": 3924,
        "item_type": "script",
        "title": "Linha Editorial em 8 Pilares, Matriz de 24 Pautas e Metodologia de Investigação de Situações Especiais B2B",
        "description": "Manual editorial em 8 pilares, cronograma de 24 pautas estratégicas e framework de transposição da lógica de turnarounds e situações especiais para inteligência competitiva B2B.",
        "category": "Finanças Pessoais / Mercado de Ações",
        "tags": ["Linha Editorial", "24 Pautas", "Calendário Editorial", "Ações Fora do Radar", "Situações Especiais", "Turnaround", "Content Marketing", "B2B"],
        "body_text": """# Linha Editorial Estratégica em 8 Pilares & Framework de Situações Especiais

Manual de governança de conteúdo e metodologia de investigação derivado da **Carta 41** (*O Código Secreto da Multiplicação de Capital*).

---

## 1. Os Oito Pilares Editoriais e Matriz de 24 Pautas

### Pilar 1 — Desmistificação das Ações Fora do Radar
1. *Por que uma ação pouco negociada não é automaticamente uma grande oportunidade.* (Carrossel)
2. *Três perguntas obrigatórias antes de estudar uma empresa esquecida pela Bolsa.* (Post reflexivo)
3. *O perigo mortal de comprar uma ação apenas porque a cotação caiu 90%.* (Reel)

### Pilar 2 — Anatomia de Situações Especiais e Turnarounds
4. *O que é uma reestruturação empresarial e por que o mercado reage tão rápido.* (Carrossel)
5. *Mudança de controle acionário: quais sinais merecem investigação imediata.* (Artigo)
6. *Venda de ativos estratégicos: quando a operação salva a empresa e quando apenas adia o fim.* (Carrossel)

### Pilar 3 — Fundamentos e Auditoria de Balanço
7. *Geração de caixa livre: o negócio produz dinheiro vivo ou apenas lucro contábil?* (Carrossel)
8. *Cronograma de amortização de dívidas: o checklist para não ser pego por uma falência.* (Infográfico)
9. *Preço baixo versus valor real: por que esses dois conceitos nunca foram sinônimos.* (Post)

### Pilar 4 — Microestrutura de Mercado e Fator Liquidez
10. *O que o volume diário de negociação diz sobre a sua capacidade de sair da posição.* (Reel)
11. *Spread entre oferta de compra e venda: o custo oculto das ações de microcapitalização.* (Carrossel)
12. *Como o fluxo de uma recomendação pública pode distorcer os preços de papéis ilíquidos.* (Post de Análise)

### Pilar 5 — Estudos de Caso Auditados (Vencedores e Perdedores)
13. *Anatomia de um turnaround vitorioso: reconstrução da tese com preços, datas e balanços.* (Estudo de Caso)
14. *Uma tese de situação especial que fracassou: o sinal de alerta que foi ignorado.* (Post de Transparência)
15. *O que mudou entre a hipótese inicial e o desfecho real da operação.* (Carrossel)

### Pilar 6 — Gestão de Riscos e Dimensionamento de Posição
16. *Como calcular o tamanho máximo de uma posição especulativa na sua carteira.* (Carrossel)
17. *O que significa invalidar uma tese e como acionar o stop loss sem hesitação.* (Reel)
18. *Por que 'entrar com pouco dinheiro' não elimina o risco de perder 100% do aporte.* (Post de Responsabilidade)

### Pilar 7 — Bastidores do Research e Inteligência Investigativa
19. *Como a nossa equipe organiza uma auditoria de campo em uma empresa fora do radar.* (Vídeo / Stories)
20. *O que um relatório semanal de situações especiais precisa conter para ser útil.* (Carrossel)
21. *Como monitoramos os fatos relevantes e a movimentação de acionistas controladores.* (Reel)

### Pilar 8 — Oferta, Governança e Seleção de Assinantes
22. *Viés de sobrevivência: por que olhar apenas para os vencedores destrói a visão do investidor.* (Post Educativo)
23. *O que você recebe ao assinar a série Empiricus Insider e para quem ela foi desenhada.* (Carrossel de Produto)
24. *Transparência contratual: como funciona a nossa garantia de 20 dias registrada em cartório.* (Post de Conversão)

---

## 2. Metodologia de Transposição da Lógica de Situações Especiais para B2B

O conceito de **"Identificação de Ativos Negligenciados + Gatilhos de Reprecificação"** é um dos frameworks mais poderosos para consultoria estratégica, M&A e inteligência competitiva:

| Conceito da Carta 41 | Aplicação em Fusões & Aquisições (M&A) | Aplicação em Consultoria de Reestruturação B2B |
| :--- | :--- | :--- |
| **Ação Fora do Radar** | Empresa familiar ou nichada com marca consolidada mas governança defasada. | Linha de produtos ou filial com margem comprimida por ineficiência operacional. |
| **Gatilho de Reprecificação** | Aquisição estratégica que remove redundâncias e corta 40% dos custos fixos. | Digitalização de canais de venda e renegociação do passivo com fornecedores. |
| **Valor Oculto** | Base de clientes fiéis e contratos de longo prazo subutilizados comercialmente. | Ativos imobiliários ou patentes próprias que não geravam receita direta. |
| **Escassez por Capacidade** | Limitar a carteira de clientes de assessoria para garantir dedicação sênior exclusiva. | Atender apenas 3 reestruturações por trimestre para evitar sobrecarga operacional. |

---

## 3. Checklist Ético de Integridade para Campanhas de Situações Especiais

- [x] Todos os retornos passados são acompanhados de datas, cotações de entrada e saída e fontes documentais.
- [x] O material esclarece expressamente que retornos passados não garantem lucros futuros e que empresas em crise têm risco de perda total.
- [x] Os riscos de baixa liquidez, spread elevado e diluição de capital estão explicitados com clareza no corpo da peça.
- [x] A escassez anunciada possui fundamento operacional e econômico demonstrável.
- [x] A política de garantia e cancelamento de 20 dias possui termos transparentes e canal direto sem fricção.
"""
    }
]

for d in derivatives:
    cur.execute("DELETE FROM library_items WHERE id = %s;", (d['id'],))
    d_meta = {
        "parent_item_id": 3484,
        "study_id": 70,
        "source_file": "2. O Código secreto da multiplicação de capital.pdf",
        "author": "Empiricus Research / Empiricus Insider",
        "original_author": "Empiricus Research / Empiricus Insider",
        "niche": "Finanças Pessoais / Mercado de Ações / Situações Especiais & Turnarounds",
        "product_type": "Ativo Derivado de Copywriting",
        "derivative_format": d['item_type'],
        "letter_number": 41,
        "study_number": 68
    }
    cur.execute("""
        INSERT INTO library_items (
            id, tenant_id, title, description, category, original_author,
            item_type, body_text, tags, metadata_json, is_active,
            created_at, updated_at
        ) VALUES (
            %s, NULL, %s, %s, %s, %s,
            %s, %s, %s, %s, TRUE,
            NOW(), NOW()
        );
    """, (
        d['id'],
        d['title'],
        d['description'],
        d['category'],
        "Empiricus Research / Empiricus Insider",
        d['item_type'],
        d['body_text'].strip(),
        json.dumps(d['tags']),
        json.dumps(d_meta)
    ))
    print(f"Inserted derivative {d['id']} ({d['item_type']}): {d['title'][:45]}...")

conn.commit()
cur.close()
conn.close()

print("\nAll Database Operations for Study 68 (Carta 41) Completed Successfully!")
