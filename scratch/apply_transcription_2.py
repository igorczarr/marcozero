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

LETTER_TEXT = """**O que nunca... jamais comer num avião!**
**A companhia aérea mais suja e mortífera de todo o mundo**

**EXPERIMENTE GRÁTIS**

* **Como obter tratamento VIP em hospitais. (Nem todos os pacientes são tratados de igual forma.)**
* **Violações em navios de cruzeiro: Os factos não censurados em que nem os meios de comunicação social tocam.**
* **Como descobrir se alguém tem um "passado" - registo criminal... falência... ou o que quer que estejam a esconder.**
* **Os casinos pouco conhecidos em Atlantic City e no Nevada que oferecem as melhores probabilidades.**
* **Deduza o custo do seu passatempo como despesa de negócios, mesmo que nunca apresente lucro.**
* **Como conseguir uma visita à Sala Oval da Casa Branca.**
* **Consiga uma suite de hotel... pagando apenas por um quarto.**
* **Quão competente/incompetente é o seu advogado e contabilista? Verifique-os... secretamente.**

**(E outros segredos surpreendentes que não é suposto saber.)**

Caro Concidadão Americano:

Esta carta é sobre informação que "não é da sua conta".

Por exemplo...
Sabia que certos alimentos específicos que servem nos aviões farão baixar a sua contagem de açúcar no sangue a grandes altitudes, deixando-o cansado... com cãibras... e dores de cabeça?

Ora, talvez esteja a pensar: "Por que motivo quereriam as companhias aéreas deixar-me cansado e rabugento?" Bem, elas não querem, claro. Mas querem, sem dúvida, cortar no custo de cada refeição — portanto, se é mais barato e (artificialmente) mais saboroso... então porque não?!!

Falemos de sobrevivência. Pensa, talvez, que a segurança aérea é escrutinada ao minuto pela FAA... que todas as companhias aéreas consideram a manutenção cuidadosa como sagrada? Bem, algumas sim... mas outras não. E se uma companhia aérea está a perder centenas de milhões de dólares por ano (como acontece com algumas)... e Wall Street sussurra "Falência"... então existe uma forte tentação de cortar atalhos — MUITOS atalhos.

Fale com as tripulações de voo de algumas companhias aéreas, e ouvirá autênticas histórias de terror. Fale com a FAA, em *off*, e dir-lhe-ão que os cortes no orçamento os deixaram esticados até ao limite. Os registos de manutenção estão a ser falsificados... demasiadas vezes.

Estou a dizer-lhe tudo isto para ilustrar um ponto: Dizem-nos que estamos a viver na Era da Informação... e estamos a afogar-nos em informação. Infelizmente, a maior parte dela é inútil. Por outro lado, não está a receber a informação que realmente conta porque "não é da sua conta".

Gostaria de saber quais as companhias aéreas que são carruagens de gado voadoras, imundas, envelhecidas e com falta de manutenção? Desculpe, "não é da sua conta".

Quais as refeições de avião que poderiam arruinar o seu dia (no mínimo)? Como reconhecer um Alerta de Segurança Aérea? (Significa um elemento extra de risco... mas não tão grande que cancele o voo.) Quais os aeroportos e companhias aéreas que têm a melhor segurança? Os piores?

"Não é da sua conta", e sabe porquê? Porque é mau para os negócios... mau para o preço das ações de uma empresa... mau (ou seja, embaraçoso) para os burocratas executivos que gerem uma empresa. Tão-pouco ouvirá falar destas coisas em revistas ou na TV. Os executivos dos meios de comunicação estão aterrorizados com a possibilidade de perder a sua publicidade aérea.

Bem, azar o deles! Agora pode descobrir o que realmente se passa.

**EXPERIMENTE TRÊS EDIÇÕES GRÁTIS DA 'BOTTOM LINE'**

Há doze anos, iniciei uma publicação periódica quinzenal incomum de 16 páginas que não se parecia com nada do que era (ou é) publicado nos EUA.

Incomum? Bem, considere isto: A BOTTOM LINE não aceita publicidade... não tem fotografias em papel brilhante... nem sequer publica editoriais ou cartas ao diretor.

Então, por que existem agora bem mais de um milhão de assinantes fanaticamente leais (mais do que a Business Week, a Forbes ou a Fortune)? É simples. Damos-lhe aquilo que não encontra em mais lado nenhum — cobrindo todos os aspetos da vida... do trabalho... do lazer.

Deixe-me mostrar-lhe o que quero dizer — em como fazer o seu dinheiro render...

* Onde encontrar as melhores compras num supermercado... posicionadas onde é menos provável que olhe!
* Sabedoria convencional: Não se pode pressionar uma seguradora quando se trata de cobrar dinheiro. Errado! Aqui estão duas formas comprovadas de receber o seu cheque numa questão de dias.
* A pensar em processar o seu advogado por negligência... ou incompetência? Existe a forma difícil (preferida pela maioria) e a forma mais fácil. Eis como prevalecer. Rapidamente.
* O cheque descontado do prémio do seguro de incêndio prova que está coberto. Certo? Errado.
* Como os corretores da bolsa descarregam títulos do seu próprio inventário a um preço superior ao do mercado... e a prova está enterrada nas letras pequenas do talão de confirmação.
* Receba juros de fundos do mercado monetário ao mesmo tempo, com o mesmo dinheiro que tem de sobra.
* O que nunca dizer a um perito de seguros. Na verdade, a primeira coisa que diz após um sinistro pode ser o seu pior erro — e ele está à espera que o diga!
* Quer vender a sua casa num mercado mau? Eis uma abordagem não convencional e fora da caixa que traz resultados... e rápido.
* Os locais de caça mais ricos e de preços mais baixos na América para antiguidades.

De onde tira a BOTTOM LINE este tipo de informação? Além da nossa própria equipa de editores, redatores e investigadores, temos um Conselho Consultivo de 165 especialistas e profissionais de topo — todos eles nacionalmente reconhecidos nas suas áreas. Isso significa que, quando estamos a trabalhar numa história, temos peritos genuínos a ajudar-nos.

Dentro de momentos dir-lhe-ei como receber três edições grátis — mas primeiro deixe-me contar-lhe mais sobre a informação invulgar que conseguimos desenterrar.

**VIVER MELHOR E MAIS SEGURO POR MENOS**
A maioria das pessoas pensa que é preciso ter mais dinheiro para viver melhor. Não é verdade. O dinheiro ajuda, claro, mas o conhecimento privilegiado também funciona. Por exemplo...

* As melhores formas de ser "desalojado" do seu lugar reservado no avião... e receber um *voucher* de viagem grátis por apanhar o próximo voo... por vezes, uma viagem de ida e volta grátis.
* Como e onde conseguir os melhores negócios ao juntar-se a um ginásio — pode poupar imenso. E como detetar um clube ou centro desportivo que é melhor evitar?
* Sendo mais esperto que os ladrões de hotel: Os melhores locais para esconder objetos de valor no seu quarto.
* Como ser mais esperto que um assaltante num elevador automático. (Uma das piores armadilhas das grandes cidades.) E o que fazer se for mulher, e for atacada no corredor de um grande hotel ou prédio de apartamentos? Gritar "Socorro!"? NÃO... há algo muito melhor.
* Onde obter um segundo passaporte 100% legal — reconhecido pelo Governo dos EUA — dando-lhe enormes vantagens no país e no estrangeiro.
* Reserve um cruzeiro de férias com 50% - 60% abaixo do preço normal. (E as linhas de cruzeiro a evitar.)
* Como os ladrões desativam os alarmes antirroubo domésticos.
* A história macabra sobre as lojas *duty-free*. (Não falada na indústria das viagens.)
* Uma forma simples de prevenir a Vingança de Montezuma.
* O que as companhias aéreas evitam dizer-lhe, porque existem formas essenciais de espremer mais dinheiro de si. (Desagradável... muito desagradável!)
* Muitos cofres domésticos que custam centenas de dólares são semi-inúteis. Porquê... e o que deve comprar?
* Como viver mais e com mais saúde — descobertas importantes ignoradas pelos meios de comunicação.
* Alguma vez foi maltratado por um funcionário público incivilizado... humilhado por algum oficial cheio de si... ou enrolado por uma grande corporação? Eis como escrever uma carta simples que cria o caos instantâneo... obtém satisfação financeira... e lhe dá uma doce vingança.

**VIVER MAIS TEMPO... VIVER COM MAIS SAÚDE**
A BOTTOM LINE tem uma grande vantagem sobre outras publicações para consumidores: Possuímos uma divisão editorial médica independente. Isto dá-nos acesso às mais recentes descobertas médicas... e sabemos o que realmente se passa na indústria dos cuidados de saúde. Por exemplo...

* Por que razão alguns pacientes recebem um estatuto de favorecimento nos hospitais... quase um tratamento preferencial. Esta informação pouco conhecida pode salvar-lhe a vida.
* Como tomar conhecimento de descobertas médicas antes do seu médico.
* Use comprimidos para dormir sem ficar viciado... e alivie uma dor de cabeça sem medicamentos.
* Falar-médico: Como traduzir o jargão médico no processo hospitalar de um paciente.
* Como avaliar um lar de idosos e as pistas que indicarão um roubo (ou pior).
* Medicina alternativa: Uma cura asiática para a constipação comum que está a surpreender a classe médica dos EUA.
* Como e quando a pressão arterial o pode enganar... e beber álcool sem ressacas.
* Factos e falácias sobre cuidados dentários... e as tecnologias mais recentes já disponíveis.
* Os dois famosos remédios para a constipação que, tomados em conjunto, lhe podem causar úlceras.

**PLANEAR OS PRÓXIMOS ANOS**
Dezenas de milhões de americanos estão a viver num mundo de sonho. Preparam-se de forma complacente para a reforma... pensando que tudo está sob controlo... planeando um rendimento certo... assumindo que terão um padrão de vida decente durante os seus anos ativos.

Certo... e também pensam que estarão a receber os seus cheques da Segurança Social daqui a 10 ou 15 anos — sem diminuição de valor? Bem, NÃO CONTE COM ISSO.

A BOTTOM LINE é uma fonte inestimável de informação que o ajudará a viver melhor não importa o que aconteça. Por exemplo...

* Os 20 bancos mais seguros dos EUA e os "limões"... que passam o tempo a emprestar a caloteiros do terceiro mundo... e a vigaristas do imobiliário.
* Os 10 melhores locais para se reformar nos EUA — tudo é quase perfeito: Clima... cuidados de saúde... instalações recreativas e culturais... etc. Melhor ainda, ainda não foram "descobertos", o que significa que os valores das propriedades ainda são razoáveis.
* Uma nova e maravilhosa forma de pessoas solitárias encontrarem amigos — no meio rural, urbano, suburbano... basicamente em qualquer lugar.
* As melhores... absolutamente as maiores ofertas de descontos para reformados no país. Poupe milhares e milhares de dólares em hotéis... seguros... todo o tipo de compras... bilhetes de avião e cruzeiro... e por aí fora. O paraíso dos descontos!
* Os 10 melhores negócios a tempo parcial e inteiro para a reforma — a trabalhar diretamente a partir de casa, com custos indiretos reduzidos.

**LIDAR COM O FISCO (IRS) E OUTROS FACTOS DA VIDA**
Cada edição da BOTTOM LINE é escrita num inglês fácil de entender, cobrindo todos os tipos de tópicos... incluindo aquela instituição que os americanos adoram odiar. E aqui, mais uma vez, podemos ajudá-lo...

* Por que razão a auditoria fiscal mais perigosa surge logo após a sua morte. Contudo... honestamente... pode de facto ripostar do túmulo. (E as suas hipóteses são melhores morto do que vivo!)
* Como uma esposa pode transferir bens para um marido moribundo — o planeamento sucessório na sua forma mais astuta.
* O que não tem de dizer a um auditor do fisco — e como evitar uma expedição de "pesca" pelos seus registos.
* Uma forma legal de deduzir as suas perdas em jogos de azar.
* Como deduzir as férias em família como despesas de negócios. (Possibilidades engenhosas que o seu contabilista nunca lhe mostrou.)
* Evitar uma auditoria fiscal: O que os computadores do fisco procuram na sua declaração — e como os despistar do seu rasto.
* Some o que gasta no casamento da sua filha, e use-o para reduzir o seu imposto sobre o rendimento.
* Quando o banco não pode devolver um cheque sem cobertura... e como depositar um cheque não assinado.
* Como os bancos fazem truques com as taxas de juro.
* Medidas de segurança para cofres de depósito bancário... e a vulnerabilidade pouco conhecida que faz de si um alvo fácil.

E por aí fora... e por aí fora. Percebe? A BOTTOM LINE mostra-lhe como fazer tudo bem feito: Impostos. Investimentos. Orçamentação. Viagens. Saúde. Preparação Física. Seguros. Operações Bancárias. Planeamento Sucessório. A gerir as suas finanças... a sua casa... a sua carreira.

Mostramos-lhe como fazer o seu dinheiro crescer — e obter o melhor valor quando o gasta. E tudo o que lê é fácil de entender... fácil de colocar em prática.

O melhor de tudo é que desafiamos ideias erradas. Sim... isto deixa algumas pessoas bastante agitadas. Sim... elas escrevem-nos cartas ameaçadoras às vezes. Mas não... isso não nos incomoda porque temos a liberdade editorial que vem do facto de não aceitarmos qualquer publicidade.

Veja por si mesmo por que motivo bem mais de um milhão de pessoas leem esta publicação única — de facto, vamos fazer-lhe uma Oferta especial de 12º Aniversário...

**Aja agora e enviaremos três edições da BOTTOM LINE absolutamente grátis como parte de uma assinatura experimental de um ano com um desconto substancial.**

Se eu estiver errado, e a BOTTOM LINE não for para si, basta devolver a fatura marcada com "cancelar". Não tem nada a perder!

Envie o formulário de teste gratuito hoje mesmo. (Até pagaremos o selo por si.) E muito obrigado por ler esta carta.

Atentamente,
Martin Edelston
Editor

P.S. Se decidir ficar como assinante regular, enviar-lhe-ei um livro que responde a todos os itens mencionados nesta carta — além de muito mais informação.

**GANHA DINHEIRO PARA SI OU DEVOLVEMOS O SEU DINHEIRO**
**Bottom Line PERSONAL**"""

