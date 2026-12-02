import os
import sys
import json
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv()

from database.connection import engine
from sqlalchemy.orm import sessionmaker
from database.marco_zero_models import LibraryItem, LibraryItemStudy

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

LETTER_TEXT = """**THE WALL STREET JOURNAL.**
**O diário do Sonho Americano.**
**22 Cortlandt Street/Nova Iorque, Nova Iorque 10007**

Caro Leitor:

Numa bela tarde de final de primavera, há vinte e cinco anos, dois jovens licenciaram-se na mesma universidade. Eles eram muito parecidos, estes dois jovens. Ambos tinham sido alunos acima da média, ambos eram simpáticos e ambos — como acontece com jovens recém-licenciados — estavam cheios de sonhos ambiciosos para o futuro.

Recentemente, estes homens regressaram à sua universidade para a reunião de 25 anos de formados. Continuavam a ser muito parecidos. Ambos estavam felizes nos seus casamentos. Ambos tinham três filhos. E ambos, descobriu-se, tinham ido trabalhar para a mesma empresa de manufatura do Centro-Oeste após a formatura, e ainda lá estavam.

Mas havia uma diferença. Um dos homens era gerente de um pequeno departamento dessa empresa. O outro era o seu presidente.

**O Que Fez A Diferença**
Já alguma vez se perguntou, tal como eu, o que faz este tipo de diferença na vida das pessoas? Nem sempre é uma inteligência inata, ou talento, ou dedicação. Não se trata do facto de uma pessoa querer o sucesso e a outra não.

A diferença reside no que cada pessoa sabe e em como ele ou ela faz uso desse conhecimento.

E é por isso que lhe estou a escrever, a si e a pessoas como você, sobre o *The Wall Street Journal*. Porque esse é o propósito completo d'O Jornal: dar aos seus leitores conhecimento — conhecimento que eles podem usar nos negócios.

**Uma Publicação Diferente De Qualquer Outra**
Veja, o *The Wall Street Journal* é uma publicação única. É o único jornal diário nacional de negócios do país. Em cada dia útil, ele é montado pela maior equipa mundial de especialistas em notícias de negócios.

Em cada dia útil, as páginas d'O Jornal incluem um amplo leque de informações de interesse e relevância para pessoas com mentalidade voltada para os negócios, independentemente de onde venham. Não apenas sobre ações e finanças, mas toda e qualquer coisa em todo o acelerado mundo dos negócios... O *The Wall Street Journal* dá-lhe todas as notícias de negócios de que precisa — quando precisa delas.

**Conhecimento É Poder**
Neste momento, estou a ler a página um d'O Jornal. Ela combina todas as notícias importantes do dia com reportagens especiais aprofundadas. Todas as fases das notícias de negócios são cobertas, desde artigos sobre inflação, preços por atacado, preços de automóveis, incentivos fiscais para as indústrias, até aos principais desenvolvimentos em Washington e noutros lugares.

E existem páginas e páginas dentro d'O Jornal, repletas de informações fascinantes e significativas que são úteis para si. Uma coluna diária sobre gestão de dinheiro pessoal ajuda-o a tornar-se um poupador mais inteligente, um melhor investidor, um gastador mais sensato. Há colunas semanais sobre pequenos negócios, marketing, imobiliário, tecnologia e desenvolvimentos regionais. Se nunca leu o *The Wall Street Journal*, não consegue imaginar quão útil ele pode ser para si.

Grande parte da informação que aparece n'O Jornal não aparece em mais nenhum outro lugar. O Jornal é impresso em inúmeras fábricas por todos os Estados Unidos, para que o receba cedo em cada dia útil.

**Uma Assinatura De 28 Dólares**
Ponha as nossas afirmações à prova, fazendo uma assinatura para as próximas 13 semanas por apenas 28 dólares. Este é o prazo de assinatura mais curto que oferecemos — e uma forma perfeita de se familiarizar com O Jornal. Ou poderá preferir aproveitar uma assinatura de longo prazo para obter maiores poupanças: uma assinatura anual a 107 dólares poupa-lhe 20 dólares em relação ao preço de capa d'O Jornal. A nossa melhor compra — dois anos por 185 dólares — poupa-lhe uns bons 69 dólares!

Basta preencher o cartão de pedido em anexo e enviá-lo pelo correio no envelope com porte pago fornecido. E aqui está a garantia d'O Jornal: Caso O Jornal não corresponda às suas expectativas, pode cancelar este acordo experimental em qualquer momento e receber um reembolso pela parte não entregue da sua assinatura.

Se sente, tal como nós, que esta é uma proposta justa e razoável, então vai querer descobrir sem demora se o *The Wall Street Journal* pode fazer por si o que está a fazer por milhões de leitores. Portanto, por favor, envie o cartão de pedido em anexo agora, e começaremos a servi-lo imediatamente.

Sobre aqueles dois colegas de faculdade que menciono no início desta carta: Eles formaram-se na universidade juntos e juntos começaram no mundo dos negócios. Então, o que tornou as suas vidas nos negócios diferentes?

Conhecimento. Conhecimento útil. E a sua aplicação.

**Um Investimento No Sucesso**
Eu não lhe posso prometer que o sucesso será instantaneamente seu se começar a ler o *The Wall Street Journal*. Mas posso garantir que achará O Jornal sempre interessante, sempre fiável, e sempre útil.

Atentamente,
Peter R. Kann
Vice-Presidente Executivo / Editor Associado

P.S. É importante notar que o preço da assinatura d'O Jornal pode ser dedutível nos impostos."""

