import os
import json
import psycopg2
from dotenv import load_dotenv

load_dotenv()
db_url = os.environ.get('DATABASE_URL')

# 1. Read clean text of Carta 32
with open('scratch/carta_32_clean.txt', 'r', encoding='utf-8') as f:
    text = f.read()

mod1_pos = text.find("MÓDULO 1\nTranscrição integral traduzida")
mod2_pos = text.find("MÓDULO 2\nDebriefing estratégico e auditoria crítica")
mod3_pos = text.find("MÓDULO 3\nExtração e aplicação prática")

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

# 2. Update library_items ID 3545
primary_title = "Crisis Education: The 4-Foot Farm Blueprint — Independência Alimentar em 4x4 Pés (Sam McCoy)"
primary_desc = (
    "Campanha histórica clássica do nicho de sobrevivencialismo e autossuficiência (7 páginas, VSL transcrita) assinada por Sam McCoy (Austin, Texas). "
    "A peça utiliza a ansiedade diante da inflação de alimentos (+73,9%), a desconfiança de grandes corporações (Monsanto/transgênicos) e o medo de "
    "restrições governamentais para vender um produto front-end de baixo custo (US$ 7): o 'Four Foot Farm Blueprint' (Guia da Horta 4x4 Pés). "
    "O mecanismo central transforma a aspiração abstrata de 'autonomia alimentar' em uma unidade física específica e alcançável (um canteiro de 4x4 pés, "
    "aprox. 1,49 m², capaz de gerar 100+ libras de alimentos), acompanhado pelo bônus de conservas ('Pro Canner’s Guide') e uma garantia agressiva de devolução do dobro do dinheiro (US$ 14)."
)

primary_tags = [
    "Crisis Education",
    "Sam McCoy",
    "4ft Farm",
    "Horta 4x4",
    "Sobrevivencialismo",
    "Independência Alimentar",
    "Autossuficiência",
    "Front-End US$ 7",
    "Garantia em Dobro",
    "Copywriting",
    "Direct Response"
]

primary_metadata = {
    "study_id": 63,
    "source_file": "Crisis Education 4ft-Farm.pdf",
    "pages": 7,
    "product": "The Four Foot Farm Blueprint",
    "expert": "Sam McCoy",
    "original_author": "Sam McCoy / Crisis Education",
    "niche": "Sobrevivencialismo / Jardinagem / Independência Alimentar",
    "category": "Carta de Vendas",
    "item_type": "letter",
    "awareness_level": "Problem / Solution Aware",
    "framework": "Systemic Threat-Concrete Unit-10 Tricks-Low Ticket Front End-Double Guarantee",
    "primary_emotion": "Medo de Escassez / Desejo de Autonomia / Alívio Prático",
    "big_idea": "Você não precisa de uma fazenda, de dinheiro ou de força física para garantir alimentos saudáveis para a sua família: com um canteiro compacto de apenas 4 por 4 pés e técnicas de plantio vertical, você recupera sua independência alimentar mesmo morando em um apartamento minúsculo.",
    "unique_mechanism": "The 4-Foot Farm Blueprint (Sistema 4x4 Pés) — Método condensado de cultivo alimentar intensivo em 16 pés quadrados (1,49 m²), combinando técnicas ancestrais e botânica vertical (Patrick Blanc) com manejo sem escavação pesada.",
    "hook": "O que você está prestes a ouvir vai irritar pessoas muito poderosas / Recupere sua independência alimentar em um espaço de 4x4 pés por uma fração do preço.",
    "pricing": {
        "entry_fee": "US$ 7,00",
        "regular_price": "US$ 27,00",
        "member_price": "US$ 17,00",
        "comparison": "O preço de um lanche no McDonald's"
    },
    "guarantee": "Devolução de 100% dos US$ 7 se não gostar, e devolução do DOBRO (US$ 14) se aplicar o método e não obtiver bons resultados.",
    "deliverables": [
        "Guia digital The Four Foot Farm Blueprint (40 páginas)",
        "Bônus Pro Canner’s Quick Start Guide (manual de conservas)",
        "Acesso imediato para download"
    ]
}

cur.execute("""
    UPDATE library_items
    SET title = %s,
        description = %s,
        body_text = %s,
        category = 'Carta de Vendas',
        tags = %s,
        original_author = 'Sam McCoy / Crisis Education',
        item_type = 'letter',
        is_active = TRUE,
        updated_at = NOW(),
        metadata_json = %s
    WHERE id = 3545;
""", (
    primary_title,
    primary_desc,
    mod1_text,
    json.dumps(primary_tags, ensure_ascii=False),
    json.dumps(primary_metadata, ensure_ascii=False)
))
print("Updated library_items ID 3545 successfully!")

# 3. Insert Study ID 63
study_title = "Estudo 60 — Crisis Education: The 4-Foot Farm Blueprint — Unidade de Ação Concreta, Narrativa de Crise, Front-End de US$ 7 e Garantia em Dobro"

key_takeaways = [
    "Unidade de Ação Concreta (4x4 Pés): Em vez de prometer 'autossuficiência genérica', a cópia ancora a promessa em uma medida física exata (16 pés quadrados / 1,49 m²), tornando a execução visual e realizável até em apartamentos.",
    "Construção de Narrativa de Ameaça e Inimigo Comum: A peça mobiliza a desconfiança em grandes monopólios agrícolas (Monsanto) e no governo para transformar a compra de um guia de horta em um ato de resistência e proteção familiar.",
    "Estratégia de Produto de Entrada (Tripwire / Front-End de US$ 7): O preço extremamente baixo ancorado contra US$ 27 serve para quebrar qualquer atrito de compra e qualificar o cliente como comprador ativo no funil.",
    "Bônus Complementar de Extensão da Jornada: O 'Pro Canner's Guide' resolve o problema imediato subsequente à colheita (como armazenar a comida por anos sem estragar), aumentando o valor percebido sem custo adicional.",
    "Garantia em Duas Camadas com Devolução do Dobro: Oferecer pagar US$ 14 se o comprador aplicar o método e não colher cria uma assimetria psicológica poderosa, transferindo o ônus do risco inteiramente para o vendedor."
]

