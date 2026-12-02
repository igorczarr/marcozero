import json
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()
db_url = os.environ.get('DATABASE_URL')

# Read clean text
with open('scratch/carta_35_clean.txt', 'r', encoding='utf-8') as f:
    text = f.read()

m1_idx = text.find('MÓDULO 1\nTranscrição integral da carta')
m2_idx = text.find('MÓDULO 2\nDebriefing estratégico')
m3_idx = text.find('MÓDULO 3\nExtração e aplicação prática')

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

# 1. Update Primary Item 3544
p_body = header + "\n\n" + m1_text
p_title = "Empiricus: A Tríade da Renda — Felipe Miranda (Série Double Income®)"
p_desc = "Carta de vendas clássica da Empiricus assinada por Felipe Miranda apresentando 'A Tríade da Renda' — alocação funcional em Fundos Imobiliários (frequência mensal), Ações pagadoras de dividendos (ganhos extraordinários) e Títulos Públicos com cupons (segurança semestral) para a assinatura da série Double Income® por 12x de R$ 7."
p_tags = [
    "Empiricus",
    "Felipe Miranda",
    "Double Income",
    "A Tríade da Renda",
    "FIIs",
    "Ações de Dividendos",
    "Títulos Públicos",
    "Tesouro Direto",
    "Renda Passiva",
    "Copywriting",
    "Direct Response"
]
p_meta = {
    "study_id": 65,
    "parent_item_id": None,
    "source_file": "5. A TRÍADE DA RENDA.pdf",
    "author": "Felipe Miranda / Empiricus",
    "original_author": "Felipe Miranda / Empiricus",
    "niche": "Finanças Pessoais / Investimentos / Renda Passiva",
    "product_type": "Assinatura de Conteúdo e Recomendações Financeiras (Double Income®)",
    "offer_type": "Front-End / Core Offer",
    "awareness_level": "Problem Aware / Solution Aware",
    "framework": "Tríade de Pilares Complementares (Frequência, Crescimento, Segurança)",
    "primary_emotion": "Esperança / Alívio / Independência Financeira",
    "big_idea": "Você pode estruturar três fontes complementares de renda com o patrimônio investido — frequência de distribuição, potencial de valorização e pagamentos de cupons — sem abrir um segundo emprego ou aumentar sua carga horária.",
    "unique_mechanism": "A Tríade da Renda (FIIs para frequência mensal, Ações de dividendos para ganhos extraordinários, Títulos públicos com cupons para segurança semestral)",
    "unique_mechanism_type": "Sistema Proprietário de Alocação Funcional em 3 Classes",
    "key_lessons": [
        "Desmistificação do segundo emprego: em vez de vender mais horas ou empreender com esforço e tempo escassos, alocar capital para gerar fluxos paralelos ao salário.",
        "Divisão de papéis em vez de escolha única: cada classe cumpre uma função psicológica e financeira (FIIs = frequência; Ações = valorização e dividendos; Títulos = segurança e cupons).",
        "Auditoria de premissas financeiras: promessas de 'três rendas automáticas caindo todo mês' contrastam com calendários semestrais de títulos e variações de dividendos, exigindo governança e clareza de capital mínimo.",
        "Empilhamento de oferta irresistível a baixo custo: 12x de R$ 7 ancorado no preço de um café, acompanhado de 3 presentes materiais e 4 garantias distintas (7 dias, 20 dias, Desafio 365 e primeira renda em 30 dias úteis)."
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
    WHERE id = 3544;
""", (
    p_title,
    p_desc,
    "Finanças Pessoais / Investimentos",
    "Felipe Miranda / Empiricus",
    "letter",
    p_body,
    json.dumps(p_tags),
    json.dumps(p_meta)
))
print("Updated library_items ID 3544 successfully!")

# 2. Insert or Update Study ID 65
s_title = "Estudo 62 — Empiricus: A Tríade da Renda — Felipe Miranda (Série Double Income®, Alocação Funcional em Três Classes e Múltiplas Garantias)"
s_takeaways = [
    "Mecanismo Proprietário Funcional: A Tríade não é uma mera carteira recomendada, mas um sistema de alocação onde cada ativo cumpre uma função psicológica (FIIs para fluxo mensal, Ações para valorização, Títulos Públicos para ancoragem de segurança).",
    "Estratégia de Desqualificação de Alternativas: A copy neutraliza as respostas convencionais de 'como ganhar renda extra' (abrir blog, revender, dar aulas) evidenciando que exigem tempo, esforço e habilidades já esgotadas no emprego principal.",
    "Antagonismo de Identidade: O contraste moral entre 'Pessoas Comuns' (que sofrem com a burocracia do imóvel físico, temem a bolsa e perdem dinheiro na poupança) e 'Pessoas Inteligentes' (que usam FIIs, dosam risco em ações e emprestam ao governo).",
    "Auditoria Numérica e Cuidados Regulatórios: Necessidade de separar valorização de cota (ganho de capital não realizado) de proventos líquidos, além de alinhar a periodicidade dos ativos (cupons do Tesouro são semestrais, não mensais).",
    "Arquitetura de Conversão Front-End: Precificação a 12x R$ 7 ('preço de um café') associada a um ecossistema de garantias empilhadas (7 dias incondicionais, 20 dias de satisfação, Desafio 365 e primeira renda em 30 dias úteis)."
]
s_actionable_steps = [
    "Passo 1: Definir a Big Idea de três pilares funcionais (Estabilidade/Estrutura, Crescimento/Expansão e Continuidade/Recorrência), adaptando o conceito para o nicho alvo.",
    "Passo 2: Construir o contraste de identidade nos materiais de atração ('Pessoas Convencionais' vs. 'Estrategistas Práticos') sem desrespeitar a dor do público.",
    "Passo 3: Mapear e ancorar as demonstrações matemáticas com total transparência de capital inicial, custos, tributação e riscos de oscilação.",
    "Passo 4: Desenhar a oferta de front-end com barreira de entrada simbólica e empilhamento coerente de produtos de implementação (guia prático, acompanhamento recorrente, comunidade/plantão e biblioteca).",
    "Passo 5: Estruturar garantias responsáveis divididas por escopo: garantia incondicional de experiência (7 a 15 dias) e garantia condicional vinculada a marcos operacionais controláveis.",
    "Passo 6: Implementar esteira de comunicação e linha editorial em 8 pilares para sustentar a autoridade, nutrir assinantes e promover expansão (upsell/back-end)."
]
s_framework = {
    "nome": "A Tríade Funcional de Alocação e Resposta Direta",
    "pilar_1": "Frequência de Fluxo (Geração de Proventos Mensais / Imagem do Aluguel sem Imóvel)",
    "pilar_2": "Potencial Extraordinário (Ações de Dividendos e Ganho de Capital / Sócio sem Trabalhar)",
    "pilar_3": "Ancoragem de Segurança (Títulos Públicos / Caixa Eletrônico do Governo)",
    "mecanismo_conversao": "Front-end de baixo ticket (R$ 7/mês) com redução total de fricção cognitiva e financeira",
    "arquitetura_garantias": "Quádruplo compromisso de confiança (7 dias, 20 dias, Desafio 365 e 30 dias úteis)"
}
s_niches = [
    "Casas de Análise, Consultorias de Investimento e Educadores de Finanças Pessoais",
    "Consultorias Estratégicas B2B e Agências de Crescimento Baseadas em Múltiplos Pilares",
    "Assinaturas de Conteúdo, Comunidades Pagas e Serviços de Curadoria Recorrente",
    "Infoprodutos e Mentorias de Carreira, Negócios Digitais e Produtividade",
    "Prestadores de Serviços Especializados que Desejam Pacotizar Entregas em Metodologias Proprietárias"
]
s_meta = {
    "study_number": 62,
    "letter_number": 35,
    "source_pdf": "5. A TRÍADE DA RENDA.pdf",
    "author": "Felipe Miranda / Empiricus",
    "original_product": "Double Income®"
}

cur.execute("DELETE FROM library_item_studies WHERE id = 65;")
cur.execute("""
    INSERT INTO library_item_studies (
        id, library_item_id, title, study_text, practical_implementation,
        key_takeaways, actionable_steps, framework_breakdown, target_niches,
        metadata_json, created_at, updated_at
    ) VALUES (
        65, 3544, %s, %s, %s,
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
print("Inserted library_item_studies ID 65 successfully!")

# 3. Insert or Update 5 Derivative Items (IDs 3895 to 3899)
derivatives = [
    {
        "id": 3895,
        "item_type": "hook",
        "title": "Ganchos & Linhas Argumentativas: Sistema de Pilares Complementares vs. Dependência de Fonte Única",
        "description": "Banco de 5 ganchos estratégicos de alta conversão e matriz de 6 linhas argumentativas baseadas na Tríade Funcional, contraste de custo de esforço e redução de sobrecarga.",
        "category": "Finanças Pessoais / Investimentos",
        "tags": ["Ganchos", "Hooks", "Linhas Argumentativas", "A Tríade da Renda", "Felipe Miranda", "Copywriting", "Direct Response"],
        "body_text": """# Ganchos Estratégicos & Linhas Argumentativas: A Tríade Funcional

Dossiê de extração prática derivado da **Carta 35: A Tríade da Renda** (Felipe Miranda / Empiricus — Série *Double Income®*).

---

## 1. Princípio Fundamental de Posicionamento

A maioria das pessoas que busca crescer ou melhorar seus resultados comete o erro de apostar todas as fichas em uma única via ou tentar solucionar um desafio multifacetado com uma ferramenta isolada. 
A arquitetura da **Tríade** resolve isso ao dividir papéis complementares em três funções insubstituíveis:
1. **Estrutura / Estabilidade:** Reduz a volatilidade e ancora a segurança emocional.
2. **Crescimento / Expansão:** Captura assimetrias de alto retorno sem arriscar a base.
3. **Continuidade / Frequência:** Fornece previsibilidade de fluxo e validação cotidiana.

---

## 2. As Cinco Variações de Ganchos de Alta Conversão

### Gancho 1 — O Contraste entre Dependência de Fonte Única e Sistema de Pilares
> *"Você não precisa de uma única solução para resolver um problema que tem três frentes.*  
> *Quando cada parte do desafio recebe uma função específica, o seu resultado deixa de depender de uma única aposta que, se falhar, derruba tudo."*
* **Mecanismo:** Desmistificação da busca pelo 'ativo ou tática milagrosa'.
* **Aplicação:** Ideal para topo/meio de funil em serviços de consultoria, planejamento financeiro e reestruturação operacional.

### Gancho 2 — A Tríade de Papéis Claros (Estrutura, Crescimento e Consistência)
> *"E se a sua estratégia tivesse três pilares — um para dar estrutura, outro para crescer e outro para manter a consistência?*  
> *É assim que organizamos a Tríade: três componentes complementares, onde nenhum deles é sobrecarregado para fazer o trabalho dos outros."*
* **Mecanismo:** Criação instantânea de método proprietário simples de visualizar.
* **Aplicação:** Apresentação de novas ofertas, métodos de mentoria e esteiras de serviços.

### Gancho 3 — A Sobrecarga da Ferramenta Única
> *"O grande problema de tentar resolver tudo com uma única ferramenta é que você acaba cobrando dela o trabalho de três.*  
> *Em vez de procurar a ferramenta perfeita, o segredo é combinar recursos acessíveis que cumpram papéis diferentes e trabalhem juntos."*
* **Mecanismo:** Tensão lógica que alivia a culpa do leitor por não ter encontrado a 'solução definitiva'.
* **Aplicação:** Campanhas contra o excesso de complexidade e contra a paralisia por análise.

### Gancho 4 — Eficiência Sem Carga Horária Extra
> *"Mais do que adicionar mais tarefas à sua rotina, o objetivo é fazer os recursos certos trabalharem em conjunto.*  
> *Conheça um processo que organiza a sua operação em três frentes simples: o pilar da fundação, o pilar da aceleração e o pilar da recorrência."*
* **Mecanismo:** Eliminação da maior barreira percebida pelo avatar: falta de tempo e esgotamento de energia.
* **Aplicação:** Front-ends voltados para profissionais sobrecarregados, empreendedores e assalariados.

### Gancho 5 — O Diagnóstico Consultivo de Apoio Estrutural
> *"Antes de buscar mais resultado a qualquer custo, descubra se a sua estrutura atual está apoiada em pilares que realmente se complementam.*  
> *Uma análise rápida de 5 minutos pode revelar onde está faltando estabilidade, onde falta tração de crescimento ou onde falta fluxo recorrente."*
* **Mecanismo:** Gancho consultivo que desperta curiosidade e conduz para um diagnóstico gratuito ou sessão estratégica.
* **Aplicação:** Captação de leads qualificados, triagens e vendas de alto ticket.

---

## 3. Matriz de 6 Linhas Argumentativas Complementares

| Linha Argumentativa | Pergunta Central que Responde | Estrutura de Condução |
| :--- | :--- | :--- |
| **1. Complementaridade** | *Por que não apostar tudo em uma única via?* | Demonstrar as fragilidades intrínsecas de cada recurso isolado e evidenciar como a combinação fecha as lacunas. |
| **2. Menos Sobrecarga** | *Como melhorar sem criar uma segunda jornada de trabalho exaustiva?* | Explicar como utilizar a estrutura de capital ou processos já existentes para produzir resultados em paralelo. |
| **3. Método Proprietário** | *Como saber o que priorizar e por onde começar?* | Nomear o sistema com passos lógicos e atribuir uma métrica de sucesso para cada pilar. |
| **4. Curadoria Especializada** | *Como escolher entre centenas de opções no mercado?* | Contrastar a sobrecarga de informação desordenada com o acompanhamento pontual de quem audita dados diariamente. |
| **5. Acompanhamento Contínuo** | *E se as condições de mercado ou do cenário mudarem?* | Destacar que a estratégia não é um PDF estático abandonado, mas uma rotina de monitoramento dinâmico. |
| **6. Prova com Premissas Claras** | *Isso funciona na prática para pessoas comuns?* | Apresentar estudos de caso com valores auditáveis, cenários conservadores e gestão realista de riscos. |
"""
    },
    {
        "id": 3896,
        "item_type": "carousel",
        "title": "Carrossel Estratégico de 12 Slides: Uma Estratégia, Três Pilares (Porque um Único Recurso Não Resolve Tudo)",
        "description": "Roteiro completo de carrossel de 12 lâminas desmontando a dependência de fontes únicas e estruturando a Tríade de Estabilidade, Crescimento e Frequência.",
        "category": "Finanças Pessoais / Investimentos",
        "tags": ["Carrossel", "Instagram", "LinkedIn", "A Tríade da Renda", "Slides", "Visual Copy", "Conteúdo Estratégico"],
        "body_text": """# Carrossel Estratégico de 12 Slides: A Arquitetura da Tríade

Roteiro visual e textual formatado para LinkedIn e Instagram. Baseado na mecânica da Carta 35 da Empiricus (*A Tríade da Renda*).

---

### Slide 01 — Capa (Gancho de Alto Impacto)
* **Texto Principal:** Uma única estratégia. Três pilares complementares.
* **Subtítulo:** Por que tentar resolver tudo com um único recurso é o caminho mais rápido para a frustração.
* **Direção Visual:** Fundo escuro premium, tipografia robusta, diagrama geométrico sutil de um triângulo equilátero com vértices destacados.

---

### Slide 02 — A Dor da Dependência Unilateral
* **Título:** A Armadilha da Fonte Única
* **Texto:** Você quer aumentar seus resultados e ter mais tranquilidade, mas tudo o que construiu até hoje depende exclusivamente de uma única engrenagem: o seu salário ou a sua hora de trabalho.
* **Destaque:** Se essa única engrenagem travar por qualquer motivo, o seu mundo para junto.

---

### Slide 03 — A Falsa Solução do Mercado
* **Título:** "Trabalhe Mais, Crie Outro Negócio..."
* **Texto:** Ao pesquisar como resolver isso, os conselhos tradicionais sempre exigem o que você menos tem:
  - *"Abra um segundo negócio nas horas vagas."*
  - *"Preste consultorias à noite."*
  - *"Venda produtos no fim de semana."*
* **Reflexão:** Mas a sua habilidade e o seu tempo já estão 100% comprometidos na sua atividade principal. Como sair desse ciclo?

---

### Slide 04 — A Mudança de Perspectiva
* **Título:** Pare de Procurar a Ferramenta Mágica
* **Texto:** Nenhum recurso isolado foi feito para resolver estabilidade, crescimento acelerado e liquidez ao mesmo tempo.
* **Virada de Chave:** Em vez de exigir o impossível de uma única via, os estrategistas mais inteligentes combinam três forças complementares.

---

### Slide 05 — A Apresentação da Tríade
* **Título:** Conheça a Lógica dos Três Papéis
* **Texto:** Toda estrutura patrimonial e operacional resiliente precisa ser sustentada por três funções independentes:
  1. **A Base de Segurança** (Proteção e Imunidade a Choques)
  2. **O Motor de Crescimento** (Assimetria e Multiplicação)
  3. **O Fluxo de Frequência** (Recorrência e Proventos)

---

### Slide 06 — Pilar 1: A Frequência Mensal (Fluxo Constante)
* **Título:** Pilar 1: O Dinheiro Pingando Todo Mês
* **Texto:** O primeiro papel é gerar caixa recorrente sem exigir venda de patrimônio. No mercado financeiro, são os Fundos Imobiliários (FIIs); nos negócios, são os contratos de assinatura.
* **Efeito:** Você recebe uma renda similar a aluguéis, com liquidez imediata e sem as dores de cabeça de gerenciar inquilinos físicos.

---

### Slide 07 — Pilar 2: O Motor de Ganhos Extraordinários
* **Título:** Pilar 2: A Alavanca de Multiplicação
* **Texto:** Como a sua base está protegida, você pode destinar uma parcela controlada para ativos de alta valorização: ações de empresas sólidas pagadoras de dividendos.
* **Efeito:** Você se torna sócio de negócios lucrativos, participando da distribuição de lucros sem ter que trabalhar na operação.

---

### Slide 08 — Pilar 3: O Caixa Eletrônico Seguro
* **Título:** Pilar 3: A Âncora de Tranquilidade
* **Texto:** O terceiro pilar não busca adrenalina, busca blindagem. São os títulos públicos com cupons semestrais emitidos pelo Governo.
* **Efeito:** A certeza de que seu capital central está protegido contra intempéries econômicas, rendendo acima da inflação e gerando injeções semestrais de liquidez.

---

### Slide 09 — A Sinergia Operacional
* **Título:** Como os 3 Pilares Trabalham Juntos
* **Diagrama Visual:**
  - **Frequência (FIIs):** Paga as contas recorrentes e alivia a rotina.
  - **Crescimento (Ações):** Multiplica o patrimônio a longo prazo.
  - **Segurança (Títulos):** Protege contra crises e sustenta a paz de espírito.
* **Conclusão:** O que falta em um, sobra no outro. O equilíbrio anula a fragilidade.

---

### Slide 10 — Pessoas Comuns vs. Pessoas Inteligentes
* **Título:** A Diferença Está na Decisão
* **Comparativo em Duas Colunas:**
  - *Comportamento Comum:* Fica refém da poupança, compra imóveis caros com alta burocracia e tem medo paralisante da bolsa.
  - *Comportamento Inteligente:* Usa instrumentos líquidos, recebe proventos isentos e diversifica com acompanhamento profissional.

---

### Slide 11 — O Que Você Precisa para Começar
* **Título:** Simplicidade de Execução
* **Texto:** Você não precisa de uma fortuna para estruturar essa lógica.
  - Não precisa ser economista ou especialista em planilhas.
  - O capital permanece sempre em seu próprio nome e na sua conta.
  - Você só precisa de uma curadoria clara que diga: o que comprar, quando balancear e onde alocar.

---

### Slide 12 — Chamada para Ação (CTA)
* **Título:** Pronto para Construir a Sua Tríade?
* **Texto:** Acesse o link da bio / comente **TRÍADE** para conhecer a nossa metodologia completa e o acompanhamento passo a passo para colocar essa estrutura em prática.
* **Assinatura:** Curadoria inteligente para quem valoriza tempo e patrimônio.
"""
    },
    {
        "id": 3897,
        "item_type": "ad",
        "title": "Template de Anúncio de Resposta Direta: Você Não Precisa de Mais Trabalho, Precisa de Recursos Trabalhando Juntos",
        "description": "Script de anúncio em 12 blocos sequenciais para tráfego pago (Meta Ads e YouTube), focado em desmistificar o segundo emprego e apresentar a Tríade de fontes passivas.",
        "category": "Finanças Pessoais / Investimentos",
        "tags": ["Anúncio", "Meta Ads", "YouTube Ads", "Resposta Direta", "Copywriting", "A Tríade da Renda", "Tráfego Pago"],
        "body_text": """# Template de Anúncio de Resposta Direta: A Tríade da Renda

Script estruturado em 12 blocos modulares para campanhas de aquisição via vídeo (Reels/YouTube) ou criativos estáticos long-copy.

---

### Bloco 1 — A Quebra de Padrão (Hook Visual e Auditivo)
*"Se você digitar agora no Google 'como ganhar renda extra', as respostas vão ser quase sempre as mesmas:*  
*'Abra uma loja virtual... Crie um blog... Venda algo nas horas vagas... Dê aulas à noite...'*  
*O problema é que tudo isso exige tempo, esforço e energia que você simplesmente não tem depois de um dia inteiro de trabalho."*

---

### Bloco 2 — A Identificação da Dor
*"Você não quer arrumar um segundo emprego. Você não quer passar os fins de semana trabalhando na frente do computador longe da sua família.*  
*O que você realmente quer é fazer com que o dinheiro trabalhe por você — exatamente como os investidores mais inteligentes do país fazem todos os dias."*

---

### Bloco 3 — A Grande Revelação (Apresentação da Big Idea)
*"Existe um método simples e acessível para você adicionar não apenas uma, mas 3 NOVAS FONTES DE RENDA em paralelo ao seu emprego atual...*  
*Sem precisar trabalhar uma única hora a mais e sem abrir mão da segurança do seu patrimônio."*

---

### Bloco 4 — O Mecanismo Único: A Tríade da Renda
*"Trata-se de uma estratégia que une três classes de ativos complementares, onde cada uma cumpre uma função específica:*  
*1. Frequência de renda todo mês, caindo na sua conta como aluguel sem que você precise comprar um imóvel.*  
*2. Potencial de ganhos extraordinários com dividendos das maiores empresas do país sem você trabalhar nelas.*  
*3. E a mais alta segurança conservadora, fazendo do Tesouro o seu caixa eletrônico semestral particular."*

---

### Bloco 5 — A Desmistificação das Objeções
*"E o melhor:*  
*- Você não precisa ter centenas de milhares de reais: dá para começar com valores simbólicos.*  
*- O dinheiro nunca sai da sua conta nem vai para a mão de terceiros: fica 100% no seu nome.*  
*- Você não precisa ser especialista em finanças: nós fazemos todo o trabalho de análise e te entregamos o passo a passo mastigado."*

---

### Bloco 6 — A Demonstração de Prova
*"Enquanto a poupança mal repõe a inflação e enriquece os grandes bancos com spreads abusivos, quem aplica a Tríade recebe proventos periódicos e vê seu patrimônio valorizar com uma carteira balanceada e testada no mercado real."*

---

### Bloco 7 — Autoridade e Credibilidade
*"Essa é a metodologia consolidada da maior publicadora financeira do Brasil, acompanhada diariamente por mais de 130 mil investidores que recebem nossas orientações de forma transparente e independente."*

---

### Bloco 8 — A Oferta de Entrada (Redução Radical de Fricção)
*"Para que você conheça esse método na prática, estruturamos uma condição inédita:*  
*O acesso completo à série Double Income®, com a carteira recomendada da Tríade, publicações de acompanhamento, plantões de dúvidas ao vivo e 3 presentes exclusivos...*  
*Por apenas 12 parcelas de R$ 7. Sim, menos do que o café da esquina."*

---

### Bloco 9 — O Pacote de Presentes Exclusivos
*"Ao destravar sua vaga hoje, você ainda recebe de bônus:*  
*1. O Mapa do Superinvestidor de Renda com o guia passo a passo de implementação.*  
*2. Acesso à newsletter diária Day One Pro.*  
*3. Dois livros essenciais em formato digital com os maiores ensaios de investimento do mercado."*

---

### Bloco 10 — O Ecossistema de Garantias Blindadas
*"E você não corre risco algum:*  
*Você tem 7 DIAS DE TESTE TOTAL sem compromisso. Se achar que não é para você, basta ligar ou mandar uma mensagem que devolvemos 100% do valor da assinatura.*  
*E se você aplicar a estratégia e não receber nenhum pagamento de renda extra em até 30 dias úteis, devolveremos o seu dinheiro integralmente."*

---

### Bloco 11 — Escassez e Racionalidade
*"Com todas essas condições, continuar refém de uma única fonte de renda é uma decisão totalmente irracional.*  
*Essa oferta pode ser encerrada a qualquer momento para garantir a exclusividade e a qualidade do atendimento da nossa comunidade."*

---

### Bloco 12 — Chamada para Ação Final (CTA)
*"Clique no botão abaixo agora mesmo, destrave sua vaga sem compromisso e adicione hoje 3 novas fontes de renda à sua vida financeira."*
"""
    },
    {
        "id": 3898,
        "item_type": "letter",
        "title": "Arquitetura de Oferta Recorrente Baseada em Tríade Funcional, Empilhamento de Bônus e Múltiplas Garantias",
        "description": "Blueprint estratégico de conversão desmontando a engenharia de copy da série Double Income: empilhamento de valor (R$ 884+ ancorado em 12x R$ 7), 4 garantias e transição de front-end.",
        "category": "Finanças Pessoais / Investimentos",
        "tags": ["Oferta", "Arquitetura de Conversão", "Double Income", "Front-End", "Garantias", "Empilhamento de Valor", "Copywriting"],
        "body_text": """# Arquitetura de Oferta Recorrente: O Modelo Double Income

Blueprint analítico da estrutura de vendas e conversão da série de maior sucesso da história da Empiricus (*Double Income® / A Tríade da Renda*).

---

## 1. Engenharia da Proposta de Valor

A oferta não comercializa uma lista estática de ativos; comercializa um **sistema contínuo de tomada de decisão** com baixíssima barreira de entrada e altíssima percepção de valor prático.

| Componente da Oferta | Descrição Funcional | Papel Psicológico na Decisão |
| :--- | :--- | :--- |
| **Carteira Recomendada da Tríade** | Seleção ativa e balanceada de FIIs, Ações e Títulos. | Elimina o medo do erro e a paralisia por análise. |
| **Publicação Mensal de Racional** | Relatório aprofundado com teses e teses de investimento. | Justifica a inteligência do método e constrói autoridade. |
| **Updates Quinzenais de Monitoramento** | Acompanhamento rápido das posições da carteira. | Garante a percepção de zelo e acompanhamento contínuo. |
| **Encontro Mensal dos Investidores** | Plantão ao vivo para dúvidas e feedbacks. | Elimina a sensação de isolamento e gera senso de comunidade. |
| **Bônus 1: Mapa do Superinvestidor** | Guia prático de bordo para execução imediata. | Acelera o primeiro resultado e combate a inércia inicial. |
| **Bônus 2: Newsletter Diária Day One Pro** | Direcionamento matinal diário de inteligência de mercado. | Cria hábito de consumo e contato diário com a marca. |
| **Bônus 3: Livros Digitais (100 Ensaios)** | Coletânea de sabedoria financeira e filosofia de alocação. | Ancora sofisticação intelectual e autoridade do fundador. |

---

## 2. A Estratégia de Precificação e Ancoragem Relativa

* **Ancoragem Nominal:** Os componentes somados avulsos atingem valor superior a R$ 884 a R$ 924 anuais.
* **Preço Comercial:** 12 parcelas de **R$ 7,00** (ou R$ 84,00 à vista).
* **Metáfora Cotidiana:** *"O preço de um cafezinho na padaria da esquina."*
* **Comparação com Serviços Populares:** Contrasta com assinaturas de entretenimento passivo (Netflix a R$ 19,90 e Spotify a R$ 16,90), posicionando o Double Income como uma ferramenta produtiva que se paga logo no primeiro ciclo.
* **Função Estratégica do Preço:** Não visa o lucro imediato na assinatura (front-end de breakeven/aquisição em massa), mas a **geração massiva de assinantes qualificados** (mais de 130 mil membros) para monetização posterior em produtos de back-end (relatórios temáticos, cursos avançados e fundos geridos).

---

## 3. O Sistema de Quatro Garantias Complementares

A Carta 35 inova ao sobrepor quatro camadas de mitigação de risco que desmontam o ceticismo do comprador:

```
[ Camada 1: Degustação Total (7 Dias) ] 
  --> Reembolso de 100% sem perguntas por telefone ou e-mail.
  
[ Camada 2: Cláusula de Satisfação (20 Dias) ] 
  --> Prazo estendido para auditar os primeiros relatórios e conteúdos.
  
[ Camada 3: Garantia de Primeira Renda (30 Dias Úteis) ] 
  --> Reembolso da assinatura se comprovada aplicação sem nenhum recebimento de proventos.
  
[ Camada 4: O Desafio 365 (12 Meses) ] 
  --> Se os lucros da carteira não cobrirem uma despesa selecionada (até 30% da renda), devolução da assinatura + 2 anos de acesso gratuito.
```

---

## 4. Recomendações Críticas para Adaptação Ética e Responsável

Ao reutilizar essa arquitetura fora do mercado financeiro ou em novos produtos:
1. **Transparência de Escopo:** Deixar explícito que a garantia cobre o valor da assinatura/serviço, e não cobre oscilações de mercado ou variáveis fora do controle da publicadora.
2. **Critérios Objetivos:** Redigir os termos do 'Desafio' com regras claras de comprovação, tickets mínimos e janelas temporais verificáveis.
3. **Equilíbrio de Promessa:** Comunicar com rigor que a geração de renda relevante exige capital proporcional investido, combatendo a ilusão de que R$ 100 podem substituir um salário formal em tempo recorde.
"""
    },
    {
        "id": 3899,
        "item_type": "script",
        "title": "Linha Editorial em 8 Pilares, Matriz de 24 Pautas e Aplicação Metodológica Fora do Mercado Financeiro",
        "description": "Planejamento editorial de 8 pilares estratégicos, 24 pautas aprofundadas e framework de transposição da lógica da Tríade para agências e consultorias B2B.",
        "category": "Finanças Pessoais / Investimentos",
        "tags": ["Linha Editorial", "24 Pautas", "Calendário de Conteúdo", "B2B", "Consultoria", "Metodologia", "Content Marketing"],
        "body_text": """# Linha Editorial Estratégica em 8 Pilares & Transposição Metodológica

Manual operacional de sustentação de autoridade derivado do estudo analítico da **Carta 35: A Tríade da Renda**.

---

## 1. Os Oito Pilares Editoriais e Matriz de 24 Pautas

### Pilar 1 — Fundamentos de Renda e Alocação Patrimonial
1. *Renda recorrente não é sinônimo de renda garantida: como separar marketing de realidade econômica.*
2. *A diferença crucial entre fluxo de caixa livre, valorização patrimonial e retorno total (Total Return).*
3. *Por que o volume do capital inicial determina o tamanho do fluxo: a verdade sobre começar com pouco.*

### Pilar 2 — Desmistificação de Fundos Imobiliários (FIIs)
4. *Como os FIIs geram proventos mensais e quais são os fatores que provocam oscilação nas cotas.*
5. *Os três riscos invisíveis do setor imobiliário financeirizado: vacância física, inadimplência e concentração.*
6. *FII versus Imóvel Tradicional: um comparativo matemático definitivo por liquidez, tributação e custos.*

### Pilar 3 — Ações Sólidas e Estratégia de Dividendos
7. *A mecânica dos dividendos: como uma grande empresa decide quando e quanto repassar aos acionistas.*
8. *A armadilha do Dividend Yield excessivamente alto: oportunidade legítima ou risco iminente de colapso?*
9. *Por que receber proventos não blinda uma ação contra a desvalorização de mercado (desmistificando o mito).*

### Pilar 4 — Títulos Públicos e Cupons Semestrais
10. *O que é um título público com juros semestrais e para que perfil ele faz sentido.*
11. *Cupom não é dinheiro grátis: como entender o desconto no preço unitário e o reinvestimento inteligente.*
12. *Marcação a mercado na prática: o que realmente acontece se você precisar vender antes do vencimento.*

### Pilar 5 — Engenharia de Carteira e Alocação de Risco
13. *A ciência de atribuir funções psicológicas aos seus ativos: frequência, crescimento e segurança.*
14. *Diversificação não elimina risco: o que ela realmente pode (e o que jamais poderá) fazer por você.*
15. *Como desenhar um balanceamento de carteira sob medida para o seu momento de vida e tolerância à volatilidade.*

### Pilar 6 — Auditoria Numérica e Estudos de Caso Reais
16. *Auditoria de um exemplo de renda na ponta do lápis: capital aplicado, alíquotas fiscais e rendimento líquido.*
17. *A ilusão dos horizontes curtos: o que um resultado de 6 meses revela e o que ele deliberadamente oculta.*
18. *Modelando três cenários de estresse: como a sua carteira se comporta no cenário base, otimista e adverso.*

### Pilar 7 — Bastidores do Processo de Análise e Curadoria
19. *Como a nossa equipe audita empresas, fundos e títulos antes de emitir qualquer recomendação pública.*
20. *A rotina de uma revisão de carteira: quando é hora de realizar lucros, cortar perdas ou reforçar posições.*
21. *Anatomia de um relatório de recomendação: tese central, catalisadores de valor e critérios de saída.*

### Pilar 8 — Relacionamento, Transparência e Comunidade
22. *O que está incluído na sua assinatura e qual é o cronograma exato de cada entrega ao longo do ano.*
23. *Como tirar o máximo proveito dos encontros mensais ao vivo e interagir com os especialistas.*
24. *As 5 perguntas que todo investidor consciente deve fazer antes de assinar qualquer serviço financeiro.*

---

## 2. Transposição da Lógica da Tríade para Serviços e Consultorias B2B

A genialidade da Carta 35 não reside nos ativos financeiros em si, mas no **conceito de pacotizar uma solução complexa em três forças complementares**. 
Veja como aplicar essa mesma estrutura em um estúdio de branding, agência de growth ou consultoria de gestão:

```
[ Metodologia dos Três Pilares para Serviços B2B ]

1. O Pilar da Clareza (Fundação / Diagnóstico)
   - Função: Diagnosticar gargalos, definir posicionamento e blindar a operação contra desperdício.
   - Entrega: Mapa estratégico, manual de cultura e análise de concorrência.
   
2. O Pilar da Diferenciação (Expansão / Crescimento)
   - Função: Destacar a empresa da comoditização e abrir novas frentes de receita de alta margem.
   - Entrega: Identidade visual, proposta de valor única e campanhas de lançamento.
   
3. O Pilar da Consistência (Recorrência / Frequência)
   - Função: Manter a marca ativa e gerar fluxo de caixa estável todos os meses.
   - Entrega: Rotina de conteúdo, régua de retenção de clientes e suporte continuado.
```

---

## 3. Checklist de Integridade para Campanhas Baseadas na Tríade

- [x] Cada um dos três pilares cumpre uma função lógica claramente distinta e insubstituível.
- [x] O nome do método é proprietário e fácil de memorizar (ex: *A Tríade da Renda*, *A Tríade do Crescimento*).
- [x] A promessa distingue claramente ganho de capital (não realizado) de fluxo de proventos periódicos.
- [x] As periodicidades são comunicadas com precisão matemática (mensal vs. semestral vs. eventual).
- [x] A barreira de entrada (preço de front-end) possui ancoragem acessível sem desvalorizar a entrega.
- [x] O ecossistema de garantias possui regras transparentes e escopo restrito às entregas sob controle do negócio.
"""
    }
]

for d in derivatives:
    cur.execute("DELETE FROM library_items WHERE id = %s;", (d['id'],))
    d_meta = {
        "parent_item_id": 3544,
        "study_id": 65,
        "source_file": "5. A TRÍADE DA RENDA.pdf",
        "author": "Felipe Miranda / Empiricus",
        "original_author": "Felipe Miranda / Empiricus",
        "niche": "Finanças Pessoais / Investimentos / Renda Passiva",
        "product_type": "Ativo Derivado de Copywriting",
        "derivative_format": d['item_type'],
        "letter_number": 35,
        "study_number": 62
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

print("\nAll Database Operations for Study 62 Completed Successfully!")
