"""
Modulo de Curadoria, Desduplicacao e Remocao de Emojis do Acervo.
1. Remove duplicidades do Swipe File (cartas repetidas) mantendo apenas a versao mais completa.
2. Gera templates genuinamente unicos para Ganchos (15), Roteiros (10), Carrosseis (10) e Anuncios (10),
   eliminando repeticoes de conteudo e modulo loops.
3. Remove todos os emojis de titulos, subtitulos, secoes, corpos e metadados.
4. Sincroniza com Neon PostgreSQL e arquivos JSON locais.
"""
import os
import sys
import json
import re
import psycopg2
from dotenv import load_dotenv

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

load_dotenv()

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CATALOG_PATH = os.path.join(BASE_DIR, "output", "swipefile_catalog.json")
FRONTEND_CATALOG_PATH = os.path.join(BASE_DIR, "frontend", "public", "data", "swipefile_catalog.json")

# Regex para limpar emojis
EMOJI_PATTERN = re.compile(
    "["
    "\U0001F600-\U0001F64F"  # emoticons
    "\U0001F300-\U0001F5FF"  # symbols & pictographs
    "\U0001F680-\U0001F6FF"  # transport & map
    "\U0001F1E0-\U0001F1FF"  # flags
    "\U0001F900-\U0001F9FF"  # supplemental symbols
    "\U0001FA00-\U0001FA6F"  # chess, symbols
    "\U0001FA70-\U0001FAFF"  # symbols and pictographs extended-A
    "\U00002702-\U000027B0"  # dingbats
    "\U000024C2-\U0001F251"
    "\U00002600-\U000026FF"  # misc symbols
    "\U0000FE00-\U0000FE0F"  # variation selectors
    "]+",
    flags=re.UNICODE
)

def remove_emojis(text: str) -> str:
    if not text:
        return ""
    cleaned = EMOJI_PATTERN.sub("", text)
    cleaned = re.sub(r"[ \t]+", " ", cleaned)
    cleaned = re.sub(r"^###\s*", "### ", cleaned, flags=re.MULTILINE)
    cleaned = re.sub(r"^####\s*", "#### ", cleaned, flags=re.MULTILINE)
    cleaned = re.sub(r"^#\s*", "# ", cleaned, flags=re.MULTILINE)
    return cleaned.strip()


def normalize_str(s: str) -> str:
    if not s:
        return ""
    return re.sub(r"[^a-zA-Z0-9]", "", s.lower())


def deduplicate_master_letters():
    with open(CATALOG_PATH, "r", encoding="utf-8") as f:
        all_items = json.load(f)

    raw_letters = [
        it for it in all_items 
        if it.get("item_type") == "letter" or it.get("category") not in ["Ganchos", "Roteiros", "Carrosséis", "Anúncios"]
    ]

    print(f"Total de cartas originais encontradas: {len(raw_letters)}")

    seen_titles = {}
    seen_bodies = {}
    unique_letters = []

    for it in raw_letters:
        raw_title = remove_emojis(it.get("title", ""))
        it["title"] = raw_title
        it["big_idea"] = remove_emojis(it.get("big_idea", ""))
        it["hook"] = remove_emojis(it.get("hook", ""))
        it["why_it_worked"] = remove_emojis(it.get("why_it_worked", ""))
        it["unique_mechanism"] = remove_emojis(it.get("unique_mechanism", ""))
        it["full_text"] = remove_emojis(it.get("full_text", ""))

        norm_title = normalize_str(raw_title)
        norm_body = normalize_str((it.get("full_text") or "")[:400])

        if norm_title in seen_titles:
            existing = seen_titles[norm_title]
            if len(it.get("full_text", "")) > len(existing.get("full_text", "")):
                unique_letters.remove(existing)
                seen_titles[norm_title] = it
                unique_letters.append(it)
            continue

        if norm_body and norm_body in seen_bodies and len(norm_body) > 60:
            existing = seen_bodies[norm_body]
            if len(it.get("full_text", "")) > len(existing.get("full_text", "")):
                unique_letters.remove(existing)
                seen_bodies[norm_body] = it
                unique_letters.append(it)
            continue

        seen_titles[norm_title] = it
        if norm_body:
            seen_bodies[norm_body] = it
        unique_letters.append(it)

    print(f"Total de cartas UNICAS apos desduplicacao: {len(unique_letters)}")
    return unique_letters