actionable_steps = [
    "Transformar Desejos Abstratos em Unidades Físicas Específicas: Substitua termos vagos como 'organize sua vida' ou 'produza sua comida' por unidades tangíveis (ex: 'o método do canteiro de 1,5 metro' ou 'o plano de 15 minutos').",
    "Construir Ofertas de Entrada de Menos de 10 Dólares / Reais: Utilize infoprodutos objetivos e condensados (30-50 páginas) como ímãs de clientes pagantes para posterior monetização no back-end.",
    "Adicionar Bônus Funcionais que Resolvem a Etapa Seguinte: Sempre inclua um recurso que atenda à consequência direta do sucesso do produto principal (ex: se o produto ensina a atrair leads, o bônus ensina a fechar a venda).",
    "Auditar Afirmações Médicas, Científicas e Legais: Não reproduza alegações conspiratórias ou estudos não conclusivos (como ratos transgênicos ou proibições de hortas) para não comprometer a autoridade ética e a longevidade da marca.",
    "Definir Critérios Objetivos para Garantias Condicionais: Se oferecer devolução em dobro ou garantias baseadas em esforço, especifique prazos, checklist de execução e formato de comprovação para evitar disputas ambíguas.",
    "Utilizar a Técnica da Curadoria Ética Condensada: Posicione o produto como o resultado de centenas de horas de pesquisa e testes que filtram a teoria inútil e entregam apenas o atalho prático."
]

framework_breakdown = {
    "hook": "O que você está prestes a ouvir vai irritar pessoas muito poderosas / Recupere sua independência alimentar em 4x4 pés.",
    "villain": "Grandes corporações agroquímicas, milho transgênico, alimentos cancerígenos e governo com restrições à autossuficiência.",
    "concrete_mechanism": "Horta compacta 4x4 pés (1,49 m²) gerando 100+ libras de alimentos sem necessidade de quintal grande ou força física.",
    "ten_tricks": "10 técnicas curiosas (comida preguiçosa, sementes grátis, botânico francês Patrick Blanc, empilhamento de caules, adaptação para idosos, clima frio).",
    "pricing_tripwire": "US$ 7 (desconto sobre US$ 27) comparado ao preço de um lanche no McDonald's.",
    "bribe_bonus": "Pro Canner's Quick Start Guide (como conservar alimentos por anos).",
    "double_guarantee": "Reembolso total incondicional + Reembolso em dobro se aplicar e não funcionar."
}

target_niches = [
    "Negócios de Jardinagem Doméstica, Permacultura, Hortas Urbanas e Agricultura Familiar",
    "Comunidades de Sobrevivencialismo, Autossuficiência, Vida Off-Grid e Preppers",
    "Cursos de Culinária Caseira, Conservação de Alimentos, Fermentação e Desidratação",
    "Infoprodutos de Entrada (Tripwires / Front-Ends de US$ 7 a US$ 10) em Nichos de DIY e Práticas Domésticas",
    "Programas de Saúde Natural, Alimentação Limpa e Desintoxicação de Alimentos Ultraprocessados"
]

study_metadata = {
    "study_number": 60,
    "letter_number": 32,
    "library_item_id": 3545,
    "author": "Sam McCoy / Crisis Education",
    "product": "The Four Foot Farm Blueprint",
    "pages": 7,
    "framework": "Low-Ticket Front-End & Concrete Solution Unit",
    "source_pdf": "Crisis Education 4ft-Farm.pdf"
}

cur.execute("DELETE FROM library_item_studies WHERE id = 63;")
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
    63,
    3545,
    study_title,
    mod2_text,
    mod3_text,
    json.dumps(key_takeaways, ensure_ascii=False),
    json.dumps(actionable_steps, ensure_ascii=False),
    json.dumps(framework_breakdown, ensure_ascii=False),
    json.dumps(target_niches, ensure_ascii=False),
    json.dumps(study_metadata, ensure_ascii=False)
))
print("Inserted library_item_studies ID 63 successfully!")

# 4. Insert 5 Derivatives (IDs 3885..3889)
cur.execute("DELETE FROM library_items WHERE id BETWEEN 3885 AND 3889;")

