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

LETTER_TEXT = """# THE ECONOMIST — CARTA Nº 7

**Posso lhe enviar três edições gratuitas do que talvez seja o semanário de notícias mais influente (e também mais seletivamente distribuído) do mundo?**

Prezado(a) colega,

Toda segunda-feira pela manhã, uma publicação bastante incomum chega às mesas de um círculo seleto de pessoas em posições de poder e influência.

Os leitores deste semanário de notícias, divulgado discretamente (quase dá vontade de dizer, relutantemente), incluem presidentes (de países, bancos, universidades e empresas da Fortune 500), altos executivos (do mundo dos negócios, do governo e da indústria) e pensadores proeminentes (do direito, da ciência, da economia e da estratégia militar).

Talvez não seja nenhuma surpresa saber que a renda pessoal média dos assinantes norte-americanos desta publicação singular ultrapassa US$ 144.800 por ano. Entretanto, talvez surpreenda você descobrir que, apesar de toda a influência e prosperidade de seus leitores mundialmente reconhecidos...

Apenas uma pequena parcela dos americanos tem conhecimento da existência desta publicação exclusiva, e menos ainda conhece a inteligência que ela proporciona.

Mas agora, por meio desta carta, você está cordialmente convidado(a) a integrar o círculo extremamente seleto de homens e mulheres que nem sequer cogitariam começar cada semana de negócios sem a visão e a cobertura jornalística incomparáveis de... The Economist.

Em anexo, você encontrará um cartão de pedido intransferível. Devolva-o para mim e enviarei três edições envolventes de The Economist para que você possa ler, por nossa conta.

Essas três edições serão suas, gratuitamente, para guardar, independentemente de você decidir ou não se tornar assinante.

Entretanto, caso deseje integrar nossa distinta lista de assinantes americanos, reduzirei o preço de capa de US$ 3,50 para apenas US$ 1,66 por cada uma das suas 30 edições.

Isso representará uma economia de 52% em relação aos preços praticados nas bancas.

Mas por que The Economist? Por que você?

Primeiramente, deixe-me esclarecer que não estou escrevendo para você hoje porque acredito que talvez não esteja ganhando US$ 144.800 por ano, ou, pelo menos, ainda não.

(Naturalmente, muitos dos nossos assinantes mais ilustres recebem consideravelmente menos do que a média de renda dos nossos leitores. Isso, porém, não os torna menos distintos aos nossos olhos.)

Entretanto, permita-me presumir que The Economist não seja exatamente um nome familiar para você.

Talvez você nunca tenha sequer ouvido falar de nós!

É possível, naturalmente, que tenha ouvido referências vagas à nossa publicação como uma revista erudita, lida exclusivamente por uma elite de economistas profissionais e outros especialistas em abstrações pouco convencionais.

Bem, nada poderia estar mais distante da verdade!

The Economist é muito mais do que apenas uma revista de economia e finanças. Na verdade, é o único semanário de notícias verdadeiramente de classe mundial concebido especificamente para ampliar sua compreensão das relações fundamentais entre os acontecimentos globais e as duras realidades do mercado atual.

De fato, como os acontecimentos da última década demonstraram, a chamada "aldeia global" tornou-se uma realidade.

Em outras palavras, o Oriente Médio estremece... o mundo inteiro treme. E assim por diante.

Mas isso é apenas uma parte da história.

Há relativamente pouco tempo, presumia-se universalmente que as técnicas de gestão americanas estavam décadas à frente das utilizadas no restante do mundo.

Afinal, foi há pouco menos de 30 anos que o autor francês Servan-Schreiber provocou uma explosão internacional com sua ampla denúncia da abordagem antiquada da Europa em relação aos negócios.

Desde então, muita coisa mudou, para dizer o mínimo.

Hoje, muitas das mais revolucionárias inovações em gestão e produtividade estão sendo testadas na Europa Ocidental, no Japão e em outros lugares.

Os empresários americanos inteligentes — aqueles que possuem uma perspectiva global — estão conquistando uma vantagem adicional ao acompanhar de perto os acontecimentos no mundo dos negócios.

The Economist é sua poderosa "arma secreta".

Mas não se trata de um segredo absoluto.

No mundo frequentemente implacável da apuração de notícias, The Economist é uma das mais raras espécies de publicação: uma revista universalmente admirada e extraordinariamente respeitada, como demonstram de maneira notável estes comentários publicados pela imprensa:

**The Wall Street Journal:**
"Deveria ser encadernada em couro e transformada em leitura obrigatória..."

**Time Magazine:**
"... exercendo uma influência muito além de sua circulação... sua autoridade serena tornou-a uma das favoritas dos líderes políticos e empresariais dos Estados Unidos, assim como da Grã-Bretanha."

**The New York Times:**
"Talvez seja a publicação mais sensata da língua inglesa."

**International Herald Tribune:**
"Este periódico singular... no qual o puro intelecto, respaldado pela integridade e por uma acolhida ousada de novas ideias, exerceu tamanha influência sobre estadistas e governos."

**Newsweek:**
"No exterior, é leitura obrigatória nos mais altos círculos do poder. Nos Estados Unidos, The Economist é um hábito de fim de semana em Wall Street e na Casa Branca."

Muito bem. Ficamos satisfeitos em saber que The Economist é considerado leitura obrigatória na Avenida Pensilvânia, número 1600.

Mas de que maneira nossa publicação se relaciona com você?

Talvez eu possa responder da melhor maneira apontando que a maioria dos homens e mulheres do mundo dos negócios jamais receberá a carta que você tem nas mãos neste exato momento.

É claro que eles receberão inúmeras solicitações para assinar jornais empresariais, revistas e boletins informativos comuns.

Mas não The Economist.

Por quê?

A razão é simplesmente que a maioria dos gestores, ao longo de suas carreiras, jamais será chamada a lidar com as informações críticas ou a tomar decisões da dimensão e magnitude daquelas que exigem The Economist.

Acredito que você já tenha tomado, ou em breve será chamado a tomar, decisões tão importantes quanto essas.

Não poderia ser mais direto do que isso.

Mas, afinal, o que exatamente você pode esperar encontrar nas páginas de The Economist?

Para começar, não espere encontrar uma repetição daquilo que já foi abordado pelo The Wall Street Journal, The New York Times, Fortune, Forbes ou Business Week.

Ao contrário desses periódicos, que também são excelentes, o jornalismo de The Economist está em uma categoria própria: é de classe mundial.

Em vez disso, conte com a descoberta de uma visão clara e profunda de como as forças que atuam hoje estão moldando o mundo em que você trabalhará amanhã.

Por exemplo...

Você se sente apreensivo com os efeitos da contínua turbulência mundial? Quem, em sã consciência, não estaria?

Terrorismo. Revoluções e invasões ameaçadas. Ameaças e demonstrações de força nuclear.

É uma maravilha que o mundo consiga absorver e sobreviver a tantos choques quanto aqueles que enfrenta!

The Economist pode organizar tudo isso para você.

Toda semana, apresentamos de seis a oito artigos aprofundados que definem e analisam claramente os acontecimentos mais importantes da semana.

É uma observação firme e lúcida que coloca o mundo em perspectiva.

Quer saber o que está acontecendo em outras capitais dos negócios? Você deveria.

Acontecimentos fascinantes estão ocorrendo em praticamente todos os cantos do mundo.

Nunca foi tão importante acompanhar de perto tantos acontecimentos empresariais em tantos lugares diferentes!

Mais uma vez, The Economist é a sua chave.

Seja a perspectiva de mais uma fase turbulenta para a indústria automobilística, as restrições comerciais e o protecionismo que afetam o mercado americano, os problemas relacionados aos investimentos em ouro, o potencial das fábricas no espaço ou as perspectivas dos supercondutores.

Teme ficar de fora de novas ideias e grandes descobertas? Bem-vindo ao clube.

Afinal, quem entre nós nunca temeu a possibilidade de se tornar obsoleto diante de um microchip?

Fique tranquilo.

The Economist, em sua amplamente reconhecida seção "Ciência e Tecnologia", mantém você atualizado, minuto a minuto, sobre o que está sendo descoberto, inventado ou simplesmente imaginado!

Computadores que pensam.

Medicamentos que aumentam a capacidade cerebral.

Microchips (nunca vire as costas para um deles!) que reúnem quase 100 milhões de componentes em uma pequena lâmina de silício.

Telecomunicações que estão trazendo o mundo inteiro para dentro do escritório e da sala de estar.

Mas esteja avisado.

Você verá uma América muito diferente quando olhar para seu país através dos "olhos" de The Economist.

Talvez seja uma espécie de efeito de estufa.

Ou talvez seja simplesmente uma questão de estar perto demais dos acontecimentos para enxergá-los com clareza.

Seja qual for a razão, é nossa opinião que a imprensa nacional frequentemente apresenta um retrato um tanto febril e exageradamente dramático do que realmente está acontecendo nos Estados Unidos.

Uma pena, realmente.

Veja bem, alguém certa vez disse que, quando a América espirra, o mundo inteiro pega pneumonia.

Nós tendemos a (cof, cof) concordar.

E assim, toda semana, The Economist dedica seis páginas inteiras a um exame minucioso da América... mas de uma certa distância, naturalmente.

Chamamos essa seção de "Panorama Americano" e, acredite em mim, você encontrará nela uma perspectiva extraordinariamente revigorante!

Em edições recentes, por exemplo, discutimos que tipo de presidente Bill Clinton seria nos Estados Unidos.

Seria o Sr. Clinton defensor do livre-comércio ou um guerreiro comercial?

O gastador dos cofres públicos ou o responsável pela redução do déficit?

O algoz do Congresso ou o amigo dos parlamentares, sempre disposto a distribuir tapinhas nas costas?

Em seus esforços para vencer a eleição, ele deu a entender que poderia ser todas essas coisas.

Alertamos sobre o protecionismo; definimos a necessidade de uma recuperação econômica de longo prazo; questionamos os limites entre a ação afirmativa e a discriminação reversa; e explicamos até que ponto a inflação deveria ser reduzida para favorecer o crescimento econômico.

Concordando ou não com nossas conclusões, acredito que você acabará concordando com os especialistas: nosso semanário "Panorama Americano" é simplesmente a avaliação mais serena e ponderada do cenário político e empresarial dos Estados Unidos publicada atualmente!

O julgamento final, entretanto, é melhor deixar para você.

E, nos parágrafos seguintes, pretendo tornar essa decisão tão atraente quanto possível, para que você concorde em experimentar algumas edições de The Economist.

Por que faço questão de que você leia suas três primeiras edições de The Economist inteiramente grátis!

Isso não tem absolutamente nada a ver, asseguro-lhe, com passar tempo demais "sob o sol do meio-dia" ou com qualquer uma dessas supostas excentricidades anglo-saxônicas!

Você pode, se preferir, atribuir isso simplesmente ao meu senso de justiça.

Veja bem, é simplesmente porque tenho plena consciência de que, muito provavelmente, você nunca viu nada remotamente parecido com The Economist.

E, por isso, simplesmente não seria razoável pedir que você assinasse nossa publicação sem antes conhecê-la.

Naturalmente, você poderá examinar suas edições gratuitas da maneira que desejar, mas, francamente, espero que leia The Economist com um olhar particularmente crítico.

Em outras palavras, seja tão cético quanto quiser!

Duvide de cada palavra nossa!

Faça-nos provar que nossas previsões e análises oferecem a você uma visão extraordinariamente precisa sobre o rumo que nosso mundo, tão confuso, está tomando.

Então, se as três primeiras edições não o impressionarem, se você decidir, por qualquer razão que seja, que The Economist não é a notável fonte de inteligência e informações valiosas que prometi que seria, simplesmente escreva "cancelar" em sua fatura e não deverá um único centavo.

Por outro lado, caso decida que nossa revista é realmente uma adição única à sua leitura habitual, basta efetuar o pagamento por meio de cheque.

Você receberá, então, um total de 30 edições semanais de The Economist pela nossa oferta especial de lançamento, por apenas US$ 49,90 — uma economia de US$ 55,10 em relação aos preços praticados nas bancas.

Mas, deixando a economia de lado por um momento, espero sinceramente que você aproveite esta oportunidade para experimentar uma das publicações semanais mais distintas e respeitadas do mundo.

Descubra como pode ser estimulante ler um semanário de notícias de classe mundial, que oferece uma perspectiva que você simplesmente não encontrará em nenhum outro lugar.

Sim, experimente The Economist.

Experimente The Economist agora, enquanto este convite especial para ler três edições envolventes por nossa conta e risco financeiro ainda está em vigor.

Tudo o que você precisa fazer é marcar uma opção no cartão anexo!

Cordialmente,

M. M. Scardino
Presidente

MS: 1cu

P.S.: Conforme mencionado anteriormente, este convite é intransferível.

Ele é válido exclusivamente em seu nome.

Caso decida não aceitar minha oferta, por favor, não a repasse a mais ninguém.

Prefiro simplesmente que você a descarte.

Obrigado."""