def get_unique_hooks():
    hook_defs = [
        {
            "title": "Gancho: O Conto dos Dois Sujeitos (Contraste Extremo)",
            "niche": "Negocios & Estrategia",
            "framework": "Story-Lesson-Pitch",
            "emotion": "Curiosidade & Aspiracao",
            "triggers": ["Contraste", "Prova Social", "Status", "Curiosidade"],
            "why_it_works": "Cria um abismo imediato entre duas pessoas com o mesmo ponto de partida. O cerebro humano odeia a incerteza e e obcecado por saber qual foi a variavel que causou a discrepancia de resultados.",
            "formula": "Dois [tipo de profissional/pessoa] comecaram exatamente no mesmo dia, com as mesmas condicoes. Hoje, um esta [resultado extraordinario] e o outro continua [estagnacao comum]. A diferenca nao foi [talento/sorte/tempo] — foi uma unica decisao silenciosa sobre [tema central].",
            "examples": [
                "Dois designers se formaram na mesma turma em 2022. Hoje, um cobra R$ 15.000 por projeto e o outro vive disputando clientes no 99Freelas por R$ 300. A diferenca nao foi o Illustrator — foi como eles posicionaram a oferta.",
                "Duas pessoas comecaram a treinar na mesma academia em janeiro. Seis meses depois, uma perdeu 14kg de gordura e a outra engordou 2kg. A diferenca nao foi o cardio — foi um ajuste de 15 minutos na primeira refeicao do dia.",
                "Dois corretores entraram na mesma imobiliaria no mesmo mes. Um bateu o recorde de vendas do ano e o outro nao vendeu um unico apartamento. A diferenca foi uma pergunta de 4 palavras que um deles fazia logo na abertura da ligacao."
            ],
            "delivery_tip": "Comece olhando fixo para a lente sem sorrir nos primeiros 2 segundos. Use tom sobrio de documentarista. Faca uma pausa de 1 segundo apos 'A diferenca nao foi...'.",
            "organic_cta": "Salve este post para analisar a estrutura e comente 'COMPARAR' para receber o mapa mental das 3 decisoes que mudam o patamar de qualquer [nicho]."
        },
        {
            "title": "Gancho: Voce Comete Estes Erros Silenciosos em [Habilidade]?",
            "niche": "Carreira & Performance",
            "framework": "PAS",
            "emotion": "Medo de Constrangimento / Status",
            "triggers": ["Ponto Cego", "Status Social", "Autoridade", "Curiosidade"],
            "why_it_works": "Ataca o medo invisivel de estar passando vergonha ou perdendo oportunidades sem perceber. Ninguem quer ser o profissional que comete erros basicos de quem 'nao sabe o que esta fazendo'.",
            "formula": "Voce comete algum destes 3 erros em [sua area/habilidade]? A maioria dos [publico-alvo] acredita que esta arrasando, mas na verdade esta [consequencia silenciosa e desagradavel].",
            "examples": [
                "Voce comete algum destes 3 erros ao negociar com clientes? A maioria dos prestadores de servico acredita que falar muito transmite autoridade, mas na verdade esta apenas revelando desespero e espantando os melhores contratos.",
                "Voce comete esse erro invisivel na esteira da academia? Mais de 90% das pessoas correm no ritmo errado achando que estao queimando gordura, quando na verdade estao apenas destruindo massa magra e travando o metabolismo.",
                "Voce comete esses 2 erros na hora de postar no Instagram? Postar todo dia sem um mecanismo de retencao nos primeiros 3 segundos so serve para treinar o algoritmo a ignorar seu perfil."
            ],
            "delivery_tip": "Aponte o indicador sutilmente para a camera ou mostre uma lista na tela com uma caneta vermelha. Tom de conselheiro proximo que quer te salvar de um desastre.",
            "organic_cta": "Quantos desses 3 voce estava cometendo ate hoje? Me conta aqui nos comentarios e salve para revisar antes do seu proximo [trabalho/treino/post]."
        },
        {
            "title": "Gancho: Eles Riram Quando Eu Sentei ao Piano (A Metamorfose)",
            "niche": "Desenvolvimento Pessoal",
            "framework": "Underdog Metamorphosis",
            "emotion": "Orgulho & Superacao",
            "triggers": ["Superacao", "Vinganca Justa", "Prova Irrefutavel", "Pertencimento"],
            "why_it_works": "A classica jornada do subestimado que da a volta por cima diante dos ceticos. E a narrativa mais irresistivel da psicologia humana porque todo mundo ja se sentiu desacreditado em algum momento.",
            "formula": "Eles riram quando eu disse que iria [objetivo audacioso] sem [recurso comum/dinheiro/faculdade]. Mas quando viram [resultado mensuravel em tempo recorde], o silencio na sala foi absoluto.",
            "examples": [
                "Eles riram quando eu disse que ia faturar meus primeiros R$ 50 mil online sem ter nenhum seguidor famoso. Mas quando abri o painel de vendas no final do terceiro mes, ninguem mais fez piada.",
                "Minha familia riu quando cortei o gluten e comecei a treinar as 6h da manha. Disseram que duraria uma semana. Hoje, 2 anos depois e 18kg mais magro, sao eles que me pedem conselho de cardapio.",
                "Todo mundo no escritorio zombou quando recusei a promocao tradicional para montar meu proprio estudio. Mas quando fechamos o terceiro contrato corporativo de 6 digitos, os mesmos chefes me mandaram mensagem no LinkedIn."
            ],
            "delivery_tip": "Comece com um sorriso ironico ou um suspiro, olhando para baixo e levantando a cabeca devagar. Demonstre seguranca inabalavel, nunca arrogancia infantil.",
            "organic_cta": "Ja teve alguem que duvidou de voce? Deixe um comentario se voce esta construindo algo grande em silencio. Salve para ver quando bater o cansaco."
        },
        {
            "title": "Gancho: A Grande Farsa da Industria de [Nicho] Revelada",
            "niche": "Negocios & Mercado",
            "framework": "Whistleblower & Inimigo Comum",
            "emotion": "Indignacao & Revelacao",
            "triggers": ["Inimigo Comum", "Informacao Privilegiada", "Transparencia Radical"],
            "why_it_works": "Posiciona o criador como um dissidente etico que esta arriscando o proprio pescoco para falar a verdade crua que as grandes marcas ou falsos gurus escondem para lucrar.",
            "formula": "A industria de [nicho] vai me odiar por gravar este video, mas voce tem o direito de saber a verdade: [conselho popular ou produto da moda] e uma farsa desenhada apenas para te manter dependente de [problema].",
            "examples": [
                "A industria de suplementos vai me odiar por postar isso: voce NAO precisa gastar R$ 300 em BCAA e termogenicos para queimar gordura. O que eles nao te contam e que 90% do seu resultado vem de duas coisas basicas que custam R$ 10 na feira.",
                "O mercado de marketing digital nao quer que voce saiba disso: postar 3 vezes por dia nao vai te trazer clientes qualificados. So vai queimar sua energia para enriquecer quem te vende pacotes de posts prontos.",
                "As grandes marcas de dermocosmeticos odeiam esse segredo: voce nao precisa de uma rotina coreana de 12 passos para ter uma pele limpa. Tres ingredientes ativos de farmacia popular resolvem 95% das queixas."
            ],
            "delivery_tip": "Use iluminacao natural e tom confidencial, como se estivesse sussurrando algo confidencial nos bastidores de um evento do setor.",
            "organic_cta": "Voce ja caiu nessa mentira antes? Comente 'VERDADE' para receber no direct o guia gratuito desmascarando os 5 maiores mitos de [nicho]."
        },
        {
            "title": "Gancho: O Metodo do Preguicoso Inteligente (Alta Alavancagem)",
            "niche": "Produtividade & Gestao",
            "framework": "Minimum Viable Effort / 80-20",
            "emotion": "Alivio & Curiosidade",
            "triggers": ["Lei do Menor Esforco", "Alavancagem", "Simplicidade", "Alivio"],
            "why_it_works": "As pessoas estao exaustas de ouvir que precisam trabalhar 16 horas por dia ou passar fome para ter resultados. Quando alguem apresenta uma rota mais inteligente e com menos atrito, a atencao e imediata.",
            "formula": "Eu sou preguicoso demais para [processo doloroso e tradicional]. Por isso, criei um sistema de [numero] passos que me da o dobro do resultado gastando apenas [tempo/esforco minimo].",
            "examples": [
                "Eu tenho preguica demais de ficar 4 horas por dia gravando e editando videos para as redes. Por isso uso este sistema de 30 minutos na segunda-feira que abastece meu feed para o mes inteiro.",
                "Eu nao tenho paciencia para dietas malucas que pesam ate a folha de alface. Uso a regra das 3 porcoes simples que me mantem com 10% de gordura sem nunca deixar de comer pizza no fim de semana.",
                "Eu odeio fazer prospeccao fria ligando para 50 estranhos por dia. Troquei essa tortura por um unico ativo de conteudo que atrai 5 leads qualificados direto para o meu WhatsApp toda semana."
            ],
            "delivery_tip": "Tom calmo, relaxado, sem afobacao. Mostre na pratica a simplicidade da ferramenta ou do metodo na tela do celular ou computador.",
            "organic_cta": "Gostou da logica? Salve este video para implementar hoje e comente 'SISTEMA' para eu te mandar o passo a passo resumido."
        },
        {
            "title": "Gancho: A Confissao Incomoda do Especialista Arrependido",
            "niche": "Autoridade & Etica",
            "framework": "Radical Vulnerability",
            "emotion": "Conexao & Empatia",
            "triggers": ["Vulnerabilidade", "Honestidade Brutal", "Humanizacao"],
            "why_it_works": "Num mar de pessoas perfeitas e ostentacao vazia na internet, admitir um erro do passado ou uma fraqueza com total transparencia gera confianca imediata e desarma qualquer ceticismo.",
            "formula": "Eu passei [numero] anos ensinando [conceito classico], mas hoje preciso vir a publico admitir que eu estava errado. A verdade e que [nova constatacao real].",
            "examples": [
                "Passei 5 anos dizendo para os meus alunos que trafego pago era a unica solucao para escalar um negocio. Hoje preciso admitir publicamente que eu estava errado: sem uma oferta unica e conteudo de retencao, colocar dinheiro em anuncios e apenas queimar caixa.",
                "Eu passei 3 anos prescrevendo jejum intermitente como a cura milagrosa para todo mundo. Hoje vejo que em mulheres sob estresse cronico, isso pode desregular a tireoide. Precisei errar na pratica para aprender a modular a estrategia.",
                "Eu acreditava piamente que para crescer na carreira voce tinha que ser o primeiro a chegar e o ultimo a sair da empresa. Me custou um burnout e um divorcio para entender que autoridade vem de resultados estrategicos, nao de horas sentado na cadeira."
            ],
            "delivery_tip": "Olhar sincero, fala pausada, sem musica de fundo nos primeiros 5 segundos. Permita que o peso da constatacao crie silencio e conexao.",
            "organic_cta": "Voce ja teve que mudar de opiniao sobre algo que defendia com unhas e dentes? Me conta aqui embaixo, quero ler sua experiencia."
        },
        {
            "title": "Gancho: O Fator Invisivel de 1% (O Efeito Domino)",
            "niche": "Crescimento & Alavancagem",
            "framework": "Micro-Cause, Macro-Effect",
            "emotion": "Fascinio & Urgencia",
            "triggers": ["Efeito Borboleta", "Curiosidade Especifica", "Simplicidade"],
            "why_it_works": "Pessoas adoram explicacoes elegantes onde uma causa microscopica gera um impacto monumental. Transforma um problema complexo em uma alavanca simples de girar.",
            "formula": "Nao foi [grande evento/grande sacrificio] que [resolveu o problema ou causou a ruina]. Foi um detalhe invisivel de 1% que quase ninguem repara: [mecanismo especifico].",
            "examples": [
                "Nao foi o valor da proposta nem o tamanho da empresa que fez o cliente fechar o contrato de R$ 80 mil. Foi uma unica linha no rodape do e-mail de follow-up que quebrou a objecao de risco.",
                "Nao foi o treino pesado na academia que tirou a dor cronica nas costas dele. Foi o ajuste de 3 centimetros na altura do monitor da mesa de trabalho.",
                "O que fez esse Reels bater 1,4 milhao de visualizacoes nao foi a edicao de cinema nem o equipamento caro. Foi uma quebra de padrao visual no segundo 0:02 que fez as pessoas assistirem ate o fim."
            ],
            "delivery_tip": "Apresente um objeto pequeno ou aponte para um detalhe minusculo na tela para ilustrar o conceito de micro-alavanca.",
            "organic_cta": "Salve para nao esquecer de aplicar esse ajuste de 1% na sua proxima tentativa e compartilhe com um amigo que precisa ver isso."
        },
        {
            "title": "Gancho: A Carta de Advertencia Preventiva",
            "niche": "Estrategia & Risco",
            "framework": "Warning / Future Pacing",
            "emotion": "Urgencia & Cuidado",
            "triggers": ["Aversao a Perda", "Prevencao", "Autoridade Protetora"],
            "why_it_works": "A aversao a perda e 2,5 vezes mais potente do que o desejo de ganho. Quando voce alerta alguem sobre um perigo iminente antes que aconteca, voce se torna o conselheiro indispensavel.",
            "formula": "Se voce esta pensando em [acao comum/decisao] nos proximos [periodo de tempo], pare tudo o que esta fazendo por 60 segundos e assista a este video antes de tomar qualquer atitude.",
            "examples": [
                "Se voce esta pensando em pedir demissao para empreender no digital nos proximos 30 dias, pare tudo e assista a este video antes de dar esse passo no escuro.",
                "Se voce comecou a tomar creatina ou whey protein esta semana, preste muita atencao neste detalhe sobre hidratacao para nao sobrecarregar seus rins a toa.",
                "Se voce esta prestes a assinar um contrato de aluguel comercial, verifique esta clausula especifica agora antes que seja tarde demais para renegociar."
            ],
            "delivery_tip": "Gesto firme com as maos pedindo calma ou atencao. Olhar serio e postura de quem esta protegendo o ouvinte de uma armadilha real.",
            "organic_cta": "Encaminhe este aviso agora para alguem que esta prestes a cometer esse erro. Voce pode poupar muito tempo e dor de cabeca a essa pessoa."
        },
        {
            "title": "Gancho: O Teste Rapido de Autoavaliacao em 30 Segundos",
            "niche": "Diagnostico & Educacao",
            "framework": "Interactive Diagnostic",
            "emotion": "Autoavaliacao & Curiosidade",
            "triggers": ["Interatividade", "Ego", "Auto-descoberta", "Engajamento"],
            "why_it_works": "Forca o usuario a parar o feed porque ele precisa responder internamente as perguntas. Transforma o espectador passivo em participante ativo da mensagem.",
            "formula": "Faca este teste de 30 segundos comigo: levante um dedo para cada uma destas 3 situacoes que ja aconteceram com voce em [area]. Se voce levantar 2 ou mais, temos um diagnostico claro.",
            "examples": [
                "Faca este teste rapido comigo: abaixe um dedo se voce acorda cansado mesmo dormindo 8 horas; se perde o foco depois do almoco; e se precisa de 4 xicaras de cafe para funcionar. Se abaixou 2, seu problema nao e cansaco — e resistencia a insulina.",
                "Teste de 30 segundos para saber se seu perfil no Instagram tem futuro: abaixe um dedo se seus stories tem menos de 5% de visualizacoes em relacao aos seguidores; se ninguem responde suas caixas de perguntas; e se seus posts so recebem curtidas de parentes. Hora de mudar a rota.",
                "Diagnostico rapido de precificacao: voce tem medo de passar o preco na hora? Seus clientes sempre pedem desconto? Voce nao consegue tirar ferias sem a empresa parar? Se marcou 2, voce nao tem um negocio, tem um emprego mal pago."
            ],
            "delivery_tip": "Conte nos dedos diante da camera junto com o publico, mantendo ritmo dinamico e marcante.",
            "organic_cta": "Quantos dedos voce abaixou? Comente aqui embaixo com honestidade e salve para comparar seu progresso daqui a 30 dias."
        },
        {
            "title": "Gancho: A Pergunta Paradoxal que 99% Erram",
            "niche": "Pensamento Critico",
            "framework": "Paradoxical Question",
            "emotion": "Provocacao Intelectual",
            "triggers": ["Curiosidade", "Desafio ao Intelecto", "Efeito Dunning-Kruger"],
            "why_it_works": "Desafia o conhecimento estabelecido do publico. Quando as pessoas percebem que a resposta obvia esta errada, elas ficam desesperadas pela resposta correta.",
            "formula": "O que voce acha que e mais importante para [resultado desejado]: [Opcao A famosa] ou [Opcao B famosa]? Se voce respondeu qualquer uma das duas, caiu na armadilha que mantem 95% das pessoas travadas.",
            "examples": [
                "O que voce acha que faz um video viralizar: a qualidade da camera ou a edicao dinamica? Se voce escolheu qualquer uma das duas, errou feio. O fator numero 1 e o gancho emocional nos primeiros 2 segundos.",
                "O que e mais determinante para emagrecer com saude: comer menos carboidrato ou fazer mais aerobico? A ciencia ja provou que nenhuma das duas e a chave mestra — o fator decisivo e o consumo proteico ajustado.",
                "O que define o sucesso de uma negociacao: ter o melhor preco ou a melhor labia? Nenhuma das duas. O fator decisivo e quem tem o melhor ponto de partida e a menor pressa de fechar."
            ],
            "delivery_tip": "Faca a pergunta com sobrancelhas levantadas, espere 1 segundo, balance a cabeca negativamente e revele a resposta com autoridade tranquila.",
            "organic_cta": "Qual tinha sido o seu palpite inicial? Escreva aqui nos comentarios para eu ver quem acertou e salve para nunca mais esquecer a regra real."
        },
        {
            "title": "Gancho: A Descoberta Acidental do Protocolo Secreto",
            "niche": "Metodologia & Ciencia",
            "framework": "Serendipity Hook",
            "emotion": "Espanto & Curiosidade",
            "triggers": ["Acidente Feliz", "Misterio", "Exclusividade"],
            "why_it_works": "Descobertas acidentais geram mais credibilidade do que promessas calculadas, porque sugerem que a verdade se revelou de forma espontanea e irrefutavel.",
            "formula": "Eu nao estava tentando descobrir [solucao]. Eu estava apenas tentando resolver [pequeno problema cotidiano], quando um erro inesperado me fez notar [padrao surpreendente].",
            "examples": [
                "Eu nao estava tentando criar um metodo de vendas. Estava apenas organizando minha caixa de entrada, quando reparei que os e-mails com uma pergunta especifica no assunto tinham 84% de resposta.",
                "Eu nao estava tentando quebrar meu recorde de corrida. Tinha esquecido meu fone de ouvido em casa, e correr prestando atencao na respiracao me fez baixar 4 minutos no meu melhor tempo.",
                "Eu nao pretendia abrir uma agencia. Apenas ajudei um amigo a reformular o perfil dele no LinkedIn e, na semana seguinte, tres empresas grandes me procuraram pedindo consultoria."
            ],
            "delivery_tip": "Tom de conversa informal de cafe, segurando uma xicara ou gesticulando com naturalidade desarmada.",
            "organic_cta": "Ja aconteceu de voce descobrir algo incrivel por puro acidente? Compartilhe este video com quem aprecia boas ideias."
        },
        {
            "title": "Gancho: O Playbook do Ponto Zero (Se Eu Perdesse Tudo Hoje)",
            "niche": "Negocios & Carreira",
            "framework": "Ground Zero Playbook",
            "emotion": "Determinacao & Clareza",
            "triggers": ["Resiliencia", "Plano Pratico", "Priorizacao Extrema"],
            "why_it_works": "Cenarios de reconstrucao forcam a eliminacao de todo o lixo operacional e mostram exatamente o que gera resultado em sua forma mais pura.",
            "formula": "Se eu perdesse todos os meus clientes, seguidores e dinheiro hoje e tivesse apenas 30 dias para me reerguer do zero, estas sao as 3 unicas acoes que eu faria:",
            "examples": [
                "Se eu perdesse todos os meus clientes de consultoria hoje, eu nao gastaria 1 real em anuncios nem criaria um novo site. Eu mandaria esta mensagem direta para 20 antigos contatos estrategicos.",
                "Se minha conta do Instagram fosse banida hoje com 500 mil seguidores, eu nao entraria em panico. Eu pegaria minha lista de e-mails e em 48 horas reconstruiria uma comunidade mais lucrativa que a anterior.",
                "Se eu tivesse que comecar na advocacia do zero hoje, sem indicacoes de familia, eu escolheria um nicho ultraespecifico de direito digital e publicaria 1 analise de caso real por dia no LinkedIn."
            ],
            "delivery_tip": "Expressao focada e decidida. Olhar penetrante que transmite confianca inabalavel na capacidade de execucao.",
            "organic_cta": "Salve esta lista de emergencia. Voce pode nao precisar dela hoje, mas um dia ela pode ser o seu maior salva-vidas."
        },
        {
            "title": "Gancho: O Custo Invisivel da Inacao (Sangria Silenciosa)",
            "niche": "Financas & Gestao",
            "framework": "Bleeding Opportunity Cost",
            "emotion": "Desconforto & Acao",
            "triggers": ["Custo de Oportunidade", "Aversao a Perda", "Despertar"],
            "why_it_works": "A maioria das pessoas avalia o risco de agir, mas ignora o risco brutal de nao fazer nada. Tornar visivel o preco da inacao forca uma tomada de posicao.",
            "formula": "Todo mundo calcula quanto custa [fazer investimento/mudanca], mas quase ninguem calcula quanto ja perdeu nos ultimos 12 meses por ter decidido [continuar adiando].",
            "examples": [
                "Voce calcula que uma consultoria financeira de R$ 5.000 e cara, mas nao percebeu que ja perdeu mais de R$ 30.000 deixando seu dinheiro parado na poupanca e pagando tarifas ocultas do banco.",
                "Voce acha dificil investir 1 hora por dia para aprender ingles, mas nao calcula as promocoes de R$ 8.000 a mais por mes que ja perdeu por nao ser fluente.",
                "Voce hesita em contratar um gestor de trafego, mas sua loja fisica perde cerca de 40 clientes qualificados por dia que compram do seu concorrente no Google."
            ],
            "delivery_tip": "Use uma calculadora ou escreva os numeros num quadro branco para tornar a perda financeira palpavel e inegavel.",
            "organic_cta": "Quanto tempo ou dinheiro voce ja perdeu esperando o 'momento perfeito'? Comente aqui e salve para agir antes que o ano acabe."
        },
        {
            "title": "Gancho: A Regra Nao Escrita que Nao Ensinam na Faculdade",
            "niche": "Carreira & Posicionamento",
            "framework": "Unwritten Rule",
            "emotion": "Frustracao & Despertar",
            "triggers": ["Segredo Corporativo", "Informacao Oculta", "Atalho Estrategico"],
            "why_it_works": "As pessoas sentem que as instituicoes tradicionais esconderam o que realmente importa no mundo real. Validar essa suspeita cria vinculo de autoridade imediato.",
            "formula": "A faculdade de [sua area] te ensinou a [competencia tecnica teorica], mas esqueceu de te contar a regra numero 1 do mercado real: [regra tatica de negociacao ou posicionamento].",
            "examples": [
                "A faculdade de arquitetura te ensinou a calcular vigas e fazer maquetes no Revit, mas esqueceu de te ensinar a negociar honorarios sem aceitar parcelamento em 10 vezes.",
                "A faculdade de direito te ensinou a citar doutrinas alemas, mas nao te ensinou como atrair clientes de alto valor sem depender de indicacao de parente.",
                "A faculdade de nutricao te ensinou o ciclo de Krebs, mas nao ensinou como fazer o paciente aderir a dieta por mais de 3 semanas sem desistir."
            ],
            "delivery_tip": "Tom de desabafo fraterno de quem ja esteve na mesma cadeira e descobriu as regras do jogo no campo de batalha.",
            "organic_cta": "Qual foi a maior licao que o mercado te ensinou e que nunca esteve na grade da faculdade? Comente aqui embaixo."
        },
        {
            "title": "Gancho: Pare de Fazer Isso Pelo Caminho Mais Dificil",
            "niche": "Estrategia & Eficiencia",
            "framework": "Frictionless Path",
            "emotion": "Alivio & Simplificacao",
            "triggers": ["Economia de Energia", "Simplicidade", "Repensar Rotina"],
            "why_it_works": "Muitas pessoas confundem sofrimento com merito. Quando alguem demonstra que o caminho tradicional e burro e desgastante, o ouvinte sente alivio imediato.",
            "formula": "Por que voce insiste em fazer [tarefa comum] pelo caminho mais dificil? Existe um metodo de [numero] etapas que reduz o esforco pela metade:",
            "examples": [
                "Por que voce insiste em produzir conteudo gravando do zero todo dia? Voce pode gravar 1 podcast de 30 minutos e desmembrar em 12 pecas de conteudo com uma ferramenta gratuita.",
                "Por que voce passa 2 horas cozinhando todo santo dia se pode aplicar o metodo do preparo em bloco de domingo e ter todas as refeicoes prontas em 90 minutos?",
                "Por que voce ainda cria propostas comerciais manuais de 15 paginas em PDF se um formulario inteligente de 1 pagina fecha contratos 3 vezes mais rapido?"
            ],
            "delivery_tip": "Balance a cabeca em tom de incredulidade amigavel, apontando para a tela com a solucao simples em funcionamento.",
            "organic_cta": "Trabalhar duro e bom, mas trabalhar inteligente e o que muda o jogo. Salve este post e marque um colega que vive sobrecarregado."
        }
    ]

    hooks = []
    for h in hook_defs:
        clean_title = remove_emojis(h["title"])
        body = f"""# {clean_title}
*Inspirado nos principios historicos da resposta direta e copy persuasiva*

---

### Autopsia & Mecanismo Psicologico
{remove_emojis(h['why_it_works'])}

- **Gatilhos Psicologicos Primarios:** {', '.join(h['triggers'])}
- **Nivel de Consciencia Recomendado:** Problem Aware
- **Emocao Dominante:** {h['emotion']}
- **Framework de Origem:** {h['framework']}

---

### Formula Universal Preenchivel (Plug & Play)
> "{remove_emojis(h['formula'])}"

---

### 3 Exemplos Reais de Aplicacao Pratica

**1. Exemplo no Nicho de Negocios & Vendas:**
{remove_emojis(h['examples'][0])}

**2. Exemplo no Nicho de Saude, Fitness & Produtividade:**
{remove_emojis(h['examples'][1])}

**3. Exemplo no Nicho de Carreira & Desenvolvimento Pessoal:**
{remove_emojis(h['examples'][2])}

---

### Instrucoes de Gravacao & Linguagem Corporal
- **Enquadramento & Expressao:** {remove_emojis(h['delivery_tip'])}
- **Tempo de Retencao:** Primeiros 0 a 3 segundos sao criticos. Nao de 'bom dia' nem se apresente; entre direto no impacto da frase.
- **Chamada de Acao Sugerida:** "{remove_emojis(h['organic_cta'])}"
"""
        hooks.append({
            "title": clean_title,
            "category": "Ganchos",
            "item_type": "hook",
            "niche": h["niche"],
            "product_type": "Template de Gancho Social",
            "offer_type": "Atracao Organica",
            "awareness_level": "Problem Aware",
            "framework": h["framework"],
            "primary_emotion": h["emotion"],
            "psychological_triggers": h["triggers"],
            "big_idea": f"Formula persuasiva: {clean_title}",
            "hook": h["formula"],
            "unique_mechanism": h["why_it_works"],
            "key_lessons": [f"Gatilho ativo: {', '.join(h['triggers'][:2])}", "Foco total na retencao inicial de 3 segundos"],
            "why_it_worked": h["why_it_works"],
            "source_letter_title": clean_title,
            "source_letter_author": "Acervo Marco Zero",
            "archetype": clean_title.replace("Gancho: ", ""),
            "social_format": "Reels / Shorts / TikTok / Carrossel",
            "body_text": body,
            "tags": ["Gancho", "Hook", h["framework"], h["niche"]]
        })
    return hooks