# Derivado 1: Hook (3885)
hook_body = """# GANCHOS & LINHAS ARGUMENTATIVAS: O ESPAÇO OCULTO, O COMEÇO POSSÍVEL E A AUTONOMIA GRADUAL
**Item Derivado de Estudo — Estudo 60 / Carta 32 (Sam McCoy / Crisis Education 4ft-Farm)**
*Diretrizes e Variações de Abertura Persuasiva para Tráfego Direto, Reels/TikTok e E-mails de Aquisição*

---

### VISÃO GERAL DO FRAMEWORK
A Carta 32 ensina como transformar uma aspiração ampla e emocionalmente pesada (**independência alimentar / autossuficiência familiar**) em uma **unidade de ação minúscula, mensurável e imediata** (um quadrado de 4 por 4 pés / 1,49 m²). O segredo da conversão está em remover todas as desculpas do cliente (espaço pequeno, falta de força física, orçamento apertado, falta de experiência) e ancorar a decisão em um preço simbólico (US$ 7 / menos que uma refeição rápida). Os ganchos abaixo adaptam esses princípios com responsabilidade e alto impacto.

---

### GANCHO 1 — O Espaço Que Você Já Tem (Potencial Oculto)
- **Headline / Hook:** *"E se aquele pequeno canto esquecido do seu quintal, da varanda ou do pátio pudesse colocar na sua mesa mais de 45 quilos de alimentos frescos e livres de agrotóxicos ao longo do ano?"*
- **Mecanismo Subjacente:** Revelação de um ativo oculto que o prospect já possui sem perceber, eliminando a barreira de ter que se mudar para o campo.
- **Nível de Consciência:** Consciência de Problema (Problem Aware).
- **Emoção Primária:** Esperança, curiosidade prática e surpresa pelo aproveitamento de espaço.
- **Aplicação Prática:** Hortas urbanas, cursos de jardinagem compacta, permacultura em apartamentos e vida sustentável.
- **Variação para Redes Sociais:** *"Você não precisa de um sítio de 10 hectares para comer comida de verdade. Um único canteiro de 1,5 metro por 1,5 metro é suficiente para colher tomates, feijões, batatas e ervas todo mês. Veja o método exato de organização vertical."*

---

### GANCHO 2 — O Começo Possível (Quebra Radical de Barreira)
- **Headline / Hook:** *"A maioria das pessoas desiste de plantar a própria comida porque acha que precisa passar horas cavando com a pá, ter força física de agricultor e gastar fortunas em ferramentas. Mas e se a ciência moderna permitisse fazer tudo isso sem levantar uma única pá?"*
- **Mecanismo Subjacente:** Desconstrução do trabalho braçal pesado; apresentação do método 'comida preguiçosa' e manejo de baixa manutenção.
- **Nível de Consciência:** Consciência de Solução (Solution Aware).
- **Emoção Primária:** Alívio imediato do cansaço antecipado e inclusão de pessoas idosas ou com mobilidade reduzida.
- **Aplicação Prática:** Produtos de faça-você-mesmo (DIY), jardinagem ergonômica e manuais para aposentados.

---

### GANCHO 3 — Da Horta à Despensa (A Jornada Completa)
- **Headline / Hook:** *"Saber colher é apenas 50% da verdadeira autonomia alimentar. O que você faz quando todos os seus tomates e legumes amadurecem na mesma semana e você não tem como consumir tudo antes de estragar?"*
- **Mecanismo Subjacente:** Antecipação do próximo problema lógico e introdução da necessidade do método de conservas caseiras de longa duração.
- **Nível de Consciência:** Consciência de Problema / Solução.
- **Emoção Primária:** Previdência, senso de economia doméstica e proteção contra desperdício.
- **Aplicação Prática:** Cursos de conservas artesanais, desidratação de alimentos e sobrevivencialismo doméstico.

---

### GANCHO 4 — Menos Improviso, Mais Geometria
- **Headline / Hook:** *"Plantar sementes aleatoriamente em um vaso e torcer para dar certo é a forma mais rápida de perder tempo e dinheiro. Uma horta de alta produtividade funciona exatamente como um tabuleiro: cada planta tem um vizinho certo que ajuda ela a crescer mais rápido."*
- **Mecanismo Subjacente:** Metáfora do tabuleiro / 'empilhamento de caules' (consórcio de plantas cooperativas).
- **Nível de Consciência:** Consciência de Produto.
- **Emoção Primária:** Desejo de método científico e aversão à tentativa e erro frustrante.
- **Aplicação Prática:** Manuais de cultivo consorciado, e-books de agricultura regenerativa e guias passo a passo.

---

### GANCHO 5 — O Preço de Um Lanche Rápido (A Decisão Óbvia)
- **Headline / Hook:** *"Deixe de comprar um único hambúrguer na lanchonete esta semana e você terá em mãos o manual completo para nunca mais depender dos preços abusivos do supermercado para ter verduras frescas em casa."*
- **Mecanismo Subjacente:** Comparação de custo de oportunidade com uma despesa fútil e prejudicial à saúde, reduzindo a fricção a zero.
- **Nível de Consciência:** Mais Consciente (Most Aware).
- **Emoção Primária:** Racionalidade econômica e sensação de decisão inteligente e sem risco."""