STUDY_TEXT = """## Debriefing estratégico — The Economist Letter #7
**AWAI Direct Mail Hall of Fame · Análise de copywriting e arquitetura persuasiva**

### Tese central da carta
**Não vender uma assinatura de revista, mas fazer o leitor desejar pertencer ao grupo de pessoas que possuem acesso a uma visão privilegiada do mundo.**

A carta poderia ter sido construída como uma apresentação convencional de uma revista: quantidade de páginas, qualidade dos artigos, preço, periodicidade e vantagens da assinatura. Em vez disso, seu redator transforma uma publicação em um símbolo de inteligência, influência, distinção e vantagem competitiva.

O produto é uma revista semanal. A oferta comercial é uma assinatura. Mas o **produto psicológico** apresentado ao leitor é outro: acesso a informações e perspectivas que o ajudam a compreender o mundo antes de tomar decisões importantes.

---

### 1. Diagnóstico da peça: o que realmente está sendo vendido?

| Camada | O que a carta apresenta |
| :--- | :--- |
| **Produto físico** | The Economist, um semanário de notícias |
| **Oferta comercial** | Três edições gratuitas e possibilidade de assinatura de 30 edições |
| **Benefício funcional** | Acesso a notícias, análises e acontecimentos internacionais |
| **Benefício profissional** | Melhor compreensão das forças que influenciam negócios e mercados |
| **Benefício emocional** | Segurança diante de um mundo complexo e em transformação |
| **Benefício identitário** | Sentir-se parte de um círculo de pessoas influentes e bem informadas |

O leitor é apresentado a uma publicação consumida por presidentes, executivos e pensadores proeminentes. Depois, descobre que ela pode ajudá-lo a compreender acontecimentos internacionais, acompanhar transformações empresariais e antecipar tendências. Finalmente, recebe um convite pessoal para integrar esse círculo. A revista passa de fonte de informação para um **instrumento de posicionamento profissional**.

---

### 2. A arquitetura persuasiva: decomposição dos 12 movimentos

1. **Oferta antecipada (Up-Front Deal):** Três edições gratuitas de uma publicação apresentada como altamente influente.
2. **Construção do círculo exclusivo (Inner Circle):** A revista é associada a pessoas em posições de poder e influência (renda média de US$ 144.800).
3. **Convite de pertencimento:** O destinatário recebe a oportunidade de integrar esse círculo.
4. **Apresentação comercial:** Cartão de pedido intransferível, gratuidade e preço promocional.
5. **Antecipação de objeções:** Isenta o leitor de ter a renda mencionada ou de já conhecer a publicação.
6. **Reposicionamento do produto (Reframing):** Não é uma revista acadêmica de economistas, mas um veículo de inteligência global ("arma secreta").
7. **Validação por terceiros (Authority Stacking):** WSJ, Time, NYT, Herald Tribune e Newsweek.
8. **Qualificação do destinatário:** Apenas profissionais que tomam decisões de alta magnitude recebem a carta.
9. **Agitação dos problemas (Point of Maximum Anxiety):** Instabilidade mundial, mudanças nos negócios e medo de obsolescência profissional.
10. **Demonstração da solução (Problem-Solution):** Artigos aprofundados, editorias e a seção Ciência & Tecnologia.
11. **Redução de risco (Risk Reversal):** Experimentar 3 edições; se não gostar, escreva "cancelar" na fatura e não deverá nada.
12. **Fechamento comercial & P.S.:** Reapresentação do preço e reforço da exclusividade intransferível.

---

### 3. Abertura: Vender antes de explicar (Up-Front Deal)
A carta começa direto ao ponto: *"Posso lhe enviar três edições gratuitas do que talvez seja o semanário de notícias mais influente (e também mais seletivamente distribuído) do mundo?"*. Elimina preâmbulos institucionais chatos e ancora imediatamente **gratuidade + prestígio**.

---

### 4. O Inner Circle e a Exclusividade como Golden Thread
A exclusividade permeia a carta do início ao fim (o *Golden Thread* destacado pela AWAI):
- **Headline:** Publicação seletivamente distribuída
- **Abertura:** Círculo seleto de pessoas influentes
- **Desenvolvimento:** Apenas uma fração dos americanos conhece a publicação
- **Convite:** Convidado a integrar esse círculo
- **Pedido:** Cartão intransferível
- **Fechamento / P.S.:** Válido exclusivamente em seu nome; se não quiser, descarte-o, não repasse a ninguém.

---

### 5. Autoridade e Credibilidade (Credibility Stacking)
Cinco citações de terceiros cobrindo dimensões complementares de autoridade:
- **Wall Street Journal:** Importância intelectual ("encadernada em couro")
- **Time Magazine:** Influência política e empresarial
- **New York Times:** Inteligência e sensatez editorial
- **International Herald Tribune:** Integridade e acolhida de novas ideias
- **Newsweek:** Presença física na Casa Branca e Wall Street

---

### 6. Reposicionamento (Reframing): Não é apenas uma revista
Quebra a crença de que The Economist é uma revista acadêmica maçante lida por teóricos. Reposiciona para **Inteligência Global Acionável** — uma "arma secreta" para prever como as forças mundiais afetam a sua empresa amanhã.

---

### 7. Point of Maximum Anxiety & Problem-Solution
Mapeamento das tensões profundas do executivo:
1. *Instabilidade internacional* → 6 a 8 artigos aprofundados que organizam o caos.
2. *Perda de competitividade global* → Cobertura dos métodos do Japão e Europa.
3. *Obsolescência tecnológica perante o microchip* → Seção dedicada de Ciência & Tecnologia.
4. *Visão distorcida da mídia nacional febril* → Seção "Panorama Americano" com olhar externo e lúcido.

---

### 8. Arquitetura da Oferta e Reversão de Risco
- **Fase 1 (Experimentação):** 3 edições gratuitas para guardar, sem compromisso financeiro.
- **Fase 2 (Conversão com Ancoragem):** 30 edições por US$ 49,90 (US$ 1,66/edição vs. US$ 3,50 na banca = 52% de desconto).
- **Garantia incondicional:** Escreva "cancelar" na fatura se não atender às expectativas.

---

### Framework de Implementação para Negócios Atuais

| Elemento da Carta | Aplicação Prática (Agências, SaaS, Infoprodutos, Serviços B2B) |
| :--- | :--- |
| **Up-Front Deal** | Oferecer um diagnóstico, auditoria ou trial gratuito da ferramenta logo na primeira interação. |
| **Inner Circle** | Posicionar a comunidade de clientes como o grupo dos 5% que tomam decisões orientadas a dados e crescimento. |
| **Golden Thread** | Manter a exclusividade como fio condutor (convite nominal, turmas restritas, vagas por aplicação). |
| **Credibility Stacking** | Empilhar depoimentos em dimensões diferentes (resultado financeiro, agilidade, suporte e liderança de mercado). |
| **Reframing** | Não vender "gestão de tráfego" ou "software", mas "sistema previsível de aquisição e proteção de margem". |
| **Point of Anxiety** | Tocar na dor real do decisor: medo de perder relevância para a IA ou concorrentes mais ágeis. |
| **Reversão de Risco** | Período de garantia transparente onde o cliente pode testar e sair sem atrito caso não veja valor. |

---

### Ficha de Arquivo — Copywriting Histórico
- **Peça:** The Economist Letter #7 (AWAI Direct Mail Hall of Fame)
- **Autor/Emissor:** M. M. Scardino / The Economist
- **Público:** Líderes de negócios, tomadores de decisão e gestores com visão global
- **Mecanismo Central:** Up-Front Deal (3 edições grátis) + Inner Circle + Cartão Intransferível
- **Nota Estratégica:** 9.3/10 (Excelência em posicionamento de prestígio e quebra antecipada de objeções)"""