def get_unique_scripts():
    script_defs = [
        {
            "title": "Roteiro Reels: A Quebra do Inimigo Invisivel",
            "niche": "Negocios & Mercado",
            "duration": "45 a 60 segundos",
            "style": "Provocativo e Direto ao Ponto",
            "beats": [
                ("00:00 - 00:03", "Gancho Visual e Quebra de Padrao", "Pare de fazer [habito comum que todos recomendam]. Voce so esta perdendo tempo.", "Olhe fixo para a lente sem sorrir nos primeiros segundos."),
                ("00:03 - 00:15", "Apresentacao da Tensao & Inimigo Comum", "A maioria dos profissionais em [nicho] passa meses se rebolando achando que o segredo e esforco bruto, mas ninguem te avisou que o mercado mudou.", "Mudanca rapida de enquadramento com corte seco."),
                ("00:15 - 00:35", "O Mecanismo Unico (Virada Epifanica)", "O que realmente separa quem escala de quem se esgota e um unico pilar: [Mecanismo Unico]. Quando voce vira essa chave, acontece o seguinte...", "Mostre um objeto simples ou aponte para um detalhe visual."),
                ("00:35 - 00:48", "Aplicacao em 2 Passos", "Passo 1: elimine [distracao]. Passo 2: concentre toda a sua energia em [alavanca real].", "Numere nos dedos com clareza para prender a vista."),
                ("00:48 - 00:60", "CTA Organico de Alto Status", "Comente a palavra ROTEIRO que eu te mando o checklist completo no direct. Salve para revisar antes de agir.", "Sorriso discreto e encerramento limpo.")
            ]
        },
        {
            "title": "Roteiro Reels: O Contraste dos Dois Caminhos",
            "niche": "Estrategia & Carreira",
            "duration": "50 a 60 segundos",
            "style": "Narrativo e Inspiracional",
            "beats": [
                ("00:00 - 00:03", "Gancho de Contraste", "Duas pessoas comecaram no mesmo dia, com as mesmas ferramentas. Por que uma disparou e a outra travou?", "Caminhando em direcao a camera."),
                ("00:03 - 00:18", "O Caminho do Cansaco", "A primeira pessoa fez o que a manada manda: acordou mais cedo, trabalhou 14 horas e fez mais do mesmo. Resultado: burnout e conta estagnada.", "Tom de empatia real, sem julgamento arrogante."),
                ("00:18 - 00:38", "A Revelacao da Alavanca", "A segunda pessoa entendeu uma lei basica: esforco sem alavanca e apenas cansaco. Em vez de remar mais forte, ela mudou a vela usando [Mecanismo].", "Aproxime a camera e reduza o ritmo da fala."),
                ("00:38 - 00:50", "A Licao Autoral", "Voce nao precisa de mais disciplina heroica. Precisa de um metodo que multiplique cada hora investida.", "Pausa reflexiva de 1 segundo."),
                ("00:50 - 00:60", "CTA de Salvamento", "Salve este video para lembrar disso quando bater o desespero e compartilhe com quem precisa ouvir isso hoje.", "Corte seco no final da frase.")
            ]
        },
        {
            "title": "Roteiro Reels: O Diagnostico Rapido de 3 Sinais",
            "niche": "Saude & Produtividade",
            "duration": "40 a 50 segundos",
            "style": "Dinamico e Interativo",
            "beats": [
                ("00:00 - 00:03", "Interrupcao com Diagnostico", "Tres sinais claros de que seu [nicho/rotina] esta sabotando seus resultados sem voce perceber:", "Dedo indicador levantado na altura dos olhos."),
                ("00:03 - 00:14", "Sinal 1 (A Armadilha Comum)", "Sinal 1: voce estuda muito mas trava na execucao por perfeccionismo.", "Corte de angulo para renovar a atencao."),
                ("00:14 - 00:26", "Sinal 2 (A Falsa Produtividade)", "Sinal 2: voce passa o dia ocupado com tarefas operacionais pequenas que nao geram autoridade nem receita.", "Olhar firme e expressao assertiva."),
                ("00:26 - 00:40", "Sinal 3 & Solucao", "Sinal 3: voce ainda nao tem um processo documentado de [Mecanismo]. Comece eliminando [habito toxico].", "Gesto com a mao indicando clareza e rumo."),
                ("00:40 - 00:50", "CTA Interativo", "Quantos desses 3 sinais estao presentes na sua semana? Comente aqui embaixo com sinceridade.", "Finalizacao com loop sutil.")
            ]
        },
        {
            "title": "Roteiro Reels: A Metamorfose do Subestimado",
            "niche": "Desenvolvimento & Mentalidade",
            "duration": "45 a 55 segundos",
            "style": "Emocional e Firme",
            "beats": [
                ("00:00 - 00:03", "Gancho de Superacao", "Eles riram quando eu disse onde queria chegar. Mas o jogo virou.", "Olhar sereno e seguro, respiracao calma."),
                ("00:03 - 00:16", "O Ponto Mais Baixo", "Ha 3 anos eu nao tinha caixa, nao tinha conexoes influentes e todo mundo dizia que o mercado estava saturado.", "Lembranca sincera dos obstaculos reais."),
                ("00:16 - 00:34", "O Ponto de Inflexao", "A virada aconteceu quando parei de pedir validacao e construi meu proprio mecanismo de [Mecanismo Unico]. Em 6 meses, os resultados falaram mais alto que qualquer opiniao.", "Aumento de intensidade na voz."),
                ("00:34 - 00:46", "Licao para o Espectador", "Nao gaste sua energia discutindo com quem nao constroi nada. Construa em silencio e deixe seu trabalho fazer o barulho.", "Tom de conselheiro experiente."),
                ("00:46 - 00:55", "CTA de Comunidade", "Se voce esta construindo seu espaco sem atalhos, comente CONSTRUIR e salve para nao esquecer seu proposito.", "Corte preciso.")
            ]
        },
        {
            "title": "Roteiro Reels: A Desconstrucao do Falso Guru",
            "niche": "Negocios & Educacao",
            "duration": "45 a 60 segundos",
            "style": "Etico e Esclarecedor",
            "beats": [
                ("00:00 - 00:03", "Gancho Antitendencia", "O conselho que os gurus mais repetem nas redes e exatamente o que esta quebrando o seu negocio.", "Sobrancelhas levemente franzidas, tom confiavel."),
                ("00:03 - 00:15", "O Conselho Toxico", "Eles te dizem que basta acordar as 5h e postar dancinhas para faturar milhoes. Mas a conta nunca fecha.", "Contraste entre discurso de palco e mundo real."),
                ("00:15 - 00:36", "A Realidade dos Bastidores", "Nos bastidores das empresas que realmente lucram, o que manda e retencao, esteira de produtos e [Mecanismo Unico]. Todo o resto e pirotecnia de vaidade.", "Mostre graficos ou relatorios reais."),
                ("00:36 - 00:48", "A Rota Correta", "Troque 10 horas de producao vazia por 1 hora de estruturacao de oferta de alto valor.", "Enquadramento fechado no rosto."),
                ("00:48 - 00:60", "CTA de Posicionamento", "Chega de amadorismo. Comente BASTIDOR para receber nossa analise de fundamentos no direct.", "Conclusao elegante.")
            ]
        },
        {
            "title": "Roteiro Reels: O Erro Silencioso de R$ 100 Mil",
            "niche": "Financas & Operacao",
            "duration": "45 a 60 segundos",
            "style": "Auditoria Firme",
            "beats": [
                ("00:00 - 00:03", "Gancho de Prejuizo Oculto", "Existe um vazamento silencioso na sua empresa que esta te custando pelo menos R$ 100 mil por ano.", "Olhar compenetrado, segurando uma caneta ou apontando para uma planilha."),
                ("00:03 - 00:16", "A Causa Comum", "Nao e o imposto nem o custo do aluguel. E o tempo que sua equipe perde fazendo manualmente tarefas que deveriam ser automatizadas por [Mecanismo].", "Expressao de alerta real."),
                ("00:16 - 00:35", "O Calculo Real", "Faca a conta: 3 pessoas perdendo 2 horas por dia sao 30 horas semanais jogadas no lixo. No final do ano, isso e o preco de um carro zero.", "Demonstracao matematica simples."),
                ("00:35 - 00:48", "A Correcao", "Padronize um fluxo de entrada unico e elimine o retrabalho em 3 passos basicos.", "Instrucao objetiva."),
                ("00:48 - 00:60", "CTA de Eficiencia", "Quer a planilha de auditoria de gargalos? Comente PLANILHA que eu envio no direct. Salve para revisar na proxima reuniao.", "Encerramento limpo.")
            ]
        },
        {
            "title": "Roteiro Reels: O Experimento Pratico dos 30 Dias",
            "niche": "Habitos & Performance",
            "duration": "45 a 55 segundos",
            "style": "Cientifico e Motivador",
            "beats": [
                ("00:00 - 00:03", "Gancho de Desafio", "Eu passei 30 dias aplicando uma unica mudanca na minha rotina e o resultado me assustou.", "Cena segurando um bloco de notas ou mostrando o calendario."),
                ("00:03 - 00:15", "A Hipotese Inicial", "Achei que seria apenas mais um teste sem graca. Mas o protocolo consistia em cortar [distracao] e focar em [Mecanismo].", "Narrativa de curiosidade."),
                ("00:15 - 00:35", "Os Dados Reais", "Na primeira semana foi desconfortavel. Na terceira semana, minha produtividade aumentou 40% e o nivel de ansiedade caiu pela metade.", "Exibicao de numeros e sensacoes concretas."),
                ("00:35 - 00:46", "O Convite", "Voce nao precisa de mais teoria. Precisa de 30 dias de consistencia cega em um unico fundamento.", "Incentivo honesto."),
                ("00:46 - 00:55", "CTA de Desafio", "Topa fazer esse teste por 7 dias? Comente TOPO e me siga para acompanhar os proximos protocolos.", "Corte final.")
            ]
        },
        {
            "title": "Roteiro Reels: A Alavanca dos 15 Minutos",
            "niche": "Produtividade & Foco",
            "duration": "40 a 50 segundos",
            "style": "Pratico e Descomplicado",
            "beats": [
                ("00:00 - 00:03", "Gancho de Economia de Tempo", "15 minutos no final do seu dia podem te economizar 3 horas de estresse amanha.", "Sentado na mesa, fechando o notebook."),
                ("00:03 - 00:14", "O Habito Tradicional Ineficaz", "A maioria das pessoas acorda sem rumo, abre o WhatsApp e passa a manha inteira respondendo urgencias dos outros.", "Contraste com a rotina reativa."),
                ("00:14 - 00:28", "A Regra dos 15 Minutos", "Antes de desligar o computador hoje, defina exatamente uma unica tarefa inegociavel que move o seu ponteiro amanha usando [Mecanismo].", "Explicacao de foco unico."),
                ("00:28 - 00:40", "O Impacto Imediato", "Quando voce acorda ja sabendo o que vai executar, sua mente nao gasta energia decidindo por onde comecar.", "Sensacao de leveza mental."),
                ("00:40 - 00:50", "CTA de Implementacao", "Implemente isso hoje antes de dormir e me conte amanha o resultado. Salve para nao esquecer.", "Corte preciso.")
            ]
        },
        {
            "title": "Roteiro Reels: A Resposta a Pergunta Tabu",
            "niche": "Autoridade & Posicionamento",
            "duration": "50 a 60 segundos",
            "style": "Sincero e Corajoso",
            "beats": [
                ("00:00 - 00:03", "Gancho Polarizador", "Todo mundo na minha profissao foge dessa pergunta, mas hoje eu vou responder sem rodeios.", "Olhar fixo, expressao decidida sem bravata."),
                ("00:03 - 00:16", "A Pergunta Dificil", "Quanto realmente custa ter resultado sustentavel em [nicho]? Vale a pena pagar o preco do desgaste?", "Colocando a duvida na mesa."),
                ("00:16 - 00:36", "A Resposta Real", "A verdade que ninguem quer admitir e que nao existe equilibrio perfeito no comeco. Mas quem usa [Mecanismo Unico] consegue atravessar a fase dificil em metade do tempo.", "Equilibrio entre realismo e solucao."),
                ("00:36 - 00:48", "A Licao de Maturidade", "Pare de procurar atalhos coloridos. Sucesso e sobre escolher quais problemas voce quer ter para resolver.", "Frase de efeito madura."),
                ("00:48 - 00:60", "CTA de Reflexao", "Voce concorda ou acha que existe atalho? Deixe sua opiniao honesta nos comentarios. Quero ler seu ponto de vista.", "Encerramento reflexivo.")
            ]
        },
        {
            "title": "Roteiro Reels: A Carta Aberta ao Mercado",
            "niche": "Lideranca & Tendencias",
            "duration": "50 a 60 segundos",
            "style": "Institucional e Imponente",
            "beats": [
                ("00:00 - 00:03", "Gancho de Declaracao", "Um comunicado formal para quem ainda acredita que [antigo paradigma] vai sobreviver nos proximos anos.", "Postura ereta, cenario limpo, tom executivo."),
                ("00:03 - 00:16", "O Fim de Uma Era", "O mercado dos amadores e dos conteudos genericos acabou. A inteligencia artificial nivelou o basico por baixo.", "Constatacao de mercado."),
                ("00:16 - 00:36", "O Que Realmente Sobrevive", "O que vai mandar a partir de agora sao tres coisas: profundidade tecnica, autoridade pessoal inimitavel e [Mecanismo]. Quem dominar isso sera insubstituivel.", "Apresentacao dos novos fundamentos."),
                ("00:36 - 00:48", "O Posicionamento", "Voce pode continuar reclamando das mudancas ou pode ser quem dita o novo padrao de excelencia no seu nicho.", "Chamado a acao de alto nivel."),
                ("00:48 - 00:60", "CTA de Lideranca", "Se voce escolheu liderar em vez de reclamar, comente PADRAO e salve este manifesto.", "Finalizacao com presenca marcante.")
            ]
        }
    ]

    scripts = []
    for s in script_defs:
        clean_title = remove_emojis(s["title"])
        beats_md = ""
        for b_time, b_act, b_dial, b_dir in s["beats"]:
            beats_md += f"\n#### [{b_time}] {b_act}\n- **Fala:** \"{b_dial}\"\n- **Direcao de Cena:** *{b_dir}*\n"

        body = f"""# {clean_title}
*Estrutura de alta retencao para redes sociais verticais*

- **Formato:** Video Vertical 9:16 (Reels, TikTok, Shorts)
- **Duracao Ideal:** {s['duration']}
- **Tom de Voz:** {s['style']}
- **Objetivo Central:** Reter o publico acima de 80% do tempo e gerar salvamentos e comentarios.

---

### Roteiro Passo a Passo (Beat-by-Beat)
{beats_md}

---

### Template Preenchivel para Gravacao Imediata

```text
[GANCHO 0-3s]: "{s['beats'][0][2]}"
[AGITACAO 3-15s]: "{s['beats'][1][2]}"
[EPIFANIA 15-35s]: "{s['beats'][2][2]}"
[PRATICA 35-48s]: "{s['beats'][3][2]}"
[CTA 48-60s]: "{s['beats'][4][2]}"
```

---

### Recomendacoes de Edicao & Direcao
1. **Cortes de Camera:** Faca um corte sutil ou zoom a cada 3 a 5 segundos para renovar a atencao do cerebro.
2. **Legendas:** Utilize legendas claras e objetivas, com contraste alto (branco com borda escura ou amarelo suave).
3. **Trilha Sonora:** Use musica instrumental sutil, sem vocais, apenas criando atmosfera de foco.
"""
        scripts.append({
            "title": clean_title,
            "category": "Roteiros",
            "item_type": "script",
            "niche": s["niche"],
            "product_type": "Roteiro de Video Curto",
            "offer_type": "Conteudo de Autoridade",
            "awareness_level": "Problem Aware",
            "framework": "Hook-Retain-Reward",
            "primary_emotion": "Clareza",
            "psychological_triggers": ["Retencao", "Curiosidade", "Autoridade", "Quebra de Padrao"],
            "big_idea": f"Roteiro de video vertical: {clean_title}",
            "hook": s["beats"][0][2],
            "unique_mechanism": "Estrutura de micro-compromissos a cada 4 segundos",
            "key_lessons": [f"Duracao recomendada: {s['duration']}", f"Estilo de entrega: {s['style']}"],
            "why_it_worked": "Desenvolvido com tecnicas de edicao ritmica e psicologia de retencao.",
            "source_letter_title": clean_title,
            "source_letter_author": "Acervo Marco Zero",
            "archetype": clean_title.replace("Roteiro Reels: ", ""),
            "social_format": "Reels / TikTok / Shorts (9:16)",
            "body_text": body,
            "tags": ["Roteiro", "Reels", "TikTok", s["niche"]]
        })
    return scripts