STUDY_TEXT = """## Debriefing Estratégico: A Carta de Mil Milhões de Dólares

A carta do *The Wall Street Journal* é o exemplo definitivo da regra "mostrar, não contar". Esta peça gerou um valor estimado de mil milhões de dólares em receitas porque não vende um jornal de papel; vende sucesso, estatuto e o alívio do medo visceral de ficar para trás.

### 1. O Hook: A História de Contraste Perfeito

A narrativa começa com dois jovens idênticos (mesma universidade, notas, família, empresa) que acabam em posições drasticamente diferentes: um é gerente de departamento e o outro é presidente.

* **Mecânica Psicológica:** Ativa o gatilho da comparação social. Funciona como uma fotografia de "antes e depois", obrigando o leitor a projetar-se na história. Todos temos antigos colegas com quem, secretamente, medimos o nosso próprio sucesso.
* **Execução Moderna:** Em Vídeos de Vendas (VSLs) ou anúncios de topo de funil, abra com "Dois empresários do mesmo setor..." para criar uma dissonância cognitiva impossível de ignorar. O contraste gera retenção imediata.

### 2. A Ponte de Empatia: Absolvição de Culpa

O redator pergunta o que fez a diferença e rapidamente isenta o leitor: não é inteligência inata, talento ou sequer dedicação.

* **Mecânica Psicológica:** Se o sucesso dependesse de trabalhar 20 horas por dia ou de um QI elevado, o leitor poderia sentir-se derrotado e abandonar a leitura. Ao afirmar que a diferença é puramente o "conhecimento" e a sua aplicação, o *copywriter* transforma o sucesso num ativo que pode ser comprado.
* **Execução Moderna:** Em funis de conversão, chamamos a isto "O Novo Mecanismo". Mostre que a falta de resultados do cliente não é culpa dele, mas sim a ausência de uma ferramenta ou método específico que o mercado lhe escondeu (e que você agora fornece).

### 3. Argumentação: Características vs. Identidade

O produto é introduzido como o veículo prático para esse conhecimento. O texto não lista apenas as colunas do jornal; ele promete que a secção de gestão de dinheiro o tornará num "poupador mais inteligente, um melhor investidor, um gastador mais sensato".

* **Mecânica Psicológica:** A transição do produto para a transformação de identidade é irrepreensível. O leitor não compra folhas impressas com notícias de Washington; compra a versão de si mesmo que toma decisões financeiras blindadas.
* **Execução Moderna:** Nas *landing pages*, elimine *bullet points* estéreis. Traduza cada funcionalidade (*feature*) do seu produto para o impacto direto na vida, na rotina e no estatuto do cliente.

### 4. O Fecho em Loop e a Oferta Ancorada

Antes da transação, o texto recupera a história inicial dos dois colegas de faculdade, recordando ao leitor o risco de inação. Segue-se uma oferta de baixo atrito (13 semanas por 28 dólares) que serve de âncora para provar o valor das assinaturas anuais.

* **Mecânica Psicológica:** A emoção fez o leitor querer agir, mas é a lógica da garantia incondicional de devolução e o detalhe final do *post scriptum* (P.S.) que fecham o negócio. O P.S. adoça o acordo sugerindo que a assinatura pode ser dedutível nos impostos, dando ao cérebro o pretexto racional perfeito para justificar a compra.
* **Execução Moderna:** Estruture os seus *webinars* ou cartas de vendas como um círculo perfeito, onde a dor apresentada no minuto um só é resolvida no *Call to Action* final.

### Adaptação para o Negócio Atual (Framework de Implementação)

| Elemento da Carta Clássica | Aplicação Prática (SaaS, Infoprodutos, Serviços B2B) |
| --- | --- |
| **História de Contraste** | E-mails de prospecção fria (*Cold E-mails*) ou os primeiros 30 segundos de um VSL, comparando o destino de dois avatares que tomaram decisões tecnológicas diferentes. |
| **Absolvição de Culpa** | Aulas inaugurais ou *Masterclasses* onde se destrói o mito do "trabalho duro" tradicional e se apresenta o produto do cliente como o atalho assimétrico. |
| **Transformação de Identidade** | Substituir secções de "O que inclui o software/curso" por "Quem você se torna após 30 dias de uso". |
| **Justificação Racional (P.S.)** | Utilizar o P.S. dos e-mails de carrinho abandonado para focar no Retorno sobre Investimento (ROI) imediato, garantias ou benefícios fiscais empresariais. |"""

