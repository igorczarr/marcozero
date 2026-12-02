import json
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()
db_url = os.environ.get('DATABASE_URL')

with open('scratch/carta_39_clean.txt', 'r', encoding='utf-8') as f:
    text = f.read()

m1_idx = text.find('MÓDULO 1 — TRANSCRIÇÃO INTEGRAL')
m2_idx = text.find('MÓDULO 2 — DEBRIEFING ESTRATÉGICO')
m3_idx = text.find('MÓDULO 3 — DESDOBRAMENTOS PRÁTICOS')
ap_idx = text.find('APÊNDICE — NOTAS DE FIDELIDADE E REFERÊNCIA')

header = text[:m1_idx].strip()
m1_text = text[m1_idx:m2_idx].strip()
m2_text = text[m2_idx:m3_idx].strip()
m3_text = text[m3_idx:ap_idx].strip() if ap_idx != -1 else text[m3_idx:].strip()
ap_text = text[ap_idx:].strip() if ap_idx != -1 else ""

print(f"Header length: {len(header)}")
print(f"Módulo 1 length: {len(m1_text)}")
print(f"Módulo 2 length: {len(m2_text)}")
print(f"Módulo 3 length: {len(m3_text)}")
print(f"Apêndice length: {len(ap_text)}")

conn = psycopg2.connect(db_url)
cur = conn.cursor()