def get_unique_carousels():
    carousel_defs = [
        {
            "title": "Carrossel: O Guia Definitivo de Desconstrucao",
            "niche": "Estrategia & Mercado",
            "slides": [
                ("Slide 1 (Capa)", "A grande mentira sobre [Tema] que voce ouviu a vida toda (e o que fazer no lugar).", "Fundo escuro, tipografia editorial elegante em alto contraste, seta indicando deslize."),
                ("Slide 2 (A Ilusao)", "Voce provavelmente foi ensinado que para ter [Resultado] precisava de [Solucao Tradicional Dolorosa].", "Texto centralizado, respiro visual, tom acolhedor."),
                ("Slide 3 (O Efeito Real)", "Mas na pratica, o que acontece e o oposto: estagnacao, desperdicio de energia e frustracao.", "Destaque em cor de alerta para a consequencia indesejada."),
                ("Slide 4 (A Virada Epifanica)", "O jogo vira quando voce entende que o problema nunca foi sua dedicacao. Foi o mecanismo utilizado.", "Frase curta de impacto no centro do slide."),
                ("Slide 5 (Pilar 1)", "Pilar 1: [Fundamento A]. Como aplicar em 15 minutos sem complicacao tecnica.", "Lista numerada com exemplo concreto."),
                ("Slide 6 (Pilar 2)", "Pilar 2: [Fundamento B]. O erro que voce deve evitar a todo custo.", "Quadro comparativo de Faca isso vs Nao faca aquilo."),
                ("Slide 7 (Pilar 3)", "Pilar 3: [Fundamento C]. A alavanca de longo prazo que cria consistencia.", "Fluxograma visual de 3 etapas."),
                ("Slide 8 (Tese Autoral)", "Resumo em uma frase: Menos esforco cego, mais alavancagem inteligente.", "Design limpo, tipografia classica, altamente compartilhavel."),
                ("Slide 9 (Checklist)", "Autoavaliacao: Voce tem o pilar 1 ativo? E o pilar 2? Ajuste o pilar 3 hoje mesmo.", "Tres caixas de selecao estilo checklist."),
                ("Slide 10 (Acao)", "Gostou desta analise? Toque no botao Salvar abaixo para consultar depois e comente GUIA para receber o PDF no direct.", "Seta elegante apontando para o icone de salvar.")
            ]
        },
        {
            "title": "Carrossel: Estudo de Caso Passo a Passo",
            "niche": "Negocios & Vendas",
            "slides": [
                ("Slide 1 (Capa)", "Como [Cliente/Empresa] saiu de [Ponto de Dor] para [Resultado Notavel] em 60 dias.", "Titulo de alto impacto com numeros claros e credibilidade."),
                ("Slide 2 (O Cenario Inicial)", "Sem orcamento para midia, com pouca audiencia e concorrencia dominando o setor.", "Narrativa empatica com a dor do leitor."),
                ("Slide 3 (A Tentativa Comum)", "A primeira tentativa seguiu a receita de bolo do mercado: postar mais e esperar milagre. Fracasso total.", "Quebra de expectativa."),
                ("Slide 4 (A Descoberta)", "Foi ai que implementamos a estrategia de [Mecanismo Unico]. Em vez de implorar atencao, geramos valor inevitavel.", "Conceito do mecanismo unico."),
                ("Slide 5 (Execucao Pratica)", "As 3 acoes que mudaram o ponteiro nas primeiras duas semanas.", "Passos claros e transparentes."),
                ("Slide 6 (Resultados Reais)", "O faturamento triplicou sem precisar gastar 1 centavo a mais em ferramentas complexas.", "Comparativo antes e depois."),
                ("Slide 7 (Como Replicar)", "A ordem exata para voce implementar esse mesmo ciclo na sua operacao.", "Guia condensado."),
                ("Slide 8 (CTA)", "Salve este estudo para guiar sua proxima reuniao e compartilhe com seu socio.", "Chamada de acao sutil e executiva.")
            ]
        },
        {
            "title": "Carrossel: Os 5 Sinais Invisiveis de Estagnacao",
            "niche": "Gestao & Carreira",
            "slides": [
                ("Slide 1 (Capa)", "5 sinais invisiveis de que voce esta trabalhando muito mas construindo pouco.", "Tipografia imponente, contraste marcante."),
                ("Slide 2 (Sinal 1)", "Sinal 1: Voce passa o dia apagando incendios operacionais e nao sobra tempo para estrategia.", "Descricao analitica."),
                ("Slide 3 (Sinal 2)", "Sinal 2: Sua receita depende 100% da sua presenca fisica ininterrupta.", "Diagnostico sem rodeios."),
                ("Slide 4 (Sinal 3)", "Sinal 3: Voce nao tem clareza de qual e o seu cliente ideal e atende qualquer pedido.", "Consequencia direta de caixa."),
                ("Slide 5 (Sinal 4 & 5)", "Sinais 4 e 5: Falta de processos documentados e precificacao por hora em vez de valor gerado.", "Resumo dos dois ultimos pontos."),
                ("Slide 6 (O Antidoto)", "A solucao comeca por estabelecer um mecanismo de qualificacao e delegar o operacional.", "Orientacao pratica."),
                ("Slide 7 (CTA)", "Quantos desses sinais voce identificou no seu dia a dia? Salve para rever no fim do mes.", "Convite a reflexao e salvamento.")
            ]
        },
        {
            "title": "Carrossel: O Comparativo Antes vs Depois",
            "niche": "Metodologia & Posicionamento",
            "slides": [
                ("Slide 1 (Capa)", "Modelo Tradicional vs Metodo Moderno: Por que os velhos habitos estao falhando.", "Design comparativo com divisao de tela."),
                ("Slide 2 (Aquisicao)", "No modelo antigo: perseguir clientes frios. No metodo moderno: construir ativos que atraem demanda qualificada.", "Tabela lado a lado."),
                ("Slide 3 (Precificacao)", "No modelo antigo: cobrar por hora. No metodo moderno: cobrar pelo impacto e transformacao gerada.", "Comparativo de margem."),
                ("Slide 4 (Retencao)", "No modelo antigo: vender uma vez e sumir. No metodo moderno: criar esteira de produtos e maximizar LTV.", "Fluxo de clientes."),
                ("Slide 5 (Conteudo)", "No modelo antigo: dancinhas e posts diarios sem rumo. No metodo moderno: conteudos profundos de autoridade e bibliotecas salvas.", "Diferenca de percepcao."),
                ("Slide 6 (Tese Central)", "Quem compete por preco e refem do cliente. Quem compete por valor dita as regras.", "Slide manifesto em destaque."),
                ("Slide 7 (CTA)", "Em qual dos dois lados a sua empresa esta jogando hoje? Salve este carrossel e envie para quem precisa evoluir.", "Chamada de acao reflexiva.")
            ]
        },
        {
            "title": "Carrossel: O Mapa Mental de Execucao Semanal",
            "niche": "Produtividade & Operacao",
            "slides": [
                ("Slide 1 (Capa)", "O sistema de 5 blocos para dominar sua semana sem terminar no sabado exausto.", "Capa com grid de blocos visuais."),
                ("Slide 2 (Segunda-Feira)", "Segunda-feira: Bloco Estrategico. Nenhuma reuniao antes das 14h. Planejamento das 3 prioridades da semana.", "Definicao de foco."),
                ("Slide 3 (Terca e Quarta)", "Terca e Quarta: Blocos de Criacao e Execucao Profunda. 4 horas ininterruptas de entrega sem notificacoes.", "Protecao de atencao."),
                ("Slide 4 (Quinta-Feira)", "Quinta-feira: Bloco Comercial e Alinhamento. Reunioes de vendas e follow-ups concentrados num unico dia.", "Agrupamento de tarefas."),
                ("Slide 5 (Sexta-Feira)", "Sexta-feira: Bloco de Auditoria e Aprendizado. Analise de metricas, caixa da semana e fechamento limpo.", "Rotina de encerramento."),
                ("Slide 6 (Regra de Ouro)", "Se tudo e urgente, nada e prioridade. O segredo esta na disciplina de respeitar os blocos.", "Frase autoral."),
                ("Slide 7 (Checklist)", "Quer o template do Notion com essa agenda pronta? Comente SEMANA e salve este post.", "CTA direto para direct.")
            ]
        },
        {
            "title": "Carrossel: O Dossie dos 3 Pilares Inegociaveis",
            "niche": "Fundamentos de Negocio",
            "slides": [
                ("Slide 1 (Capa)", "Os 3 pilares inegociaveis que sustentam qualquer negocio lucrativo no digital.", "Tipografia serifada classica, sobria."),
                ("Slide 2 (Pilar 1: Oferta Irrecusavel)", "Pilar 1: Uma promessa clara que resolve uma dor urgente com mecanismo unico comprovado.", "Desdobramento do primeiro pilar."),
                ("Slide 3 (Pilar 2: Tracao Previsivel)", "Pilar 2: Um canal constante de atracao organica e paga que traz pessoas qualificadas todo dia.", "Desdobramento do segundo pilar."),
                ("Slide 4 (Pilar 3: Entrega Impecavel)", "Pilar 3: Uma experiencia de cliente que gera indicacoes espontaneas e recompra continua.", "Desdobramento do terceiro pilar."),
                ("Slide 5 (O Erro Frequente)", "A maioria tenta resolver problemas de entrega aumentando anuncios. Se o balde esta furado, mais agua so gera prejuizo.", "Analogia poderosa."),
                ("Slide 6 (Sua Avaliacao)", "Qual dos 3 pilares e o elo mais fraco da sua empresa agora?", "Provocacao de autoavaliacao."),
                ("Slide 7 (CTA)", "Salve este dossie para orientar suas decisoes do trimestre e me siga para mais analises praticas.", "Chamada final com autoridade.")
            ]
        },
        {
            "title": "Carrossel: Os Erros Mortais na Hora de Escalar",
            "niche": "Crescimento & Gestao",
            "slides": [
                ("Slide 1 (Capa)", "4 erros que parecem crescimento, mas na verdade estao destruindo sua margem de lucro.", "Visual imponente com alerta sutil."),
                ("Slide 2 (Erro 1: Faturamento de Vaidade)", "Erro 1: Comemorar receita bruta enquanto o lucro liquido despenca por conta de custos ocultos.", "Analise financeira."),
                ("Slide 3 (Erro 2: Contratar na Ansiedade)", "Erro 2: Contratar pessoas para resolver processos ruins. O caos so se multiplica.", "Analise de gestao."),
                ("Slide 4 (Erro 3: Complexidade Precoce)", "Erro 3: Criar 5 produtos novos antes de ter 1 produto validado e escalavel.", "Foco em simplicidade."),
                ("Slide 5 (Erro 4: Ignorar a Base)", "Erro 4: Esquecer os clientes antigos para correr atras de clientes novos.", "Custo de aquisicao vs retencao."),
                ("Slide 6 (A Bula da Escala)", "Escalar e fazer mais com a mesma estrutura atraves de alavancagem de processos e tecnologia.", "Tese metodologica."),
                ("Slide 7 (CTA)", "Salve este post para consultar antes de tomar qualquer decisao de expansao precipitada.", "Encerramento seguro.")
            ]
        },
        {
            "title": "Carrossel: O Framework da Matriz de Decisao",
            "niche": "Estrategia & Foco",
            "slides": [
                ("Slide 1 (Capa)", "A Matriz 2x2 que eu uso para dizer NAO para 90% das oportunidades sem culpa.", "Design minimalista com esquema visual."),
                ("Slide 2 (O Eixo do Impacto)", "Eixo Vertical: Alto Impacto no Negocio vs Baixo Impacto. Onde esta o ponteiro real?", "Explicacao de escala."),
                ("Slide 3 (O Eixo da Energia)", "Eixo Horizontal: Baixo Esforco de Execucao vs Alto Esforco e Friccao.", "Explicacao de atrito."),
                ("Slide 4 (Os 4 Quadrantes)", "Quadrante 1: Oportunidades de Ouro (Alto Impacto / Baixo Esforco). Execute imediatamente.", "Mapa pratico."),
                ("Slide 5 (As Armadilhas)", "Quadrante 2: Drenos de Energia (Baixo Impacto / Alto Esforco). Elimine da sua rotina hoje.", "Orientacao de descarte."),
                ("Slide 6 (Licao de Vida)", "Dizer sim para tudo e o jeito mais rapido de nao construir nada com profundidade.", "Frase de memorizacao."),
                ("Slide 7 (CTA)", "Salve este framework para filtrar seus proximos convites e projetos.", "Chamada de acao direta.")
            ]
        },
        {
            "title": "Carrossel: A Tese Autoral em 6 Frases",
            "niche": "Posicionamento & Marca",
            "slides": [
                ("Slide 1 (Capa)", "6 verdades desconfortaveis sobre posicionamento que demorei 8 anos para aceitar.", "Estilo editorial minimalista em marfim e preto."),
                ("Slide 2 (Frase 1 e 2)", "1. Ninguem compra seu produto, compram quem eles se tornam ao usar. 2. A clareza sempre vence a genialidade incompreendida.", "Frases curtas de alto impacto."),
                ("Slide 3 (Frase 3 e 4)", "3. Se voce fala com todo mundo, ninguem escuta. 4. Preco e o que voce cobra; valor e a certeza de que valeu a pena.", "Ritmo de leitura agradavel."),
                ("Slide 4 (Frase 5 e 6)", "5. Consistencia vence talento esporadico. 6. A reputacao e construida em anos e perdida em um e-mail mal respondido.", "Fechamento da tese."),
                ("Slide 5 (Reflexao)", "Qual dessas verdades doeu mais de ler hoje? Seja honesto consigo mesmo.", "Momento de pausa reflexiva."),
                ("Slide 6 (CTA)", "Salve este carrossel para ler sempre que precisar realinhar suas prioridades.", "Chamada elegante.")
            ]
        },
        {
            "title": "Carrossel: O Checklist de Qualificacao Comercial",
            "niche": "Vendas & Negociacao",
            "slides": [
                ("Slide 1 (Capa)", "O filtro de 4 perguntas para nunca mais perder tempo com clientes sem verba ou sem perfil.", "Capa com aparencia de documento confidencial."),
                ("Slide 2 (Pergunta 1)", "Pergunta 1: Qual e o custo real de NAO resolver esse problema nos proximos 90 dias?", "Medindo o nivel de urgencia."),
                ("Slide 3 (Pergunta 2)", "Pergunta 2: Alem de voce, quem mais precisa dar o aval final para essa decisao?", "Identificando o tomador de decisao real."),
                ("Slide 4 (Pergunta 3)", "Pergunta 3: Voces ja tentaram resolver isso antes? O que deu errado na tentativa anterior?", "Descobrindo traumas e objecoes ocultas."),
                ("Slide 5 (Pergunta 4)", "Pergunta 4: Existe um orcamento ja aprovado para esse investimento ou estao apenas cotando precos?", "Filtrando curiosos imediatamente."),
                ("Slide 6 (A Regra de Ouro)", "Se o cliente nao passa no filtro, nao faca proposta. Fazer proposta para cliente desqualificado e pedir para ouvir 'esta caro'.", "Posicionamento firme."),
                ("Slide 7 (CTA)", "Salve este roteiro de perguntas para usar na sua proxima reuniao de apresentacao.", "Chamada de acao funcional.")
            ]
        }
    ]

    carousels = []
    for c in carousel_defs:
        clean_title = remove_emojis(c["title"])
        slides_md = ""
        for s_num, s_txt, s_dir in c["slides"]:
            slides_md += f"\n#### {s_num}\n- **Texto do Slide:** \"{s_txt}\"\n- **Direcao Visual:** *{s_dir}*\n"

        body = f"""# {clean_title}
*Arquitetura slide por slide para engajamento e salvamentos*

- **Formato Recomendado:** Carrossel Instagram / Documento PDF LinkedIn (4:5 vertical)
- **Quantidade de Slides:** {len(c['slides'])}
- **Objetivo Principal:** Maximizar taxas de salvamento e compartilhamento nos Stories.

---

### Roteiro Slide por Slide
{slides_md}

---

### Dicas de Design & Diagramacao
1. **Slide 1 (Capa):** Utilize alto contraste entre fundo e tipografia. Nao polua a capa com excesso de elementos.
2. **Ritmo de Leitura:** Nenhum slide deve passar de 35 a 40 palavras. O leitor precisa entender cada tela em menos de 4 segundos.
3. **Indicador de Deslize:** Coloque uma seta sutil no canto inferior direito para guiar o movimento do dedo.
4. **Chamada Final:** Estimule o salvamento explicito do post para aumentar o alcance organico entregue pelo algoritmo.
"""
        carousels.append({
            "title": clean_title,
            "category": "Carrosséis",
            "item_type": "carousel",
            "niche": c["niche"],
            "product_type": "Template de Carrossel Instagram",
            "offer_type": "Conteudo Salvavel",
            "awareness_level": "Problem Aware",
            "framework": "Problem-Agitation-Solution-Framework",
            "primary_emotion": "Inspiracao & Clareza",
            "psychological_triggers": ["Saves Massivos", "Compartilhamento", "Autoridade Visual", "Clareza"],
            "big_idea": f"Carrossel educativo: {clean_title}",
            "hook": c["slides"][0][1],
            "unique_mechanism": "Micro-compromissos visuais tela a tela",
            "key_lessons": [f"Total de telas: {len(c['slides'])}", "Foco em retencao e salvamento"],
            "why_it_worked": "Desenvolvido com ritmo editorial que incentiva a leitura fluida ate o ultimo slide.",
            "source_letter_title": clean_title,
            "source_letter_author": "Acervo Marco Zero",
            "archetype": clean_title.replace("Carrossel: ", ""),
            "social_format": "Carrossel Instagram (1080x1350)",
            "body_text": body,
            "tags": ["Carrossel", "Instagram", "LinkedIn", c["niche"]]
        })
    return carousels