PRACTICAL_IMPL = """### Framework de Implementação Inspirado na The Economist #7

1. **A Oferta que Captura Atenção (Up-Front Deal):**
   - Apresente um valor inicial sem atrito (diagnóstico, 3 edições/aulas gratuitas, trial focado).
2. **O Universo de Pertencimento (Inner Circle):**
   - Assuma uma postura de seleção mútua: o produto é feito para quem toma decisões sérias.
3. **Fio Condutor de Exclusividade (Golden Thread):**
   - Do convite ao P.S., sustente a ideia de que a oportunidade é intransferível e individual.
4. **Empilhamento de Prova Social (Authority Stacking):**
   - Combine depoimentos que atestem inteligência, suporte, velocidade e ROI.
5. **Ataque ao Ponto de Ansiedade Máxima (Maximum Anxiety):**
   - Não venda comodidades; resolva o medo visceral de obsolescência ou perda de competitividade.
6. **Reversão Total de Risco (Risk Reversal):**
   - Permita a experimentação completa com saída simples caso não gere valor percebido."""

def main():
    db = SessionLocal()
    try:
        item = db.query(LibraryItem).filter(LibraryItem.id == 3436).first()
        if not item:
            print("[ERRO] Item 3436 não encontrado")
            return

        print(f"Atualizando item {item.id}: {item.title}")
        item.body_text = LETTER_TEXT.strip()
        item.original_author = "M. M. Scardino / The Economist"
        item.updated_at = datetime.now(timezone.utc)

        meta = dict(item.metadata_json or {})
        meta["commented_study"] = STUDY_TEXT.strip()
        meta["practical_implementation"] = PRACTICAL_IMPL.strip()
        meta["author"] = "M. M. Scardino / The Economist"
        meta["source_letter_title"] = "THE ECONOMIST — CARTA Nº 7"
        item.metadata_json = meta

        study = db.query(LibraryItemStudy).filter(LibraryItemStudy.library_item_id == item.id).first()
        if not study:
            study = LibraryItemStudy(
                library_item_id=item.id,
                title="Debriefing Estratégico — The Economist Letter #7",
                study_text=STUDY_TEXT.strip(),
                practical_implementation=PRACTICAL_IMPL.strip(),
                actionable_steps=[
                    "Utilizar a técnica Up-Front Deal para apresentar amostra ou diagnóstico sem atrito no início",
                    "Construir o Inner Circle posicionando o público comprador em um estrato aspiracional",
                    "Sustentar a Exclusividade como Golden Thread por toda a comunicação até o P.S.",
                    "Empilhar autoridade de terceiros cobrindo dimensões intelectuais, de liderança e práticas",
                    "Identificar o Point of Maximum Anxiety (medo de obsolescência tecnológica e perda de competitividade)",
                    "Oferecer reversão de risco com cancelamento transparente pós-experimentação"
                ],
                key_takeaways=[
                    "Não venda apenas a publicação; venda o status e a capacidade de tomar decisões de alto impacto",
                    "O Golden Thread de exclusividade aumenta a retenção e o valor percebido da mensagem",
                    "Prova de terceiros conceituados supera qualquer autopromoção direta",
                    "Três edições gratuitas que servem como rampa de entrada sem compromisso inicial"
                ],
                framework_breakdown={
                    "hook": "Up-Front Deal com prestígio (três edições grátis da publicação mais influente e seletiva)",
                    "bridge": "Construção do Inner Circle (presidentes, executivos, US$ 144.800 de renda)",
                    "body": "Repositioning (não é acadêmica, é arma secreta) + Authority Stacking + Point of Anxiety",
                    "close": "Oferta em duas etapas (3 edições grátis + 30 edições por US$ 49,90) e cancelamento livre",
                    "ps": "Golden Thread intransferível (se não quiser, descarte-o, não repasse)"
                },
                target_niches=["B2B Executivo", "Consultorias de Gestão", "Software de Inteligência", "Newsletters", "Educação Executiva"],
                metadata_json={}
            )
            db.add(study)
        else:
            study.title = "Debriefing Estratégico — The Economist Letter #7"
            study.study_text = STUDY_TEXT.strip()
            study.practical_implementation = PRACTICAL_IMPL.strip()
            study.actionable_steps = [
                "Utilizar a técnica Up-Front Deal para apresentar amostra ou diagnóstico sem atrito no início",
                "Construir o Inner Circle posicionando o público comprador em um estrato aspiracional",
                "Sustentar a Exclusividade como Golden Thread por toda a comunicação até o P.S.",
                "Empilhar autoridade de terceiros cobrindo dimensões intelectuais, de liderança e práticas",
                "Identificar o Point of Maximum Anxiety (medo de obsolescência tecnológica e perda de competitividade)",
                "Oferecer reversão de risco com cancelamento transparente pós-experimentação"
            ]
            study.key_takeaways = [
                "Não venda apenas a publicação; venda o status e a capacidade de tomar decisões de alto impacto",
                "O Golden Thread de exclusividade aumenta a retenção e o valor percebido da mensagem",
                "Prova de terceiros conceituados supera qualquer autopromoção direta",
                "Três edições gratuitas que servem como rampa de entrada sem compromisso inicial"
            ]
            study.framework_breakdown = {
                "hook": "Up-Front Deal com prestígio (três edições grátis da publicação mais influente e seletiva)",
                "bridge": "Construção do Inner Circle (presidentes, executivos, US$ 144.800 de renda)",
                "body": "Repositioning (não é acadêmica, é arma secreta) + Authority Stacking + Point of Anxiety",
                "close": "Oferta em duas etapas (3 edições grátis + 30 edições por US$ 49,90) e cancelamento livre",
                "ps": "Golden Thread intransferível (se não quiser, descarte-o, não repasse)"
            }
            study.target_niches = ["B2B Executivo", "Consultorias de Gestão", "Software de Inteligência", "Newsletters", "Educação Executiva"]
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
                    if c_item.get('source_file') == '3. The Economist.pdf' or c_item.get('title') == 'The Economist: O Segredo de Quem Toma Decisões no Mundo':
                        c_item['full_text'] = LETTER_TEXT.strip()
                        c_item['commented_study'] = STUDY_TEXT.strip()
                        c_item['practical_implementation'] = PRACTICAL_IMPL.strip()
                        c_item['author'] = "M. M. Scardino / The Economist"
                        updated_count += 1
                
                with open(cpath, 'w', encoding='utf-8') as f:
                    json.dump(cat, f, ensure_ascii=False, indent=2)
                print(f"Arquivo {cpath} atualizado! ({updated_count} registro modificado)")

    finally:
        db.close()

if __name__ == '__main__':
    main()
