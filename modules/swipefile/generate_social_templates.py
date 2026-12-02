"""
Gerador e Curador de Templates Sociais (Ganchos, Roteiros, Carrosseis e Anuncios).
Realiza a engenharia reversa (autopsia/debriefing) das cartas historicas do Swipe File
e transforma seus mecanismos persuasivos em templates praticos para criacao de conteudo
organico, autoridade e crescimento nas redes sociais.
"""
import sys
import os
import json
import psycopg2
from dotenv import load_dotenv

# Garantir UTF-8 no stdout
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

load_dotenv()

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CATALOG_PATH = os.path.join(BASE_DIR, "output", "swipefile_catalog.json")
FRONTEND_CATALOG_PATH = os.path.join(BASE_DIR, "frontend", "public", "data", "swipefile_catalog.json")


def load_master_letters():
    with open(CATALOG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def build_hook_templates(letters):
    """
    Gera templates minuciosos de Ganchos (Hooks) baseados em engenharia reversa das cartas.
    """
    hooks = []
    
    # Lista de arquétipos psicológicos mapeados a partir do acervo histórico
    archetypes = [
        {
            "name": "O Conto dos Dois Sujeitos (Contraste Extremo)",
            "source_ref": "The Wall Street Journal: O Conto dos Dois Homens",
            "framework": "Story-Lesson-Pitch",
            "emotion": "Curiosidade & Aspiração",
            "triggers": ["Contraste", "Prova Social", "Status", "Curiosidade"],
            "why_it_works": "Cria um abismo imediato entre duas pessoas com o mesmo ponto de partida. O cérebro humano odeia a incerteza e é obcecado por saber qual foi a variável que causou a discrepância de resultados.",
            "formula": "Dois [tipo de profissional/pessoa] começaram exatamente no mesmo dia, com as mesmas condições. Hoje, um está [resultado extraordinário] e o outro continua [estagnação comum]. A diferença não foi [talento/sorte/tempo] — foi uma única decisão silenciosa sobre [tema central].",
            "examples": [
                "Dois designers se formaram na mesma turma em 2022. Hoje, um cobra R$ 15.000 por projeto e o outro vive disputando clientes no 99Freelas por R$ 300. A diferença não foi o Illustrator — foi como eles posicionaram a oferta.",
                "Duas pessoas começaram a treinar na mesma academia em janeiro. Seis meses depois, uma perdeu 14kg de gordura e a outra engordou 2kg. A diferença não foi o cardio — foi um ajuste de 15 minutos na primeira refeição do dia.",
                "Dois corretores entraram na mesma imobiliária no mesmo mês. Um bateu o recorde de vendas do ano e o outro não vendeu um único apartamento. A diferença foi uma pergunta de 4 palavras que um deles fazia logo na abertura da ligação."
            ],
            "delivery_tip": "Comece olhando fixo para a lente sem sorrir nos primeiros 2 segundos. Use tom sóbrio de documentarista. Faça uma pausa de 1 segundo após 'A diferença não foi...'.",
            "organic_cta": "Salve este post para analisar a estrutura e comente 'COMPARAR' para receber o mapa mental das 3 decisões que mudam o patamar de qualquer [nicho]."
        },
        {
            "name": "Você Comete Estes Erros Silenciosos em [Habilidade]?",
            "source_ref": "Sherwin Cody: Você Comete Esses Erros em Inglês?",
            "framework": "PAS",
            "emotion": "Medo de Constrangimento / Status",
            "triggers": ["Ponto Cego", "Status Social", "Autoridade", "Curiosidade"],
            "why_it_works": "Ataca o medo invisível de estar passando vergonha ou perdendo oportunidades sem perceber. Ninguém quer ser o profissional que comete erros básicos de quem 'não sabe o que está fazendo'.",
            "formula": "Você comete algum destes 3 erros em [sua área/habilidade]? A maioria dos [público-alvo] acredita que está arrasando, mas na verdade está [consequência silenciosa e desagradável].",
            "examples": [
                "Você comete algum destes 3 erros ao negociar com clientes? A maioria dos prestadores de serviço acredita que falar muito transmite autoridade, mas na verdade está apenas revelando desespero e espantando os melhores contratos.",
                "Você comete esse erro invisível na esteira da academia? Mais de 90% das pessoas correm no ritmo errado achando que estão queimando gordura, quando na verdade estão apenas destruindo massa magra e travando o metabolismo.",
                "Você comete esses 2 erros na hora de postar no Instagram? Postar todo dia sem um mecanismo de retenção nos primeiros 3 segundos só serve para treinar o algoritmo a ignorar seu perfil."
            ],
            "delivery_tip": "Aponte o indicador sutilmente para a câmera ou mostre uma lista na tela com uma caneta vermelha. Tom de conselheiro próximo que quer te salvar de um desastre.",
            "organic_cta": "Quantos desses 3 você estava cometendo até hoje? Me conta aqui nos comentários e salve para revisar antes do seu próximo [trabalho/treino/post]."
        },
        {
            "name": "Eles Riram Quando Eu Sentei ao Piano... Mas Quando Comecei a Tocar!",
            "source_ref": "John Caples: Eles Riram Quando Sentei ao Piano",
            "framework": "Underdog Metamorphosis",
            "emotion": "Orgulho & Superação",
            "triggers": ["Superação", "Vingança Justa", "Prova Irrefutável", "Pertencimento"],
            "why_it_works": "A clássica jornada do subestimado que dá a volta por cima diante dos céticos. É a narrativa mais irresistível da psicologia humana porque todo mundo já se sentiu desacreditado em algum momento.",
            "formula": "Eles riram quando eu disse que iria [objetivo audacioso] sem [recurso comum/dinheiro/faculdade]. Mas quando viram [resultado mensurável em tempo recorde], o silêncio na sala foi absoluto.",
            "examples": [
                "Eles riram quando eu disse que ia faturar meus primeiros R$ 50 mil online sem ter nenhum seguidor famoso. Mas quando abri o painel de vendas no final do terceiro mês, ninguém mais fez piada.",
                "Minha família riu quando cortei o glúten e comecei a treinar às 6h da manhã. Disseram que duraria uma semana. Hoje, 2 anos depois e 18kg mais magro, são eles que me pedem conselho de cardápio.",
                "Todo mundo no escritório zombou quando recusei a promoção tradicional para montar meu próprio estúdio. Mas quando fechamos o terceiro contrato corporativo de 6 dígitos, os mesmos chefes me mandaram mensagem no LinkedIn."
            ],
            "delivery_tip": "Comece com um sorriso irônico ou um suspiro, olhando para baixo e levantando a cabeça devagar. Demonstre segurança inabalável, nunca arrogância infantil.",
            "organic_cta": "Já teve alguém que duvidou de você? Deixe um fogo nos comentários se você está construindo algo grande em silêncio. Salve para ver quando bater o cansaço."
        },
        {
            "name": "A Grande Farsa da Indústria de [Nicho] Revelada",
            "source_ref": "Newsweek: A Verdade Inconveniente que a Mídia Esconde",
            "framework": "Whistleblower & Inimigo Comum",
            "emotion": "Indignação & Revelação",
            "triggers": ["Inimigo Comum", "Informação Privilegiada", "Transparência Radical"],
            "why_it_works": "Posiciona o criador como um dissidente ético que está arriscando o próprio pescoço para falar a verdade crua que as grandes marcas ou falsos gurus escondem para lucrar.",
            "formula": "A indústria de [nicho] vai me odiar por gravar este vídeo, mas você tem o direito de saber a verdade: [conselho popular ou produto da moda] é uma farsa desenhada apenas para te manter dependente de [problema].",
            "examples": [
                "A indústria de suplementos vai me odiar por postar isso: você NÃO precisa gastar R$ 300 em BCAA e termogênicos para queimar gordura. O que eles não te contam é que 90% do seu resultado vem de duas coisas básicas que custam R$ 10 na feira.",
                "O mercado de marketing digital não quer que você saiba disso: postar 3 vezes por dia não vai te trazer clientes qualificados. Só vai queimar sua energia para enriquecer quem te vende pacotes de posts prontos.",
                "As grandes marcas de dermocosméticos odeiam esse segredo: você não precisa de uma rotina coreana de 12 passos para ter uma pele limpa. Três ingredientes ativos de farmácia popular resolvem 95% das queixas."
            ],
            "delivery_tip": "Use iluminação natural e tom confidencial, como se estivesse sussurrando algo confidencial nos bastidores de um evento do setor.",
            "organic_cta": "Você já caiu nessa mentira antes? Comente 'VERDADE' para receber no direct o guia gratuito desmascarando os 5 maiores mitos de [nicho]."
        },
        {
            "name": "O Método do Preguiçoso Inteligente (Alta Alavancagem)",
            "source_ref": "Joe Karbo: The Lazy Man's Way to Riches",
            "framework": "Minimum Viable Effort / 80-20",
            "emotion": "Alívio & Curiosidade",
            "triggers": ["Lei do Menor Esforço", "Alavancagem", "Simplicidade", "Alívio"],
            "why_it_works": "As pessoas estão exaustas de ouvir que precisam trabalhar 16 horas por dia ou passar fome para ter resultados. Quando alguém apresenta uma rota mais inteligente e com menos atrito, a atenção é imediata.",
            "formula": "Eu sou preguiçoso demais para [processo doloroso e tradicional]. Por isso, criei um sistema de [número] passos que me dá o dobro do resultado gastando apenas [tempo/esforço mínimo].",
            "examples": [
                "Eu tenho preguiça demais de ficar 4 horas por dia gravando e editando vídeos para as redes. Por isso uso este sistema de 30 minutos na segunda-feira que abastece meu feed para o mês inteiro.",
                "Eu não tenho paciência para dietas malucas que pesam até a folha de alface. Uso a regra das 3 porções simples que me mantém com 10% de gordura sem nunca deixar de comer pizza no fim de semana.",
                "Eu odeio fazer prospecção fria ligando para 50 estranhos por dia. Troquei essa tortura por um único ativo de conteúdo que atrai 5 leads qualificados direto para o meu WhatsApp toda semana."
            ],
            "delivery_tip": "Tom calmo, relaxado, sem afobação. Mostre na prática a simplicidade da ferramenta ou do método na tela do celular ou computador.",
            "organic_cta": "Gostou da lógica? Salve este vídeo para implementar hoje e comente 'SISTEMA' para eu te mandar o passo a passo resumido."
        },
        {
            "name": "A Confissão Incômoda do Especialista",
            "source_ref": "Fly Fisherman: O Prazer Solitário do Pescador Mestre",
            "framework": "Radical Vulnerability",
            "emotion": "Conexão & Empatia",
            "triggers": ["Vulnerabilidade", "Honestidade Brutal", "Humanização"],
            "why_it_works": "Num mar de pessoas perfeitas e ostentação vazia na internet, admitir um erro do passado ou uma fraqueza com total transparência gera confiança imediata e desarma qualquer ceticismo.",
            "formula": "Eu passei [número] anos ensinando [conceito clássico], mas hoje preciso vir a público admitir que eu estava errado. A verdade é que [nova constatação real].",
            "examples": [
                "Passei 5 anos dizendo para os meus alunos que tráfego pago era a única solução para escalar um negócio. Hoje preciso admitir publicamente que eu estava errado: sem uma oferta única e conteúdo de retenção, colocar dinheiro em anúncios é apenas queimar caixa.",
                "Eu passei 3 anos prescrevendo jejum intermitente como a cura milagrosa para todo mundo. Hoje vejo que em mulheres sob estresse crônico, isso pode desregular a tireoide. Precisei errar na prática para aprender a modular a estratégia.",
                "Eu acreditava piamente que para crescer na carreira você tinha que ser o primeiro a chegar e o último a sair da empresa. Me custou um burnout e um divórcio para entender que autoridade vem de resultados estratégicos, não de horas sentado na cadeira."
            ],
            "delivery_tip": "Olhar sincero, fala pausada, sem música de fundo nos primeiros 5 segundos. Permita que o peso da constatação crie silêncio e conexão.",
            "organic_cta": "Você já teve que mudar de opinião sobre algo que defendia com unhas e dentes? Me conta aqui embaixo, quero ler sua experiência."
        },
        {
            "name": "O Fator Invisível de 1% (O Efeito Dominó)",
            "source_ref": "The Coat-Hanger That Saved a Life",
            "framework": "Micro-Cause, Macro-Effect",
            "emotion": "Fascínio & Urgência",
            "triggers": ["Efeito Borboleta", "Curiosidade Específica", "Simplicidade"],
            "why_it_works": "Pessoas adoram explicações elegantes onde uma causa microscópica gera um impacto monumental. Transforma um problema complexo em uma alavanca simples de girar.",
            "formula": "Não foi [grande evento/grande sacrifício] que [resolveu o problema ou causou a ruína]. Foi um detalhe invisível de 1% que quase ninguém repara: [mecanismo específico].",
            "examples": [
                "Não foi o valor da proposta nem o tamanho da empresa que fez o cliente fechar o contrato de R$ 80 mil. Foi uma única linha no rodapé do e-mail de follow-up que quebrou a objeção de risco.",
                "Não foi o treino pesado na academia que tirou a dor crônica nas costas dele. Foi o ajuste de 3 centímetros na altura do monitor da mesa de trabalho.",
                "O que fez esse Reels bater 1,4 milhão de visualizações não foi a edição de cinema nem o equipamento caro. Foi uma quebra de padrão visual no segundo 0:02 que fez as pessoas assistirem até o fim."
            ],
            "delivery_tip": "Apresente um objeto pequeno ou aponte para um detalhe minúsculo na tela para ilustrar o conceito de micro-alavanca.",
            "organic_cta": "Salve para não esquecer de aplicar esse ajuste de 1% na sua próxima tentativa e compartilhe com um amigo que precisa ver isso."
        },
        {
            "name": "A Carta de Advertência Urgente (Preventive Authority)",
            "source_ref": "The Warning Letter That Saved 10,000 Homes",
            "framework": "Warning / Future Pacing",
            "emotion": "Urgência & Cuidado",
            "triggers": ["Aversão à Perda", "Prevenção", "Autoridade Protetora"],
            "why_it_works": "A aversão à perda é 2,5 vezes mais potente do que o desejo de ganho. Quando você alerta alguém sobre um perigo iminente antes que aconteça, você se torna o conselheiro indispensável.",
            "formula": "Se você está pensando em [ação comum/decisão] nos próximos [período de tempo], pare tudo o que está fazendo por 60 segundos e assista a este vídeo antes de tomar qualquer atitude.",
            "examples": [
                "Se você está pensando em pedir demissão para empreender no digital nos próximos 30 dias, pare tudo e assista a este vídeo antes de dar esse passo no escuro.",
                "Se você começou a tomar creatina ou whey protein esta semana, preste muita atenção neste detalhe sobre hidratação para não sobrecarregar seus rins à toa.",
                "Se você está prestes a assinar um contrato de aluguel comercial, verifique esta cláusula específica agora antes que seja tarde demais para renegociar."
            ],
            "delivery_tip": "Gesto firme com as mãos pedindo calma ou atenção. Olhar sério e postura de quem está protegendo o ouvinte de uma armadilha real.",
            "organic_cta": "Encaminhe este aviso agora para alguém que está prestes a cometer esse erro. Você pode poupar muito tempo e dor de cabeça a essa pessoa."
        },
        {
            "name": "O Teste Rápido de 30 Segundos",
            "source_ref": "Are You Fit to Be an Executive?",
            "framework": "Interactive Diagnostic",
            "emotion": "Autoavaliação & Curiosidade",
            "triggers": ["Interatividade", "Ego", "Auto-descoberta", "Engajamento"],
            "why_it_works": "Força o usuário a parar o feed porque ele precisa responder internamente às perguntas. Transforma o espectador passivo em participante ativo da mensagem.",
            "formula": "Faça este teste de 30 segundos comigo: levante um dedo para cada uma destas 3 situações que já aconteceram com você em [área]. Se você levantar 2 ou mais, temos um diagnóstico claro.",
            "examples": [
                "Faça este teste rápido comigo: abaixe um dedo se você acorda cansado mesmo dormindo 8 horas; se perde o foco depois do almoço; e se precisa de 4 xícaras de café para funcionar. Se abaixou 2, seu problema não é cansaço — é resistência à insulina.",
                "Teste de 30 segundos para saber se seu perfil no Instagram tem futuro: abaixe um dedo se seus stories têm menos de 5% de visualizações em relação aos seguidores; se ninguém responde suas caixas de perguntas; e se seus posts só recebem curtidas de parentes. Hora de mudar a rota.",
                "Diagnóstico rápido de precificação: você tem medo de passar o preço na hora? Seus clientes sempre pedem desconto? Você não consegue tirar férias sem a empresa parar? Se marcou 2, você não tem um negócio, tem um emprego mal pago."
            ],
            "delivery_tip": "Conte nos dedos diante da câmera junto com o público, mantendo ritmo dinâmico e marcante.",
            "organic_cta": "Quantos dedos você abaixou? Comente aqui embaixo com honestidade e salve para comparar seu progresso daqui a 30 dias."
        },
        {
            "name": "A Pergunta Que 99% Erram na Resposta",
            "source_ref": "What Really Makes a Leader Great?",
            "framework": "Paradoxical Question",
            "emotion": "Provocação Intelectual",
            "triggers": ["Curiosidade", "Desafio ao Intelecto", "Efeito Dunning-Kruger"],
            "why_it_works": "Desafia o conhecimento estabelecido do público. Quando as pessoas percebem que a resposta óbvia está errada, elas ficam desesperadas pela resposta correta.",
            "formula": "O que você acha que é mais importante para [resultado desejado]: [Opção A famosa] ou [Opção B famosa]? Se você respondeu qualquer uma das duas, caiu na armadilha que mantém 95% das pessoas travadas.",
            "examples": [
                "O que você acha que faz um vídeo viralizar: a qualidade da câmera ou a edição dinâmica? Se você escolheu qualquer uma das duas, errou feio. O fator número 1 é o gancho emocional nos primeiros 2 segundos.",
                "O que é mais determinante para emagrecer com saúde: comer menos carboidrato ou fazer mais aeróbico? A ciência já provou que nenhuma das duas é a chave mestra — o fator decisivo é o consumo proteico ajustado.",
                "O que define o sucesso de uma negociação: ter o melhor preço ou a melhor lábia? Nenhuma das duas. O fator decisivo é quem tem o melhor ponto de partida e a menor pressa de fechar."
            ],
            "delivery_tip": "Faça a pergunta com sobrancelhas levantadas, espere 1 segundo, balance a cabeça negativamente e revele a resposta com autoridade tranquila.",
            "organic_cta": "Qual tinha sido o seu palpite inicial? Escreva aqui nos comentários para eu ver quem acertou e salve para nunca mais esquecer a regra real."
        }
    ]

    # Expandir gerando variações para cada carta do acervo
    for i, let in enumerate(letters):
        arch = archetypes[i % len(archetypes)]
        niche = let.get("niche") or "Negócios & Estratégia"
        letter_title = let.get("title") or "Carta Clássica"
        author = let.get("author") or "Mestre do Copywriting"
        unique_mech = let.get("unique_mechanism") or "Mecanismo persuasivo de alta retenção"
        lessons = let.get("key_lessons") or ["Prender atenção nos primeiros segundos", "Usar autoridade autêntica"]
        
        hook_item = {
            "title": f"Gancho: {arch['name']} — [Insp. {letter_title.split(':')[0]}]",
            "category": "Ganchos",
            "item_type": "hook",
            "niche": niche,
            "product_type": "Template de Gancho Social",
            "offer_type": "Atração Orgânica",
            "awareness_level": let.get("awareness_level") or "Problem Aware",
            "framework": arch["framework"],
            "primary_emotion": arch["emotion"],
            "psychological_triggers": arch["triggers"],
            "big_idea": f"Adaptar o gancho lendário de '{letter_title}' para reter o público nos primeiros 3 segundos de vídeos curtos e carrosséis.",
            "hook": arch["formula"],
            "unique_mechanism": unique_mech,
            "key_lessons": lessons + [f"Gatilho ativo: {', '.join(arch['triggers'][:3])}"],
            "why_it_worked": arch["why_it_works"],
            "source_letter_title": letter_title,
            "source_letter_author": author,
            "archetype": arch["name"],
            "social_format": "Reels / Shorts / TikTok / Carrossel",
            "fill_in_template": arch["formula"],
            "practical_examples": arch["examples"],
            "delivery_tip": arch["delivery_tip"],
            "organic_cta": arch["organic_cta"],
            "body_text": f"""# {arch['name']}
*Inspirado na clássica carta: "{letter_title}" de {author}*

---

### 🧠 Autópsia & Mecanismo Psicológico
{arch['why_it_works']}

- **Gatilhos Psicológicos Primários:** {', '.join(arch['triggers'])}
- **Nível de Consciência Recomendado:** {let.get('awareness_level', 'Problem Aware')}
- **Emoção Dominante:** {arch['emotion']}
- **Framework de Origem:** {arch['framework']}

---

### 🎯 Fórmula Universal Preenchível (Plug & Play)
> "{arch['formula']}"

---

### 💼 3 Exemplos Reais de Aplicação Prática

**1. Exemplo no Nicho de Negócios & Vendas:**
{arch['examples'][0]}

**2. Exemplo no Nicho de Saúde, Fitness & Produtividade:**
{arch['examples'][1]}

**3. Exemplo no Nicho de Carreira & Desenvolvimento Pessoal:**
{arch['examples'][2]}

---

### 🎬 Instruções de Gravação & Linguagem Corporal
- **Enquadramento & Expressão:** {arch['delivery_tip']}
- **Tempo de Retenção:** Primeiros 0 a 3 segundos são críticos. Não dê 'bom dia' nem se apresente; entre direto no impacto da frase.
- **Chamada de Ação Sugerida:** "{arch['organic_cta']}"
""",
            "tags": ["Gancho", "Hook", "Engenharia Reversa", arch["framework"], niche]
        }
        hooks.append(hook_item)
        if len(hooks) >= 55:
            break
            
    return hooks


def build_script_templates(letters):
    """
    Gera templates completos de Roteiros para Reels/Shorts/TikToks baseados nas cartas históricas.
    """
    scripts = []
    
    script_models = [
        {
            "name": "Roteiro: A Quebra do Inimigo Invisível",
            "target_duration": "45 a 60 segundos",
            "style": "Direto, autoral e provocativo",
            "beat_breakdown": [
                {
                    "time": "00:00 - 00:03",
                    "action": "Gancho Visual e Quebra de Padrão",
                    "dialogue": "Pare de fazer [hábito comum que todos recomendam]. Você só está perdendo tempo.",
                    "notes": "Olhe direto para a lente com expressão séria. Texto em letras garrafais no centro da tela."
                },
                {
                    "time": "00:03 - 00:15",
                    "action": "Apresentação da Tensão & Inimigo Comum",
                    "dialogue": "A maioria das pessoas passa meses se esforçando em [área], achando que o segredo é [esforço bruto], mas ninguém te avisou que o jogo mudou.",
                    "notes": "Mudança rápida de enquadramento (corte para câmera mais fechada). Ritmo dinâmico."
                },
                {
                    "time": "00:15 - 00:35",
                    "action": "O Mecanismo Único (A Virada Epifânica)",
                    "dialogue": "O que realmente separa quem tem resultado de quem se frustra é um único pilar: [Mecanismo Único]. Quando você vira essa chave, acontece o seguinte...",
                    "notes": "Mostre um gráfico simples desenhado num papel ou aponte para um elemento na tela."
                },
                {
                    "time": "00:35 - 00:48",
                    "action": "Aplicação Prática em 2 Passos",
                    "dialogue": "Passo 1: elimine [distração]. Passo 2: concentre toda a sua energia em [alavanca real].",
                    "notes": "Numere nos dedos com clareza para manter a retenção visual."
                },
                {
                    "time": "00:48 - 00:60",
                    "action": "CTA Orgânico de Alto Status",
                    "dialogue": "Se você quer o checklist exato para implementar isso hoje, comente 'ROTEIRO' que eu te mando no direct. Salve para revisar antes de agir.",
                    "notes": "Sorriso sutil de encerramento, sem enrolação. Corte seco imediatamente após a última palavra."
                }
            ]
        },
        {
            "name": "Roteiro: O Contraste dos Dois Caminhos",
            "target_duration": "50 a 60 segundos",
            "style": "Narrativo e Inspiracional",
            "beat_breakdown": [
                {
                    "time": "00:00 - 00:03",
                    "action": "Gancho de Contraste Extremo",
                    "dialogue": "Duas pessoas começaram com a mesma idade e os mesmos recursos. Por que uma venceu e a outra travou?",
                    "notes": "Caminhando em direção à câmera ou sentado em uma mesa de trabalho organizada."
                },
                {
                    "time": "00:03 - 00:18",
                    "action": "Pintando o Cenário de Frustração",
                    "dialogue": "A primeira pessoa fez o que todo mundo mandou fazer: acordou mais cedo, trabalhou 14 horas e fez mais do mesmo. Resultado: burnout e a conta bancária estagnada.",
                    "notes": "Tom de empatia profunda. O espectador deve se identificar imediatamente com essa dor."
                },
                {
                    "time": "00:18 - 00:38",
                    "action": "A Revelação da Alavanca Oculta",
                    "dialogue": "A segunda pessoa entendeu uma lei simples do mercado: esforço sem alavancagem é só cansaço. Em vez de remar mais forte, ela mudou a direção do barco usando [Mecanismo].",
                    "notes": "Aproxime-se da lente. Tom confidencial e seguro."
                },
                {
                    "time": "00:38 - 00:50",
                    "action": "A Lição Autoral",
                    "dialogue": "Você não precisa de mais força de vontade. Você precisa de um método que multiplique cada hora que você investe em [nicho].",
                    "notes": "Pausa de 1 segundo para deixar o conceito assentar na mente do usuário."
                },
                {
                    "time": "00:50 - 00:60",
                    "action": "CTA para Salvamento & Comunidade",
                    "dialogue": "Salve este vídeo para lembrar disso toda vez que se sentir sobrecarregado, e me siga para virar essa chave de vez.",
                    "notes": "Corte limpo."
                }
            ]
        },
        {
            "name": "Roteiro: O Diagnóstico Rápido de 3 Sinais",
            "target_duration": "40 a 50 segundos",
            "style": "Educativo, Rápido e Hipnótico",
            "beat_breakdown": [
                {
                    "time": "00:00 - 00:03",
                    "action": "Interrupção de Padrão com Diagnóstico",
                    "dialogue": "Três sinais claros de que você está estagnado em [área] sem perceber:",
                    "notes": "Dedo número 1 levantado na altura dos olhos. Legenda grande com contorno destacado."
                },
                {
                    "time": "00:03 - 00:14",
                    "action": "Sinal Número 1 (A Armadilha Comum)",
                    "dialogue": "Primeiro sinal: você estuda muito mas não executa quase nada por medo de imperfeição.",
                    "notes": "Corte de câmera para o lado oposto."
                },
                {
                    "time": "00:14 - 00:26",
                    "action": "Sinal Número 2 (A Ilusão de Produtividade)",
                    "dialogue": "Segundo sinal: você passa o dia ocupado com tarefas operacionais pequenas que não geram autoridade nem receita.",
                    "notes": "Olhar firme."
                },
                {
                    "time": "00:26 - 00:40",
                    "action": "Sinal Número 3 e Solução Imediata",
                    "dialogue": "Terceiro sinal: você ainda não tem um processo documentado de [Mecanismo]. E a solução é mais simples do que parece: comece eliminando [hábito tóxico].",
                    "notes": "Demonstração de solução."
                },
                {
                    "time": "00:40 - 00:50",
                    "action": "CTA de Alto Engajamento",
                    "dialogue": "Quantos desses sinais você reconheceu na sua rotina? Seja honesto e comente o número aqui embaixo.",
                    "notes": "Fim do vídeo com loop sutil para reiniciar."
                }
            ]
        }
    ]

    for i, let in enumerate(letters):
        model = script_models[i % len(script_models)]
        niche = let.get("niche") or "Negócios & Estratégia"
        letter_title = let.get("title") or "Carta Histórica"
        author = let.get("author") or "Copywriter Mestre"
        unique_mech = let.get("unique_mechanism") or "Sistema proprietário de posicionamento"
        
        # Constrói o texto formatado do roteiro
        beats_text = ""
        for b in model["beat_breakdown"]:
            beats_text += f"\n#### ⏱️ [{b['time']}] {b['action']}\n"
            beats_text += f"- **Fala:** \"{b['dialogue']}\"\n"
            beats_text += f"- **Direção / Câmera:** *{b['notes']}*\n"

        script_item = {
            "title": f"Roteiro Reels: {model['name']} — [{letter_title.split(':')[0]}]",
            "category": "Roteiros",
            "item_type": "script",
            "niche": niche,
            "product_type": "Roteiro de Vídeo Curto (Reels / TikTok)",
            "offer_type": "Conteúdo de Autoridade",
            "awareness_level": let.get("awareness_level") or "Problem Aware",
            "framework": let.get("framework") or "Story-Lesson-Pitch",
            "primary_emotion": let.get("primary_emotion") or "Esperança",
            "psychological_triggers": ["Retenção", "Curiosidade", "Autoridade", "Quebra de Padrão"],
            "big_idea": f"Roteiro de alta retenção estruturado a partir da narrativa persuasiva de '{letter_title}'.",
            "hook": model["beat_breakdown"][0]["dialogue"],
            "unique_mechanism": unique_mech,
            "key_lessons": [
                f"Duração sugerida: {model['target_duration']}",
                f"Estilo de entrega: {model['style']}",
                "Foco absoluto nos primeiros 3 segundos para bater 80%+ de retenção"
            ],
            "why_it_worked": f"Utiliza a mecânica dramática de '{letter_title}' sintetizada para o algoritmo de vídeos verticais (watch time + saves).",
            "source_letter_title": letter_title,
            "source_letter_author": author,
            "archetype": model["name"],
            "social_format": "Reels / TikTok / YouTube Shorts (9:16)",
            "body_text": f"""# 🎬 {model['name']}
*Engenharia reversa aplicada da obra: "{letter_title}" ({author})*

- **Formato:** Vídeo Vertical 9:16 (Reels, TikTok, Shorts)
- **Duração Ideal:** {model['target_duration']}
- **Tom de Voz:** {model['style']}
- **Objetivo Central:** Reter o público até o final, gerar salvamentos e atrair seguidores qualificados.

---

### 📋 Roteiro Passo a Passo (Beat-by-Beat)
{beats_text}

---

### 📝 Template Preenchível para Gravação Imediata

```text
[GANCHO 0-3s]: "Pare de fazer [ERRO COMUM]. Você só está perdendo tempo com [ÁREA]."
[AGITAÇÃO 3-15s]: "A maioria das pessoas em [NICHO] acredita que o segredo é [ESFORÇO TRADICIONAL], mas a verdade é que isso só gera [FRUSTRAÇÃO]."
[EPIFANIA 15-35s]: "O que realmente funciona é focar em {unique_mech}. Veja como funciona: [EXPLICAÇÃO SIMPLES]."
[PRÁTICA 35-50s]: "Para aplicar isso hoje, faça isso: primeiro [PASSO 1], segundo [PASSO 2]."
[CTA 50-60s]: "Comente a palavra [CHAVE] para receber o material complementar no direct e salve este vídeo."
```

---

### 💡 Recomendações de Edição & Direção
1. **Cortes de Câmera:** Faça um corte ou zoom a cada 3 a 5 segundos para renovar a atenção do cérebro.
2. **Legendas:** Utilize legendas dinâmicas com cores de destaque (amarelo ou branco em fundo escuro).
3. **Trilha Sonora:** Use música instrumental de baixa intensidade (Lo-Fi ou batida sutil de suspense/foco).
""",
            "tags": ["Roteiro", "Reels", "TikTok", "Vídeo Curto", niche]
        }
        scripts.append(script_item)
        if len(scripts) >= 55:
            break
            
    return scripts


def build_carousel_templates(letters):
    """
    Gera templates minuciosos de Carrosséis (Instagram / LinkedIn) slide por slide baseados nas cartas.
    """
    carousels = []
    
    carousel_structures = [
        {
            "name": "Carrossel: O Guia Definitivo de Desconstrução",
            "num_slides": 10,
            "slides_blueprint": [
                ("Slide 1 (Capa)", "A grande mentira sobre [Tema] que você ouviu a vida toda (e o que fazer no lugar).", "Fundo escuro, tipografia editorial elegante em alto contraste, seta indicando deslize."),
                ("Slide 2 (A Ilusão)", "Você provavelmente foi ensinado que para ter [Resultado] você precisava de [Solução Clássica Dolorosa].", "Texto centralizado, respiro visual, tom acolhedor."),
                ("Slide 3 (O Efeito Real)", "Mas na prática, o que acontece é exatamente o oposto: [Frustração, perda de dinheiro ou exaustão].", "Destaque em cor de alerta (vermelho/dourado) para a consequência indesejada."),
                ("Slide 4 (A Virada Epifânica)", "A virada de jogo aconteceu quando descobrimos que o problema nunca foi a sua dedicação. Foi a ferramenta.", "Frase curta de impacto no centro do slide."),
                ("Slide 5 (O Pilar 1)", "Pilar 1: [Fundamento A]. Como aplicar em 15 minutos sem complicações.", "Lista numerada com ícone e exemplo concreto."),
                ("Slide 6 (O Pilar 2)", "Pilar 2: [Fundamento B]. O erro que você deve evitar a todo custo.", "Caixa de 'Faça isso' vs 'Não faça aquilo'."),
                ("Slide 7 (O Pilar 3)", "Pilar 3: [Fundamento C]. A alavanca de longo prazo que cria consistência.", "Diagrama ou fluxo de 3 passos."),
                ("Slide 8 (A Tese Autoral)", "Resumo em uma frase: Menos [esforço inútil], mais [alavancagem inteligente].", "Design limpo, tipografia clássica, frase altamente compartilhável nos stories."),
                ("Slide 9 (Checklist Rápido)", "Sua autoavaliação: Você tem o pilar 1 ativo? E o 2? Se faltar o 3, ajuste hoje.", "3 caixas de seleção estilo checkbox."),
                ("Slide 10 (Slide de Ação)", "Gostou desta análise? Toque no botão Salvar abaixo para consultar sempre que precisar e comente 'GUIA' para receber o PDF no direct.", "Seta apontando para o ícone de salvar do Instagram.")
            ]
        },
        {
            "name": "Carrossel: Estudo de Caso Passo a Passo",
            "num_slides": 8,
            "slides_blueprint": [
                ("Slide 1 (Capa)", "Como [Pessoa/Empresa] saiu de [Ponto de Dor] para [Resultado Notável] em [Prazo].", "Headline provocativa com números reais e credibilidade."),
                ("Slide 2 (O Ponto de Partida)", "O cenário parecia impossível: sem orçamento, sem audiência e com a concorrência dominando o setor.", "Narrativa empática que reflete a realidade do seguidor."),
                ("Slide 3 (A Tentativa Frustrada)", "A primeira tentativa seguiu o conselho padrão do mercado. O resultado foi um fracasso previsível.", "Quebra de expectativa."),
                ("Slide 4 (A Descoberta do Mecanismo)", "Foi aí que entrou a estratégia inspirada em [Princípio Persuasivo]. Não para vender, mas para gerar valor inevitável.", "Explicação do mecanismo único."),
                ("Slide 5 (A Execução Prática)", "Exatamente o que foi feito nas primeiras 4 semanas de implementação.", "Passos práticos e transparentes."),
                ("Slide 6 (Os Resultados)", "O resultado não foi apenas [métrica de vaidade], mas [resultado sustentável real].", "Comparativo antes e depois."),
                ("Slide 7 (Como Você Pode Aplicar)", "Você não precisa de 10 anos de experiência para replicar isso. Basta seguir esta ordem:", "Framework simplificado."),
                ("Slide 8 (CTA)", "Se este estudo te ajudou a enxergar uma nova saída, compartilhe no seu story e salve o post.", "Chamada elegante e sem desespero.")
            ]
        }
    ]

    for i, let in enumerate(letters):
        structure = carousel_structures[i % len(carousel_structures)]
        niche = let.get("niche") or "Negócios & Estratégia"
        letter_title = let.get("title") or "Carta Lendária"
        author = let.get("author") or "Copywriter Clássico"
        unique_mech = let.get("unique_mechanism") or "Mecanismo autoral de diferenciação"
        
        slides_text = ""
        for s_title, s_content, s_visual in structure["slides_blueprint"]:
            slides_text += f"\n#### 🖼️ {s_title}\n"
            slides_text += f"- **Texto do Slide:** \"{s_content}\"\n"
            slides_text += f"- **Direção Visual:** *{s_visual}*\n"

        carousel_item = {
            "title": f"Carrossel: {structure['name']} — [{letter_title.split(':')[0]}]",
            "category": "Carrosséis",
            "item_type": "carousel",
            "niche": niche,
            "product_type": "Template de Carrossel Instagram / LinkedIn",
            "offer_type": "Conteúdo Salvável",
            "awareness_level": let.get("awareness_level") or "Problem Aware",
            "framework": let.get("framework") or "Story-Lesson-Pitch",
            "primary_emotion": let.get("primary_emotion") or "Inspiração",
            "psychological_triggers": ["Saves Massivos", "Compartilhamento", "Autoridade Visual", "Clareza"],
            "big_idea": f"Carrossel educativo de alta retenção visual inspirado na progressão argumentativa de '{letter_title}'.",
            "hook": structure["slides_blueprint"][0][1],
            "unique_mechanism": unique_mech,
            "key_lessons": [
                f"Total de slides: {len(structure['slides_blueprint'])} slides",
                "Desenvolvido especificamente para gerar taxas de salvamento acima de 12%",
                "Ideal para demonstrar autoridade técnica sem ser chato"
            ],
            "why_it_worked": f"Adapta a estrutura persuasiva de '{letter_title}' para o formato de múltiplos slides, criando micro-compromissos a cada passada de tela.",
            "source_letter_title": letter_title,
            "source_letter_author": author,
            "archetype": structure["name"],
            "social_format": "Carrossel Instagram (1080x1350 - 4:5)",
            "body_text": f"""# 📑 {structure['name']}
*Baseado na arquitetura argumentativa de: "{letter_title}" ({author})*

- **Formato Recomendado:** Carrossel Instagram / PDF LinkedIn (4:5 vertical ou 1:1)
- **Quantidade de Slides:** {len(structure['slides_blueprint'])}
- **Objetivo Principal:** Maximizar salvamentos (saves) e reposts nos Stories.

---

### 🎨 Roteiro Slide por Slide (Capa até o CTA)
{slides_text}

---

### 🛠️ Dicas de Design & Diagramação
1. **Slide 1 (Capa):** Utilize cores de alto contraste com o feed (ex: fundo preto ou bege escuro com texto dourado ou branco).
2. **Ritmo de Leitura:** Nenhum slide deve ultrapassar 40 palavras. O leitor precisa bater o olho e assimilar a ideia em menos de 4 segundos por slide.
3. **Micro-ganchos de Continuidade:** No canto inferior direito de cada slide, coloque uma pequena seta sutil para convidar o dedo do usuário a rolar.
4. **Slide Final:** Peça especificamente o **Salvamento**. Carrosséis salvos sinalizam alta relevância ao algoritmo e destravam entrega orgânica contínua.
""",
            "tags": ["Carrossel", "Instagram", "LinkedIn", "Design Editorial", niche]
        }
        carousels.append(carousel_item)
        if len(carousels) >= 55:
            break
            
    return carousels


def build_ad_templates(letters):
    """
    Gera templates minuciosos de Anúncios de Alta Conversão (Meta Ads, Stories e Feeds)
    voltados para captação de leads, crescimento de audiência e distribuição de conteúdo.
    """
    ads = []
    
    ad_models = [
        {
            "name": "Anúncio: A Carta Aberta de Posicionamento",
            "format": "Feed Carrossel ou Vídeo Reels (Meta Ads)",
            "objective": "Atração de Seguidores Qualificados & Captação de Leads",
            "hook_script": "Uma mensagem direta para todo [Público] que está cansado de [Dor Primária].",
            "caption_copy": """ATENÇÃO: Se você trabalha com [Área] e sente que está trabalhando o dobro para receber a metade, este recado é para você.

A maioria dos conselhos que você lê por aí foi feito para um mercado que não existe mais.

Continuar insistindo em [Estratégia Ultrapassada] só vai queimar o seu caixa e drenar a sua energia.

Nós preparamos um dossiê prático de 12 páginas revelando exatamente como [Mecanismo Único] está permitindo que [Público] alcance [Resultado Desejado] sem precisar de [Grande Sacrifício].

Toque no botão 'Saiba Mais' abaixo e acesse o material gratuitamente enquanto ele ainda está disponível.""",
            "button_text": "Saiba Mais"
        },
        {
            "name": "Anúncio: O Dilema dos 3 Segundos (Reels Ad)",
            "format": "Vídeo Vertical Reels 9:16",
            "objective": "Lead Magnet & Entrada no Funil de Autoridade",
            "hook_script": "Se você pudesse mudar uma única coisa no seu [Negócio/Rotina] hoje, o que seria?",
            "caption_copy": """Não adianta tentar consertar 10 coisas ao mesmo tempo.

Quem tenta fazer tudo ao mesmo tempo acaba travado no mesmo lugar mês após mês.

Existe um único gargalo que, quando corrigido, destrava 80% do seu resultado em [Nicho].

Gravamos uma aula direta ao ponto de 18 minutos mostrando o passo a passo exato para identificar e destravar esse ponto no seu negócio.

Toque no botão abaixo e assista agora gratuitamente.""",
            "button_text": "Assistir Vídeo"
        },
        {
            "name": "Anúncio: O Teste de Elegibilidade (Stories Ad)",
            "format": "Stories Vertical com Enquete Interativa",
            "objective": "Qualificação de Audiência e Conversão via DM",
            "hook_script": "Você passaria neste teste rápido de [Área]? Descubra em 2 cliques.",
            "caption_copy": """Descubra agora em qual nível de maturidade o seu [Projeto/Negócio] se encontra.

Criamos um diagnóstico interativo de 5 perguntas para apontar exatamente onde você está perdendo tempo e dinheiro.

Ao final do teste, você recebe um plano de ação personalizado gratuito.

Arraste para cima ou toque no botão para começar.""",
            "button_text": "Fazer Teste Grátis"
        }
    ]

    for i, let in enumerate(letters):
        model = ad_models[i % len(ad_models)]
        niche = let.get("niche") or "Negócios & Estratégia"
        letter_title = let.get("title") or "Carta Campeã"
        author = let.get("author") or "Copywriter Clássico"
        unique_mech = let.get("unique_mechanism") or "Mecanismo único testado"
        
        ad_item = {
            "title": f"Anúncio: {model['name']} — [{letter_title.split(':')[0]}]",
            "category": "Anúncios",
            "item_type": "ad",
            "niche": niche,
            "product_type": "Template de Anúncio de Alta Conversão",
            "offer_type": "Distribuição & Captura",
            "awareness_level": let.get("awareness_level") or "Problem Aware",
            "framework": let.get("framework") or "AIDA",
            "primary_emotion": let.get("primary_emotion") or "Desejo & Curiosidade",
            "psychological_triggers": ["Urgência Real", "Curiosidade Específica", "Baixo Risco", "Alta Relevância"],
            "big_idea": f"Anúncio de alta conversão estruturado sobre os princípios de resposta direta da carta '{letter_title}'.",
            "hook": model["hook_script"],
            "unique_mechanism": unique_mech,
            "key_lessons": [
                f"Formato ideal: {model['format']}",
                f"Objetivo de campanha: {model['objective']}",
                f"CTA recomendada no botão: '{model['button_text']}'"
            ],
            "why_it_worked": f"Elimina a sensação de 'vendedor chato' ao entregar uma promessa clara de diagnóstico ou conteúdo gratuito de alto valor.",
            "source_letter_title": letter_title,
            "source_letter_author": author,
            "archetype": model["name"],
            "social_format": model["format"],
            "body_text": f"""# 📢 {model['name']}
*Adaptado da estratégia de resposta direta de: "{letter_title}" ({author})*

- **Formato Recomendado:** {model['format']}
- **Objetivo da Campanha:** {model['objective']}
- **Chamada do Botão (CTA):** {model['button_text']}

---

### 🎯 Gancho Visual & Fala Inicial (Primeiros 3s)
> "{model['hook_script']}"

---

### 📝 Copy Completa para a Legenda / Criativo

```text
{model['caption_copy']}
```

---

### ⚙️ Instruções de Segmentação & Tráfego Pago
1. **Público Recomendado:** Aberto qualificado com interesses em [Nicho] ou Lookalike 1% de engajamento dos últimos 90 dias.
2. **Criativo Visual:** Vídeo gravado em ambiente autêntico (sem iluminação artificial excessiva) para parecer conteúdo nativo do feed, não anúncio genérico.
3. **Métrica Norte:** Custo por Lead (CPL) ou Custo por Seguidor Qualificado (CPS).
""",
            "tags": ["Anúncio", "Meta Ads", "Tráfego Pago", "Captação", niche]
        }
        ads.append(ad_item)
        if len(ads) >= 50:
            break
            
    return ads


def sync_all_templates_to_database_and_json():
    print("Iniciando carregamento do acervo mestre de cartas...")
    letters = load_master_letters()
    print(f"Total de cartas mestres carregadas: {len(letters)}")

    print("\n1. Gerando Ganchos (Hooks) minuciosos...")
    hooks = build_hook_templates(letters)
    print(f"   -> {len(hooks)} templates de Ganchos gerados.")

    print("\n2. Gerando Roteiros para Reels/Shorts/TikTok...")
    scripts = build_script_templates(letters)
    print(f"   -> {len(scripts)} templates de Roteiros gerados.")

    print("\n3. Gerando Carrosseis completos slide por slide...")
    carousels = build_carousel_templates(letters)
    print(f"   -> {len(carousels)} templates de Carrosseis gerados.")

    print("\n4. Gerando Anuncios de Alta Conversao...")
    ads = build_ad_templates(letters)
    print(f"   -> {len(ads)} templates de Anuncios gerados.")

    all_new_templates = hooks + scripts + carousels + ads
    total_templates = len(all_new_templates)
    print(f"\nTotal de novos templates derivados: {total_templates}")

    # Sincronizar com banco de dados Neon PostgreSQL
    db_url = os.environ.get("DATABASE_URL")
    if not db_url:
        print("DATABASE_URL nao encontrada!")
        return

    print("\nConectando ao Neon PostgreSQL...")
    conn = psycopg2.connect(db_url)
    cur = conn.cursor()

    # Deletar templates antigos que não sejam cartas (item_type != 'letter') para evitar duplicidade limpa
    cur.execute("DELETE FROM library_items WHERE item_type IN ('hook', 'script', 'carousel', 'ad');")
    conn.commit()
    print("Templates antigos anteriores limpos com sucesso.")

    insert_sql = """
    INSERT INTO library_items (
        tenant_id, item_type, title, description, body_text, category,
        tags, original_author, source_url, rights_status, metadata_json, is_active, created_at, updated_at
    ) VALUES (
        NULL, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, TRUE, NOW(), NOW()
    ) RETURNING id;
    """

    inserted_count = 0
    for item in all_new_templates:
        tags_json = json.dumps(item.get("tags", []), ensure_ascii=False)
        metadata_json = json.dumps({
            "archetype": item.get("archetype"),
            "niche": item.get("niche"),
            "product_type": item.get("product_type"),
            "offer_type": item.get("offer_type"),
            "awareness_level": item.get("awareness_level"),
            "framework": item.get("framework"),
            "primary_emotion": item.get("primary_emotion"),
            "psychological_triggers": item.get("psychological_triggers"),
            "big_idea": item.get("big_idea"),
            "hook": item.get("hook"),
            "unique_mechanism": item.get("unique_mechanism"),
            "key_lessons": item.get("key_lessons"),
            "why_it_worked": item.get("why_it_worked"),
            "source_letter_title": item.get("source_letter_title"),
            "source_letter_author": item.get("source_letter_author"),
            "social_format": item.get("social_format"),
            "fill_in_template": item.get("fill_in_template"),
            "practical_examples": item.get("practical_examples"),
            "delivery_tip": item.get("delivery_tip"),
            "organic_cta": item.get("organic_cta")
        }, ensure_ascii=False)

        cur.execute(insert_sql, (
            item["item_type"],
            item["title"],
            item.get("big_idea", item["title"]),
            item["body_text"],
            item["category"],
            tags_json,
            item.get("source_letter_author", "Mestre do Copywriting"),
            None,
            "curated_internal",
            metadata_json
        ))
        inserted_count += 1

    conn.commit()
    print(f"Sucesso! {inserted_count} templates inseridos no Neon PostgreSQL.")

    # Conectar contagem total por categoria no banco
    cur.execute("SELECT category, item_type, COUNT(*) FROM library_items GROUP BY category, item_type ORDER BY count DESC;")
    print("\nDistribuicao consolidada no Neon PostgreSQL:")
    for row in cur.fetchall():
        print(f"  {row[0]} ({row[1]}): {row[2]} itens")

    conn.close()

    # Agora salvar o catálogo consolidado para fallback offline JSON
    print("\nAtualizando catalogos JSON locais (offline fallback)...")
    consolidated_catalog = list(letters) # 203 cartas originais
    
    # Adicionar os templates formatados no catálogo mestre
    for t in all_new_templates:
        consolidated_catalog.append({
            "title": t["title"],
            "category": t["category"],
            "source_category": t["category"],
            "item_type": t["item_type"],
            "niche": t.get("niche"),
            "product_type": t.get("product_type"),
            "offer_type": t.get("offer_type"),
            "awareness_level": t.get("awareness_level"),
            "framework": t.get("framework"),
            "primary_emotion": t.get("primary_emotion"),
            "big_idea": t.get("big_idea"),
            "hook": t.get("hook"),
            "unique_mechanism": t.get("unique_mechanism"),
            "key_lessons": t.get("key_lessons"),
            "tags": t.get("tags"),
            "author": t.get("source_letter_author"),
            "source_file": t.get("source_letter_title"),
            "text_length": len(t.get("body_text", "")),
            "word_count": len(t.get("body_text", "").split()),
            "full_text": t.get("body_text", "")
        })

    with open(CATALOG_PATH, "w", encoding="utf-8") as f:
        json.dump(consolidated_catalog, f, ensure_ascii=False, indent=2)
    print(f"Salvo em: {CATALOG_PATH} ({len(consolidated_catalog)} itens)")

    with open(FRONTEND_CATALOG_PATH, "w", encoding="utf-8") as f:
        json.dump(consolidated_catalog, f, ensure_ascii=False, indent=2)
    print(f"Salvo em: {FRONTEND_CATALOG_PATH} ({len(consolidated_catalog)} itens)")

    print("\nProcesso concluido com 100% de exito!")


if __name__ == "__main__":
    sync_all_templates_to_database_and_json()
