import json
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()
db_url = os.environ.get('DATABASE_URL')

with open('scratch/carta_38_clean.txt', 'r', encoding='utf-8') as f:
    text = f.read()

m1_idx = text.find('MÓDULO 1 — TRANSCRIÇÃO INTEGRAL')
m2_idx = text.find('MÓDULO 2 — DEBRIEFING ESTRATÉGICO')
m3_idx = text.find('MÓDULO 3 — TEMPLATES E APLICAÇÃO PRÁTICA')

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

# 1. Update Primary Item 3549
p_body = header + "\n\n" + m1_text
p_title = "Empiricus: O Calendário “Mágico” da Renda Extra — Luiz Rogé (Série High Yield)"
p_desc = "Carta de vendas clássica da Empiricus assinada por Luiz Rogé apresentando o mecanismo proprietário do 'Calendário Mágico da Renda Extra' — arranjo de cupons semestrais de títulos públicos do Tesouro Direto distribuídos em 6 datas ao longo do ano para a assinatura da série High Yield por 12x de R$ 9,90 com garantia dupla."
p_tags = [
    "Empiricus",
    "Luiz Rogé",
    "High Yield",
    "Calendário Mágico",
    "Tesouro Direto",
    "Renda Fixa",
    "Cupons Semestrais",
    "Renda Programada",
    "Fluxo de Caixa",
    "Copywriting",
    "Direct Response"
]
p_meta = {
    "study_id": 67,
    "parent_item_id": None,
    "source_file": "8. O Calendário _Mágico_ da Renda Extra.pdf",
    "author": "Luiz Rogé / Empiricus",
    "original_author": "Luiz Rogé / Empiricus",
    "niche": "Finanças Pessoais / Renda Fixa / Planejamento Financeiro",
    "product_type": "Assinatura de Conteúdo e Recomendações Financeiras (High Yield)",
    "offer_type": "Front-End / Core Offer",
    "awareness_level": "Problem Aware / Solution Aware",
    "framework": "Visualização de Calendário Temporal + Storytelling Imobiliário vs. Renda Fixa + Garantia em Duas Camadas",
    "primary_emotion": "Esperança / Segurança / Previsibilidade",
    "big_idea": "Você pode organizar melhor o fluxo de caixa do seu patrimônio ao transformar o investimento mais seguro do país em um calendário de recebimentos programados em datas fixas ao longo do ano, alinhando entradas com despesas sazonais.",
    "unique_mechanism": "O Calendário “Mágico” da Renda Extra (Arranjo de Cupons Semestrais do Tesouro Direto em 6 Datas Anuais)",
    "unique_mechanism_type": "Mecanismo Proprietário de Visualização de Fluxo de Caixa",
    "key_lessons": [
        "Metáfora do Calendário: transformar um ativo técnico abstrato (título com cupom semestral) em datas visíveis e circuladas no calendário que conectam diretamente com compromissos cotidianos (IPVA, IPTU, matrícula escolar).",
        "Storytelling de Troca de Ativo (José Mário): contrastar o trabalho, vacância e custos de condomínio de um imóvel físico com a previsibilidade e liquidez dos títulos de renda fixa com cupom.",
        "Auditoria de Risco e Premissas: separar cupom (distribuição prevista que desconta do preço unitário) de valorização de mercado, eliminando afirmações de 'risco zero' e 'renda vitalícia automática'.",
        "Garantia em Duas Camadas: combinação de garantia de satisfação incondicional (7 dias) com garantia de desempenho condicionada (2 anos de créditos na casa se não houver lucro)."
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
    WHERE id = 3549;
""", (
    p_title,
    p_desc,
    "Finanças Pessoais / Renda Fixa",
    "Luiz Rogé / Empiricus",
    "letter",
    p_body,
    json.dumps(p_tags),
    json.dumps(p_meta)
))
print("Updated library_items ID 3549 successfully!")

# 2. Insert or Update Study ID 67
s_title = "Estudo 65 — Empiricus: O Calendário “Mágico” da Renda Extra — Luiz Rogé (Série High Yield, Visualização de Fluxo e Garantia em Duas Camadas)"
s_takeaways = [
    "Materialização de Benefício por Calendário: A copy parte das datas em que o dinheiro cai na conta antes de explicar o ativo financeiro, tornando o benefício sensorial e imediatamente compreensível para qualquer leigo.",
    "Contraste de Experiência Imóvel vs. Tesouro: O caso de José Mário desconstrói a crença de que imóvel alugado é o melhor investimento de renda, expondo as dores de vacância, condomínio e manutenção contra a praticidade dos títulos públicos.",
    "Autoridade Acadêmica e Prática Alinhada: Luiz Rogé se posiciona com credenciais sólidas (FEA-USP, Mackenzie, 3 livros publicados e ex-gestor de fundos milionários), justificando a necessidade de curadoria contínua.",
    "Auditoria de Provas Numéricas: A soma dos 5 cupons narrados de José Mário (R$ 23.945) não reconcilia diretamente com a promessa de R$ 62.141 da capa sem explicar a valorização de capital, demonstrando a importância de separar retorno total de fluxo de caixa.",
    "Arquitetura de Conversão Front-End: Preço de 12x R$ 9,90 ('3 cafezinhos por mês') associado a 3 relatórios bônus tangíveis e garantia dupla (reembolso em 7 dias + créditos em dobro no ano seguinte)."
]
s_actionable_steps = [
    "Passo 1: Criar um mecanismo proprietário baseado em linha do tempo ou calendário visual para tangibilizar entregas ou fluxos de caixa futuros no nicho de atuação.",
    "Passo 2: Ancorar as promessas em despesas e aspirações cotidianas do avatar (gastos de início de ano, parcelas de financiamento, viagens familiares).",
    "Passo 3: Utilizar histórias de transição ('Caso José Mário') que comparem a solução proposta com alternativas tradicionais tidas como 'seguras', evidenciando os custos ocultos do modelo antigo.",
    "Passo 4: Estruturar a oferta de front-end com um guia de entrada específico (lead magnet de alto valor), complementado por materiais de implementação e acompanhamento recorrente.",
    "Passo 5: Definir garantias responsáveis com regras transparentes: garantia de satisfação de curto prazo (7 a 15 dias) e regras estritas para qualquer compromisso condicionado a desempenho.",
    "Passo 6: Desenvolver esteira editorial em 8 pilares para educar o cliente sobre fundamentos, riscos de liquidez, retorno real versus nominal e disciplina de reinvestimento."
]
s_framework = {
    "nome": "Visualização de Calendário Temporal & Curadoria Recorrente",
    "pilar_1": "Gancho de Datas Marcadas (Foco em quando o benefício se materializa)",
    "pilar_2": "Mecanismo Proprietário do Calendário (Agrupamento funcional de múltiplos fluxos)",
    "pilar_3": "Storytelling de Substituição de Ativo (Imóvel Físico vs. Carteira de Títulos)",
    "mecanismo_conversao": "Assinatura essencial de baixo ticket (12x R$ 9,90) ancorada em bônus materiais",
    "arquitetura_garantias": "Garantia dupla (7 dias incondicionais + créditos em dobro no ano seguinte sob condição de desempenho)"
}
s_niches = [
    "Casas de Análise e Portais de Educação Financeira Focados em Renda Fixa e Previdência",
    "Consultorias de Planejamento Patrimonial e Gestão de Fluxo de Caixa Familiar",
    "Empresas SaaS e Serviços B2B que Comercializam Entregáveis em Datas Pré-Agendadas",
    "Consultorias de Eficiência Operacional e Gestão de Contratos Recorrentes",
    "Mentorias de Carreira e Negócios que Estruturam Planos de Ação Trimestrais ou Semestrais"
]
s_meta = {
    "study_number": 65,
    "letter_number": 38,
    "source_pdf": "8. O Calendário _Mágico_ da Renda Extra.pdf",
    "author": "Luiz Rogé / Empiricus",
    "original_product": "Série High Yield"
}

cur.execute("DELETE FROM library_item_studies WHERE id = 67;")
cur.execute("""
    INSERT INTO library_item_studies (
        id, library_item_id, title, study_text, practical_implementation,
        key_takeaways, actionable_steps, framework_breakdown, target_niches,
        metadata_json, created_at, updated_at
    ) VALUES (
        67, 3549, %s, %s, %s,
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
print("Inserted library_item_studies ID 67 successfully!")

# 3. Insert or Update 5 Derivative Items (IDs 3905 to 3909)
derivatives = [
    {
        "id": 3905,
        "item_type": "hook",
        "title": "Ganchos & Linhas Argumentativas: Previsibilidade de Caixa e Datas Marcadas vs. Taxa Abstrata",
        "description": "Banco de 5 ganchos estratégicos de alta retenção e matriz de 6 linhas argumentativas baseadas na visualização de calendário, datas fixas e empoderamento de fluxo de caixa.",
        "category": "Finanças Pessoais / Renda Fixa",
        "tags": ["Ganchos", "Hooks", "Linhas Argumentativas", "O Calendário Mágico", "Luiz Rogé", "High Yield", "Tesouro Direto", "Copywriting"],
        "body_text": """# Ganchos Estratégicos & Linhas Argumentativas: O Poder do Calendário

Dossiê de extração prática derivado da **Carta 38: O Calendário “Mágico” da Renda Extra** (Luiz Rogé / Empiricus — Série *High Yield*).

---

## 1. Princípio Fundamental de Posicionamento

A maioria das pessoas falha ao planejar seus investimentos ou seu fluxo financeiro porque foca exclusivamente em números abstratos (*taxa de juros, rentabilidade acumulada, patrimônio total*) em vez de focar no elemento que governa a vida real: **o tempo e as datas de vencimento**.
A genialidade da Carta 38 está em inverter a lógica de apresentação:
* Em vez de vender: *"Um título público do Tesouro com cupom semestral indexado ao IPCA."*
* Ela vende: *"Seis datas circuladas no calendário onde você recebe uma renda adicional programada para cobrir despesas fixas."*

A data de recebimento torna o benefício concreto, sensorial e emocionalmente tangível.

---

## 2. As Cinco Variações de Ganchos de Alta Conversão

### Gancho 1 — O Calendário Visual (Concretude Temporal)
> *"Você sabe exatamente em quais datas, ao longo dos próximos 12 meses, seus investimentos podem colocar dinheiro vivo na sua conta?*  
> *Quando você organiza sua carteira por datas marcadas, o rendimento deixa de ser um gráfico distante e vira fluxo de caixa para pagar suas contas."*
* **Mecanismo:** Curiosidade aguçada e rito visual de antecipação.
* **Aplicação:** Ideal para produtos de renda fixa, fundos de proventos, consultoria financeira e planejamento de aposentadoria.

### Gancho 2 — Despesas Previsíveis vs. Entradas Desordenadas
> *"E se o seu planejamento financeiro começasse pelas datas em que você mais precisa de dinheiro — e não apenas pelo saldo parado no aplicativo?*  
> *Descubra como casar as despesas mais pesadas do ano (IPVA, IPTU, matrícula escolar) com um calendário inteligente de recebimentos programados."*
* **Mecanismo:** Conexão direta com dores financeiras sazonais e alívio de estresse.
* **Aplicação:** Campanhas de início de ano, previdência e organização orçamentária familiar.

### Gancho 3 — O Mecanismo Desconhecido dos Cupons
> *"Poucas pessoas sabem, mas os títulos públicos mais seguros do país possuem uma modalidade que te paga 'aluguéis' semestrais com garantia do governo.*  
> *Veja como organizar essas datas para criar um calendário contínuo de entradas pelo resto da vida."*
* **Mecanismo:** Desmistificação de ferramenta financeira conservadora e remoção do medo da bolsa.
* **Aplicação:** Atrair perfis ultraconservadores que ainda deixam dinheiro na poupança.

### Gancho 4 — A Comparação Inteligente além da Taxa
> *"Antes de escolher um investimento olhando apenas para a taxa de rentabilidade da moda, faça três perguntas fundamentais:*  
> *Quando ele paga? Quanto ele pode oscilar se você precisar vender antes? E qual o valor líquido real que chega à sua conta?"*
* **Mecanismo:** Posicionamento de maturidade e autoridade técnica contra promessas fáceis.
* **Aplicação:** Meio de funil para investidores que já se frustraram com oscilações de mercado.

### Gancho 5 — Renda Fixa com Estratégia de Profissional
> *"Renda fixa não precisa ser uma aplicação passiva onde você deixa o dinheiro esquecido perdendo para a inflação.*  
> *Com uma carteira estruturada por datas e vencimentos, você aproveita o melhor dos juros e ainda mantém liquidez para agir nos momentos certos."*
* **Mecanismo:** Elevação de sofisticação e percepção de método profissional acessível.
* **Aplicação:** Lançamentos de relatórios temáticos, cursos de renda fixa e serviços de wealth management.

---

## 3. Matriz de 6 Linhas Argumentativas Estratégicas

| Linha Argumentativa | Pergunta Central que Responde | Estrutura de Condução |
| :--- | :--- | :--- |
| **1. Tangibilidade de Datas** | *Por que pensar em datas em vez de taxas?* | Explicar que contas a pagar têm dia certo para vencer, logo o fluxo de proventos deve ser planejado com a mesma sincronia. |
| **2. Fim da Fricção Imobiliária** | *Por que não comprar um imóvel para alugar?* | Demonstrar as dores reais do aluguel físico (vacância, condomínio na carência, inquilino inadimplente) vs. a pontualidade do Tesouro. |
| **3. Segurança sem Ilusão** | *O que significa investir no ativo mais seguro?* | Explicar o baixo risco de crédito soberano sem esconder a marcação a mercado caso o investidor decida sair antes do prazo. |
| **4. Acessibilidade de Entrada** | *Preciso de muito dinheiro para montar o calendário?* | Provar que a estratégia é modular: é possível iniciar com aportes a partir de R$ 30 e expandir a carteira com disciplina. |
| **5. Curadoria Descomplicada** | *Como escolher os títulos certos sem errar?* | Posicionar o especialista como o filtro que poupa tempo e livra o investidor de informações desencontradas na internet. |
| **6. Blindagem por Garantia Dupla** | *E se eu não gostar ou não lucrar?* | Apresentar o duplo compromisso: 7 dias de devolução total sem perguntas + créditos em dobro no ano seguinte caso a carteira não performe. |
"""
    },
    {
        "id": 3906,
        "item_type": "carousel",
        "title": "Carrossel Estratégico de 12 Slides: Seis Datas, Uma Estratégia de Renda Programada",
        "description": "Roteiro visual de 12 lâminas para redes sociais desdobrando o conceito do Calendário Mágico: datas marcadas, comparação com imóveis e alinhamento de fluxo de caixa.",
        "category": "Finanças Pessoais / Renda Fixa",
        "tags": ["Carrossel", "Instagram", "LinkedIn", "Calendário Mágico", "Renda Fixa", "Tesouro Direto", "Visual Copy", "Conteúdo Estratégico"],
        "body_text": """# Carrossel Estratégico de 12 Slides: O Calendário de Renda Programada

Roteiro visual e textual estruturado para LinkedIn e Instagram. Baseado na arquitetura da Carta 38 (*O Calendário “Mágico” da Renda Extra*).

---

### Slide 01 — Capa (Gancho Visual)
* **Texto Principal:** Você sabe em quais datas seus investimentos colocam dinheiro na sua conta?
* **Subtítulo:** Por que organizar seus recebimentos em um calendário anual vale mais do que perseguir taxas mágicas.
* **Direção Visual:** Imagem elegante de um calendário de mesa com datas assinaladas em círculos vermelhos, fundo sóbrio em cinza escuro e letras douradas.

---

### Slide 02 — O Problema do Investidor Comum
* **Título:** Saldo Acumulado Não Paga Contas
* **Texto:** Muita gente olha para a conta da corretora e vê um patrimônio investido, mas quando chegam as contas pesadas do início do ano, precisa se endividar no cartão ou resgatar ativos no pior momento.
* **Diagnóstico:** Falta de sincronia entre o dia em que o dinheiro vence e o dia em que você precisa dele.

---

### Slide 03 — A Falsa Solução do Aluguel Tradicional
* **Título:** A Ilusão do Imóvel para Renda
* **Texto:** No passado, a resposta padrão era comprar um imóvel comercial ou residencial para receber aluguel todo mês.
* **A Realidade Oculta:**
  - Meses de vacância sem inquilino.
  -IPTU e condomínio saindo do seu bolso.
  - Custos pesados de reforma e dor de cabeça com contratos.

---

### Slide 04 — O Caso de José Mário
* **Título:** A Mudança de Chave
* **Texto:** Um de nossos leitores vendeu uma pequena sala comercial que rendia R$ 1.000 (quando alugada) e realocou os recursos em uma estratégia de renda programada com títulos públicos.
* **Resultado:** Passou a receber proventos periódicos com previsibilidade, sem condomínio para pagar e com liquidez imediata.

---

### Slide 05 — A Revelação do Mecanismo
* **Título:** Cupons do Tesouro Direto
* **Texto:** Títulos públicos de renda fixa emitidos pelo Tesouro Nacional possuem versões que pagam cupons semestrais de juros diretamente na sua conta corrente.
* **O Segredo:** Combinando títulos com calendários diferentes, você distribui entradas previsíveis ao longo de todo o ano.

---

### Slide 06 — As Seis Datas do Calendário
* **Título:** O Seu Calendário Anual
* **Visual da Linha do Tempo:**
  - *15 de Novembro* -> Fim de ano e preparativos de férias.
  - *01 de Janeiro* -> Despesas escolares e início de ano.
  - *15 de Fevereiro* -> IPTU e IPVA.
  - *15 de Maio* -> Planejamento do meio do ano.
  - *01 de Julho* -> Férias de inverno.
  - *15 de Agosto* -> Reforço de caixa no segundo semestre.

---

### Slide 07 — Segurança Institucional Máxima
* **Título:** O Ativo Mais Seguro do País
* **Texto:** Títulos públicos possuem a garantia soberana do Governo Federal — o menor risco de crédito de toda a economia brasileira.
* **Tranquilidade:** Você não depende das oscilações da Bolsa de Valores nem do sobe e desce do dólar para receber seus cupons.

---

### Slide 08 — A Diferença Crítica: Cupom vs. Valorização
* **Título:** Renda Não É Mágica: É Matemática
* **Texto:** O cupom não é dinheiro que surge do nada: ele é parte do rendimento do seu título pago antecipadamente.
* **Aviso de Responsabilidade:** Para manter o fluxo pelo resto da vida, é essencial reinvestir parte dos ganhos e acompanhar as taxas de juros com disciplina.

---

### Slide 09 — Acessibilidade Real
* **Título:** Você Não Precisa Ser Milionário
* **Texto:** O Tesouro Direto é democrático: você pode comprar frações de títulos a partir de cerca de R$ 30.
* **Escalabilidade:** O método é idêntico quer você esteja começando com R$ 100 ou gerindo uma carteira de R$ 500 mil.

---

### Slide 10 — O Papel da Curadoria Profissional
* **Título:** Economize Tempo e Evite Armadilhas
* **Texto:** Escolher entre dezenas de títulos, prazos de vencimento e regras fiscais exige horas de estudo que você não tem.
* **Solução:** Na série **High Yield**, Luiz Rogé e sua equipe auditam o mercado e entregam a carteira pronta com o calendário mastigado.

---

### Slide 11 — A Oferta de Fricção Zero
* **Título:** Menos do Que Três Cafés por Mês
* **Texto:** Acesso completo à série High Yield, relatório do Calendário Mágico e plantões de dúvidas por apenas **12x de R$ 9,90**.
* **Garantia Dupla:** 7 dias para testar sem risco + créditos em dobro no ano seguinte caso a carteira não dê lucro.

---

### Slide 12 — Chamada para Ação (CTA)
* **Título:** Comece a Organizar Seu Calendário
* **Texto:** Acesse o link da bio / comente **CALENDÁRIO** para receber o relatório completo e descobrir como estruturar sua renda programada hoje mesmo.
* **Assinatura:** Planejamento, previsibilidade e tranquilidade para o seu patrimônio.
"""
    },
    {
        "id": 3907,
        "item_type": "ad",
        "title": "Template de Anúncio de Resposta Direta: O Calendário de Recebimentos do Investimento Mais Seguro do País",
        "description": "Script de anúncio em 11 blocos sequenciais para tráfego pago (Meta Ads e YouTube), estruturado em torno da metáfora do calendário de datas marcadas e cupom de renda fixa.",
        "category": "Finanças Pessoais / Renda Fixa",
        "tags": ["Anúncio", "Meta Ads", "YouTube Ads", "Resposta Direta", "O Calendário Mágico", "Luiz Rogé", "High Yield", "Tráfego Pago"],
        "body_text": """# Template de Anúncio de Resposta Direta: O Calendário da Renda Extra

Script em 11 blocos para campanhas de aquisição de tráfego pago via vídeo ou criativos estáticos long-copy.

---

### Bloco 1 — Gancho Visual e Auditivo com Calendário
*(Especialista segurando um calendário de mesa com datas circuladas em caneta vermelha)*  
*"Pegue o seu calendário agora mesmo e circule estas 6 datas:*  
*15 de novembro... 1º de janeiro... 15 de fevereiro... 15 de maio... 1º de julho... e 15 de agosto.*  
*Você sabia que é possível programar o investimento mais seguro do Brasil para pingar uma renda extra na sua conta exatamente em cada um desses dias?"*

---

### Bloco 2 — Quebra de Objeção Imediata
*"E não pense que estou falando de operações arriscadas na Bolsa, apostas em criptomoedas ou promessas duvidosas da internet.*  
*Estou falando de títulos públicos do Tesouro Direto — um investimento 100% garantido pelo governo, onde você pode começar com cerca de R$ 30."*

---

### Bloco 3 — Identificação de Necessidades Reais
*"Pense comigo: de quanto você precisa a mais no início do ano para pagar o IPVA, o IPTU e o material escolar dos seus filhos sem entrar no cheque especial?*  
*R$ 1.000? R$ 3.000? R$ 5.000?*  
*Quando o seu dinheiro tem data certa para cair, o seu planejamento financeiro muda da água para o vinho."*

---

### Bloco 4 — O Mecanismo Proprietário
*"Eu chamo essa estratégia de Calendário Mágico da Renda Extra.*  
*Ao combinar títulos públicos específicos que pagam juros semestrais, nós criamos um fluxo contínuo de entradas ao longo de todo o ano, muito superior à rentabilidade da poupança e sem o estresse de alugar imóveis físicos."*

---

### Bloco 5 — Apresentação da Autoridade
*"Meu nome é Luiz Rogé. Sou economista formado pela USP, autor de três livros sobre mercado financeiro, ex-gestor de fundos milionários e hoje lidero a área de Renda Fixa da Empiricus, a maior publicadora financeira do país."*

---

### Bloco 6 — Prova Documentada
*"Centenas de leitores já colocaram essa estratégia em prática e hoje colhem os frutos dessa previsibilidade, trocando dores de cabeça por tranquilidade e proteção patrimonial."*

---

### Bloco 7 — A Oferta de Entrada (Série High Yield)
*"Tudo o que você precisa saber para montar o seu calendário está detalhado no relatório especial 'O Calendário Mágico', liberado imediatamente ao assinar a série High Yield da Empiricus."*

---

### Bloco 8 — Empilhamento de Bônus Gratuitos
*"Ao garantir seu acesso hoje, você ainda leva de presente:*  
*1. O guia 'Estratégia 30 a um Milhão'.*  
*2. O relatório com os melhores títulos de renda fixa do Brasil.*  
*3. O curso completo 'Jóias do Tesouro'.*  
*4. Plantões de dúvidas em vídeo e a newsletter matinal Day One Pro."*

---

### Bloco 9 — Preço Acessível (3 Cafezinhos)
*"Todo esse pacote custa apenas 12 parcelas de R$ 9,90 por um ano inteiro de acompanhamento.*  
*Menos do que 3 cafezinhos por mês para ter uma equipe de especialistas cuidando do seu dinheiro."*

---

### Bloco 10 — A Garantia Dupla Inédita
*"E para você ficar totalmente tranquilo:*  
*Você tem 7 dias de garantia incondicional com devolução de 100% do valor pago.*  
*E mais: se no próximo ano você não tiver lucro com as ideias da série, nós te entregamos o equivalente a dois anos de assinatura em créditos na casa. Ou seja: você não perde de jeito nenhum."*

---

### Bloco 11 — Chamada para Ação Final (CTA)
*"Clique no botão abaixo agora mesmo, garanta sua vaga na série High Yield e destrave hoje o seu Calendário Mágico da Renda Extra."*
"""
    },
    {
        "id": 3908,
        "item_type": "letter",
        "title": "Arquitetura de Oferta com Mecanismo de Calendário, Lead Magnet de Entrada e Garantia Dupla (Série High Yield)",
        "description": "Blueprint de conversão e esteira de vendas dissecando o modelo de empilhamento de valor, precificação de baixo ticket e garantias em duas camadas da série High Yield.",
        "category": "Finanças Pessoais / Renda Fixa",
        "tags": ["Oferta", "Arquitetura de Conversão", "High Yield", "Garantia Dupla", "Lead Magnet", "Empiricus", "Copywriting"],
        "body_text": """# Arquitetura de Conversão: O Modelo do Calendário Mágico

Estudo estrutural da engenharia de copy e proposta de valor da série **High Yield** (Carta 38).

---

## 1. O Mecanismo da Concretude Temporal

A grande barreira para a venda de produtos de renda fixa é a percepção de que são "tediosos", "lentos" ou excessivamente técnicos.
A Carta 38 resolve isso convertendo um produto bancário frio em um **objeto físico e rotineiro**: o calendário.

```
[ Gancho Sensorial ] 
  --> Pegue um calendário e circule 6 datas com caneta vermelha.
        │
        ▼
[ Ancoragem em Despesas Reais ] 
  --> IPVA, IPTU, matrícula escolar, férias e parcelas de financiamento.
        │
        ▼
[ Storytelling de Troca ] 
  --> José Mário vende imóvel de R$ 400k (vacância e estresse) e migra para Tesouro com cupons.
        │
        ▼
[ O Lead Magnet de Entrada ] 
  --> Relatório Especial "O Calendário Mágico" (gratuito na assinatura).
        │
        ▼
[ Empilhamento de Valor Tangível ] 
  --> 3 relatórios especiais + curso em vídeo + newsletter diária + plantões.
        │
        ▼
[ Oferta de Baixo Ticket ] 
  --> 12x de R$ 9,90 (total nominal R$ 118,80 / 5% off à vista).
        │
        ▼
[ Sistema de Garantia Dupla ] 
  --> 7 dias de satisfação + 2x o valor em créditos se não houver lucro no ano.
```

---

## 2. Tabela de Componentes da Oferta High Yield

| Camada | Elemento da Oferta | Função de Conversão |
| :--- | :--- | :--- |
| **Isca Principal** | Relatório Especial: O Calendário Mágico. | Resolve a curiosidade imediata e entrega o passo a passo dos cupons. |
| **Bônus Aspiracional** | Relatório: Estratégia 30 a um Milhão em 20 Anos. | Ativa a ambição de longo prazo e a preocupação com os filhos. |
| **Bônus Curadoria** | Relatório: Os Melhores Títulos de Renda Fixa do Brasil. | Posiciona o filtro contra opções medíocres de mercado. |
| **Veículo Contínuo** | Publicações semanais High Yield. | Garante o hábito de consumo e a retenção do assinante. |
| **Educação Prática** | Curso em vídeo: Jóias do Tesouro. | Reduz a insegurança técnica do investidor iniciante. |
| **Contato Diário** | Newsletter Day One Pro. | Fortalece o relacionamento diário matinal com a publicadora. |
| **Suporte Interativo** | Plantão de dúvidas quinzenal gravado em vídeo. | Elimina a sensação de abandono pós-venda. |
| **Preço de Ancoragem** | 12x de R$ 9,90 (comparado a 3 cafezinhos ou um lanche). | Minimiza a resistência financeira na tomada de decisão. |

---

## 3. O Sistema de Garantias em Duas Camadas

A Carta 38 estrutura duas redes de proteção para o comprador:
1. **Camada 1 — Garantia de Satisfação (7 Dias):** Reembolso integral do valor da assinatura caso o leitor desista por qualquer razão no período de reflexão.
2. **Camada 2 — Garantia Condicional de Desempenho (12 Meses):** Caso as ideias recomendadas não entreguem lucro ao final de um ano, o assinante recebe o equivalente ao dobro do que pagou em créditos para adquirir outros produtos da casa.

*Recomendação Crítica:* Em aplicações éticas, o regulamento da garantia de desempenho precisa explicitar com exatidão qual carteira é utilizada como benchmark, se o resultado considera custos e impostos e como o cliente deve comprovar a execução das ordens.
"""
    },
    {
        "id": 3909,
        "item_type": "script",
        "title": "Linha Editorial em 8 Pilares, Matriz de 24 Pautas e Aplicação de Previsibilidade em Serviços e B2B",
        "description": "Manual editorial em 8 pilares, cronograma de 24 pautas estratégicas e framework de transposição do conceito de calendário para empresas e consultorias B2B.",
        "category": "Finanças Pessoais / Renda Fixa",
        "tags": ["Linha Editorial", "24 Pautas", "Calendário Editorial", "B2B", "Consultoria", "Content Marketing", "High Yield", "Previsibilidade"],
        "body_text": """# Linha Editorial Estratégica em 8 Pilares & Transposição para Serviços

Manual de governança de conteúdo derivado do debriefing da **Carta 38: O Calendário “Mágico” da Renda Extra**.

---

## 1. Os Oito Pilares Editoriais e Matriz de 24 Pautas

### Pilar 1 — Calendário e Sincronia de Fluxo de Caixa
1. *Como transformar datas de pagamento em um calendário financeiro previsível.*
2. *Cupom, vencimento e resgate: as três datas fundamentais que não significam a mesma coisa.*
3. *Alinhando o fluxo: como casar despesas sazonais pesadas com entradas programadas de investimentos.*

### Pilar 2 — Fundamentos de Renda Fixa sem Jargões
4. *O que é um cupom de título público explicado de forma simples para quem nunca investiu.*
5. *Prefixado, Inflação e Selic: qual a lógica de remuneração de cada um e quando escolher.*
6. *O checklist de três itens para analisar na lâmina de um título antes de aplicar seu dinheiro.*

### Pilar 3 — Risco Real e Desmistificação de 'Risco Zero'
7. *Por que títulos públicos têm o menor risco de crédito, mas não significam 'risco zero'.*
8. *O que é a marcação a mercado e o que acontece se você precisar vender seu título antes do prazo.*
9. *A diferença essencial entre liquidez de mercado e garantia de recuperação do capital integral.*

### Pilar 4 — Retorno Total vs. Renda Distribuída
10. *Cupom não é dinheiro grátis: entenda como a distribuição de juros impacta o preço do ativo.*
11. *Rentabilidade bruta, líquida de impostos e ganho real acima da inflação: aprenda a diferenciar.*
12. *Como os ciclos de alta e queda da taxa Selic afetam o valor de face da sua carteira de títulos.*

### Pilar 5 — Planejamento Patrimonial e Objetivos de Vida
13. *Como se planejar para o IPTU, IPVA e escola sem depender de empréstimos bancários.*
14. *Renda complementar e reserva de emergência: por que esses dois dinheiros não podem se misturar.*
15. *Como planejar recebimentos para a aposentadoria sem comprometer a sua liquidez imediata.*

### Pilar 6 — Estudos de Caso Reais e Auditoria de Métricas
16. *Anatomia de um caso auditado: o que precisa aparecer em um extrato para o retorno ser real.*
17. *O que um comprovante de cupom recebido mostra — e o que ele deliberadamente oculta.*
18. *Comparativo justo e histórico: a diferença real entre uma carteira de títulos e a caderneta de poupança.*

### Pilar 7 — Bastidores da Curadoria e Seleção de Ativos
19. *Como a nossa equipe analisa dezenas de títulos públicos e privados toda semana.*
20. *A importância de diversificar emissores, prazos e indexadores para não ficar refém de um único cenário.*
21. *Quando é hora de revisar o calendário: como agir quando as taxas de juros sofrem inflexão.*

### Pilar 8 — Oferta, Relacionamento e Governança
22. *O que exatamente você recebe ao assinar a série High Yield e como acessar os materiais.*
23. *Para quem a nossa série é essencial e qual perfil de investidor NÃO deve assinar este serviço.*
24. *Transparência total: como funciona a nossa política de cancelamento em 7 dias e a garantia em créditos.*

---

## 2. Transposição da Lógica do Calendário para Serviços e Mercados B2B

O conceito de **"Datas Programadas + Previsibilidade + Curadoria"** é um dos frameworks mais poderosos para serviços recorrentes fora do mercado financeiro:

| Elemento da Carta 38 | Aplicação em Consultoria B2B | Aplicação em Agências & Design |
| :--- | :--- | :--- |
| **Datas Marcadas de Cupons** | Datas fixas de entrega de relatórios e reuniões de alinhamento trimestral. | Marcos quinzenais de entrega de campanhas e entregáveis visuais. |
| **O Calendário Mágico** | *O Calendário de Eficiência Operacional* (cronograma fechado de implantação). | *O Calendário de Ativos de Marca* (roadmap de pontos de contato). |
| **Storytelling de Troca** | Comparar o custo fixo de um funcionário interno com a eficiência de uma consultoria externa. | Comparar contratações pontuais e desordenadas com um fee mensal previsível. |
| **Garantia Dupla** | Período de teste de 14 dias + extensão gratuita de horas se as metas do sprint não forem batidas. | Primeira entrega sem compromisso + revisão ilimitada dentro do primeiro ciclo. |

---

## 3. Checklist de Integridade para Campanhas Baseadas em Calendário

- [x] As datas anunciadas correspondem rigorosamente aos vencimentos e fluxos reais dos ativos/serviços.
- [x] A comunicação distingue claramente distribuição de proventos de valorização patrimonial líquida.
- [x] O valor do capital necessário para atingir os objetivos de renda é apresentado de forma realista e proporcional.
- [x] Conceitos como "segurança" e "liquidez" são contextualizados sem promessas levianas de "risco zero".
- [x] A política de garantia possui regras de solicitação, prazos e critérios de cálculo completamente acessíveis.
"""
    }
]

for d in derivatives:
    cur.execute("DELETE FROM library_items WHERE id = %s;", (d['id'],))
    d_meta = {
        "parent_item_id": 3549,
        "study_id": 67,
        "source_file": "8. O Calendário _Mágico_ da Renda Extra.pdf",
        "author": "Luiz Rogé / Empiricus",
        "original_author": "Luiz Rogé / Empiricus",
        "niche": "Finanças Pessoais / Renda Fixa / Planejamento Financeiro",
        "product_type": "Ativo Derivado de Copywriting",
        "derivative_format": d['item_type'],
        "letter_number": 38,
        "study_number": 65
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
        "Luiz Rogé / Empiricus",
        d['item_type'],
        d['body_text'].strip(),
        json.dumps(d['tags']),
        json.dumps(d_meta)
    ))
    print(f"Inserted derivative {d['id']} ({d['item_type']}): {d['title'][:45]}...")

conn.commit()
cur.close()
conn.close()

print("\nAll Database Operations for Study 65 (Carta 38) Completed Successfully!")