STUDY_TEXT = """## Debriefing Estratégico: A Masterclass das "Fascinações"

Esta carta não é apenas uma peça de *copy*; ela ajudou a moldar a indústria do marketing de resposta direta. A *Bottom Line Personal*, com os textos de Mel Martin e do editor Martin Edelston, praticamente inventou e aperfeiçoou o que chamamos de **"Fascinações"** (*Fascinations* ou *Blind Bullets*).

Eis o raio-X completo da estrutura e como o nosso cliente pode aplicar este arsenal.

### 1. O Gatilho do Segredo e o Ângulo "Nós vs. Eles"

O texto abre com a premissa de que o leitor está a ser intencionalmente mantido na ignorância por corporações gigantes, companhias aéreas corruptas e *media* comprados. A frase "*Esta carta é sobre informação que 'não é da sua conta'*" ativa um estado imediato de curiosidade e indignação.

* **Mecânica Psicológica:** As pessoas amam teorias da conspiração e informação confidencial. A sensação de ter acesso aos "bastidores" que as elites querem esconder gera um desejo visceral de posse.
* **Aplicação Atual:** Em vez de promover o produto do seu cliente como algo "novo e inovador", posicione-o como "A técnica que a indústria X não quer que você saiba". Este enquadramento funciona incrivelmente bem em lançamentos no nicho de saúde (*Health*), finanças ou B2B (*Software* vs. Monopólios).

### 2. A Engenharia das "Fascinações" (Blind Bullets)

Cerca de 80% do corpo da carta são *bullet points*. Mas repare que não são *bullets* comuns. Eles prometem o benefício final e mencionam que existe um método para lá chegar, mas **ocultam o mecanismo exato**.
*(Ex: "O que nunca dizer a um perito de seguros... a primeira coisa que diz pode ser o seu pior erro"**)*.

* **Mecânica Psicológica:** Criam aquilo que chamamos de "Loop Aberto" (Efeito Zeigarnik). O cérebro humano odeia tarefas incompletas ou mistérios por resolver. O leitor é forçado a ler todos os *bullets* e sente uma comichão mental que só pode ser aliviada lendo a revista (ou comprando o produto).
* **Aplicação Atual:** Utilize a **Regra dos 4 U's** (Urgente, Único, Útil, Ultra-específico) para escrever *Subject Lines* de e-mail, *Threads* do Twitter/X ou *hooks* para o TikTok. Nunca entregue o ouro nos *bullets* de uma *Landing Page*; entregue o "O quê" e o "Porquê", escondendo o "Como".

### 3. Posicionamento por Inversão (O "Defeito" como Vantagem)

O *copywriter* gaba-se de que a revista "não aceita publicidade... não tem fotografias brilhantes". Em circunstâncias normais, uma revista a preto e branco poderia ser vista como inferior.

* **Mecânica Psicológica:** Ele transforma a ausência de *glamour* numa prova inquestionável de **integridade**. Se não recebem dinheiro de publicidade, são independentes e imparciais. Estão do lado do leitor.
* **Aplicação Atual:** Ensine o nosso cliente a usar os "defeitos" do seu produto a favor dele ("*O nosso software não tem um design bonitinho cheio de gráficos 3D. Focamo-nos 100% na velocidade do servidor e segurança dos seus dados.*"). Isto constrói uma confiança tremenda.

### 4. O Fecho Genial (O P.S. que amarra os Loops)

Ao ler os dezenas de *bullets*, o leitor inevitavelmente pensa: *"Eu só quero a assinatura gratuita para ver as respostas a estas perguntas, não me interessa a revista em si"*.

* **A Jogada de Mestre:** Edelston bloqueia isso no *P.S.* da carta. Ele diz: "Se decidir **ficar** como assinante regular, enviar-lhe-ei um livro que responde a todos os itens mencionados...".
* **Mecânica Psicológica:** Ele sabe que os *bullets* venderam as respostas específicas e não a revista. Portanto, ele condiciona a entrega do "antídoto" (o livro com os segredos) à manutenção da assinatura regular.
* **Aplicação Atual:** Ao vender Mentorias, Cursos ou Subscrições, use os seus bónus como a solução direta para as dores levantadas no *pitch* de vendas. O produto base ensina o método; o Bónus de Ação Rápida remove a objeção imediata ou revela o segredo mais suculento usado na argumentação.

Este documento é a "Bíblia" de como gerar curiosidade. Se o cliente tiver um produto com muitos sub-módulos, ou informação massiva, esta é exatamente a estrutura que devemos replicar."""