# Derivado 2: Carousel (3886)
carousel_body = """# CARROSSEL ESTRATÉGICO DE 12 SLIDES: VOCÊ NÃO PRECISA DE UMA FAZENDA PARA TER SUA PRÓPRIA HORTA
**Item Derivado de Estudo — Estudo 60 / Carta 32 (Sam McCoy / Crisis Education 4ft-Farm)**
*Roteiro Visual Completo para Redes Sociais (Instagram / LinkedIn / Threads)*

---

### SLIDE 1 — CAPA (Gancho Visual & Quebra de Padrão)
- **Texto Principal:** Você realmente precisa de um sítio para cultivar seus próprios alimentos?
- **Subtítulo:** Como um quadrado de apenas 1,5 metro por 1,5 metro pode abastecer sua mesa de legumes e verduras o ano todo.
- **Elemento Visual:** Foto aérea elegante de um canteiro quadrado de madeira de 4x4 pés, perfeitamente dividido em grade de 16 nichos verdes e viçosos, no pátio de uma casa de cidade.

---

### SLIDE 2 — O MITO DO ESPAÇO GIGANTE
- **Texto Principal:** 'Eu adoraria plantar minha comida, mas não tenho quintal.'
- **Corpo:** Essa é a desculpa mais comum. Fomos ensinados que agricultura exige hectares de terra, trator e adubo químico. Mas a botânica moderna provou que o segredo não é a extensão da terra: é a densidade e a organização vertical.
- **Elemento Visual:** Imagem de uma cerca com vasos verticais e canteiro suspenso ao lado de um prédio residencial.

---

### SLIDE 3 — O CONCEITO 4X4 (A Geometria Perfeita)
- **Texto Principal:** 4 por 4 pés: exatamente 16 pés quadrados (1,49 m²).
- **Corpo:** Essa medida não é aleatória. Ela permite que qualquer pessoa alcance o centro do canteiro pelos dois lados sem precisar pisar na terra e compactar o solo. Zero esforço desnecessário.
- **Elemento Visual:** Ilustração técnica isométrica com medidas de 1,20m x 1,20m (4ft) e divisão em grade quadriculada.

---

### SLIDE 4 — A TÉCNICA DO EMPILHAMENTO DE CAULES
- **Texto Principal:** Faça as plantas trabalharem em equipe.
- **Corpo:** Em vez de espalhar tudo, você consorcia espécies: plantas que crescem para cima (como feijões ou tomates) criam sombra amena para plantas rasteiras (como alfaces e espinafres), enquanto raízes (como cenouras) ocupam o subsolo.
- **Elemento Visual:** Diagrama em corte lateral mostrando três camadas de plantas ocupando o mesmo nicho em harmonia.

---

### SLIDE 5 — ADEUS TRABALHO PESADO: CULTIVO SEM PÁ
- **Texto Principal:** Você não precisa de força física de lavrador.
- **Corpo:** Com canteiros elevados e cobertura orgânica inteligente do solo, a terra permanece fofa, úmida e sem ervas daninhas. Você planta, rega e colhe com as mãos, sem dores na coluna e sem precisar capinar.
- **Elemento Visual:** Mãos calmas colhendo uma cenoura limpa em solo solto e fértil sem esforço.

---

### SLIDE 6 — O QUE CABE EM UM QUADRADO 4X4?
- **Texto Principal:** A colheita acumulada vai surpreender você:
- **Corpo:**
  • Tomates cereja e pimentões nas treliças de fundo;
  • Batatas-doces e cenouras no estrato subterrâneo;
  • Feijão-de-corda ou ervilhas escalando estacas;
  • Alfaces, rúculas, manjericão e alecrim nas bordas.
- **Elemento Visual:** Cesta rústica transbordando de vegetais frescos e coloridos colhidos no mesmo dia.

---

### SLIDE 7 — O SEGREDO DO CLIMA EXTREMO
- **Texto Principal:** E se na sua região fizer muito frio ou muito calor?
- **Corpo:** A vantagem de um canteiro compacto é que ele é fácil de proteger. Uma cobertura plástica leve em formato de cúpula cria uma mini-estufa para o inverno; uma tela de sombreamento protege contra o sol escaldante do verão.
- **Elemento Visual:** Mini-estufa arqueada de fácil encaixe protegendo o canteiro contra geada.

---

### SLIDE 8 — O PASSO SEGUINTE: A DESPENSA PERFEITA
- **Texto Principal:** O que fazer quando a horta produzir mais do que você come?
- **Corpo:** Colher é maravilhoso, mas o desperdício é um perigo. Técnicas simples de conservas em potes de vidro e desidratação caseira garantem que você tenha temperos e legumes nutritivos guardados por meses ou até anos.
- **Elemento Visual:** Prateleira de despensa organizada com potes de vidro de conservas caseiras coloridas.

---

### SLIDE 9 — UM GUIA DIRETO AO PONTO, SEM ENROLAÇÃO
- **Texto Principal:** 40 páginas com o que realmente funciona.
- **Corpo:** Nada de história da botânica de 500 páginas. O manual 'The Four Foot Farm Blueprint' foi desenhado para ser lido em 20 minutos e colocado em prática em um único fim de semana.
- **Elemento Visual:** Mockup digital do guia em um tablet posicionado ao lado de um canteiro real.

---

### SLIDE 10 — O BÔNUS: MANUAL RÁPIDO DE CONSERVAS
- **Texto Principal:** Aprenda a armazenar sua colheita como um profissional.
- **Corpo:** Receba gratuitamente o 'Guia do Especialista em Conservas', com o passo a passo para esterilização, preparo de salmouras e guarda segura de alimentos de longo prazo.
- **Elemento Visual:** Capa digital do bônus 'Pro Canner's Guide' com selo de incluso.

---

### SLIDE 11 — A GARANTIA EM DOBRO (RISCO ZERO)
- **Texto Principal:** O compromisso mais audacioso que você já viu:
- **Corpo:**
  1. Se não gostar do material, peça seus US$ 7 de volta a qualquer momento.
  2. Se você aplicar o método e a sua horta não produzir bem, nós pagamos o DOBRO (US$ 14) pelo seu tempo.
- **Elemento Visual:** Selo dourado de garantia de 100% de satisfação e reembolso em dobro.

---

### SLIDE 12 — CTA & FECHAMENTO
- **Texto Principal:** Comece pelo espaço que você já tem em casa hoje mesmo.
- **Corpo:** Clique no link da bio e baixe o Guia da Horta 4x4 Pés com o bônus de conservas por apenas US$ 7 (preço de um lanche).
- **Elemento Visual:** Botão de chamada para ação com seta indicativa para a bio."""