def get_unique_ads():
    ad_defs = [
        {
            "title": "Anúncio: A Carta Aberta de Posicionamento",
            "niche": "Negocios & Servicos",
            "format": "Feed Carrossel ou Video Reels (Meta Ads)",
            "objective": "Atracao de Seguidores Qualificados & Captacao de Leads",
            "hook_script": "Uma mensagem direta para todo profissional de [nicho] que esta cansado de trabalhar o dobro para receber a metade.",
            "caption": """ATENCAO: Se voce trabalha com [Area] e sente que sua margem esta sendo espremida a cada mes, este recado e para voce.

A maioria das tecnicas que ensinam por ai foi feita para um cenario de 5 anos atras que nao existe mais.

Continuar insistindo em [Estrategia Ultrapassada] so vai queimar seu caixa e esgotar sua equipe.

Desenvolvemos um dossie tecnico de 14 paginas demonstrando como o mecanismo de [Mecanismo Unico] permite alcancar [Resultado Desejado] sem depender de [Grande Sacrificio].

Toque no botao Saiba Mais abaixo e baixe o documento gratuitamente.""",
            "btn": "Saiba Mais"
        },
        {
            "title": "Anúncio: O Dilema dos 3 Segundos",
            "niche": "Marketing & Vendas",
            "format": "Video Vertical Reels 9:16",
            "objective": "Captacao para Masterclass ou Aula Exclusiva",
            "hook_script": "Se voce pudesse corrigir um unico gargalo na sua operacao comercial esta semana, qual seria?",
            "caption": """Nao adianta tentar consertar 10 problemas ao mesmo tempo.

Quem atira para todos os lados acaba paralisado e sem folego financeiro.

Existe um unico ponto de alavancagem que, quando corrigido, destrava 80% do fluxo de clientes qualificados em [Nicho].

Gravamos uma aula direta e sem enrolacao de 18 minutos mostrando exatamente como diagnosticar e resolver esse gargalo.

Toque no link abaixo para assistir agora enquanto o acesso gratuito esta liberado.""",
            "btn": "Assistir Aula"
        },
        {
            "title": "Anúncio: O Teste de Elegibilidade Interativo",
            "niche": "Consultoria & B2B",
            "format": "Stories Vertical com Enquete",
            "objective": "Qualificacao de Leads e Conversao via WhatsApp/Direct",
            "hook_script": "Sua operacao passaria neste teste rapido de 4 perguntas? Descubra em 60 segundos.",
            "caption": """Descubra agora em qual estagio de maturidade seu modelo de negocio se encontra.

Criamos um diagnostico interativo de 4 perguntas que aponta exatamente onde estao as fugas de receita da sua empresa.

Ao finalizar, voce recebe um plano de acao pratico sob medida.

Toque no botao abaixo para responder o diagnostico gratuito.""",
            "btn": "Fazer Diagnostico"
        },
        {
            "title": "Anúncio: A Advertencia Preventiva de Risco",
            "niche": "Direito & Financas",
            "format": "Feed Estatico 1:1 ou Video Reels",
            "objective": "Conscientizacao de Problema Latente e Captacao",
            "hook_script": "Se a sua empresa ainda nao implementou esta clausula nos contratos de prestacao de servicos, voce esta assumindo um risco desnecessario.",
            "caption": """Muitos empreendedores so descobrem a importancia da blindagem contratual quando recebem a primeira notificacao judicial.

O custo de prevenir uma disputa com um contrato bem amarrado e uma fracao minima do prejuizo de uma acao civil.

Preparamos uma lista de checagem com os 7 pontos criticos que todo contrato precisa conter para proteger o seu patrimonio.

Toque abaixo para fazer o download gratuito do checklist de protecao contratual.""",
            "btn": "Baixar Checklist"
        },
        {
            "title": "Anúncio: O Estudo de Caso em Formato Nativo",
            "niche": "E-commerce & Varejo",
            "format": "Video Vertical UGC (Sem Aparencia Comercial)",
            "objective": "Aquisicao de Clientes com Prova Social Real",
            "hook_script": "Eu estava prestes a pausar as campanhas dessa loja, quando decidimos testar uma mudanca simples no checkout.",
            "caption": """Sem mudar nada no investimento de trafego, apenas ajustando a ordem dos campos e adicionando prova social em tempo real.

O resultado: a taxa de conversao subiu de 1,2% para 2,8% em apenas duas semanas.

Documentamos o passo a passo exato dessa otimizacao em um guia visual gratuito de 8 paginas.

Clique no link e veja como aplicar essa mesma mudanca no seu e-commerce hoje mesmo.""",
            "btn": "Ver Estudo de Caso"
        },
        {
            "title": "Anúncio: O Diagnostico Gratuito em 4 Perguntas",
            "niche": "Gestao & Processos",
            "format": "Carrossel de Feed (1080x1080)",
            "objective": "Captacao de Leads Qualificados para Consultoria",
            "hook_script": "Voce tem um negocio lucrativo ou apenas comprou um emprego estressante de 14 horas por dia?",
            "caption": """Se a sua empresa para quando voce tira 7 dias de ferias, voce nao tem um ativo: tem uma armadilha.

Criamos uma avaliacao rapida de gestao para diagnosticar a independencia operacional da sua empresa.

Leva menos de 3 minutos para responder e voce recebe uma analise clara dos seus pontos de estrangulamento.

Toque no botao abaixo e inicie o diagnostico gratuito agora.""",
            "btn": "Comecar Teste"
        },
        {
            "title": "Anúncio: A Quebra da Objecao de Tempo",
            "niche": "Educacao & Idiomas",
            "format": "Video Reels 9:16",
            "objective": "Quebra de Objecao e Aquisicao de Alunos",
            "hook_script": "Voce nao precisa de mais 2 horas livres no seu dia para [Objetivo]. Voce precisa de 15 minutos de imersao concentrada.",
            "caption": """O maior mito que te contaram e que para aprender [Habilidade] voce precisa passar horas sentado com livros chatos.

A neurociencia ja provou que a retencao cerebral e muito maior com ciclos curtos de repeticao espacada.

Liberamos o modulo introdutorio do nosso treinamento pratico para voce testar o metodo por 7 dias sem custo.

Toque no botao abaixo e comece hoje mesmo.""",
            "btn": "Experimentar Gratis"
        },
        {
            "title": "Anúncio: O Convite Direto para Masterclass",
            "niche": "Lideranca & Estrategia",
            "format": "Feed Carrossel ou Video 1:1",
            "objective": "Inscricoes para Evento Online ao Vivo",
            "hook_script": "Na proxima terca-feira, vou abrir os bastidores da metodologia que usamos para [Resultado Mensuravel].",
            "caption": """Sem enrolacao, sem historinhas motivacionais e sem formulas magicas.

Apenas planilhas, processos documentados e a rotina exata que permitiu escalar de [Ponto A] para [Ponto B].

As vagas para a sala ao vivo sao limitadas para permitir que eu responda as duvidas individuais no final.

Clique no botao abaixo e reserve o seu lugar gratuitamente agora.""",
            "btn": "Garantir Vaga"
        },
        {
            "title": "Anúncio: O Manifesto dos Inconformados",
            "niche": "Comunidade & Marca",
            "format": "Video Manifesto com Trilha Sobria",
            "objective": "Branding de Topo de Funil e Aumento de Seguidores",
            "hook_script": "Se voce se recusa a seguir a cartilha dos atalhos faceis e prefere construir algo que dure decadas, voce nao esta sozinho.",
            "caption": """Em um mercado dominado por promessas vazias e modismos passageiros, nos escolhemos o caminho dos fundamentos solidos.

Acreditamos em excelencia tecnica, respeito ao cliente e constancia silenciosa.

Se esse e o tipo de visao que voce quer para a sua trajetoria profissional, acompanhe nosso perfil diario aqui no Instagram.

Toque no botao abaixo e siga a nossa pagina.""",
            "btn": "Seguir Perfil"
        },
        {
            "title": "Anúncio: A Oferta de Entrada de Baixo Risco",
            "niche": "Ferramentas & Templates",
            "format": "Feed Estatico ou Carrossel",
            "objective": "Conversao Direta de Baixo Ticket (Tripwire)",
            "hook_script": "Economize mais de 40 horas de trabalho manual com o nosso acervo completo de [Recursos Prontos].",
            "caption": """Chega de perder tardes inteiras tentando reinventar a roda do zero.

Reunimos os nossos melhores modelos validados e empacotamos tudo em um kit pronto para copiar, colar e adaptar a sua realidade.

Acesso vitalicio e garantia incondicional de satisfacao de 7 dias.

Toque no botao abaixo e adquira o kit completo por um valor promocional por tempo limitado.""",
            "btn": "Adquirir Agora"
        }
    ]

    ads = []
    for a in ad_defs:
        clean_title = remove_emojis(a["title"])
        body = f"""# {clean_title}
*Estrategia de resposta direta para aquisicao e captacao de alto valor*

- **Formato Recomendado:** {a['format']}
- **Objetivo da Campanha:** {a['objective']}
- **Chamada do Botao (CTA):** {a['btn']}

---

### Gancho Visual & Fala Inicial (Primeiros 3 segundos)
> "{remove_emojis(a['hook_script'])}"

---

### Copy Completa para a Legenda / Criativo

```text
{remove_emojis(a['caption'])}
```

---

### Instrucoes de Segmentacao & Trafego Pago
1. **Publico Recomendado:** Publico aberto qualificado por interesses estrategicos em [Nicho] ou Lookalike 1% dos clientes mais rentaveis.
2. **Criativo Visual:** Gravado em ambiente sobrio e autoral, parecendo conteudo nativo do feed em vez de anuncio comercial espalhafatoso.
3. **Metrica de Ouro:** Custo por Lead Qualificado (CPL) e taxa de retencao de video nos primeiros 5 segundos.
"""
        ads.append({
            "title": clean_title,
            "category": "Anúncios",
            "item_type": "ad",
            "niche": a["niche"],
            "product_type": "Template de Anuncio de Alta Conversao",
            "offer_type": "Distribuicao & Captura",
            "awareness_level": "Problem Aware",
            "framework": "Direct Response Ad",
            "primary_emotion": "Desejo & Curiosidade",
            "psychological_triggers": ["Urgencia Real", "Curiosidade Especifica", "Baixo Risco", "Alta Relevancia"],
            "big_idea": f"Anuncio de alta conversao: {clean_title}",
            "hook": a["hook_script"],
            "unique_mechanism": "Oferta de diagnostico de alto valor percebido",
            "key_lessons": [f"Formato ideal: {a['format']}", f"Objetivo de campanha: {a['objective']}"],
            "why_it_worked": "Gera autoridade imediata sem parecer panfleto de venda agressiva.",
            "source_letter_title": clean_title,
            "source_letter_author": "Acervo Marco Zero",
            "archetype": clean_title.replace("Anúncio: ", ""),
            "social_format": a["format"],
            "body_text": body,
            "tags": ["Anúncio", "Meta Ads", "Trafego Pago", a["niche"]]
        })
    return ads