# 1. Update Primary Item 3547
p_body = header + "\n\n" + m1_text
p_title = "Empiricus: Fique Milionário Pagando Aluguel — Método da Multiplicação Imobiliária (Fundos Imobiliários)"
p_desc = "Carta de vendas clássica da Empiricus em 25 páginas assinada pela equipe de análise imobiliária (Marcio Fenelon e Alexandre Mastrocinque), apresentando a tese contrária ao senso comum de que morar de aluguel e investir a entrada e a diferença das parcelas em Fundos Imobiliários (FIIs) pode multiplicar o patrimônio em múltiplos imóveis ao longo do tempo. Inclui simulação comparativa SAC vs. FIIs e oferta Especial Imóveis por 12x de R$ 12,00 com Cláusula de Confiança de 20 dias em cartório."
p_tags = [
    "Empiricus",
    "Marcio Fenelon",
    "Alexandre Mastrocinque",
    "FIIs",
    "Fundos Imobiliários",
    "Multiplicação Imobiliária",
    "Aluguel vs. Financiamento",
    "Quebra de Senso Comum",
    "Renda Imobiliária",
    "Copywriting",
    "Direct Response"
]
p_meta = {
    "study_id": 68,
    "parent_item_id": None,
    "source_file": "9. Fique milionário pagando aluguel.pdf",
    "author": "Marcio Fenelon & Alexandre Mastrocinque / Empiricus",
    "original_author": "Marcio Fenelon & Alexandre Mastrocinque / Empiricus",
    "niche": "Finanças Pessoais / Mercado Imobiliário / FIIs",
    "product_type": "Combo de Assinaturas (Fundos Imobiliários + Valor Imobiliário + Relatório Especial)",
    "offer_type": "Front-End / Core Offer Promocional",
    "awareness_level": "Problem Aware / Solution Aware",
    "framework": "Inversão de Crença Cultural + Storytelling Ilustrativo (Caso Cláudio) + Simulação Numérica Comparativa SAC vs. FIIs + Garantia Registrada em Cartório",
    "primary_emotion": "Curiosidade Chocante / Alívio Financeiro / Ambição Patrimonial",
    "big_idea": "Comprar a casa própria imediatamente pode aprisionar o seu patrimônio; ao alugar a moradia e investir a entrada e a diferença entre parcela e aluguel em Fundos Imobiliários (FIIs), você pode acumular o equivalente a múltiplos imóveis com liquidez e sem custos de manutenção.",
    "unique_mechanism": "Método da Multiplicação Imobiliária (Arbitragem de Moradia via FIIs e Investimento da Diferença)",
    "unique_mechanism_type": "Mecanismo Proprietário de Acumulação e Arbitragem Imobiliária",
    "key_lessons": [
        "Quebra de Crença Cultural: reposicionar uma verdade inquestionável da classe média ('pagar aluguel é jogar dinheiro fora') transformando o inquilino consciente em investidor sofisticado.",
        "Dramatização de Custo de Oportunidade: usar a história de Cláudio para expor as algemas da casa própria (perda de mobilidade profissional, desvalorização cíclica, custos de condomínio e IPTU).",
        "Demonstração Matemática Concreta: comparar o custo total de um financiamento em tabela SAC (pagar dois imóveis para ter um) contra a capitalização composta da entrada e dos aportes da diferença mensal.",
        "Transição da Venda de Ativo para Venda de Papel: não vender cotas de FIIs como produto financeiro técnico, mas como um caminho para se tornar dono proporcional de prédios de alto padrão sem lidar com inquilinos ou reformas.",
        "Cláusula de Confiança Registrada em Cartório: garantia estendida de 20 dias com reembolso integral incondicional para anular o ceticismo de entrada."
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
    WHERE id = 3547;
""", (
    p_title,
    p_desc,
    "Finanças Pessoais / Mercado Imobiliário",
    "Marcio Fenelon & Alexandre Mastrocinque / Empiricus",
    "letter",
    p_body,
    json.dumps(p_tags),
    json.dumps(p_meta)
))
print("Updated library_items ID 3547 successfully!")

# 2. Insert or Update Study ID 68
s_title = "Estudo 66 — Empiricus: Fique Milionário Pagando Aluguel — Método da Multiplicação Imobiliária (Quebra de Senso Comum, Arbitragem de Moradia e Simulação Patrimonial)"
s_takeaways = [
    "Inversão de Status e Crença Social: A copy não ataca uma empresa concorrente, mas um mito cultural profundamente arraigado ('o sonho da casa própria'). O leitor é desculpado por ter acreditado no mito ('a culpa não é sua') e elevado ao papel de investidor estratégico.",
    "Contrafactual Emocional com o Caso Cláudio: A narrativa de Cláudio expõe o lado oculto da posse imobiliária — perda de oportunidade profissional por falta de liquidez e flexibilidade, sobrecarga orçamentária e risco de desemprego.",
    "Demonstração Matemática de Dois Caminhos: Ao contrastar o financiamento SAC (onde R$ 350 mil financiados viram R$ 901 mil de parcelas) com a capitalização dos R$ 150 mil de entrada somados à diferença mensal de R$ 2.166, a copy tangibiliza a multiplicação do patrimônio.",
    "Auditoria de Premissas e Limitações: O dossiê identifica que os R$ 1,99 milhão decorrentes apenas da entrada correspondem a 9% ao ano por 30 anos, mas ressalva que a projeção final de R$ 10,56 milhões omite a memória detalhada de reajustes de aluguel, custos de vacância, impostos na venda de cotas e disciplina comportamental do investidor.",
    "Arquitetura de Pacote com Garantia em Cartório: Empilhamento de três produtos (séries Fundos Imobiliários e Valor Imobiliário + relatório do método) por 12x de R$ 12,00 (5% off à vista) com Cláusula de Confiança de 20 dias registrada em cartório."
]
s_actionable_steps = [
    "Passo 1: Identificar a crença 'sagrada' do seu nicho (aquilo que todos repetem sem questionar) e mapear os custos ocultos e perdas de oportunidade que ela impõe.",
    "Passo 2: Construir uma história contrafactual realista ('Caso Cláudio') onde um personagem exemplar sofre as consequências de seguir o senso comum e perde flexibilidade.",
    "Passo 3: Criar um mecanismo proprietário com nome memorável ('Método da Multiplicação Imobiliária') que conecte uma despesa evitada ou capital economizado a uma estratégia de acumulação.",
    "Passo 4: Elaborar uma simulação matemática comparativa rigorosa (Cenário A vs. Cenário B), auditando taxas, prazos, custos tributários e de manutenção para manter integridade analítica.",
    "Passo 5: Empilhar a oferta em três camadas complementares (o produto de ativos/tático, o produto de estratégia/negociação e o relatório de implementação passo a passo).",
    "Passo 6: Implementar uma garantia estendida e juridicamente reforçada ('registrada em cartório') com canal de atendimento expresso para quebrar o atrito na oferta de front-end."
]
s_framework = {
    "nome": "Quebra de Senso Comum, Arbitragem de Ativos & Simulação Comparativa",
    "pilar_1": "Inversão de Crença Cultural (Desmistificação do mito da casa própria)",
    "pilar_2": "Dramatização de Custo de Oportunidade (Storytelling de rigidez vs. mobilidade)",
    "pilar_3": "Mecanismo Proprietário de Arbitragem (Morar de aluguel + aporte da diferença em ativos geradores de renda)",
    "mecanismo_conversao": "Pacote triplo promocional (Especial Imóveis a 12x R$ 12,00 com 5% de desconto à vista)",
    "arquitetura_garantias": "Garantia incondicional de 20 dias com Cláusula de Confiança registrada em cartório (máximo 3 cancelamentos/ano)"
}
s_niches = [
    "Casas de Análise e Portais de Conteúdo Financeiro focados em FIIs, Ações e Renda Imobiliária",
    "Consultorias de Planejamento Financeiro Pessoal e Gestão de Patrimônio Familiar",
    "Plataformas Imobiliárias, Proptechs e Gestoras de Fundos Imobiliários",
    "Empresas de Consultoria de Negócios e Arbitragem de Custos Operacionais (CapEx vs. OpEx)",
    "Educadores e Mentores de Finanças Pessoais e Liberdade Geográfica"
]
s_meta = {
    "study_number": 66,
    "letter_number": 39,
    "source_pdf": "9. Fique milionário pagando aluguel.pdf",
    "author": "Marcio Fenelon & Alexandre Mastrocinque / Empiricus",
    "original_product": "Especial Imóveis (Fundos Imobiliários + Valor Imobiliário)"
}

s_practical = m3_text + ("\n\n" + ap_text if ap_text else "")

cur.execute("DELETE FROM library_item_studies WHERE id = 68;")
cur.execute("""
    INSERT INTO library_item_studies (
        id, library_item_id, title, study_text, practical_implementation,
        key_takeaways, actionable_steps, framework_breakdown, target_niches,
        metadata_json, created_at, updated_at
    ) VALUES (
        68, 3547, %s, %s, %s,
        %s, %s, %s, %s,
        %s, NOW(), NOW()
    );
""", (
    s_title,
    m2_text,
    s_practical,
    json.dumps(s_takeaways),
    json.dumps(s_actionable_steps),
    json.dumps(s_framework),
    json.dumps(s_niches),
    json.dumps(s_meta)
))
print("Inserted library_item_studies ID 68 successfully!")

# 3. Insert 5 Derivative Items (IDs 3910 to 3914)
derivatives = [
    {
        "id": 3910,
        "item_type": "hook",
        "title": "Ganchos & Linhas Argumentativas: Quebra do Mito da Casa Própria, Custo de Oportunidade e Inversão de Status",
        "description": "Banco de 5 ganchos estratégicos de alta retenção e matriz de 6 linhas argumentativas baseadas na quebra da crença do aluguel como desperdício e no custo de oportunidade do capital imobilizado.",
        "category": "Finanças Pessoais / Mercado Imobiliário",
        "tags": ["Ganchos", "Hooks", "Linhas Argumentativas", "Fique Milionário Pagando Aluguel", "FIIs", "Empiricus", "Copywriting", "Senso Comum"],
        "body_text": """# Ganchos Estratégicos & Linhas Argumentativas: Quebra do Mito da Casa Própria

Dossiê de extração prática derivado da **Carta 39: Fique Milionário Pagando Aluguel** (Empiricus — *Método da Multiplicação Imobiliária*).

---

## 1. Princípio Fundamental de Posicionamento

A maioria das pessoas falha ao avaliar grandes decisões financeiras porque confunde **símbolos culturais de segurança** com **eficiência patrimonial**.
A genialidade da Carta 39 está em atacar o maior tabu financeiro do brasileiro médio:
* Em vez de vender: *"Um curso ou assinatura sobre cotas de fundos imobiliários."*
* Ela vende: *"Uma libertação da armadilha do financiamento de 30 anos que aprisiona seu capital e custa múltiplos imóveis em juros."*

A copy não diz simplesmente 'não compre imóveis'. Ela afirma: 'não confunda o orgulho da escritura com inteligência financeira — seja um inquilino investidor que acumula patrimônio líquido antes de comprar moradia à vista'.

---

## 2. As Cinco Variações de Ganchos de Alta Conversão

### Gancho 1 — A Quebra Frontal do Dogma Social
> *"E se a frase 'pagar aluguel é jogar dinheiro fora' for exatamente o motivo que está impedindo você de construir um patrimônio multimilionário?*  
> *Descubra por que quem mora de aluguel com estratégia pode acumular quatro vezes mais patrimônio do que quem assume um financiamento de 30 anos."*
* **Mecanismo:** Desmistificação de crença popular e inversão de autoridade moral.
* **Aplicação:** Conteúdos de topo de funil para investidores iniciantes e pessoas em fase de planejamento familiar.

### Gancho 2 — A Conta Incompleta da Prestação
> *"Quando você financia um imóvel de R$ 500 mil, você não está comprando uma casa. Você está comprando uma casa para você e outra inteira para o banco.*  
> *Antes de assinar um contrato de 360 meses, faça a conta do custo total de propriedade que o gerente do banco nunca te mostrou."*
* **Mecanismo:** Choque de realidade numérica (SAC: pague dois para ter um).
* **Aplicação:** Campanhas de aquisição voltadas para pessoas que estão pesquisando crédito imobiliário.

### Gancho 3 — A Armadilha da Rigidez Geográfica (Caso Cláudio)
> *"Um imóvel financiado não amarra apenas o seu dinheiro: ele amarra a sua carreira e as suas escolhas de vida.*  
> *Veja como a obsessão pela casa própria fez um profissional brilhante perder a melhor oportunidade da sua vida por não conseguir vender seu apartamento a tempo."*
* **Mecanismo:** Storytelling de identificação e medo de perda de mobilidade.
* **Aplicação:** Anúncios em vídeo para jovens profissionais e executivos em ascensão.

### Gancho 4 — A Arbitragem Inteligente de Aluguel
> *"O aluguel residencial no Brasil rende em média 4,4% ao ano — menos que a inflação e com 27,5% de imposto retido para o proprietário.*  
> *Isso significa que o dono do imóvel está praticamente subsidiando a sua moradia enquanto você investe seu capital em ativos que pagam o triplo sem pagar imposto de renda."*
* **Mecanismo:** Raciocínio econômico assimétrico e reposicionamento de poder na negociação.
* **Aplicação:** Meio de funil para investidores que já possuem capital para compra à vista.

### Gancho 5 — Inquilino Não, Investidor
> *"Quem compra um imóvel financiado vira devedor por três décadas. Quem mora de aluguel e investe a diferença vira dono proporcional dos melhores shoppings, galpões e lajes corporativas do país.*  
> *Qual dos dois lados da mesa você prefere ocupar?"*
* **Mecanismo:** Inversão de status e oferta de nova identidade aspiracional.
* **Aplicação:** Lançamentos de relatórios temáticos, cursos de FIIs e consultorias patrimoniais.

---

## 3. Matriz de 6 Linhas Argumentativas Estratégicas

| Linha Argumentativa | Pergunta Central que Responde | Estrutura de Condução |
| :--- | :--- | :--- |
| **1. Desconstrução do Dogma** | *Pagar aluguel não é jogar dinheiro no lixo?* | Provar que pagar juros bancários, taxas cartorárias, reformas e condomínio na vacância queima muito mais capital do que uma locação eficiente. |
| **2. Custo Total de Propriedade** | *O que está embutido no financiamento?* | Abrir a memória SAC: R$ 350 mil financiados viram mais de R$ 901 mil em prestações somadas, dobrando o custo do imóvel sem considerar reformas e impostos. |
| **3. Custo de Oportunidade do Capital** | *O que aconteceria se a entrada fosse investida?* | Demonstrar que R$ 150 mil aplicados com juros compostos a taxas líquidas consistentes geram mais patrimônio do que as paredes físicas de uma única residência. |
| **4. O Poder dos Fundos Imobiliários** | *Por que investir em FIIs em vez de comprar imóveis?* | Apresentar as vantagens: isenção tributária legal para rendimentos mensais de pessoas físicas, liquidez em Bolsa, fracionamento a partir de R$ 100 e gestão profissional. |
| **5. Disciplina do Inquilino-Investidor** | *Basta apenas morar de aluguel para ficar rico?* | Enfatizar com responsabilidade que alugar sem investir a diferença não gera riqueza; o método exige aporte mensal rigoroso e acompanhamento contínuo. |
| **6. Blindagem da Oferta com Cartório** | *Como confiar em uma promessa tão contraintuitiva?* | Apresentar a Cláusula de Confiança de 20 dias registrada em cartório, permitindo cancelamento com reembolso total de 100% sem perguntas. |
"""
    },
    {
        "id": 3911,
        "item_type": "carousel",
        "title": "Carrossel Estratégico de 12 Slides: Comprar ou Alugar? A Conta Completa que Ninguém Te Mostra",
        "description": "Roteiro visual de 12 lâminas para redes sociais desdobrando o debate entre comprar a casa própria e alugar para investir, com simulação de custos e análise de oportunidade.",
        "category": "Finanças Pessoais / Mercado Imobiliário",
        "tags": ["Carrossel", "Instagram", "LinkedIn", "Comprar ou Alugar", "FIIs", "Mercado Imobiliário", "Visual Copy", "Educação Financeira"],
        "body_text": """# Carrossel Estratégico de 12 Slides: Comprar ou Alugar?

Roteiro visual e textual estruturado para Instagram e LinkedIn. Baseado nos princípios da Carta 39 (*Fique Milionário Pagando Aluguel*).

---

### Slide 01 — Capa (Gancho Visual)
* **Texto Principal:** Comprar a casa própria é sempre a melhor decisão financeira?
* **Subtítulo:** Por que comparar apenas a prestação com o aluguel pode custar o seu patrimônio futuro.
* **Direção Visual:** Imagem elegante dividida ao meio: de um lado, chaves pesadas de um apartamento antigo; do outro, uma tela limpa de smartphone mostrando rendimentos caindo em conta. Estética editorial premium.

---

### Slide 02 — O Dogma Popular
* **Título:** “Pagar Aluguel é Jogar Dinheiro Fora”
* **Texto:** Essa frase faz parte do inconsciente coletivo brasileiro há décadas. Comprar a casa própria virou sinônimo de maturidade e conquista social.
* **O Problema:** Quando tomamos decisões de milhões de reais baseadas exclusivamente em emoção, abrimos mão da matemática.

---

### Slide 03 — A Conta Invisível da Compra
* **Título:** O que Não Aparece na Parcela
* **Texto:** Quem compra um imóvel não paga apenas as paredes.
* **A Lista de Custos:**
  - Juros que dobram ou triplicam o valor financiado.
  - ITBI, escritura, registro e avaliação bancária (4% a 7% do valor).
  - Condomínio, IPTU e reformas estruturais contínuas.
  - Custos pesados e perda de até 6% em corretagem na hora de vender.

---

### Slide 04 — O Financiamento na Prática
* **Título:** A Realidade da Tabela SAC
* **Exemplo Real:**
  - Apartamento: R$ 500.000
  - Entrada de 30%: R$ 150.000 à vista
  - Saldo financiado: R$ 350.000 em 30 anos (360 meses)
* **Resultado:** Você paga mais de R$ 901.000 só em prestações. Somando a entrada, o imóvel de R$ 500 mil custa mais de R$ 1,05 milhão. Compre um, pague dois.

---

### Slide 05 — A Alternativa da Locação
* **Título:** O Aluguel Como Alavanca
* **Texto:** O retorno médio do aluguel residencial no Brasil gira em torno de 4,4% ao ano.
* **A Diferença:** Alugar o mesmo imóvel de R$ 500 mil custaria cerca de R$ 1.833 mensais — menos da metade da primeira parcela do financiamento (R$ 4.029).

---

### Slide 06 — O Custo de Oportunidade
* **Título:** O Destino dos R$ 150 Mil da Entrada
* **Texto:** E se, em vez de entregar suas economias de entrada para a construtora, você investisse esse capital em ativos geradores de renda?
* **O Efeito dos Juros Compostos:** Ao longo de 30 anos, uma carteira de ativos bem selecionada capitaliza os juros a seu favor, em vez de fazê-lo pagar juros ao banco.

---

### Slide 07 — O Mecanismo: Fundos Imobiliários (FIIs)
* **Título:** Dono de Imóveis sem Escritura
* **Texto:** Com FIIs, você adquire cotas de grandes empreendimentos imobiliários negociadas na Bolsa:
  - Prédios comerciais classe A, galpões logísticos e shoppings.
  - Proventos mensais isentos de Imposto de Renda para pessoa física.
  - Liquidez diária para vender quando quiser, sem placas de 'vende-se' empoeiradas.

---

### Slide 08 — A Armadilha da Rigidez
* **Título:** Imóvel Prende o Capital e os Seus Passos
* **Texto:** Uma casa própria financiada reduz drasticamente sua mobilidade:
  - Dificuldade extrema de vender rápido sem dar desconto agressivo.
  - Impossibilidade de mudar de bairro ou de cidade para aproveitar oportunidades de carreira.
* **Vantagem do Aluguel:** Liberdade para adequar sua residência a cada fase da vida.

---

### Slide 09 — O Alerta de Integridade
* **Título:** Alugar Só Funciona com Método
* **Texto:** Morar de aluguel e gastar a diferença em supérfluos não constrói riqueza.
* **A Regra de Ouro:** A estratégia só é superior se você tiver a disciplina de investir a entrada e a diferença mensal das parcelas com rigor e consistência.

---

### Slide 10 — O Que Avaliar Antes de Decidir
* **Checklist Estratégico:**
  - [ ] Quanto tempo você pretende morar na mesma cidade?
  - [ ] Qual o custo total do financiamento (CET) versus o custo da locação local?
  - [ ] Você possui disciplina para investir a diferença todos os meses?
  - [ ] Sua estabilidade de renda suporta uma dívida de 30 anos?

---

### Slide 11 — A Série Especial Imóveis
* **Título:** Curadoria e Análise Imobiliária Independente
* **Texto:** Para não tomar essa decisão no escuro, tenha acesso a quem analisa centenas de fundos e imóveis semanalmente:
  - Carteira recomendada de FIIs com foco em renda e segurança.
  - Guia completo de negociação imobiliária (compra, venda e locação).
  - Assinatura por apenas **12x de R$ 12,00** com Cláusula de Confiança de 20 dias.

---

### Slide 12 — Chamada para Ação (CTA)
* **Texto:** Antes de assinar um financiamento de três décadas, faça a conta completa.
* **Instrução:** Salve este post para consultar antes de comprar ou alugar seu próximo imóvel e comente **IMÓVEIS** para conhecer a estratégia detalhada.
"""
    },
    {
        "id": 3912,
        "item_type": "ad",
        "title": "Template de Anúncio de Resposta Direta: A Decisão Imobiliária que Custa Mais de R$ 1 Milhão em Juros",
        "description": "Roteiro de vídeo de resposta direta em 11 blocos para campanhas de Meta Ads e YouTube, focado no choque do custo do financiamento SAC e na alternativa dos FIIs.",
        "category": "Finanças Pessoais / Mercado Imobiliário",
        "tags": ["Anúncio", "Meta Ads", "YouTube Ads", "Resposta Direta", "Fique Milionário Pagando Aluguel", "FIIs", "Empiricus", "Tráfego Pago"],
        "body_text": """# Script de Anúncio de Resposta Direta: A Conta Oculta da Casa Própria

Script sequencial em 11 blocos para vídeo de tráfego pago (Meta Ads e YouTube Ads).

---

### Bloco 1 — Gancho Provocativo (0:00 - 0:15)
*(Especialista segurando duas chaves: uma chave de casa com chaveiro de banco e um smartphone com extrato de rendimentos)*  
*"Se você mora no Brasil e está planejando comprar a casa própria nos próximos meses... pare tudo o que está fazendo por 2 minutos.*  
*Essa decisão pode estar prestes a custar mais de R$ 1 milhão do seu bolso em juros bancários."*

---

### Bloco 2 — Quebra do Senso Comum (0:15 - 0:30)
*"Desde pequenos, ouvimos que pagar aluguel é jogar dinheiro fora e que financiar é investir em algo que é seu.*  
*Mas a matemática financeira prova exatamente o oposto: na maioria dos casos, quem mora de aluguel e investe a diferença constrói muito mais patrimônio do que quem assume uma dívida de 30 anos."*

---

### Bloco 3 — A Realidade do Financiamento (0:30 - 0:50)
*"Faça uma conta simples comigo:*  
*Um apartamento de R$ 500 mil exige R$ 150 mil de entrada.*  
*Os outros R$ 350 mil financiados em 30 anos vão te custar mais de R$ 900 mil em parcelas.*  
*Ou seja: você paga por dois apartamentos inteiros e só fica com um. O segundo apartamento fica de presente para o banco."*

---

### Bloco 4 — O Contraste da Locação Inteligente (0:50 - 1:10)
*"Por outro lado, o aluguel do mesmo imóvel custa menos da metade da parcela.*  
*Se você pegar os R$ 150 mil da entrada e a diferença que economiza todo mês e investir em ativos que pagam renda mensal... os juros passam a trabalhar para você, e não contra você."*

---

### Bloco 5 — O Mecanismo Revelado (1:10 - 1:30)
*"E não estou falando de arriscar seu dinheiro na Bolsa ou em promessas malucas da internet.*  
*Estou falando de Fundos Imobiliários — FIIs.*  
*Você se torna sócio dos maiores shoppings, hospitais e prédios corporativos do país, recebendo aluguéis na sua conta todo mês, sem pagar um centavo de Imposto de Renda e com liquidez para resgatar quando quiser."*

---

### Bloco 6 — Apresentação da Equipe e Autoridade (1:30 - 1:45)
*"Na Empiricus, nós criamos o Método da Multiplicação Imobiliária, liderado por especialistas como Alexandre Mastrocinque, com certificação internacional CFA, e Marcio Fenelon, referência em mercado imobiliário."*

---

### Bloco 7 — A Solução Pronta: Especial Imóveis (1:45 - 2:05)
*"Nós analisamos mais de 100 fundos imobiliários do mercado para entregar a você uma carteira pronta, mastigada, indicando exatamente onde investir para multiplicar seu patrimônio com segurança."*

---

### Bloco 8 — O Pacote Completo (2:05 - 2:25)
*"Ao assinar hoje o Especial Imóveis, você recebe:*  
*1. A série completa Fundos Imobiliários.*  
*2. A série Valor Imobiliário, com técnicas para negociar compra, venda e aluguel.*  
*3. O relatório exclusivo do Método da Multiplicação Imobiliária.*  
*4. Plantões de dúvidas e acompanhamento semanal."*

---

### Bloco 9 — Preço Ridículo (2:25 - 2:40)
*"Tudo isso, que separadamente custaria R$ 360,00, está disponível hoje por apenas **12 parcelas de R$ 12,00**.*  
*E se pagar à vista, você ainda ganha 5% de desconto adicional."*

---

### Bloco 10 — A Garantia Registrada em Cartório (2:40 - 2:55)
*"E você não corre risco algum:*  
*Temos a Cláusula de Confiança Empiricus, registrada em cartório. Você tem 20 dias para testar todo o material. Se não gostar, basta enviar um único e-mail e devolvemos 100% do seu dinheiro."*

---

### Bloco 11 — Chamada para Ação Final (2:55 - 3:10)
*"Não assuma uma dívida de 30 anos antes de conhecer essa estratégia.*  
*Toque no botão abaixo agora mesmo e destrave o Método da Multiplicação Imobiliária."*
"""
    },
    {
        "id": 3913,
        "item_type": "letter",
        "title": "Arquitetura de Oferta: O Modelo de Arbitragem Imobiliária, Pacote Especial Imóveis e Cláusula de Cartório",
        "description": "Blueprint estratégico dissecando a engenharia de copy da Carta 39: empilhamento de valor em 3 camadas, precificação de R$ 12/mês e ancoragem jurídica com garantia registrada em cartório.",
        "category": "Finanças Pessoais / Mercado Imobiliário",
        "tags": ["Oferta", "Arquitetura de Conversão", "FIIs", "Especial Imóveis", "Cláusula de Confiança", "Cartório", "Copywriting"],
        "body_text": """# Arquitetura de Conversão: O Modelo do Especial Imóveis

Estudo estrutural da engenharia de copy e proposta de valor da **Carta 39** (*Fique Milionário Pagando Aluguel*).

---

## 1. O Fluxo de Persuasão em Sete Estágios

A Carta 39 constrói sua autoridade convertendo uma escolha cotidiana e emocional em um problema de alocação de ativos:

```
[ 1. Alerta Contra o Senso Comum ]
   --> Desista da casa própria: pagar aluguel pode te deixar milionário.
         │
         ▼
[ 2. Ampliação do Público-Alvo ]
   --> Quem tem o valor total, quem só tem a entrada, quem tem imóvel parado e quem está começando.
         │
         ▼
[ 3. O Vilão Cultural & Storytelling ]
   --> O 'sonho da casa própria' como prisão de 30 anos. Caso Cláudio perde mobilidade e renda.
         │
         ▼
[ 4. Demonstração Numérica SAC ]
   --> Apartamento de R$ 500k custa R$ 1,05M financiado. Aluguel custa R$ 1.833 vs. R$ 4.029 da parcela.
         │
         ▼
[ 5. O Mecanismo Proprietário ]
   --> Método da Multiplicação Imobiliária baseado em cotas de Fundos Imobiliários (FIIs).
         │
         ▼
[ 6. As Cinco Vantagens Inerentes ]
   --> Isenção de IR para PF, risco diversificado, ganho com queda de juros, liquidez diária e potencial proporcional.
         │
         ▼
[ 7. Empilhamento Triplo & Garantia em Cartório ]
   --> Fundos Imobiliários (R$ 180) + Valor Imobiliário (R$ 180) por 12x R$ 12,00 + 20 dias com Cláusula em Cartório.
```

---

## 2. A Composição do Pacote Especial Imóveis

| Camada do Produto | Entregável Concreto | Papel Estratégico no Funil |
| :--- | :--- | :--- |
| **Pilar Tático (Ativos)** | Série *Fundos Imobiliários* (Alexandre Mastrocinque). | Responde *onde investir*: carteira recomendada com mais de 10 FIIs com dividend yield acima de 9% a.a. |
| **Pilar Estratégico (Mercado)** | Série *Valor Imobiliário* (Marcio Fenelon). | Responde *como negociar*: técnicas para vender imóveis parados, negociar aluguel barato e avaliar imóveis físicos. |
| **Guia Metodológico** | Relatório Especial *Método da Multiplicação Imobiliária*. | Entrega a ponte que conecta o dinheiro economizado no aluguel à estratégia de acumulação em FIIs. |
| **Suporte Contínuo** | Atualizações semanais e plantões de dúvidas em vídeo. | Reduz a ansiedade pós-compra e estimula o consumo continuado da tese. |

---

## 3. A Engenharia de Precificação e Ancoragem

* **Preço de Ancoragem Individual:** Cada uma das duas séries principais custa R$ 180,00 anuais se adquirida separadamente.
* **Preço do Pacote Combinado:** R$ 360,00 anuais de valor de referência percebido.
* **Preço Promocional do Especial:** **12x de R$ 12,00** (total de R$ 144,00 no parcelamento).
* **Desconto à Vista:** 5% adicional, reduzindo o valor para R$ 136,80 no pagamento único.
* **Desconto Percentual Efetivo:** Mais de 60% de desconto sobre o valor de referência das duas séries somadas.

---

## 4. A Cláusula de Confiança Registrada em Cartório

A carta utiliza um dos dispositivos de reversão de risco mais memoráveis da história do marketing direto brasileiro:
1. **Prazo Estendido de 20 Dias:** Superior aos 7 dias obrigatórios pelo Código de Defesa do Consumidor.
2. **Reversão Total:** 100% de reembolso sem perguntas ou justificativas.
3. **Chancela Jurídica:** Apresentada com o selo visual de *"Compromisso Registrado em Cartório"*.
4. **Regra de Fair Play:** Limite transparente de 3 cancelamentos por assinante em um período de 12 meses, evitando abusadores contumazes da garantia.
"""
    },
    {
        "id": 3914,
        "item_type": "script",
        "title": "Linha Editorial em 8 Pilares, Matriz de 24 Pautas e Framework de Decisão Patrimonial Responsável",
        "description": "Manual de governança editorial em 8 pilares, cronograma de 24 conteúdos multiformato e modelo de consultoria de diagnóstico imobiliário aplicável a serviços patrimoniais.",
        "category": "Finanças Pessoais / Mercado Imobiliário",
        "tags": ["Linha Editorial", "24 Pautas", "Calendário Editorial", "Consultoria Imobiliária", "Planejamento Patrimonial", "FIIs", "Content Marketing"],
        "body_text": """# Linha Editorial Estratégica em 8 Pilares & Framework de Diagnóstico

Manual de produção de conteúdo e estrutura de serviço derivado da **Carta 39** (*Fique Milionário Pagando Aluguel*).

---

## 1. Os Oito Pilares Editoriais e Matriz de 24 Pautas

### Pilar 1 — Crenças e Mitos sobre a Casa Própria
1. *Aluguel é jogar dinheiro fora? A frase que merece uma conta completa.* (Carrossel)
2. *Patrimônio não é sinônimo de escritura: o que significa ter liquidez real.* (Post reflexivo)
3. *Quando comprar um imóvel faz sentido — e quando é apenas uma armadilha emocional.* (Carrossel)

### Pilar 2 — Custo Total de Propriedade
4. *O que a prestação não mostra: os seis custos ocultos de comprar um imóvel.* (Reel)
5. *ITBI, registro, escritura e reformas: quanto custa entrar e sair de uma propriedade.* (Carrossel)
6. *Como a taxa de financiamento altera o custo total de um imóvel em 30 anos.* (Infográfico)

### Pilar 3 — Aluguel Estratégico e Mobilidade
7. *Morar de aluguel pode ser uma decisão planejada e sofisticada, não um improviso.* (Post)
8. *Uma mudança de trabalho pode transformar o custo de um financiamento.* (Reel)
9. *Checklist de negociação: como conseguir descontos reais no valor da sua locação.* (Carrossel)

### Pilar 4 — Fundamentos de Fundos Imobiliários (FIIs)
10. *O que você realmente compra quando adquire uma cota de fundo imobiliário.* (Carrossel)
11. *Rendimento distribuído não é a mesma coisa que valorização da cota.* (Reel)
12. *Tijolo, Papel ou FoFs: quais as diferenças básicas entre os tipos de FIIs.* (Carrossel)

### Pilar 5 — Riscos Reais e Desmistificação
13. *Cinco riscos que existem em fundos imobiliários e que você precisa conhecer.* (Carrossel)
14. *Ter cota negociada em Bolsa não significa liquidez infinita: entenda o spread.* (Post)
15. *O que acontece com as cotas de FIIs quando a taxa Selic sobe ou desce.* (Reel)

### Pilar 6 — Comparação, Modelagem e Simulação
16. *Como montar uma planilha comparativa de compra versus aluguel em 5 etapas.* (Carrossel)
17. *O que é custo de oportunidade em uma decisão imobiliária familiar.* (Reel)
18. *Três cenários para avaliar uma decisão imobiliária: conservador, base e otimista.* (Carrossel)

### Pilar 7 — Estudos de Caso e Bastidores da Análise
19. *Estudo de caso auditado: quando a flexibilidade do aluguel salvou o orçamento.* (Carrossel)
20. *Como a nossa equipe analisa um fundo imobiliário antes de recomendar.* (Reel / Stories)
21. *O que avaliamos além do Dividend Yield: vacância física, financeira e contratos atípicos.* (Carrossel)

### Pilar 8 — Oferta, Governança e Decisão
22. *O que você recebe no diagnóstico completo de decisão imobiliária.* (Carrossel)
23. *Para quem este serviço é indispensável — e para quem NÃO recomendamos.* (Reel)
24. *Faça a conta completa antes de assumir um compromisso de 30 anos.* (Post de conversão)

---

## 2. Framework de Diagnóstico de Decisão Imobiliária (Aplicação em Serviços)

Para consultores financeiros, planejadores patrimoniais e wealth managers, o conceito da Carta 39 se traduz em um **serviço consultivo de alto valor**:

| Etapa do Serviço | Entregável Concreto | Ferramenta Utilizada |
| :--- | :--- | :--- |
| **1. Coleta de Premissas** | Mapeamento de orçamento familiar, horizonte de permanência e capacidade de aporte. | Questionário de Perfil e Diagnóstico Patrimonial. |
| **2. Auditoria Imobiliária** | Levantamento do custo de compra (preço, CET, ITBI, cartório, taxa condominial, IPTU e depreciação) vs. locação equivalente. | Calculadora de Custo Total de Posse. |
| **3. Modelagem de Cenários** | Projeção comparativa em 5, 10 e 20 anos com 3 cenários de retorno líquido de investimentos. | Planilha de Arbitragem Financeira (SAC vs. Carteira de Renda). |
| **4. Relatório Executivo** | Documento consolidado com parecer técnico independente e recomendação fundamentada. | Dossiê de Tomada de Decisão Imobiliária. |
| **5. Sessão de Alinhamento** | Reunião estratégica de 90 minutos para apresentação dos números à família. | Apresentação Executiva em Slides. |

---

## 3. Checklist Ético de Integridade para Campanhas Imobiliárias

- [x] O material explicita todas as taxas, prazos e custos do financiamento utilizado na comparação.
- [x] A simulação considera despesas adicionais da compra (ITBI, escritura, IPTU, condomínio e reformas).
- [x] O retorno dos investimentos em FIIs é apresentado com premissas conservadoras e acompanhado de cenários de estresse.
- [x] A comunicação separa explicitamente proventos distribuídos de valorização patrimonial de cotas.
- [x] A disciplina necessária para investir a diferença mensal é enfatizada como condição indispensável para o sucesso da estratégia.
- [x] A política de garantia e cancelamento possui regras claras, acessíveis e prazos documentados.
"""
    }
]

for d in derivatives:
    cur.execute("DELETE FROM library_items WHERE id = %s;", (d['id'],))
    d_meta = {
        "parent_item_id": 3547,
        "study_id": 68,
        "source_file": "9. Fique milionário pagando aluguel.pdf",
        "author": "Marcio Fenelon & Alexandre Mastrocinque / Empiricus",
        "original_author": "Marcio Fenelon & Alexandre Mastrocinque / Empiricus",
        "niche": "Finanças Pessoais / Mercado Imobiliário / FIIs",
        "product_type": "Ativo Derivado de Copywriting",
        "derivative_format": d['item_type'],
        "letter_number": 39,
        "study_number": 66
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
        "Marcio Fenelon & Alexandre Mastrocinque / Empiricus",
        d['item_type'],
        d['body_text'].strip(),
        json.dumps(d['tags']),
        json.dumps(d_meta)
    ))
    print(f"Inserted derivative {d['id']} ({d['item_type']}): {d['title'][:45]}...")

conn.commit()
cur.close()
conn.close()

print("\nAll Database Operations for Study 66 (Carta 39) Completed Successfully!")