# Derivado 3: Ad (3887)
ad_body = """# TEMPLATE DE ANÚNCIO DE RESPOSTA DIRETA: DA VARANDA À MESA — A HORTA PRÁTICA DE 4X4 PÉS
**Item Derivado de Estudo — Estudo 60 / Carta 32 (Sam McCoy / Crisis Education 4ft-Farm)**
*Copy Completa de Alta Conversão para Tráfego Pago (Meta Ads / YouTube / Google Discovery)*

---

### FICHA TÉCNICA DO ANÚNCIO
- **Formato:** Copy de Entrada para Feed e Roteiro de Vídeo Curto para Produto Front-End (Tripwire de US$ 7 / R$ 37)
- **Objetivo:** Venda Imediata de Livro Digital com Download Instantâneo (The Four Foot Farm Blueprint)
- **Público-Alvo:** Homens e mulheres de 28 a 70 anos interessados em alimentação saudável, redução de custos de supermercado, jardinagem urbana, vida simples e autossuficiência
- **Ângulo Central:** Como um espaço minúsculo de 1,5m x 1,5m pode produzir comida fresca o ano todo sem exigir esforço físico pesado

---

### COPY DO ANÚNCIO (TEXTO PRINCIPAL)

**Headline do Feed:** Você tem um espaço de 1,5m livre em casa? Ele pode colocar mais de 45 kg de comida fresca na sua mesa.

Dê uma olhada no seu último extrato do supermercado.

O preço dos alimentos frescos, legumes e verduras parece subir a cada semana. E para piorar, o que você compra na maioria das gôndolas passou por semanas de transporte e está carregado de agrotóxicos e conservantes químicos.

Muita gente sonha em produzir os próprios alimentos em casa para fugir dessa dependência...

Mas logo desiste pensando:
*“Eu moro em apartamento.”*
*“Meu quintal é minúsculo.”*
*“Eu não tenho força física nem tempo para ficar capinando a terra.”*

Se você já pensou assim, você precisa conhecer o **Método da Horta 4x4 Pés**.

Desenvolvido a partir de técnicas de botânica vertical e consórcio inteligente de plantas, esse método permite montar uma horta de altíssima produtividade em um espaço de apenas **1,5 metro por 1,5 metro** (16 pés quadrados).

É um canteiro compacto que cabe em qualquer varanda, pátio ou pequeno canto de quintal.

**O que torna o sistema tão diferente de uma horta comum?**

✓ **Sem escavação pesada:** Você não precisa levantar pás ou machucar as costas; a terra permanece solta e manejável com as mãos.
✓ **Plantio em camadas (empilhamento de caules):** Plantas verticais criam sombra benéfica para folhas rasteiras, enquanto raízes ocupam o solo em harmonia.
✓ **Proteção climática simples:** Por ser compacto, você protege facilmente seu canteiro contra o calor escaldante ou geadas de inverno.
✓ **Economia real:** Produza tomates, feijões, batatas-doces, ervilhas, temperos e saladas frescas por uma fração do preço da feira.

Nós reunimos todo o projeto passo a passo — com diagramas de plantio, lista de espécies e roteiro de manutenção — no guia digital **The Four Foot Farm Blueprint** (Guia da Horta 4x4 Pés).

São apenas 40 páginas práticas. Sem enrolação teórica. Você lê em 20 minutos e monta sua horta em um único fim de semana.

E comprando hoje, você ainda leva de bônus o **Guia Rápido do Especialista em Conservas**, ensinando como guardar e armazenar o excedente da sua colheita para durar meses com total segurança.

O valor normal deste material é de US$ 27.

Mas nesta página especial, você pode baixar o guia completo com o bônus por **APENAS US$ 7,00** (menos que o valor de um lanche de fast-food).

E o seu risco é rigorosamente ZERO:
Se você ler o guia e achar que ele não foi útil, nós devolvemos seus US$ 7 na hora.
E mais: se você aplicar o método e a sua horta não produzir bem, nós devolvemos o **DOBRO do seu dinheiro (US$ 14)** direto na sua conta.

Você não tem nada a perder e uma colheita inteira de comida de verdade a ganhar.

👉 **Clique no botão abaixo e garanta o seu Guia da Horta 4x4 Pés por apenas US$ 7 agora mesmo!**

---
**CTA do Botão:** [Quero Baixar o Guia da Horta 4x4 — US$ 7]"""