def execute_full_deduplication():
    print("=== INICIANDO DESDUPLICACAO COMPLETA E REMOCAO DE EMOJIS ===")
    
    unique_letters = deduplicate_master_letters()
    
    print("\nGerando templates unicos e sem duplicidades...")
    unique_hooks = get_unique_hooks()
    print(f"  -> Ganchos unicos: {len(unique_hooks)}")
    
    unique_scripts = get_unique_scripts()
    print(f"  -> Roteiros unicos: {len(unique_scripts)}")
    
    unique_carousels = get_unique_carousels()
    print(f"  -> Carrosseis unicos: {len(unique_carousels)}")
    
    unique_ads = get_unique_ads()
    print(f"  -> Anuncios unicos: {len(unique_ads)}")
    
    all_templates = unique_hooks + unique_scripts + unique_carousels + unique_ads
    total_items = len(unique_letters) + len(all_templates)
    print(f"\nTotal consolidado de itens sem duplicidades: {total_items}")

    db_url = os.environ.get("DATABASE_URL")
    if not db_url:
        print("DATABASE_URL nao encontrada!")
        return

    print("\nConectando ao Neon PostgreSQL para reconstrucao limpa...")
    conn = psycopg2.connect(db_url)
    cur = conn.cursor()

    cur.execute("DELETE FROM library_items;")
    conn.commit()
    print("Tabela library_items limpa para reescrita desduplicada.")

    insert_sql = """
    INSERT INTO library_items (
        tenant_id, item_type, title, description, body_text, category,
        tags, original_author, source_url, rights_status, metadata_json, is_active, created_at, updated_at
    ) VALUES (
        NULL, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, TRUE, NOW(), NOW()
    );
    """

    for let in unique_letters:
        tags_json = json.dumps(let.get("tags", []), ensure_ascii=False)
        meta_json = json.dumps({
            "source_folder": let.get("source_category") or let.get("category"),
            "niche": let.get("niche"),
            "product_type": let.get("product_type"),
            "offer_type": let.get("offer_type"),
            "awareness_level": let.get("awareness_level"),
            "framework": let.get("framework"),
            "primary_emotion": let.get("primary_emotion"),
            "psychological_triggers": let.get("psychological_triggers", []),
            "big_idea": let.get("big_idea"),
            "hook": let.get("hook"),
            "unique_mechanism": let.get("unique_mechanism"),
            "key_lessons": let.get("key_lessons", []),
            "source_file": let.get("source_file"),
            "author": let.get("author")
        }, ensure_ascii=False)

        cur.execute(insert_sql, (
            "letter",
            let["title"],
            let.get("big_idea", let["title"]),
            let.get("full_text", ""),
            let.get("category", "Swipe File"),
            tags_json,
            let.get("author", "Mestre do Copywriting"),
            None,
            "curated_internal",
            meta_json
        ))

    for t in all_templates:
        tags_json = json.dumps(t.get("tags", []), ensure_ascii=False)
        meta_json = json.dumps({
            "archetype": t.get("archetype"),
            "niche": t.get("niche"),
            "product_type": t.get("product_type"),
            "offer_type": t.get("offer_type"),
            "awareness_level": t.get("awareness_level"),
            "framework": t.get("framework"),
            "primary_emotion": t.get("primary_emotion"),
            "psychological_triggers": t.get("psychological_triggers", []),
            "big_idea": t.get("big_idea"),
            "hook": t.get("hook"),
            "unique_mechanism": t.get("unique_mechanism"),
            "key_lessons": t.get("key_lessons", []),
            "why_it_worked": t.get("why_it_worked"),
            "source_letter_title": t.get("source_letter_title"),
            "source_letter_author": t.get("source_letter_author"),
            "social_format": t.get("social_format")
        }, ensure_ascii=False)

        cur.execute(insert_sql, (
            t["item_type"],
            t["title"],
            t.get("big_idea", t["title"]),
            t.get("body_text", ""),
            t["category"],
            tags_json,
            t.get("source_letter_author", "Acervo Marco Zero"),
            None,
            "curated_internal",
            meta_json
        ))

    conn.commit()
    print("Sucesso! Todos os itens foram salvos no Neon PostgreSQL de forma desduplicada.")

    cur.execute("SELECT category, item_type, COUNT(*) FROM library_items GROUP BY category, item_type ORDER BY count DESC;")
    print("\nDistribuicao final desduplicada no Neon PostgreSQL:")
    for row in cur.fetchall():
        print(f"  {row[0]} ({row[1]}): {row[2]} itens")
    conn.close()

    master_catalog = []
    for let in unique_letters:
        master_catalog.append({
            "title": let["title"],
            "category": let.get("category", "Swipe File"),
            "source_category": let.get("source_category", let.get("category")),
            "item_type": "letter",
            "niche": let.get("niche"),
            "product_type": let.get("product_type"),
            "offer_type": let.get("offer_type"),
            "awareness_level": let.get("awareness_level"),
            "framework": let.get("framework"),
            "primary_emotion": let.get("primary_emotion"),
            "big_idea": let.get("big_idea"),
            "hook": let.get("hook"),
            "unique_mechanism": let.get("unique_mechanism"),
            "key_lessons": let.get("key_lessons"),
            "tags": let.get("tags"),
            "author": let.get("author"),
            "source_file": let.get("source_file"),
            "full_text": let.get("full_text", "")
        })

    for t in all_templates:
        master_catalog.append({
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
            "full_text": t.get("body_text", "")
        })

    with open(CATALOG_PATH, "w", encoding="utf-8") as f:
        json.dump(master_catalog, f, ensure_ascii=False, indent=2)
    print(f"\nSalvo em: {CATALOG_PATH} ({len(master_catalog)} itens)")

    with open(FRONTEND_CATALOG_PATH, "w", encoding="utf-8") as f:
        json.dump(master_catalog, f, ensure_ascii=False, indent=2)
    print(f"Salvo em: {FRONTEND_CATALOG_PATH} ({len(master_catalog)} itens)")

    print("\nCuradoria, desduplicacao e remocao de emojis concluidas com sucesso!")


if __name__ == "__main__":
    execute_full_deduplication()
