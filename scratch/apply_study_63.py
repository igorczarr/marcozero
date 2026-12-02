import json
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()
db_url = os.environ.get('DATABASE_URL')

with open('scratch/carta_36_clean.txt', 'r', encoding='utf-8') as f:
    text = f.read()

m1_idx = text.find('MÓDULO 1\nTranscrição integral da carta')
m2_idx = text.find('MÓDULO 2\nDebriefing estratégico e análise crítica')
m3_idx = text.find('MÓDULO 3\nDesdobramentos práticos e modelos reutilizáveis')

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

# 1. Update Primary Item 3550
p_body = header + "\n\n" + m1_text
p_title = "Empiricus: Os Melhores Investimentos para Quem Não Quer Sair do Itaú — Beatriz Cutait (Série Você Investidor)"
p_desc = "Carta de vendas clássica da Empiricus assinada por Beatriz Cutait apresentando pesquisa comparativa inédita no portfólio de renda fixa do Itaú (CDB, Fundo DI, LCI e LCA) para correntistas do varejo e Personnalité, como conteúdo-âncora para a assinatura da série Você Investidor por 12x de R$ 9,90."
p_tags = [
    "Empiricus",
    "Beatriz Cutait",
    "Você Investidor",
    "Itaú",
    "Itaú Personnalité",
    "Renda Fixa",
    "CDB",
    "Fundo DI",
    "LCI",
    "LCA",
    "Pesquisa Independente",
    "Copywriting",
    "Direct Response"
]
p_meta = {
    "study_id": 66,
    "parent_item_id": None,
    "source_file": "6. Os melhores investimentos para quem não quer sair do Itaú.pdf",
    "author": "Beatriz Cutait / Empiricus",
    "original_author": "Beatriz Cutait / Empiricus",
    "niche": "Finanças Pessoais / Renda Fixa / Educação Financeira",
    "product_type": "Assinatura de Conteúdo e Educação Financeira (Você Investidor)",
    "offer_type": "Front-End / Core Offer",
    "awareness_level": "Problem Aware / Solution Aware",
    "framework": "Redução de Fricção no Status Quo + Conteúdo-Âncora Específico",
    "primary_emotion": "Curiosidade / Alívio / Empoderamento",
    "big_idea": "Você não precisa abandonar o banco em que já confia para começar a ter rendimentos melhores; uma pesquisa independente revela as melhores opções dentro do Itaú e te dá munição para agir em 5 minutos.",
    "unique_mechanism": "Pesquisa Comparativa Independente do Portfólio Bancário (CDB, DI, LCI e LCA divididos por Varejo e Personnalité)",
    "unique_mechanism_type": "Curadoria Comparativa de Produtos Existentes",
    "key_lessons": [
        "Redução drástica de atrito: respeitar o apego do cliente à sua instituição atual converte muito mais do que exigir migração imediata para corretoras desconhecidas.",
        "Conteúdo-âncora como isca para ecossistema recorrente: uma dúvida pontual e urgente ('onde investir no meu banco?') viabiliza a venda de uma assinatura contínua com bônus e ferramentas.",
        "Empoderamento contra assimetria de informação: transformar a pesquisa em um roteiro prático para o cliente levar ao gerente ('quero meu dinheiro neste investimento').",
        "Rigor em comparações numéricas: a comparação de taxas (85% vs 121,5% do CDI) precisa sempre evidenciar prazos, risco de crédito, liquidez e tributação para manter integridade regulatória."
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
    WHERE id = 3550;
""", (
    p_title,
    p_desc,
    "Finanças Pessoais / Renda Fixa",
    "Beatriz Cutait / Empiricus",
    "letter",
    p_body,
    json.dumps(p_tags),
    json.dumps(p_meta)
))
print("Updated library_items ID 3550 successfully!")

# 2. Insert or Update Study ID 66
s_title = "Estudo 63 — Empiricus: Os Melhores Investimentos para Quem Não Quer Sair do Itaú — Beatriz Cutait (Série Você Investidor, Redução de Fricção e Conteúdo-Âncora)"
s_takeaways = [
    "Respeito ao Status Quo como Alavanca de Conversão: Em vez de combater a inércia do correntista e forçar uma ruptura para corretoras, a copy valida sua preferência ('respeitamos sua vontade') e promete otimização dentro do ambiente conhecido.",
    "Conteúdo-Âncora de Alta Relevância: A pesquisa do Itaú resolve uma dor imediata e específica, funcionando como porta de entrada para comercializar a infraestrutura contínua da série Você Investidor.",
    "Roteirização da Ação Prática: A carta elimina a hesitação ao fornecer um roteiro concreto ('imprima, tire print e leve ao gerente: quero meu dinheiro neste investimento') ou atalho ('5 minutos no internet banking').",
    "Auditoria e Limitações de Comparabilidade: Contraste entre CDB do Itaú (85%-93% do CDI) e CDB externo (121,5% do CDI) sem abertura de emissor, prazo, liquidez ou risco de crédito serve como lição sobre a necessidade de rigor metodológico.",
    "Arquitetura de Front-End Educacional: Ancoragem de R$ 2.000 (curso presencial) e R$ 18/mês (tabela) contra 12x de R$ 9,90, sustentada por empilhamento de planilhas, tutoriais, plantões e garantia de 20 dias em cartório."
]
s_actionable_steps = [
    "Passo 1: Identificar o ecossistema ou ferramenta dominante em que o público já opera (banco, ERP, CRM, plataforma) e mapear as melhores opções subutilizadas nele.",
    "Passo 2: Construir uma pesquisa ou diagnóstico comparativo independente que organize as opções por perfil, eliminando a confusão de taxas e termos técnicos.",
    "Passo 3: Posicionar a pesquisa como conteúdo-âncora específico de entrada, acoplada a um ecossistema recorrente de acompanhamento e suporte continuado.",
    "Passo 4: Elaborar roteiros de execução imediatos (scripts de negociação com fornecedores, atalhos de configuração ou checklists de ativação em poucos minutos).",
    "Passo 5: Estruturar a oferta de front-end com barreira mínima de desembolso (baixo ticket) e garantia clara de satisfação limitada ao valor do produto contratado.",
    "Passo 6: Implementar esteira editorial em 8 pilares para educar o cliente, desmistificar custos ocultos e conduzi-lo gradualmente a soluções mais sofisticadas."
]
s_framework = {
    "nome": "Otimização no Status Quo + Conteúdo-Âncora Específico",
    "pilar_1": "Validação da Preferência Atual (Sem ruptura traumática para o cliente)",
    "pilar_2": "Curadoria Comparativa Independente (Pesquisa por categorias e perfis)",
    "pilar_3": "Roteiro Operacional Imediato (Scripts e comandos práticos em 5 minutos)",
    "mecanismo_conversao": "Front-end de assinatura essencial (12x R$ 9,90) com conteúdo-âncora gratuito como bônus de entrada",
    "arquitetura_garantias": "Garantia incondicional de satisfação de 20 dias registrada em cartório"
}
s_niches = [
    "Casas de Análise e Portais de Educação Financeira para Investidores Iniciantes",
    "Consultorias de Tecnologia e Implementação de Softwares (Otimização de planos em plataformas já contratadas)",
    "Agências de Marketing e Mídia de Performance (Auditoria de canais e fornecedores existentes)",
    "Consultorias de Gestão de Custos e Telecomunicações para Pequenas e Médias Empresas",
    "Estúdios de Branding e Design (Ajustes de identidade sem necessidade de rebranding completo)"
]
s_meta = {
    "study_number": 63,
    "letter_number": 36,
    "source_pdf": "6. Os melhores investimentos para quem não quer sair do Itaú.pdf",
    "author": "Beatriz Cutait / Empiricus",
    "original_product": "Série Você Investidor"
}

cur.execute("DELETE FROM library_item_studies WHERE id = 66;")
cur.execute("""
    INSERT INTO library_item_studies (
        id, library_item_id, title, study_text, practical_implementation,
        key_takeaways, actionable_steps, framework_breakdown, target_niches,
        metadata_json, created_at, updated_at
    ) VALUES (
        66, 3550, %s, %s, %s,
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
print("Inserted library_item_studies ID 66 successfully!")

# 3. Insert or Update 5 Derivative Items (IDs 3900 to 3904)
derivatives = [
    {
        "id": 3900,
        "item_type": "hook",
        "title": "Ganchos & Linhas Argumentativas: Redução Radical de Fricção e Melhoria Dentro do Status Quo",
        "description": "Banco de 5 ganchos estratégicos de alta retenção e matriz de 6 linhas argumentativas baseadas na otimização dentro do ambiente atual e empoderamento contra assimetria.",
        "category": "Finanças Pessoais / Renda Fixa",
        "tags": ["Ganchos", "Hooks", "Linhas Argumentativas", "Status Quo", "Beatriz Cutait", "Você Investidor", "Copywriting", "Direct Response"],
        "body_text": """# Ganchos Estratégicos & Linhas Argumentativas: Melhoria no Status Quo

Dossiê de extração prática derivado da **Carta 36: Os Melhores Investimentos para Quem Não Quer Sair do Itaú** (Beatriz Cutait / Empiricus — Série *Você Investidor*).

---

## 1. Princípio Fundamental de Posicionamento

A barreira mais alta para qualquer cliente em potencial é a fricção de mudança: o medo do desconhecido, o trabalho de abrir novas contas, migrar ferramentas e reaprender processos.
A campanha da Carta 36 utiliza uma abordagem contraintuitiva magistral:
* Em vez de dizer: *"O seu banco é péssimo, saia correndo e venha para a corretora X."*
* Ela diz: *"Nós respeitamos a sua vontade de continuar onde você está. Fizemos uma pesquisa completa dentro do seu banco para que você acesse as melhores opções sem sair do lugar."*

Essa validação desfaz a defensiva do lead e transforma uma resistência psicológica em alavanca de compra.

---

## 2. As Cinco Variações de Ganchos de Alta Conversão

### Gancho 1 — Melhorar Sem Migrar (Respeito ao Status Quo)
> *"Você não precisa trocar de banco para começar a cuidar melhor do seu dinheiro.*  
> *Antes de qualquer mudança radical, descubra se já não existe uma opção muito mais rentável dentro da própria instituição que você já utiliza todos os dias."*
* **Mecanismo:** Redução de fricção e acolhimento da inércia comportamental.
* **Aplicação:** Ideal para serviços bancários, softwares corporativos, planos de saúde e telecomunicações.

### Gancho 2 — O Que o Portfólio do Fornecedor Esconde
> *"Seu banco oferece muito mais alternativas do que aquelas que o seu gerente te mostra na tela.*  
> *A grande questão é: você está aplicando no produto que é bom para você, ou no produto que bate as metas dele?"*
* **Mecanismo:** Curiosidade aguçada e exploração do conflito de interesses inerente.
* **Aplicação:** Meio de funil para correntistas, usuários de serviços financeiros e compradores B2B.

### Gancho 3 — A Pesquisa Feita por Quem Entende
> *"Comparar dezenas de opções espalhadas em simulações confusas consome horas do seu dia.*  
> *Nós auditamos o portfólio completo do [Banco/Plataforma] e colocamos lado a lado taxas, prazos e custos para você saber exatamente onde alocar em 5 minutos."*
* **Mecanismo:** Economia de tempo, esforço e validação de curadoria independente.
* **Aplicação:** Venda de relatórios de auditoria, diagnósticos comparativos e consultorias.

### Gancho 4 — Uma Pequena Decisão, Um Salto na Rotina
> *"Às vezes, dobrar a eficiência da sua rotina não exige contratar uma nova ferramenta cara.*  
> *Exige apenas identificar qual recurso já disponível no seu plano atual você está deixando de usar."*
* **Mecanismo:** Simplicidade de execução e destravamento de valor esquecido.
* **Aplicação:** SaaS, treinamentos de produtividade e consultoria operacional.

### Gancho 5 — A Munição Perfeita para Negociar
> *"Antes de renovar seu contrato ou aceitar a próxima sugestão do seu gerente, tenha uma comparação independente em mãos.*  
> *Quando você chega sabendo o que perguntar e qual produto exigir, o jogo vira a seu favor."*
* **Mecanismo:** Empoderamento do consumidor e anulação da assimetria de informação.
* **Aplicação:** Negociação de contratos, renegociação de tarifas e aquisições corporativas.

---

## 3. Matriz de 6 Linhas Argumentativas Estratégicas

| Linha Argumentativa | Pergunta Central que Responde | Estrutura de Condução |
| :--- | :--- | :--- |
| **1. Validação de Conforto** | *Por que eu deveria me mexer se não quero mudar de instituição?* | Conceder que a comodidade é legítima, mas alertar que comodidade não deve significar aceitar produtos ruins. |
| **2. Conflito de Interesses** | *Por que meu gerente não me ofereceu esses produtos antes?* | Explicar que gerentes possuem metas comerciais institucionais, enquanto uma casa independente pesquisa a favor do assinante. |
| **3. Acessibilidade Universal** | *Preciso de muito dinheiro para acessar essas opções?* | Destacar que a pesquisa contempla desde quem tem R$ 50 até clientes de alta renda (Personnalité). |
| **4. Roteirização Imediata** | *Como eu faço para contratar sem complicação?* | Fornecer a instrução exata em 3 passos: imprimir o relatório, levar ao banco ou selecionar no internet banking em 5 minutos. |
| **5. Ponte para o Futuro** | *E se um dia eu quiser opções ainda melhores?* | Demonstrar que a assinatura ensina a dominar o ambiente atual hoje e prepara o investidor para voos maiores quando estiver pronto. |
| **6. Prova de Competência** | *Quem garante que essa orientação funciona?* | Apresentar métricas de satisfação (91% de aprovação), testes comparativos e depoimentos de quem saiu da inércia. |
"""
    },
    {
        "id": 3901,
        "item_type": "carousel",
        "title": "Carrossel Estratégico de 12 Slides: Você Não Precisa Mudar de Banco para Investir Melhor",
        "description": "Roteiro completo de carrossel de 12 lâminas para Instagram e LinkedIn focado em demonstrar como otimizar investimentos dentro do próprio banco sem trocar de instituição.",
        "category": "Finanças Pessoais / Renda Fixa",
        "tags": ["Carrossel", "Instagram", "LinkedIn", "Você Investidor", "Itaú", "Renda Fixa", "Visual Copy", "Conteúdo Estratégico"],
        "body_text": """# Carrossel Estratégico de 12 Slides: Otimize Sem Mudar de Banco

Roteiro visual e textual formatado para LinkedIn e Instagram. Baseado na arquitetura da Carta 36 da Empiricus (*Os Melhores Investimentos do Itaú*).

---

### Slide 01 — Capa (Gancho Direto)
* **Texto Principal:** Você está usando a melhor opção do banco que já utiliza?
* **Subtítulo:** Por que você não precisa trocar de instituição para começar a ter rendimentos muito superiores.
* **Direção Visual:** Design sóbrio e profissional, fundo azul marinho ou cinza grafite, tipografia limpa em branco e amarelo ouro.

---

### Slide 02 — O Apego Legítimo à Comodidade
* **Título:** A Fricção de Mudar de Casa
* **Texto:** Você já tem conta no seu banco há anos. Já tem a chave PIX cadastrada, o cartão de crédito ajustado e conhece o aplicativo de cor.
* **Reflexão:** Mudar tudo para uma nova instituição dá trabalho, gera desconfiança e consome tempo que você não tem. E tudo bem.

---

### Slide 03 — O Erro da Inércia Cega
* **Título:** Ficar Não Significa Aceitar Qualquer Coisa
* **Texto:** O grande problema é achar que, para continuar no conforto do seu banco, você precisa aceitar a poupança ou aquele CDB padrão de rentabilidade medíocre que o gerente recomendou.
* **Alerta:** Dentro da mesma instituição, existem produtos excelentes convivendo lado a lado com aplicações que drenam seu patrimônio.

---

### Slide 04 — O Conflito de Interesses dos Bancões
* **Título:** Por Que Ninguém Te Avisou?
* **Texto:** Os gerentes de banco têm metas para cumprir. Eles costumam recomendar aquilo que gera maior margem de lucro para o banco — não necessariamente o que rende mais para você.
* **Realidade:** Produtos mais rentáveis muitas vezes ficam escondidos em abas secundárias do aplicativo.

---

### Slide 05 — A Revelação da Pesquisa
* **Título:** A Auditoria Independente
* **Texto:** Uma análise técnica e independente no portfólio do banco examinou quatro categorias essenciais de renda fixa:
  1. O melhor CDB disponível.
  2. A melhor LCI isenta de imposto.
  3. A melhor LCA do agronegócio.
  4. O melhor Fundo DI de baixa taxa.

---

### Slide 06 — Para Todo Perfil de Cliente
* **Título:** Varejo e Alta Renda
* **Texto:** A pesquisa separou as recomendações por faixa de atendimento:
  - Opções para quem tem a partir de R$ 50 para começar.
  - Alternativas exclusivas para clientes do segmento alta renda (ex: Personnalité).
* **Conclusão:** Você não precisa ser milionário para ter acesso a taxas justas.

---

### Slide 07 — O Contraste Visual das Taxas
* **Título:** A Diferença na Ponta do Lápis
* **Comparativo Gráfico:**
  - *CDB Padrão de Balcão:* 85% do CDI (com custos embutidos).
  - *Melhor Opção no Próprio Banco:* até 93% do CDI (com liquidez garantida).
  - *Opção Externa fora do Banco:* até 121,5% do CDI (quando você decidir dar o próximo passo).

---

### Slide 08 — Ação em 5 Minutos
* **Título:** Como Fazer Valer o Seu Direito
* **Texto:** A execução é ridiculamente simples:
  1. Identifique o nome do produto selecionado na pesquisa.
  2. Abra seu internet banking ou app do banco.
  3. Resgate a aplicação ruim e transfira o saldo para o produto correto.
* **Tempo gasto:** Menos de 5 minutos do seu dia.

---

### Slide 09 — O Roteiro para Conversar com o Gerente
* **Título:** "Quero Meu Dinheiro Aqui"
* **Texto:** Se você prefere falar com seu gerente, tire um print da pesquisa e diga uma única frase:
  *"Quero que minha aplicação seja direcionada para este produto específico."*
* **Efeito:** A assimetria acaba na hora. O gerente percebe que está conversando com alguém informado.

---

### Slide 10 — O Ecossistema Educacional
* **Título:** Muito Mais do Que uma Lista de Ativos
* **Texto:** A pesquisa especial é apenas o primeiro passo da série **Você Investidor**:
  - Relatórios quinzenais com temas essenciais do dia a dia.
  - Planilhas práticas para comparar taxas e controlar despesas.
  - Tutoriais passo a passo e plantões de dúvidas ao vivo.

---

### Slide 11 — Condição Irrecusável
* **Título:** Acesso por Menos de R$ 0,33 por Dia
* **Texto:** Todo esse ecossistema, incluindo o relatório de melhores investimentos do seu banco, por apenas **12x de R$ 9,90**.
* **Blindagem:** 20 dias de garantia incondicional para testar, avaliar e pedir reembolso integral se não aprovar.

---

### Slide 12 — Chamada para Ação (CTA)
* **Título:** O Seu Dinheiro Merece Render Mais
* **Texto:** Acesse o link da bio / comente **BANCO** para receber o relatório completo e descobrir onde seu dinheiro pode render mais hoje mesmo.
* **Assinatura:** Curadoria independente para o seu patrimônio.
"""
    },
    {
        "id": 3902,
        "item_type": "ad",
        "title": "Template de Anúncio de Resposta Direta: A Pesquisa Independente que Seu Gerente Não Quer que Você Veja",
        "description": "Script de anúncio em 12 blocos sequenciais para tráfego pago (Meta Ads e YouTube), focado em desmistificar a inércia bancária e apresentar a pesquisa do Itaú.",
        "category": "Finanças Pessoais / Renda Fixa",
        "tags": ["Anúncio", "Meta Ads", "YouTube Ads", "Resposta Direta", "Copywriting", "Você Investidor", "Itaú", "Tráfego Pago"],
        "body_text": """# Template de Anúncio de Resposta Direta: O Segredo do Portfólio Bancário

Script de resposta direta em 12 blocos modulares para aquisição em tráfego pago (vídeo e texto estático).

---

### Bloco 1 — Gancho Direto e Qualificação de Audiência
*"Seu dinheiro está parado na conta corrente, na poupança ou em um CDB do Itaú?*  
*Então você precisa ver esta informação agora mesmo antes de tomar qualquer outra decisão financeira."*

---

### Bloco 2 — A Revelação da Dor Oculta
*"Muita gente não sabe, mas o mesmo banco onde você tem conta oferece aplicações muito mais rentáveis do que aquelas que o seu gerente costuma indicar.*  
*E você não precisa sair do Itaú e nem abrir conta em corretora para começar a ganhar mais."*

---

### Bloco 3 — Apresentação da Pesquisa Independente
*"Nossa equipe de analistas independentes realizou um raio-x completo no portfólio de investimentos do Itaú — tanto para clientes do varejo quanto do Personnalité.*  
*Fomos atrás do que o banco tem de melhor para quem busca segurança e rentabilidade de verdade."*

---

### Bloco 4 — O Mecanismo Revelado
*"Nesta pesquisa especial, revelamos sem rodeios:*  
*1. O melhor CDB do Itaú.*  
*2. O melhor Fundo DI com menor taxa de administração.*  
*3. A melhor LCI isenta de imposto de renda.*  
*4. A melhor LCA do banco para proteger seu patrimônio.*  
*E um dos produtos aceita aportes a partir de apenas R$ 50."*

---

### Bloco 5 — Facilidade de Ação
*"Com essas informações na mão, você só precisa de 5 minutos no seu internet banking para resgatar a aplicação ruim e direcionar seu dinheiro para a melhor opção do banco.*  
*Ou simplesmente tirar um print e dizer ao seu gerente: 'quero meu dinheiro neste investimento'."*

---

### Bloco 6 — Autoridade e Independência
*"Eu sou Beatriz Cutait, analista de investimentos da Empiricus. Nós somos uma publicadora 100% independente: não recebemos comissão de bancos nem temos conflito de interesse. O nosso único compromisso é com o seu rendimento."*

---

### Bloco 7 — Prova Social Concreta
*"Mais de 91% dos nossos assinantes avaliam nossa orientação como excelente, e centenas de leitores já conseguiram multiplicar o retorno de suas reservas sem passar pelo estresse de mudar de banco."*

---

### Bloco 8 — A Oferta de Entrada (Front-End)
*"Para liberar o relatório 'Os Melhores Investimentos do Itaú' agora mesmo, basta ingressar na série Você Investidor.*  
*Trata-se do programa mais acessível da Empiricus para quem quer aprender a investir com inteligência e linguagem descomplicada."*

---

### Bloco 9 — Empilhamento de Bônus Gratuitos
*"Ao assinar hoje, além da pesquisa do seu banco, você recebe:*  
*- Cursos completos de educação financeira.*  
*- Planilhas automáticas de comparação de taxas e gastos.*  
*- Análise detalhada das maiores corretoras do país.*  
*- Guias de declaração de Imposto de Renda e plantões de dúvidas ao vivo."*

---

### Bloco 10 — Preço Simbólico
*"Tudo isso por apenas 12 parcelas de R$ 9,90.*  
*Menos de R$ 0,33 por dia para você nunca mais ser refém de taxas abusivas ou conselhos enviesados."*

---

### Bloco 11 — Garantia Incondicional de 20 Dias
*"E você tem 20 DIAS de teste total. Acesse o relatório, veja as recomendações e, se achar que não valeu a pena, basta pedir o cancelamento que reembolsamos 100% do seu dinheiro, sem burocracia."*

---

### Bloco 12 — Chamada para Ação Final (CTA)
*"Clique no link abaixo agora mesmo, destrave seu acesso aos Melhores Investimentos do Itaú e faça o seu dinheiro render mais a partir de hoje."*
"""
    },
    {
        "id": 3903,
        "item_type": "letter",
        "title": "Arquitetura de Oferta com Conteúdo-Âncora Pontual + Assinatura Recorrente Educacional (Série Você Investidor)",
        "description": "Blueprint de conversão e esteira de produtos dissecando a estratégia de usar uma dor específica e pontual (o banco atual) para vender uma assinatura contínua.",
        "category": "Finanças Pessoais / Renda Fixa",
        "tags": ["Oferta", "Arquitetura de Conversão", "Você Investidor", "Conteúdo-Âncora", "Front-End", "Empiricus", "Copywriting"],
        "body_text": """# Arquitetura de Conversão: Conteúdo-Âncora + Assinatura Educacional

Estudo analítico da engenharia de copy e esteira de monetização da série **Você Investidor** (Carta 36).

---

## 1. O Modelo do Conteúdo-Âncora como Isca de Conversão

A maioria das empresas de serviços ou educação comete o erro de vender o "todo" genérico (ex: *"Aprenda a investir em finanças"*), o que gera baixa urgência e alta taxa de adiamento.
A Carta 36 utiliza a estratégia do **Conteúdo-Âncora**:
1. **O Âncora Pontual:** Uma resposta exata e imediata para uma pergunta que queima na mente do lead (*"Onde investir meu dinheiro no Itaú hoje?"*).
2. **O Veículo Recorrente:** A resposta está dentro de uma assinatura contínua (*Você Investidor*), que aproveita o momento da compra para entregar acompanhamento contínuo e ferramentas.

```
[ Pergunta Urgente / Fricção Zero ] 
  --> "Quero saber o melhor produto do Itaú sem mudar de banco"
        │
        ▼
[ Conteúdo-Âncora Imediato ] 
  --> Relatório Especial "Os Melhores Investimentos do Seu Banco"
        │
        ▼
[ Esteira de Retenção Recorrente ] 
  --> Série Você Investidor (12x R$ 9,90) + Cursos + Planilhas + Plantões
        │
        ▼
[ Expansão para Back-End ] 
  --> Migração futura para corretoras e séries avançadas (Ações, FIIs, Fundos)
```

---

## 2. Tabela de Engenharia da Oferta

| Camada | Elemento da Oferta | Função de Conversão |
| :--- | :--- | :--- |
| **Entrada (Âncora)** | Relatório Especial: Melhores Investimentos do Itaú. | Desperta curiosidade irresistível e resolve a dor sem atrito. |
| **Continuidade** | Publicações quinzenais da série Você Investidor. | Garante hábito de leitura e retenção ao longo dos 12 meses. |
| **Capacitação** | Curso FinanceiraMENTE + E-book de Investimentos. | Eleva a sofisticação do assinante e constrói autoconfiança. |
| **Utilitários** | Planilhas de comparação (CDBs vs LCIs) e controle de gastos. | Tangibiliza valor funcional de uso diário. |
| **Suporte Ativo** | Plantões de dúvidas ao vivo gravados na área de membros. | Quebra o isolamento do investidor iniciante. |
| **Ancoragem de Preço** | R$ 2.000 (curso presencial) e R$ 18/mês (site) vs R$ 9,90/mês. | Faz o desembolso parecer infinitesimal diante do benefício. |
| **Garantia** | 20 dias para reembolso integral em cartório. | Elimina o risco percebido de arrependimento. |

---

## 3. Diretrizes para Replicação Ética em Outros Nichos

Ao aplicar a dinâmica de "Melhoria no Ambiente Atual":
1. **Defina Critérios Claros:** Deixe explícito por que um produto é considerado "o melhor" (liquidez, risco, taxa, proteção).
2. **Evite Vilificação Absoluta:** O antagonista não precisa ser uma instituição específica, mas a assimetria de informação e as escolhas inadequadas.
3. **Escopo da Garantia:** Deixar absolutamente transparente que a garantia cobre a devolução da assinatura editorial, e não o resultado financeiro das aplicações escolhidas pelo leitor.
"""
    },
    {
        "id": 3904,
        "item_type": "script",
        "title": "Linha Editorial em 8 Pilares, Matriz de 24 Pautas e Aplicação Prática em Mercados Tradicionais e B2B",
        "description": "Calendário e matriz de 24 pautas estratégicas estruturadas em 8 pilares, incluindo adaptação completa para consultorias e agências B2B.",
        "category": "Finanças Pessoais / Renda Fixa",
        "tags": ["Linha Editorial", "24 Pautas", "Calendário Editorial", "B2B", "Consultoria", "Content Marketing", "Você Investidor"],
        "body_text": """# Linha Editorial Estratégica em 8 Pilares & Aplicação B2B

Manual prático de comunicação e conteúdo derivado do debriefing da **Carta 36: Os Melhores Investimentos do Itaú**.

---

## 1. Os Oito Pilares Editoriais e Matriz de 24 Pautas

### Pilar 1 — Comparação e Transparência
1. *Como comparar duas ofertas de investimento que parecem idênticas à primeira vista.*
2. *As 5 condições contratuais essenciais para checar antes de aceitar qualquer recomendação bancária.*
3. *O que o percentual de rentabilidade nominal esconde: aprenda a calcular o ganho líquido.*

### Pilar 2 — Custos e Taxas Invisíveis
4. *Taxa de administração baixa sempre significa investimento melhor? Desmistificando o mito.*
5. *Onde as tarifas ocultas e spreads aparecem nos relatórios do internet banking.*
6. *Como calcular o impacto cumulativo de 1% a mais de taxas no seu patrimônio em 10 anos.*

### Pilar 3 — Perfil e Adequação de Risco
7. *Por que a melhor aplicação para o seu amigo pode ser a pior escolha para você.*
8. *As três perguntas essenciais que definem sua necessidade real de liquidez imediata.*
9. *Quando NÃO vale a pena migrar para outra instituição: os casos onde o status quo vence.*

### Pilar 4 — Pesquisa e Curadoria Especializada
10. *Os bastidores de uma apuração independente: como nós filtramos o portfólio dos grandes bancos.*
11. *Quais critérios técnicos eliminam 90% dos produtos de renda fixa logo na triagem.*
12. *O que nós deliberadamente deixamos de fora das nossas recomendações e por quê.*

### Pilar 5 — Educação e Autonomia Prática
13. *Glossário dos termos essenciais de renda fixa sem financês: CDB, CDI, LCI, LCA e Fundo DI.*
14. *Passo a passo no app: como transferir seu saldo da poupança para um CDB seguro em 3 cliques.*
15. *Roteiro de conversa: exatamente o que responder quando seu gerente oferecer um título de capitalização.*

### Pilar 6 — Prova Documentada e Estudos de Caso
16. *Estudo de caso real: a trajetória de quem reorganizou a carteira sem mudar de banco.*
17. *Comparativo histórico auditado: o rendimento real da poupança vs. CDBs de primeira linha.*
18. *O que aprendemos após revisar os portfólios de investimento de centenas de correntistas.*

### Pilar 7 — Bastidores e Independência Editorial
19. *Quem são os analistas por trás dos relatórios e qual é a nossa rotina diária de pesquisa.*
20. *Como uma publicadora financeira independente lida com conflitos de interesse de mercado.*
21. *O papel social da transparência: por que auditar produtos bancários melhora o mercado para todos.*

### Pilar 8 — Oferta e Acesso Descomplicado
22. *O que exatamente está incluído na série Você Investidor e como tirar proveito das ferramentas.*
23. *Para quem é indicada a série e quem NÃO deve assinar este serviço.*
24. *Transparência total: como funciona a garantia incondicional de 20 dias e a política de cancelamento.*

---

## 2. Aplicação do Modelo fora do Mercado Financeiro (Setores B2B e Serviços)

A lógica do *"Melhor do que você já tem"* pode ser transferida diretamente para diversos mercados corporativos:

| Segmento | Gancho Adaptado ("O Melhor do Itaú") | Oferta Contínua de Retenção |
| :--- | :--- | :--- |
| **Branding & Design** | *"Auditoria de Marca Atual: ajustes pontuais de identidade sem o custo de um rebranding total."* | Acompanhamento e manutenção contínua de pontos de contato. |
| **Growth & Tráfego** | *"Diagnóstico de Mídia Atual: como extrair 30% a mais dos canais que sua empresa já utiliza."* | Gestão mensal de campanhas, testes A/B e relatórios analíticos. |
| **SaaS & Tecnologia** | *"Auditoria de Licenças: descubra planos e recursos esquecidos no software que você já paga."* | Suporte especializado, treinamento de equipe e automações. |
| **Gestão Operacional** | *"Benchmark de Custos Fixos: renegociando fornecedores existentes com dados de mercado."* | Consultoria mensal de eficiência e governança financeira. |

---

## 3. Checklist de Integridade Editorial

- [x] O foco da comunicação está em ajudar o cliente a tomar decisões melhores, e não em atacar a concorrência de forma leviana.
- [x] O conteúdo-âncora entrega valor prático imediato e cumpre 100% da promessa feita no título.
- [x] As comparações numéricas explicitam data-base, riscos de crédito e condições de resgate.
- [x] A garantia possui prazo, canais e procedimentos de reembolso perfeitamente definidos.
- [x] A transição entre o gancho específico e a assinatura contínua ocorre de forma natural e justificada.
"""
    }
]

for d in derivatives:
    cur.execute("DELETE FROM library_items WHERE id = %s;", (d['id'],))
    d_meta = {
        "parent_item_id": 3550,
        "study_id": 66,
        "source_file": "6. Os melhores investimentos para quem não quer sair do Itaú.pdf",
        "author": "Beatriz Cutait / Empiricus",
        "original_author": "Beatriz Cutait / Empiricus",
        "niche": "Finanças Pessoais / Renda Fixa / Educação Financeira",
        "product_type": "Ativo Derivado de Copywriting",
        "derivative_format": d['item_type'],
        "letter_number": 36,
        "study_number": 63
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
        "Beatriz Cutait / Empiricus",
        d['item_type'],
        d['body_text'].strip(),
        json.dumps(d['tags']),
        json.dumps(d_meta)
    ))
    print(f"Inserted derivative {d['id']} ({d['item_type']}): {d['title'][:45]}...")

conn.commit()
cur.close()
conn.close()

print("\nAll Database Operations for Study 63 Completed Successfully!")