# Derivado 4: Letter (3888)
letter_body = """# ARQUITETURA DE CARTA DE VENDAS FRONT-END DE US$ 7 BASEADA EM UNIDADE CONCRETA E GARANTIA EM DOBRO
**Item Derivado de Estudo — Estudo 60 / Carta 32 (Sam McCoy / Crisis Education 4ft-Farm)**
*Framework Completo de Copywriting para Venda de Produtos Tripwire / Front-Ends de Baixo Custo e Alta Escala*

---

### ESTRUTURA SECCIONAL DA CARTA (13 BLOCOS ESTRATÉGICOS)

#### BLOCO 1: O ALERTA DE CURIOSIDADE E SEGREDOS REVELADOS
- **Gancho de Abertura:** Advertência inicial de choque (*"O que você vai ouvir certamente vai irritar pessoas poderosas / Este vídeo pode sair do ar"*).
- **A Grande Revelação Temporal:** Promessa de entregar em poucos minutos um método legal e prático para obter alimentos saudáveis por uma fração do custo de mercado.

#### BLOCO 2: A CRIAÇÃO DO INIMIGO EXTERNO E DA AMEAÇA SISTÊMICA
- Introdução de temas de indignação pública: a perda da autonomia individual, leis absurdas e dependência obrigatória das grandes cadeias industriais de suprimento.
- Apelo à proteção familiar: a constatação de que quem não controla o que come está à mercê de decisões corporativas distantes.

#### BLOCO 3: A INTRODUÇÃO DA TENSÃO ECONÔMICA (A INFLAÇÃO DE ALIMENTOS)
- Uso de dados de choque: custos de alimentos subindo ano após ano, escassez localizada e instabilidade social global.
- A conclusão inevitável: a comida tem poder estratégico superior a armas ou petróleo para a sobrevivência diária.

#### BLOCO 4: A APRESENTAÇÃO DO PERSONAGEM NARRATIVO
- Sam McCoy se apresenta como um cidadão comum de Austin, Texas, cansado de depender de alimentos caros e de baixa qualidade nos supermercados.
- Construção de empatia e identificação horizontal com o leitor comum.

#### BLOCO 5: A INTRODUÇÃO DO MECANISMO DA UNIDADE FÍSICA (A HORTA 4X4 PÉS)
- Transição da ideia genérica de 'viver da terra' para a unidade de ação prática: um espaço de 4 por 4 pés (16 pés quadrados / 1,49 m²).
- Desconstrução da barreira de espaço: o método funciona mesmo em apartamentos minúsculos, varandas ou pátios cimentados.

#### BLOCO 6: O CATÁLOGO DE CURIOSIDADE (OS 10 TRUQUES PROMETIDOS)
Apresentação em lista rápida de fascinações e benefícios que atiçam o desejo de ler o manual:
1. Mais de 100 libras de comida colhida em 16 pés quadrados;
2. A verdade sobre sementes grátis e multiplicação de mudas;
3. Como cultivar sua horta de maneira discreta e protegida;
4. O truque da 'comida preguiçosa' sem precisar levantar pás;
5. Como economizar centenas de dólares e até lucrar com excedentes;
6. Métodos de cultivo adaptados para climas frios e extremos;
7. O 'empilhamento de caules' (consórcio vertical de plantas);
8. O manejo adaptado para pessoas com mais de 70 anos e pouca mobilidade;
9. A técnica do botânico francês Patrick Blanc aplicada a vegetais comestíveis;
10. Os três nutrientes essenciais sem os quais nenhuma planta se desenvolve.

#### BLOCO 7: O POSICIONAMENTO DA CURADORIA CONDENSADA
- A revelação honesta: *"Você poderia passar 200 horas lendo dezenas de livros pesados e errando no campo, ou pode pegar este resumo de 40 páginas que filtra a teoria e entrega apenas o plano de ação de 20 minutos"*.
- Valorizar a síntese em vez da quantidade de páginas.

#### BLOCO 8: A ANCORAGEM DE PREÇO E A OFERTA TRIPWIRE
- Ancoragem em degraus:
  • Preço de varejo regular: US$ 27;
  • Preço com desconto de membros: US$ 17;
  • Preço especial de ação imediata: **US$ 7,00**.
- Comparação de valor: o preço de um único lanche rápido no McDonald's.

#### BLOCO 9: AS TRÊS JUSTIFICATIVAS DO PREÇO BAIXO
Explicação psicológica para desarmar a desconfiança de preço baixo:
1. Permite que qualquer pessoa acerte as contas da casa sem sofrimento;
2. Filtra quem tem compromisso real de colocar o plano em prática;
3. O boca a boca dos clientes satisfeitos reduz os custos de publicidade.

#### BLOCO 10: O BÔNUS FUNCIONAL COMPLEMENTAR
- Inclusão do **Guia Rápido do Especialista em Conservas** (*Pro Canner’s Quick Start Guide*).
- Fechamento da cadeia de valor: produzir o alimento na horta e conservá-lo na despensa por anos.

#### BLOCO 11: A GARANTIA AUDACIOSA EM DUAS CAMADAS (DEVOLUÇÃO EM DOBRO)
- **Camada 1:** Devolução de 100% dos US$ 7 se não achar o melhor investimento já feito.
- **Camada 2:** Devolução de **US$ 14 (o dobro do dinheiro)** se o comprador seguir os passos do método e não obtiver uma boa colheita.
- Inversão absoluta de risco: o cliente é pago pelo próprio autor caso o sistema falhe.

#### BLOCO 12: O GATILHO DE URGÊNCIA TEMPORAL
- Cronômetro verbal de 6 minutos e aviso de encerramento iminente para estimular o clique por impulso lógico.

#### BLOCO 13: CALL TO ACTION DIRETO E FECHAMENTO
- Botão chamativo de 'Adicionar ao Carrinho', entrega digital instantânea e aviso sobre a facilidade de evitar erros graves com o apoio do manual."""

