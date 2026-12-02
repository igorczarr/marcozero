import json
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()
db_url = os.environ.get('DATABASE_URL')

with open('scratch/carta_42_clean.txt', 'r', encoding='utf-8') as f:
    text = f.read()

m1_idx = text.find('MÓDULO 1 — TRANSCRIÇÃO INTEGRAL')
m2_idx = text.find('MÓDULO 2 — DEBRIEFING ESTRATÉGICO')
m3_idx = text.find('MÓDULO 3 — GANCHOS, TEMPLATES E APLICAÇÃO')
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

# 1. Update Primary Item 3556
p_body = header + "\n\n" + m1_text
p_title = "Empiricus: Os Cinco Segredos Financeiros Mais Valiosos de 2017 — Palavra do Estrategista (Felipe Miranda)"
p_desc = "Carta de vendas clássica da Empiricus em 15 páginas assinada por Felipe Miranda promovendo a série Palavra do Estrategista. Constrói a tese da 'maior janela de oportunidade dos últimos 14 anos' ancorada em convergência macroeconômica (reformas, queda da Selic via Regra de Taylor e recuperação de margens corporativas), analogia com resoluções de ano-novo e oferta de entrada a R$ 12/mês com transição para o plano vitalício a 12x de R$ 36,00."
p_tags = [
    "Empiricus",
    "Felipe Miranda",
    "Palavra do Estrategista",
    "Cinco Segredos Financeiros",
    "Janela de Oportunidade",
    "Convergência Macroeconômica",
    "Regra de Taylor",
    "Queda da Selic",
    "Bull Market",
    "Acesso Vitalício",
    "Copywriting",
    "Direct Response"
]
p_meta = {
    "study_id": 71,
    "parent_item_id": None,
    "source_file": "4. OS CINCO SEGREDOS FINANCEIROS MAIS VALIOSOS DE 2017 - REVELADOS.pdf",
    "author": "Felipe Miranda / Empiricus",
    "original_author": "Felipe Miranda / Empiricus",
    "niche": "Finanças Pessoais / Estratégia Macro / Alocação de Ativos (Palavra do Estrategista)",
    "product_type": "Assinatura de Conteúdo e Recomendações Financeiras (Palavra do Estrategista)",
    "offer_type": "Front-End / Core Offer (com opção Vitalícia)",
    "awareness_level": "Problem Aware / Solution Aware",
    "framework": "Analogia com Resoluções de Ano-Novo + Promessa de Baixo Esforço (15 min/semana) + Convergência Macroeconômica (Taylor Rule & Queda de Juros) + Escalonamento de Planos (Anual, Trienal e Vitalício)",
    "primary_emotion": "Esperança / Alívio da Incerteza / Ambição de Retomada Econômica",
    "big_idea": "Existe uma combinação rara de fatores macroeconômicos convergentes (reformas, queda da Selic via Regra de Taylor e recuperação de margens corporativas) criando a maior janela de valorização dos últimos 14 anos no Brasil, acessível a qualquer investidor que dedique 15 minutos por semana à estratégia certa.",
    "unique_mechanism": "A Janela de Convergência Macroeconômica de 2017 (Curadoria Integrada: Títulos Longos, Carteira Bull Market de 11 Ações e Deslocamento em Commodities)",
    "unique_mechanism_type": "Mecanismo de Convergência e Alocação Tática Macroeconômica",
    "key_lessons": [
        "Analogia com Resoluções de Ano-Novo: conectar decisões financeiras a frustrações cotidianas (dietas e metas de início de ano) para provar que mudanças duradouras exigem mexer nas bases estruturais.",
        "Redução Extrema de Fricção Operacional: pedir apenas '15 minutos por semana' do leitor para transferir o peso da complexidade técnica para o analista e viabilizar a conversão de iniciantes.",
        "Autoridade por Track Record e Prova Numérica: ancorar a credibilidade em previsões históricas polêmicas ('O Fim do Brasil', Dólar a R$ 4,00 e rali do impeachment) e multiplicar ganhos hipotéticos pela base de 150 mil assinantes (R$ 120 milhões gerados).",
        "Visualização Gráfica de Política Monetária: usar a Regra de Taylor (Itaú / Gustavo Franco) para materializar a inevitabilidade matemática da queda da Selic para um dígito e justificar o posicionamento em juro longo.",
        "Arquitetura de Escalonamento de Planos: ancorar o plano anual em R$ 12/mês e promover o plano de 3 anos e o acesso vitalício pelo mesmo valor de parcela (12x de R$ 36,00), convertendo a tese de longo prazo em lealdade permanente."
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
    WHERE id = 3556;
""", (
    p_title,
    p_desc,
    "Finanças Pessoais / Estratégia Macro",
    "Felipe Miranda / Empiricus",
    "letter",
    p_body,
    json.dumps(p_tags),
    json.dumps(p_meta)
))
print("Updated library_items ID 3556 successfully!")

# 2. Insert or Update Study ID 71
s_title = "Estudo 69 — Empiricus: Os Cinco Segredos Financeiros Mais Valiosos de 2017 — Palavra do Estrategista (Felipe Miranda, Convergência Macroeconômica e Arquitetura Vitalícia)"
s_takeaways = [
    "Engenharia da Big Idea por Convergência: A carta não vende um único papel ou nicho, mas a convergência de múltiplos vetores macroeconômicos (reformas fiscais, Regra de Taylor apontando Selic de 1 dígito e dobra de margens corporativas), criando a sensação de uma janela histórica imperdível.",
    "Contraste entre Resoluções de Ano-Novo e Reeducação Patrimonial: A analogia inicial estabelece um pacto psicológico com o leitor: o esforço de 15 minutos por semana contorna o descompasso entre privação imediata e benefício futuro típico das dietas e promessas de janeiro.",
    "Auditoria Crítica de Provas e Retenção de Conteúdo: A carta promete 'cinco segredos revelados', mas retém os ativos específicos (nomes dos 2 títulos longos, a commodity em queda, a carteira de 11 ações e o grande gestor de R$ 31 bilhões) para os relatórios do produto pago, operando como um clássico modelo de fascinação/teaser.",
    "Multiplicação Teórica da Base de Clientes: O cálculo de R$ 120 milhões de riqueza gerada assume que todos os 150 mil assinantes compraram US$ 1.000 a R$ 1,90 e venderam a R$ 4,00, servindo como poderoso recurso retórico de prova de escala, embora desprovido de auditoria individual.",
    "Engenharia de Conversão para Acesso Vitalício: A oferta quebra o padrão de precificação ao oferecer o plano trienal e o vitalício sob as mesmas parcelas (12x de R$ 36,00), justificando a promoção pela pesquisa de que leitores que permanecem mais de 3 anos nas teses alcançam retornos exponencialmente maiores."
]
s_actionable_steps = [
    "Passo 1: Identificar momentos de inflexão ou convergência de cenário no seu nicho e articulá-los sob uma tese unificada (a 'janela de oportunidade').",
    "Passo 2: Utilizar analogias cotidianas e emocionais (como resoluções de ano-novo) para criar empatia e demonstrar por que as abordagens convencionais fracassam.",
    "Passo 3: Reduzir a barreira de entrada prometendo um ritual de compromisso de baixo esforço e tempo delimitado (ex: '15 minutos por semana').",
    "Passo 4: Estruturar a argumentação técnica através de modelos conceituais visuais e reconhecidos (como a Regra de Taylor) para legitimar projeções futuras.",
    "Passo 5: Desenhar a oferta em múltiplos níveis de compromisso, utilizando o empilhamento de valor para guiar o cliente do ticket baixo (R$ 12/mês) para o plano vitalício.",
    "Passo 6: Estabelecer regras transparentes de alocação de risco (core em preservação/renda e satélite menor em ativos assimétricos de alta volatilidade)."
]
s_framework = {
    "nome": "Convergência Macroeconômica, Resoluções Temporais & Escalonamento Vitalício",
    "pilar_1": "Narrativa de Janela Excepcional (Convergência de múltiplos fatores macroeconômicos)",
    "pilar_2": "Ritual de Baixo Esforço (15 minutos semanais para transformar a gestão financeira)",
    "pilar_3": "Curadoria em Três Camadas (Renda fixa longa defensiva + carteira de 11 ações bull market + proteção/hedge)",
    "mecanismo_conversao": "Entrada acessível a 12x R$ 12,00 escalonada para plano vitalício a 12x R$ 36,00",
    "arquitetura_garantias": "Garantia de experiência/satisfação associada à rotina de acompanhamento do Palavra do Estrategista"
}
s_niches = [
    "Casas de Análise e Portais de Research Macroeconômico e Alocação Global",
    "Consultorias de Planejamento Financeiro Familiar e Gestão Patrimonial",
    "Gestoras de Recursos e Family Offices focados em Alocação Top-Down",
    "Empresas de Consultoria de Estratégia Empresarial e Cenários Econômicos B2B",
    "Educadores e Mentores de Finanças Pessoais e Liberdade de Tempo"
]
s_meta = {
    "study_number": 69,
    "letter_number": 42,
    "source_pdf": "4. OS CINCO SEGREDOS FINANCEIROS MAIS VALIOSOS DE 2017 - REVELADOS.pdf",
    "author": "Felipe Miranda / Empiricus",
    "original_product": "Palavra do Estrategista"
}

cur.execute("DELETE FROM library_item_studies WHERE id = 71;")
cur.execute("""
    INSERT INTO library_item_studies (
        id, library_item_id, title, study_text, practical_implementation,
        key_takeaways, actionable_steps, framework_breakdown, target_niches,
        metadata_json, created_at, updated_at
    ) VALUES (
        71, 3556, %s, %s, %s,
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
print("Inserted library_item_studies ID 71 successfully!")

# 3. Insert 5 Derivative Items (IDs 3925 to 3929)
derivatives = [
    {
        "id": 3925,
        "item_type": "hook",
        "title": "Ganchos & Linhas Argumentativas: Janela de Oportunidade, Resoluções de Ano-Novo e o Ritual de 15 Minutos",
        "description": "Banco de 5 ganchos estratégicos de alta retenção e matriz de 6 linhas argumentativas baseadas na quebra da inércia de início de ano, convergência de tendências e rito de baixo esforço.",
        "category": "Finanças Pessoais / Estratégia Macro",
        "tags": ["Ganchos", "Hooks", "Linhas Argumentativas", "Palavra do Estrategista", "Felipe Miranda", "Ano Novo", "Convergência", "Copywriting"],
        "body_text": """# Ganchos Estratégicos & Linhas Argumentativas: A Janela de Oportunidade

Dossiê de extração prática derivado da **Carta 42: Os Cinco Segredos Financeiros Mais Valiosos de 2017 — Revelados** (Felipe Miranda / Empiricus — *Palavra do Estrategista*).

---

## 1. Princípio Fundamental de Posicionamento

A maioria das pessoas falha ao planejar seu futuro financeiro porque trata suas decisões patrimoniais como **resoluções passageiras de início de ano**: metas emocionais descoladas da estrutura real da economia.
A genialidade da Carta 42 está em conectar um gancho comportamental universal (as resoluções de janeiro que falham em semanas) a um convite de reeducação profunda:
* Em vez de vender: *"Um pacote de recomendações isoladas de ações e renda fixa."*
* Ela vende: *"Um ritual de 15 minutos por semana que coloca o assinante à frente da maior virada de ciclo macroeconômico em mais de uma década."*

A tese não depende de sorte: ela se apoia na convergência de forças que já passaram pelos piores testes possíveis de mercado.

---

## 2. As Cinco Variações de Ganchos de Alta Conversão

### Gancho 1 — A Quebra das Resoluções Clássicas
> *"Se você tivesse apenas um desejo para este ano, qual seria? Economizar mais? Cuidar melhor da sua família? Mudar de vida?*  
> *Todo início de ano é a mesma coisa: promessas feitas na virada que são abandonadas em fevereiro porque o esforço vem antes da recompensa. Descubra como mudar a estrutura das suas finanças com apenas 15 minutos por semana."*
* **Mecanismo:** Identificação empática com a frustração humana de metas de início de ano.
* **Aplicação:** Campanhas de virada de ano, planejamento orçamentário e educação financeira.

### Gancho 2 — O Teste dos Piores Cenários
> *"O que acontece quando um mercado passa pela maior recessão da história, por quedas de governo, escândalos diários de corrupção... e mesmo assim sobe quase 40% no ano?*  
> *A resposta é simples: se o pior já aconteceu e o mercado subiu, estamos no início da maior janela de valorização de ativos em 14 anos."*
* **Mecanismo:** Prova por resiliência e quebra do pessimismo paralisante.
* **Aplicação:** Topo de funil para investidores traumatizados por crises políticas.

### Gancho 3 — O Alerta Silencioso dos Bancos
> *"O gerente do seu banco te ligou recentemente para avisar que as suas aplicações de renda fixa estão prestes a render muito menos por causa da queda da taxa de juros?*  
> *É claro que não. Enquanto o investidor desavisado perde dinheiro na inércia, quem conhece a Regra de Taylor já está travando taxas históricas pelos próximos 5 anos."*
* **Mecanismo:** Ataque ao gerente bancário passivo e revelação de desvantagem oculta.
* **Aplicação:** Captação de investidores conservadores posicionados em CDI e poupança.

### Gancho 4 — A Curadoria com Retenção de Alto Impacto
> *"Existe uma commodity agrícola prestes a despencar nos mercados globais e dois títulos de renda fixa que concentrarão o grosso do fluxo financeiro deste ano.*  
> *Essas informações não são segredos místicos: são o resultado de uma equipe de 20 analistas investigando onde os maiores gestores do país estão colocando bilhões de reais."*
* **Mecanismo:** Curiosidade aguçada por fascinações e autoridade de research.
* **Aplicação:** Anúncios em vídeo de resposta direta e e-mails de aquisição.

### Gancho 5 — O Escalonamento para o Vitalício
> *"Nossa pesquisa com mais de 150 mil leitores comprovou um fato inquestionável: quem carrega nossas recomendações por três anos ou mais atinge os maiores patrimônios da história da casa.*  
> *É por isso que estamos liberando o acesso vitalício pelo mesmo valor de um plano trienal: queremos você alinhado com o tempo do mercado."*
* **Mecanismo:** Alinhamento temporal de longo prazo e ancoragem de benefício permanente.
* **Aplicação:** Campanhas de renovação, upsell e encerramento de carrinho de assinaturas.

---

## 3. Matriz de 6 Linhas Argumentativas Estratégicas

| Linha Argumentativa | Pergunta Central que Responde | Estrutura de Condução |
| :--- | :--- | :--- |
| **1. O Ritual dos 15 Minutos** | *Não tenho tempo para acompanhar o mercado financeiro?* | Provar que 15 minutos semanais lendo um relatório quinzenal e o boletim matinal bastam para agir com qualidade institucional. |
| **2. A Prova do Teste Supremo** | *Como confiar na Bolsa se o país ainda enfrenta crise?* | Explicar que preços sobem antes da recuperação da economia real e que a alta de quase 40% após o impeachment provou a força da tendência. |
| **3. A Matemática da Taylor Rule** | *Por que os juros vão cair tanto e tão rápido?* | Apresentar o modelo formal do Banco Central (Itaú / Gustavo Franco), provando que o hiato do produto e a desinflação forçam a queda da Selic. |
| **4. Alocação em Duas Velocidades** | *Como lucrar sem correr riscos desproporcionais?* | Ensinar a alocação saudável: a maior parte do patrimônio travada em renda fixa longa com juros altos e uma fatia menor em 11 ações com potencial explosivo. |
| **5. A Assimetria do Crowded Trade** | *Por que seguir os grandes gestores do mercado?* | Mostrar que fundos com mais de R$ 31 bilhões estão montando as mesmas posições, criando uma onda institucional favorável ao leitor. |
| **6. Decisão Sem Risco de Fricção** | *E se eu não me adaptar ao estilo do relatório?* | Ancorar na mensalidade acessível de R$ 12/mês com garantia de satisfação para experimentar as recomendações na íntegra. |
"""
    },
    {
        "id": 3926,
        "item_type": "carousel",
        "title": "Carrossel Estratégico de 12 Slides: A Janela de Convergência — Como Se Posicionar na Virada de Ciclo",
        "description": "Roteiro visual de 12 lâminas para redes sociais desdobrando a tese da convergência macroeconômica, o impacto da queda dos juros e a divisão inteligente da carteira.",
        "category": "Finanças Pessoais / Estratégia Macro",
        "tags": ["Carrossel", "Instagram", "LinkedIn", "Palavra do Estrategista", "Macroeconomia", "Ciclo de Mercado", "Visual Copy", "Educação Financeira"],
        "body_text": """# Carrossel Estratégico de 12 Slides: A Janela de Convergência

Roteiro visual e textual estruturado para Instagram e LinkedIn. Baseado no framework da Carta 42 (*Os Cinco Segredos Financeiros de 2017*).

---

### Slide 01 — Capa (Gancho Visual)
* **Texto Principal:** O que fazer quando vários sinais econômicos mudam ao mesmo tempo?
* **Subtítulo:** Como identificar o início de uma virada de ciclo macroeconômico e se posicionar antes que ela fique óbvia.
* **Direção Visual:** Imagem cinematográfica de uma bússola de latão sobre uma mesa de carvalho com gráficos e jornais abertos. Tipografia serifada elegante em dourado e marrom escuro.

---

### Slide 02 — A Ilusão das Resoluções
* **Título:** Por Que Promessas de Início de Ano Falham?
* **Texto:** No começo do ano, todo mundo promete cuidar melhor da saúde e economizar dinheiro. Mas a maioria desiste em semanas.
* **A Razão:** O sacrifício é imediato, mas a recompensa demora a aparecer. Para ter resultado financeiro duradouro, você não precisa de mais força de vontade: precisa de uma nova estrutura.

---

### Slide 03 — O Poder do Baixo Esforço
* **Título:** O Ritual dos 15 Minutos
* **Texto:** Você não precisa virar um especialista de mercado e passar 8 horas por dia lendo notícias.
* **A Solução:** Dedicar apenas 15 minutos por semana para ler a análise de quem investiga o mercado integralmente já coloca você anos à frente da maioria.

---

### Slide 04 — O Mito da Notícia Perfeita
* **Título:** O Mercado Sobe no Pior Momento
* **Fato Histórico:** Em plena recessão histórica, com desemprego alto e turbulência política severa, o Ibovespa acumulou quase 40% de alta em 12 meses.
* **A Lição:** Os preços dos ativos se movem pela expectativa futura, não pelas manchetes ruins de ontem. Quando o noticiário estiver perfeito, os preços já estarão no topo.

---

### Slide 05 — O Motor dos Juros (Regra de Taylor)
* **Título:** O Que Ninguém Te Contou Sobre a Selic
* **Texto:** Quando a inflação desacelera e a economia está abaixo do potencial, o Banco Central é forçado tecnicamente a reduzir os juros básicos.
* **A Consequência:** Aplicações convencionais pós-fixadas (como Tesouro Selic e CDB de liquidez diária) passam a render cada vez menos.

---

### Slide 06 — O Primeiro Movimento: Renda Fixa Longa
* **Título:** Travando as Taxas do Passado
* **A Estratégia:** Antes que a Selic caia para um dígito, o investidor inteligente amarra a maior parte do seu patrimônio em títulos prefixados ou indexados à inflação de longo prazo.
* **O Ganho:** Você garante rentabilidade elevada por 5 anos ou mais e ainda lucra com a marcação a mercado.

---

### Slide 07 — O Segundo Movimento: A Retomada dos Lucros
* **Título:** O Efeito Alavanca das Empresas
* **O Ciclo Empresarial:**
  1. Na crise, as empresas cortam custos e enxugam despesas.
  2. Com a queda dos juros, as despesas financeiras despencam.
  3. Quando a demanda volta, a margem líquida e o retorno (ROE) dobram rapidamente.
* **Resultado:** Multiplicações expressivas nas ações certas.

---

### Slide 08 — A Carteira em Duas Velocidades
* **Título:** Como Estruturar Seu Dinheiro
* **A Maior Parte (80% a 90%):** Títulos de renda fixa de alto rendimento para proteger o patrimônio com previsibilidade.
* **A Menor Parte (10% a 20%):** Carteira defensiva e agressiva de ações com elevado potencial de valorização em bull market.

---

### Slide 09 — O Comportamento dos Grandes Gestores
* **Título:** Siga o Dinheiro Profissional
* **O Fenômeno do Crowded Trade:** Quando fundos que administram dezenas de bilhões de reais começam a se posicionar silenciosamente na mesma direção, o fluxo empurra os preços para cima.
* **Sua Vantagem:** Entrar enquanto o grande público ainda está paralisado pelo medo.

---

### Slide 10 — O Fator Paciência
* **Título:** O Horizonte de Três Anos
* **Nossa Pesquisa:** Os maiores ganhos patrimoniais são obtidos por investidores que carregam as posições recomendadas por três anos ou mais.
* **O Alerta:** No meio do caminho haverá oscilações e notícias ruins. Quem entra em pânico e vende no primeiro susto perde o rali principal.

---

### Slide 11 — A Série Palavra do Estrategista
* **Título:** O Seu Guia Macroeconômico Contínuo
* **O Que Você Recebe:**
  - Relatório quinzenal completo com Felipe Miranda.
  - Relatórios especiais com a carteira de ações e títulos recomendados.
  - Newsletter diária DailyPRO com os bastidores matinais do mercado.
  - Acesso por apenas **12x de R$ 12,00** na assinatura anual.

---

### Slide 12 — Chamada para Ação (CTA)
* **Texto:** De qual lado você quer estar na próxima virada de ciclo?
* **Instrução:** Salve este post para consultar sua alocação estratégica e comente **ESTRATEGISTA** para destravar o relatório completo.
"""
    },
    {
        "id": 3927,
        "item_type": "ad",
        "title": "Template de Anúncio de Resposta Direta: Se Você Tivesse Apenas um Desejo Financeiro Este Ano",
        "description": "Script de resposta direta em 11 blocos para tráfego pago (Meta Ads e YouTube), contrastando promessas de ano-novo com a realidade da virada de ciclo macroeconômico.",
        "category": "Finanças Pessoais / Estratégia Macro",
        "tags": ["Anúncio", "Meta Ads", "YouTube Ads", "Resposta Direta", "Palavra do Estrategista", "Felipe Miranda", "Tráfego Pago", "Ano Novo"],
        "body_text": """# Script de Anúncio de Resposta Direta: A Maior Janela em 14 Anos

Roteiro de vídeo de resposta direta em 11 blocos sequenciais para Meta Ads e YouTube.

---

### Bloco 1 — Gancho Provocativo de Ano-Novo (0:00 - 0:15)
*(Especialista Felipe Miranda sentado em sua mesa de trabalho com relatórios e xícara de café)*  
*"Se você tivesse apenas um desejo financeiro para este ano, qual seria?*  
*Todo início de ano é a mesma coisa: promessas de economizar, metas de planejamento... que morrem logo após o Carnaval porque exigem sacrifícios imediatos sem resultado visível."*

---

### Bloco 2 — A Proposta do Ritual (0:15 - 0:30)
*"Eu quero lhe propor algo diferente:*  
*Não estou pedindo para você passar fome ou fazer cálculos complexos. Eu peço apenas 15 minutos da sua semana para repensar a forma como você investe o seu dinheiro."*

---

### Bloco 3 — A Revelação da Janela Histórica (0:30 - 0:50)
*"Em uma vida inteira dedicada aos mercados financeiros, eu nunca vi uma combinação de fatores tão favorável quanto a que estamos vivendo agora.*  
*Estamos diante da maior janela de oportunidade dos últimos 14 anos no Brasil."*

---

### Bloco 4 — A Prova dos Piores Testes (0:50 - 1:10)
*"Pense comigo: mesmo com a maior recessão da nossa história, crise política diária e incertezas globais... a Bolsa brasileira subiu quase 40% no ano passado.*  
*Se nem o pior cenário do mundo conseguiu derrubar o mercado, o que você acha que vai acontecer quando os juros desabarem e as reformas avançarem?"*

---

### Bloco 5 — O Mecanismo da Queda de Juros (1:10 - 1:30)
*"A Regra de Taylor e a desinflação mostram que o Banco Central será obrigado a cortar a taxa Selic com força.*  
*O gerente do seu banco não vai te avisar que o seu dinheiro parado no CDB vai render cada vez menos. Mas quem agir agora pode amarrar taxas elevadíssimas pelos próximos 5 anos."*

---

### Bloco 6 — Apresentação da Autoridade (1:30 - 1:45)
*"Minha equipe foi a primeira a alertar o país sobre 'O Fim do Brasil', a disparada do dólar a R$ 4,00 e o rali do impeachment. Nós geramos mais de R$ 120 milhões para os nossos mais de 150 mil assinantes.*  
*E o que vem agora é ainda maior."*

---

### Bloco 7 — Os Segredos Revelados no Produto (1:45 - 2:05)
*"Eu preparei dois documentos indispensáveis:*  
*1. Os segredos financeiros que revelam os títulos de renda fixa ideais e a estratégia dos maiores gestores do país.*  
*2. A carteira com 11 ações com a melhor combinação de perfil defensivo e alto potencial de valorização."*

---

### Bloco 8 — Acessibilidade Absoluta (2:05 - 2:25)
*"E o melhor: essa estratégia não é apenas para quem tem milhões.*  
*Você pode começar com pouco dinheiro, sem conhecimento prévio de economia e sem gastar horas do seu dia."*

---

### Bloco 9 — Preço Simbólico de Entrada (2:25 - 2:40)
*"Para ter acesso quinzenal às minhas recomendações na série **Palavra do Estrategista**, você não pagará o preço normal da nossa loja.*  
*Você terá acesso a tudo isso por apenas **12 parcelas de R$ 12,00** por um ano inteiro. Menos do que um cafezinho por semana."*

---

### Bloco 10 — Reversão de Risco com Teste (2:40 - 2:55)
*"Você não corre risco algum: ao assinar hoje, você entra, acessa todos os relatórios especiais e experimenta o meu trabalho.*  
*Se não gostar ou achar que não é para você, basta solicitar o cancelamento."*

---

### Bloco 11 — Chamada para Ação Final (2:55 - 3:10)
*"Algumas pessoas farão fortuna com a virada deste ciclo. Outras perderão dinheiro na inércia.*  
*De qual lado você quer estar? Toque no botão abaixo agora mesmo e garanta sua vaga na série Palavra do Estrategista."*
"""
    },
    {
        "id": 3928,
        "item_type": "letter",
        "title": "Arquitetura de Oferta: A Engenharia do Palavra do Estrategista, Relatórios Especiais e Transição para Acesso Vitalício",
        "description": "Blueprint estratégico dissecando a engenharia de conversão da Carta 42: empilhamento de tese macro, relatórios bônus e a quebra de padrão com planos de 3 anos e vitalício pelo mesmo preço.",
        "category": "Finanças Pessoais / Estratégia Macro",
        "tags": ["Oferta", "Arquitetura de Conversão", "Palavra do Estrategista", "Felipe Miranda", "Acesso Vitalício", "Copywriting"],
        "body_text": """# Arquitetura de Conversão: O Modelo Palavra do Estrategista

Estudo estrutural da engenharia de copy e proposta de valor da **Carta 42** (*Os Cinco Segredos Financeiros Mais Valiosos de 2017*).

---

## 1. O Fluxo de Persuasão em Sete Estágios

A Carta 42 conduz o investidor comum através de uma narrativa de empoderamento baseada em convergência de forças econômicas:

```
[ 1. Gancho Emocional de Ano-Novo ]
   --> Resoluções frustradas vs. reeducação estrutural em 15 minutos por semana.
         │
         ▼
[ 2. Autoridade por Histórico Provado ]
   --> 'O Fim do Brasil', Dólar a R$ 4,00 e o rali do impeachment (R$ 120M gerados).
         │
         ▼
[ 3. A Prova do Teste Supremo ]
   --> O mercado subiu quase 40% em meio à recessão; a virada de ciclo já começou.
         │
         ▼
[ 4. A Técnica Visual da Regra de Taylor ]
   --> Desinflação + hiato = queda inevitável da Selic para um dígito (Itaú / Gustavo Franco).
         │
         ▼
[ 5. Alocação em Duas Velocidades ]
   --> Maior parte amarrada em títulos longos + menor parte em carteira defensiva de 11 ações.
         │
         ▼
[ 6. Oferta de Entrada de Fricção Zero ]
   --> 12x de R$ 12,00 na assinatura anual com dois relatórios especiais e newsletter DailyPRO.
         │
         ▼
[ 7. A Jogada do Acesso Vitalício ]
   --> Plano de 3 anos e Plano Vitalício pelo mesmo valor de parcela (12x de R$ 36,00).
```

---

## 2. A Composição da Entrega do Palavra do Estrategista

| Componente | Frequência / Formato | Função no Ciclo de Vida do Assinante |
| :--- | :--- | :--- |
| **Relatório Quinzenal Palavra do Estrategista** | Quinzenal / PDF aprofundado | Análise macroeconômica direta de Felipe Miranda, apontando riscos globais e oportunidades táticas. |
| **Relatório 'Os Segredos de 2017'** | Entrega imediata / Relatório Especial | Passo a passo dos dois títulos de renda fixa longa e a estratégia dos grandes gestores. |
| **Relatório 'Carteira Bull Market'** | Entrega imediata / Carteira de 11 Ações | Seleção de papéis com perfil defensivo e assimetria para surfar a recuperação dos lucros. |
| **Guia da Primeira Ação** | Tutorial / Onboarding | Material didático para desmistificar a operação no home broker para investidores iniciantes. |
| **Newsletter DailyPRO** | Diário (matinal) / E-mail | Resumo matinal de todos os analistas da Empiricus antes da abertura do pregão. |

---

## 3. A Engenharia de Precificação e Escalonamento de Planos

A Carta 42 apresenta uma das estruturas de fechamento de carrinho mais agressivas e inovadoras do mercado editorial financeiro:

1. **Plano Anual (Front-End Acessível):**
   * Preço promocional: **12x de R$ 12,00** (total de R$ 144,00 no ano).
   * Preço de tabela na loja: R$ 15,00/mês (R$ 180,00).
   * Desconto à vista: 5% adicional no pagamento único.
   * *Função:* Quebrar qualquer resistência financeira e transformar o leitor em assinante pagante com ticket de baixo atrito.

2. **Plano Trienal (Compromisso de Médio Prazo):**
   * Preço: **12x de R$ 36,00** (total de R$ 432,00 por 3 anos).
   * *Função:* Alinhar o assinante com o tempo de maturação da tese econômica.

3. **Plano Vitalício (A Oferta Irrecusável):**
   * Preço: **12x de R$ 36,00** (exatamente o mesmo valor de parcelas do plano de 3 anos).
   * *A Justificativa da Copy:* Uma pesquisa com mais de 150 mil leitores mostrou que os maiores ganhos ocorrem para quem carrega posições por 3 anos ou mais. Os sócios "atropelaram o marketing" para garantir acesso vitalício pelo preço de 3 anos.
   * *O Efeito:* Tornar a opção vitalícia uma escolha óbvia de valor assimétrico para quem já considerava assinar por mais de um ano.
"""
    },
    {
        "id": 3929,
        "item_type": "script",
        "title": "Linha Editorial em 8 Pilares, Matriz de 24 Pautas e Metodologia de Leitura de Cenários B2B",
        "description": "Manual editorial em 8 pilares, cronograma de 24 pautas estratégicas e framework de transposição da lógica de virada de ciclo macroeconômico para planejamento estratégico B2B.",
        "category": "Finanças Pessoais / Estratégia Macro",
        "tags": ["Linha Editorial", "24 Pautas", "Calendário Editorial", "Palavra do Estrategista", "Macroeconomia", "Planejamento Estratégico", "B2B"],
        "body_text": """# Linha Editorial Estratégica em 8 Pilares & Framework de Leitura de Cenários

Manual de governança de conteúdo e metodologia de inteligência estratégica derivado da **Carta 42** (*Os Cinco Segredos Financeiros de 2017*).

---

## 1. Os Oito Pilares Editoriais e Matriz de 24 Pautas

### Pilar 1 — Leitura de Cenário e Mudança Estrutural
1. *O que mudou no cenário econômico e por que sua estratégia antiga precisa ser revisada.* (Carrossel)
2. *Três perguntas indispensáveis para separar ruído político de tendência estrutural.* (Reel)
3. *O custo invisível de adiar uma decisão de investimento importante.* (Post reflexivo)

### Pilar 2 — Desmistificação de Crenças e Vieses
4. *O mito da notícia perfeita: por que a Bolsa sobe enquanto as manchetes ainda estão péssimas.* (Carrossel)
5. *Por que promessas de início de ano falham — e como estruturar um planejamento que dura.* (Artigo)
6. *O perigo de olhar apenas para o retrovisor ao escolher investimentos.* (Reel)

### Pilar 3 — Indicadores que Antecipam Tendências
7. *Regra de Taylor explicada sem economês: como prever a direção da taxa Selic.* (Infográfico)
8. *A diferença essencial entre dado estatístico, hipótese de trabalho e previsão.* (Carrossel)
9. *Três sinais que você deve acompanhar toda semana — e dois que só servem para distrair.* (Post salvável)

### Pilar 4 — Mecânica e Métodos de Alocação
10. *Alocação em duas velocidades: como blindar o patrimônio e surfar o rali ao mesmo tempo.* (Carrossel)
11. *O ritual dos 15 minutos: como gerenciar seu patrimônio dedicando pouco tempo.* (Tutorial)
12. *Como montar uma carteira balanceada entre títulos longos e ações defensivas.* (Planilha / Guia)

### Pilar 5 — Estudos de Caso e Lições Históricas
13. *Caso Dólar a R$ 4,00 e Fim do Brasil: lições práticas de quem antecipou a maior crise.* (Estudo de Caso)
14. *O rali do impeachment: o que aconteceu nos 12 meses seguintes à mudança de governo.* (Carrossel Histórico)
15. *O que um caso de sucesso histórico prova — e o que ele deliberadamente não prova.* (Post Crítico)

### Pilar 6 — Gestão de Riscos e Ponderação de Carteira
16. *O que significa diversificar por função e não apenas por número de ativos.* (Carrossel)
17. *Como preparar sua carteira para três cenários: base, otimista e estresse.* (Infográfico)
18. *Cinco sinais claros de que uma tese de investimento foi invalidada e precisa de stop.* (Reel)

### Pilar 7 — Bastidores do Research e Curadoria Independente
19. *Como a nossa equipe analisa dezenas de dados macroeconômicos todas as semanas.* (Vídeo / Stories)
20. *O que é um crowded trade e por que monitorar a carteira dos grandes gestores.* (Carrossel)
21. *Por que a independência editorial é o único modelo sem conflito de interesse com o banco.* (Post Institucional)

### Pilar 8 — Oferta, Governança e Acompanhamento
22. *O que você recebe ao assinar a série Palavra do Estrategista com Felipe Miranda.* (Carrossel de Produto)
23. *A ciência do acesso vitalício: por que investidores de longo prazo lucram muito mais.* (Reel de Fechamento)
24. *De qual lado você quer estar quando a virada de ciclo se consolidar.* (Post de Conversão)

---

## 2. Metodologia de Transposição da Lógica de Cenários para Negócios B2B

A estrutura de **"Convergência de Sinais + Interpretação Antecipada + Ajuste de Rota"** é diretamente aplicável ao planejamento estratégico de empresas:

| Conceito da Carta 42 | Aplicação em Gestão & Estratégia B2B | Aplicação em Inteligência Comercial |
| :--- | :--- | :--- |
| **Janela de Convergência** | Momento em que crédito mais barato, nova regulação e demanda reprimida coincidem. | Período de renegociação contratual antes que os concorrentes percebam a alta de custos. |
| **Ritual de 15 Minutos** | Reunião semanal de alinhamento executivo de 15 minutos focada em 3 KPIs centrais. | Revisão semanal rápida de pipeline para descartar leads frios e focar nos decisores. |
| **Alocação em Duas Velocidades** | Manter 80% dos recursos no produto consolidado (vaca leiteira) e 20% em inovação de ponta. | Garantir contratos anuais previsíveis enquanto testa propostas de alto ticket. |
| **Plano Vitalício** | Transformar clientes avulsos em contratos plurianuais com lock-in vantajoso para ambos. | Oferecer planos corporativos 'all-inclusive' garantindo receita previsível no longo prazo. |

---

## 3. Checklist Ético de Integridade para Campanhas de Cenário e Macroeconomia

- [x] Toda projeção macroeconômica é expressamente apresentada como hipótese de cenário, não como certeza de retorno.
- [x] O material esclarece que retornos passados não garantem lucros futuros e que ativos de renda variável sofrem volatilidade.
- [x] O investidor é expressamente alertado sobre a perda de atratividade de produtos pós-fixados na queda da Selic.
- [x] Os preços, condições de parcelamento e regras de cancelamento estão integralmente descritos de forma legível.
- [x] O compromisso editorial separa o serviço de informação e pesquisa de qualquer consultoria financeira individualizada.
"""
    }
]

for d in derivatives:
    cur.execute("DELETE FROM library_items WHERE id = %s;", (d['id'],))
    d_meta = {
        "parent_item_id": 3556,
        "study_id": 71,
        "source_file": "4. OS CINCO SEGREDOS FINANCEIROS MAIS VALIOSOS DE 2017 - REVELADOS.pdf",
        "author": "Felipe Miranda / Empiricus",
        "original_author": "Felipe Miranda / Empiricus",
        "niche": "Finanças Pessoais / Estratégia Macro / Alocação de Ativos (Palavra do Estrategista)",
        "product_type": "Ativo Derivado de Copywriting",
        "derivative_format": d['item_type'],
        "letter_number": 42,
        "study_number": 69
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
        "Felipe Miranda / Empiricus",
        d['item_type'],
        d['body_text'].strip(),
        json.dumps(d['tags']),
        json.dumps(d_meta)
    ))
    print(f"Inserted derivative {d['id']} ({d['item_type']}): {d['title'][:45]}...")

conn.commit()
cur.close()
conn.close()

print("\nAll Database Operations for Study 69 (Carta 42) Completed Successfully!")