PRACTICAL_IMPL = """### Aplicação Prática das Fascinações & Blind Bullets

1. **Gatilho Nós vs. Eles:** Posicione a solução como "A informação/método que o status quo esconde de você".
2. **Engenharia de Blind Bullets (Regra dos 4 U's):**
   - Entregue o benefício final dramático.
   - Revele o "O quê" e o "Porquê", mas oculte o "Como".
   - Aplique o Efeito Zeigarnik (loop aberto) para induzir a compra compulsiva pelo alívio da curiosidade.
3. **Inversão de Defeitos:** Transforme características cruas do produto em atestados de integridade e foco em performance (ex: sem firulas visuais = 100% focado no resultado).
4. **O P.S. de Retenção:** Condicione o manual/antídoto completo das fascinações à permanência como cliente ou aquisição do plano completo."""

def main():
    db = SessionLocal()
    try:
        item = db.query(LibraryItem).filter(LibraryItem.id == 3431).first()
        if not item:
            print("[ERRO] Item 3431 não encontrado")
            return

        print(f"Atualizando item {item.id}: {item.title}")
        item.body_text = LETTER_TEXT.strip()
        item.original_author = "Mel Martin / Martin Edelston"
        item.updated_at = datetime.now(timezone.utc)

        meta = dict(item.metadata_json or {})
        meta["commented_study"] = STUDY_TEXT.strip()
        meta["practical_implementation"] = PRACTICAL_IMPL.strip()
        meta["author"] = "Mel Martin / Martin Edelston"
        meta["headline"] = "O que nunca... jamais comer num avião!"
        item.metadata_json = meta

        study = db.query(LibraryItemStudy).filter(LibraryItemStudy.library_item_id == item.id).first()
        if not study:
            study = LibraryItemStudy(
                library_item_id=item.id,
                title="Debriefing Estratégico: A Masterclass das 'Fascinações'",
                study_text=STUDY_TEXT.strip(),
                practical_implementation=PRACTICAL_IMPL.strip(),
                actionable_steps=[
                    "Escrever blind bullets com a Regra dos 4 U's (Urgente, Único, Útil, Ultra-específico)",
                    "Criar loops abertos no leitor entregando a promessa e escondendo o método exato",
                    "Usar o ângulo Nós vs. Eles e desmascarar o status quo/indústria",
                    "Transformar limitações aparentes em provas inquestionáveis de integridade e foco",
                    "Usar o P.S. como ímã de retenção vinculando o livro de respostas à assinatura"
                ],
                key_takeaways=[
                    "Fascinações (Blind Bullets) vendem gerando loops abertos irresistíveis (Efeito Zeigarnik)",
                    "Segredos e bastidores confidenciais ativam desejo de posse imediato",
                    "A ausência de glamour como diferencial de independência e autoridade",
                    "Bônus de retenção condicionado à permanência como assinante"
                ],
                framework_breakdown={
                    "hook": "Gatilho do Segredo ('Informação que não é da sua conta') e perigo real (comida de avião e segurança)",
                    "bridge": "Nós vs. Eles: a Era da Informação inútil vs. os segredos que afetam a sua sobrevivência",
                    "body": "Cascata de Fascinações (Finanças, Saúde, Segurança, Aposentadoria e Fisco)",
                    "close": "Oferta suave de 3 edições grátis com cancelamento sem risco",
                    "ps": "O Livro que responde a todos os itens entregue para quem permanecer assinante"
                },
                target_niches=["Saúde / Health", "Finanças", "SaaS B2B", "Newsletters", "Info e Mentorias"],
                metadata_json={}
            )
            db.add(study)
        else:
            study.title = "Debriefing Estratégico: A Masterclass das 'Fascinações'"
            study.study_text = STUDY_TEXT.strip()
            study.practical_implementation = PRACTICAL_IMPL.strip()
            study.actionable_steps = [
                "Escrever blind bullets com a Regra dos 4 U's (Urgente, Único, Útil, Ultra-específico)",
                "Criar loops abertos no leitor entregando a promessa e escondendo o método exato",
                "Usar o ângulo Nós vs. Eles e desmascarar o status quo/indústria",
                "Transformar limitações aparentes em provas inquestionáveis de integridade e foco",
                "Usar o P.S. como ímã de retenção vinculando o livro de respostas à assinatura"
            ]
            study.key_takeaways = [
                "Fascinações (Blind Bullets) vendem gerando loops abertos irresistíveis (Efeito Zeigarnik)",
                "Segredos e bastidores confidenciais ativam desejo de posse imediato",
                "A ausência de glamour como diferencial de independência e autoridade",
                "Bônus de retenção condicionado à permanência como assinante"
            ]
            study.framework_breakdown = {
                "hook": "Gatilho do Segredo ('Informação que não é da sua conta') e perigo real (comida de avião e segurança)",
                "bridge": "Nós vs. Eles: a Era da Informação inútil vs. os segredos que afetam a sua sobrevivência",
                "body": "Cascata de Fascinações (Finanças, Saúde, Segurança, Aposentadoria e Fisco)",
                "close": "Oferta suave de 3 edições grátis com cancelamento sem risco",
                "ps": "O Livro que responde a todos os itens entregue para quem permanecer assinante"
            }
            study.target_niches = ["Saúde / Health", "Finanças", "SaaS B2B", "Newsletters", "Info e Mentorias"]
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
                    # Match por título ou source_file
                    if c_item.get('source_file') == '2. Bottom Line Letter.pdf' or 'Bottom Line' in c_item.get('title', ''):
                        if c_item.get('category') == 'Hall da Fama' or c_item.get('item_type') == 'letter':
                            c_item['full_text'] = LETTER_TEXT.strip()
                            c_item['commented_study'] = STUDY_TEXT.strip()
                            c_item['practical_implementation'] = PRACTICAL_IMPL.strip()
                            c_item['author'] = "Mel Martin / Martin Edelston"
                            updated_count += 1
                
                with open(cpath, 'w', encoding='utf-8') as f:
                    json.dump(cat, f, ensure_ascii=False, indent=2)
                print(f"Arquivo {cpath} atualizado! ({updated_count} registro modificado)")

    finally:
        db.close()

if __name__ == '__main__':
    main()