# Derivado 5: Script (3889)
script_body = """# LINHA EDITORIAL EM 8 PILARES, MATRIZ DE 24 PAUTAS E ROTEIRO AUDIOVISUAL 4FT-FARM
**Item Derivado de Estudo — Estudo 60 / Carta 32 (Sam McCoy / Crisis Education 4ft-Farm)**
*Planejamento Editorial de 24 Dias Úteis e Roteiro de Vídeo para Conversão Front-End (Tripwire)*

---

## PARTE 1 — MATRIZ EDITORIAL DE 24 DIAS ÚTEIS (8 PILARES ESTRATÉGICOS)

| Dia | Pilar Editorial | Pauta & Tema Específico | Formato Recomendado | Objetivo Estratégico |
| :---: | :--- | :--- | :--- | :--- |
| **01** | 1. Começar Pequeno | O quadrado de 1,5m: como medir seu espaço e começar sem quintal | Carrossel Visual | Eliminar a objeção de falta de espaço |
| **02** | 1. Começar Pequeno | Os 5 erros mais caros de quem tenta montar uma horta pela primeira vez | Reel / Shorts Rápido | Gerar identificação e autoridade |
| **03** | 1. Começar Pequeno | Por que vasos redondos isolados desperdiçam mais espaço do que um canteiro | Comparativo Gráfico | Introduzir o conceito de canteiro integrado |
| **04** | 2. Planejamento do Espaço | Como rastrear a luz solar da sua casa em 3 horários do dia | Tutorial Prático | Ensinar leitura de insolação |
| **05** | 2. Planejamento do Espaço | Canteiro elevado vs. Plantio no chão: qual a melhor escolha para a sua coluna? | Post de Benefício Ergonômico | Atrair público maduro e idosos |
| **06** | 2. Planejamento do Espaço | A profundidade ideal do solo: por que 20 a 30 cm bastam para quase tudo | Infográfico Técnico | Desmistificar a necessidade de terra profunda |
| **07** | 3. Escolha de Culturas | As 3 hortaliças mais fáceis do mundo que brotam em qualquer lugar | Carrossel de Espécies | Gerar vitória rápida para o iniciante |
| **08** | 3. Escolha de Culturas | Colheita contínua: como colher as folhas de fora sem matar o pé de alface | Demonstração em Vídeo | Ensinar técnica de rendimento infinito |
| **09** | 3. Escolha de Culturas | Ervas aromáticas que funcionam como repelente natural contra insetos | Post de Manejo Orgânico | Ensinar controle biológico de pragas |
| **10** | 4. Cultivo Sem Pá | A técnica da cobertura morta: como manter a terra úmida sem regar todo dia | Vídeo de Passo a Passo | Reduzir a rotina de manutenção |
| **11** | 4. Cultivo Sem Pá | Por que você nunca deve revirar a terra com a enxada em uma horta compacta | Post Quebra de Crença | Ensinar preservação da microbiota |
| **12** | 4. Cultivo Sem Pá | Sistema de rega por gotejamento caseiro usando garrafas reutilizadas | Dica de Baixo Custo | Provar que não precisa gastar dinheiro |
| **13** | 5. Clima e Extremos | Como fazer uma cúpula térmica de PVC para colher verduras até na geada | Mini-Projeto DIY | Superar a barreira de inverno |
| **14** | 5. Clima e Extremos | Protegendo suas plantas do sol de 40 graus: o truque da tela sombrite | Post de Manejo Térmico | Adaptar o método para o verão |
| **15** | 5. Clima e Extremos | O que plantar em cada estação do ano: o calendário básico de bolso | Tabela Salva-Vidas | Criar post de alto salvamento |
| **16** | 6. Colheita e Despensa | O ponto exato de colher tomates e pimentões para durarem semanas | Vídeo de Dica Prática | Reduzir o desperdício pós-colheita |
| **17** | 6. Colheita e Despensa | Conservas em água e sal: a receita básica de esterilização em banho-maria | Tutorial Culinário | Introduzir o bônus de conservas |
| **18** | 6. Colheita e Despensa | Como congelar ervas frescas em azeite usando formas de gelo | Dica Visual Rápida | Engajar com utilidade doméstica |
| **19** | 7. Bastidores e Testes | Pesando a colheita da semana: quanto economizamos da feira em 1 mês | Diário de Resultados | Provar a economia financeira real |
| **20** | 7. Bastidores e Testes | O que deu errado quando plantamos cenouras em solo argiloso | Post de Transparência | Fortalecer a confiança do público |
| **21** | 7. Bastidores e Testes | Mostrando a horta de um seguidor de 72 anos montada na varanda | Estudo de Caso Social | Inspirar e comprovar acessibilidade |
| **22** | 8. Produto e Oferta | Por dentro do manual Four Foot Farm: o que você encontra nas 40 páginas | Vídeo de Folheio Digital | Mostrar a clareza dos diagramas |
| **23** | 8. Produto e Oferta | Por que cobramos apenas US$ 7 (menos que um lanche) pelo guia completo | Post de Posicionamento | Justificar o preço de entrada |
| **24** | 8. Produto e Oferta | A garantia de devolver o dobro: por que confiamos 100% nesse método | Carrossel de Fechamento | Gerar conversões de última hora |

---

## PARTE 2 — ROTEIRO AUDIOVISUAL COMPLETO: VSL / VÍDEO DE VENDAS TRIPWIRE (US$ 7)

- **Tempo Estimado:** 4 minutos
- **Tom:** Direto, pragmático, acolhedor, inspirador e sem exageros conspiratórios
- **Cenário:** Quintal agradável ou pátio residencial iluminado pelo sol da manhã, com um canteiro de madeira 4x4 pés verdejante e repleto de legumes ao fundo.

---

### [CENA 1 — A QUEBRA DE PADRÃO (00:00 - 00:40)]
*(Câmera abre em plano médio no apresentador Sam McCoy ao lado do canteiro)*

**Apresentador:**
Dê uma olhada rápida neste canteiro aqui atrás de mim.

Ele mede exatamente 1 metro e 20 centímetros de cada lado. Ocupa menos espaço do que uma cama de solteiro.

Se você dissesse para a maioria das pessoas que um quadradinho desse tamanho consegue produzir mais de 45 quilos de alimentos frescos, saudáveis e livres de veneno ao longo do ano, elas provavelmente ririam de você.

Elas acham que ter uma horta de verdade exige uma chácara no interior, tratores e horas intermináveis de trabalho pesado debaixo de sol quente.

Mas a verdade é que você não precisa de uma fazenda para ter comida fresca na mesa da sua família.

---

### [CENA 2 — O PROBLEMA DO SUPERMERCADO (00:40 - 01:25)]
*(Apresentador segura uma cesta com legumes frescos recém-colhidos)*

**Apresentador:**
Se você vai ao supermercado hoje, você sabe exatamente do que eu estou falando:

Os preços dos legumes e das verduras subiram assustadoramente nos últimos anos. E quando você olha a procedência daqueles alimentos na gôndola, descobre que eles passaram dias viajando em caminhões refrigerados e foram bombardeados com conservantes e agrotóxicos.

Você paga caro por uma comida que muitas vezes nem tem sabor de verdade.

A boa notícia é que você não precisa ficar refém dessa cadeia cara e industrializada.

Mesmo que você more em uma casa sem quintal de terra, em um apartamento com varanda ou em uma casa pequena na cidade, você pode recuperar a sua autonomia alimentar.

---

### [CENA 3 — O MÉTODO DA HORTA 4X4 (01:25 - 02:25)]
*(Câmera dá um zoom detalhado nas divisões do canteiro em 16 nichos ordenados)*

**Apresentador:**
O segredo deste sistema está em uma técnica simples que nós chamamos de **Método da Horta 4x4 Pés**.

Em vez de plantar mudas aleatoriamente, nós organizamos o canteiro em uma grade geométrica de 16 nichos, combinando espécies que se ajudam mutuamente:

Enquanto os tomates e feijões crescem pelas treliças verticais no fundo, eles criam a sombra perfeita para as folhas de alface e rúcula crescerem viçosas na frente, enquanto cenouras e rabanetes se desenvolvem no subsolo.

E o melhor de tudo:
Você nunca precisa levantar uma pá pesada. A terra nunca é pisoteada, então ela permanece fofa, úmida e sem mato. Qualquer pessoa, até mesmo quem tem mais de 70 anos ou dores nas costas, consegue cuidar dessa horta com apenas alguns minutos por dia.

---

### [CENA 4 — A APRESENTAÇÃO DO GUIA & O BÔNUS (02:25 - 03:15)]
*(Apresentador mostra um tablet com a capa e os diagramas do guia digital)*

**Apresentador:**
Eu passei centenas de horas testando e refinando esse método para que você não precise cometer nenhum erro.

E condensei todo o passo a passo em um guia digital prático e direto ao ponto: o **The Four Foot Farm Blueprint** (Guia da Horta 4x4 Pés).

São apenas 40 páginas com diagramas ilustrados, mostrando exatamente onde colocar cada semente, como regar sem encharcar e como colher sem matar as plantas.

E para garantir que você aproveite 100% da sua colheita, você ainda vai receber de presente o **Guia Rápido do Especialista em Conservas**, ensinando como guardar o excedente em potes de vidro para durar meses na despensa com total segurança.

---

### [CENA 5 — O PREÇO DE US$ 7 E A GARANTIA EM DOBRO (03:15 - 04:00)]
*(Aparece na tela o valor de US$ 7 com selo da garantia de devolução em dobro)*

**Apresentador:**
O valor normal deste pacote completo é de 27 dólares.

Mas hoje, clicando no botão abaixo deste vídeo, você vai ter acesso instantâneo ao guia e a todos os bônus por **APENAS 7 DÓLARES**.

É literalmente menos do que você gastaria em um único lanche rápido na rua.

E eu tenho tanta certeza de que este método vai funcionar para você que ofereço uma garantia que ninguém mais no mercado tem coragem de dar:

Se você ler o guia e achar que ele não te ajudou, me mande um e-mail e eu devolvo seus 7 dólares na hora.

E se você montar o canteiro seguindo as instruções e não conseguir colher alimentos frescos, eu **pago o DOBRO do seu dinheiro — 14 dólares direto na sua conta** — pelo seu tempo.

O risco é todo meu. O benefício da comida fresca e barata é todo seu.

Clique no botão abaixo agora mesmo e comece a montar sua Horta 4x4 ainda este fim de semana."""