PRACTICAL_IMPL = """### Adaptação para o Negócio Atual (Framework de Implementação)

| Elemento da Carta Clássica | Aplicação Prática (SaaS, Infoprodutos, Serviços B2B) |
| --- | --- |
| **História de Contraste** | E-mails de prospecção fria (*Cold E-mails*) ou os primeiros 30 segundos de um VSL, comparando o destino de dois avatares que tomaram decisões tecnológicas diferentes. |
| **Absolvição de Culpa** | Aulas inaugurais ou *Masterclasses* onde se destrói o mito do "trabalho duro" tradicional e se apresenta o produto do cliente como o atalho assimétrico. |
| **Transformação de Identidade** | Substituir secções de "O que inclui o software/curso" por "Quem você se torna após 30 dias de uso". |
| **Justificação Racional (P.S.)** | Utilizar o P.S. dos e-mails de carrinho abandonado para focar no Retorno sobre Investimento (ROI) imediato, garantias ou benefícios fiscais empresariais. |"""

def main():
    db = SessionLocal()
    try:
        item = db.query(LibraryItem).filter(LibraryItem.id == 3408).first()
        if not item:
            print("[ERRO] Item 3408 não encontrado")
            return

        print(f"Atualizando item {item.id}: {item.title}")
        item.body_text = LETTER_TEXT.strip()
        item.updated_at = datetime.now(timezone.utc)

        meta = dict(item.metadata_json or {})
        meta["commented_study"] = STUDY_TEXT.strip()
        meta["practical_implementation"] = PRACTICAL_IMPL.strip()
        item.metadata_json = meta

        # Atualiza ou cria em library_item_studies
        study = db.query(LibraryItemStudy).filter(LibraryItemStudy.library_item_id == item.id).first()
        if not study:
            study = LibraryItemStudy(
                library_item_id=item.id,
                title="Debriefing Estratégico: A Carta de Mil Milhões de Dólares",
                study_text=STUDY_TEXT.strip(),
                practical_implementation=PRACTICAL_IMPL.strip(),
                actionable_steps=[
                    "Abrir anúncios ou VSLs com contraste radical entre dois avatares idênticos (O Hook)",
                    "Absolver o leitor de culpa, atribuindo a diferença ao Novo Mecanismo",
                    "Traduzir features de produto em transformações diretas de identidade",
                    "Fechar a carta em loop recuperando a história inicial com oferta ancorada e garantia incondicional",
                    "Usar o P.S. com benefício fiscal ou lógica racional de fechamento"
                ],
                key_takeaways=[
                    "Mostrar, não contar (Show, don't tell)",
                    "Comparação social gera retenção instantânea",
                    "O conhecimento útil e sua aplicação como ativo de compra",
                    "P.S. como pretexto racional para justificar decisão emocional"
                ],
                framework_breakdown={
                    "hook": "A História de Contraste Perfeito (dois jovens formados na mesma universidade)",
                    "bridge": "A Ponte de Empatia e Absolvição de Culpa (o que fez a diferença foi o conhecimento)",
                    "pitch": "Argumentação e transformação de identidade (gestão pessoal, colunas e aplicabilidade)",
                    "close": "Fecho em loop, oferta suave de 13 semanas por $28 e garantia total"
                },
                target_niches=["SaaS", "Infoprodutos", "Serviços B2B", "Newsletters", "Consultorias"],
                metadata_json={}
            )
            db.add(study)
        else:
            study.title = "Debriefing Estratégico: A Carta de Mil Milhões de Dólares"
            study.study_text = STUDY_TEXT.strip()
            study.practical_implementation = PRACTICAL_IMPL.strip()
            study.actionable_steps = [
                "Abrir anúncios ou VSLs com contraste radical entre dois avatares idênticos (O Hook)",
                "Absolver o leitor de culpa, atribuindo a diferença ao Novo Mecanismo",
                "Traduzir features de produto em transformações diretas de identidade",
                "Fechar a carta em loop recuperando a história inicial com oferta ancorada e garantia incondicional",
                "Usar o P.S. com benefício fiscal ou lógica racional de fechamento"
            ]
            study.key_takeaways = [
                "Mostrar, não contar (Show, don't tell)",
                "Comparação social gera retenção instantânea",
                "O conhecimento útil e sua aplicação como ativo de compra",
                "P.S. como pretexto racional para justificar decisão emocional"
            ]
            study.framework_breakdown = {
                "hook": "A História de Contraste Perfeito (dois jovens formados na mesma universidade)",
                "bridge": "A Ponte de Empatia e Absolvição de Culpa (o que fez a diferença foi o conhecimento)",
                "pitch": "Argumentação e transformação de identidade (gestão pessoal, colunas e aplicabilidade)",
                "close": "Fecho em loop, oferta suave de 13 semanas por $28 e garantia total"
            }
            study.target_niches = ["SaaS", "Infoprodutos", "Serviços B2B", "Newsletters", "Consultorias"]
            study.updated_at = datetime.now(timezone.utc)

        db.commit()
        print("Banco de dados atualizado com sucesso!")

        # Atualizar os catálogos JSON
        for cpath in ['output/swipefile_catalog.json', 'frontend/public/data/swipefile_catalog.json']:
            if os.path.exists(cpath):
                with open(cpath, 'r', encoding='utf-8') as f:
                    cat = json.load(f)
                
                updated_count = 0
                for c_item in cat:
                    if c_item.get('title') == 'The Wall Street Journal: O Conto dos Dois Homens':
                        c_item['full_text'] = LETTER_TEXT.strip()
                        c_item['commented_study'] = STUDY_TEXT.strip()
                        c_item['practical_implementation'] = PRACTICAL_IMPL.strip()
                        updated_count += 1
                
                with open(cpath, 'w', encoding='utf-8') as f:
                    json.dump(cat, f, ensure_ascii=False, indent=2)
                print(f"Arquivo {cpath} atualizado! ({updated_count} registro modificado)")

    finally:
        db.close()

if __name__ == '__main__':
    main()