derivatives_data = [
    (3885, "hook", "Ganchos & Linhas Argumentativas: O Espaço Oculto, O Começo Possível e a Autonomia Gradual",
     "Coleção de 5 variações de ganchos de alta conversão explorando o espaço esquecido de 1,5m, quebra do mito do trabalho pesado com pá, consórcio de plantas e comparação de preço de US$ 7 com lanches rápidos.", hook_body),
    (3886, "carousel", "Carrossel Estratégico de 12 Slides: Você Não Precisa de Uma Fazenda Para Ter Sua Própria Horta",
     "Roteiro visual de 12 slides para redes sociais apresentando a geometria 4x4 pés (1,49 m²), o consórcio em camadas, o manejo sem escavação pesada e a garantia de reembolso em dobro.", carousel_body),
    (3887, "ad", "Template de Anúncio de Resposta Direta: Da Varanda à Mesa — A Horta Prática de 4x4 Pés",
     "Copy completa de alta conversão para tráfego pago (Meta Ads e YouTube) contrastando o custo e agrotóxicos do supermercado com a simplicidade do método Four Foot Farm de US$ 7.", ad_body),
    (3888, "letter", "Arquitetura de Carta de Vendas Front-End de US$ 7 Baseada em Unidade Concreta e Garantia em Dobro",
     "Framework de copywriting em 13 blocos com gancho de curiosidade, concretização em 16 pés quadrados, catálogo de 10 truques, precificação tripwire e garantia de devolver o dobro do dinheiro.", letter_body),
    (3889, "script", "Linha Editorial em 8 Pilares, Matriz de 24 Pautas e Roteiro Audiovisual 4ft-Farm",
     "Planejamento editorial de 24 dias úteis em 8 pilares estratégicos e roteiro audiovisual de 4 minutos com rubricas de cena e teleprompter para conversão imediata de produto tripwire de jardinagem.", script_body),
]

for d_id, d_type, d_title, d_desc, d_body in derivatives_data:
    d_tags = [
        "Crisis Education", "Sam McCoy", "4ft Farm", "Horta 4x4", 
        "Derivado", d_type.capitalize(), "Copywriting", "Direct Response"
    ]
    d_metadata = {
        "parent_item_id": 3545,
        "study_id": 63,
        "derivative_type": d_type,
        "source_letter": "Carta 32 — Crisis Education 4ft-Farm: The Four Foot Farm Blueprint (Sam McCoy)",
        "source_study": "Estudo 60"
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
        ) VALUES (%s, NULL, %s, %s, %s, %s, 'Derivado', %s, 'Orion Copywriting Studio / Sam McCoy', TRUE, NOW(), NOW(), %s);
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
print("\nAll Database Operations for Study 60 Completed Successfully!")
