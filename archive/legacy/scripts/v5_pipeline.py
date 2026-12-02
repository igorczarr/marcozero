import os
import sys
import json
import asyncio
from openai import AsyncOpenAI
from modules.exports.persona_pdf_engine import PersonaPDFEngine
from dotenv import load_dotenv

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

load_dotenv('.env')
aclient = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# ============================================================================
# PROMPTS DA ESTEIRA DE ALTA DENSIDADE (V5)
# ============================================================================

DIMENSIONS = [
    {
        "id": "persona",
        "title": "1. DIMENSÃO: PERSONA",
        "system": "Você é o Chefe de Inteligência Comportamental e Psicanálise de Consumo de um estúdio de marketing de elite. Sua função é analisar dados empíricos e construir perfis hiper-realistas. Você tem aversão a personas genéricas. Você deve dissecar os medos inconfessáveis, os micro-hábitos de autossabotagem e a transferência de responsabilidade do público. Seu output deve ser um documento denso, equivalente a 10 páginas de um dossiê militar sobre o alvo.",
        "user": """Com base no JSON de comentários brutos fornecido, onde o público demonstra uma dependência crônica de soluções mágicas, áudios subliminares e orações para resolver dores financeiras reais, construa um Dossiê de Persona de profundidade extrema.
O documento DEVE ser dividido nas seguintes seções, com parágrafos longos, analíticos e sem superficialidade:

## I. A Anatomia do Desespero (O Locus de Controle Externo)
Mapeie como essa persona transfere a responsabilidade do sucesso comercial para entidades, frequências ou sorte. Qual é a dor insuportável que a faz buscar essas saídas?

## II. O Raio-X do Cotidiano (Micro-Hábitos e Sabotagem)
Descreva a rotina de falência silenciosa. O que ela pensa ao acordar e ver a loja vazia? Como ela se comporta diante de um boleto vencido? O que ela come, como dorme e para quem ela mente dizendo que 'está tudo bem'?

## III. A Fome de Validação e o Pertencimento Tribal
Analise a linguagem que ela usa (ex: 'gratidão', 'testemunho', 'chuva de clientes'). O que essas palavras revelam sobre a carência afetiva e comercial dela?

## IV. O Mapa da Dissonância Cognitiva
Qual é a distância exata entre o que ela *sabe* que precisa fazer (gestão, vendas ativas) e o que ela *escolhe* fazer (ouvir áudios no YouTube)? Como quebramos esse transe?

## V. Dores Físicas, Emocionais e Sociais (Análise de 3 Camadas)
Liste 15 medos ocultos (o que ela não conta para ninguém) e 15 desejos inconfessáveis (a verdadeira razão pela qual ela quer dinheiro).

*Restrição Tática:* Gere um conteúdo massivo, analítico e baseado inteiramente nos dados fornecidos. Aprofunde-se na psicologia humana. NÃO USE BLOCOS ```markdown."""
    },
    {
        "id": "branding",
        "title": "2. DIMENSÃO: BRANDING",
        "system": "Você é o Diretor Global de Branding e Arquitetura de Marcas. Sua missão é criar identidades corporativas magnéticas que atuam como antídotos para a dor do consumidor. Você domina os Arquétipos de Jung e a construção de Marcas Culturais (Cult Brands). O desenvolvimento deve ser exaustivo, crítico e fundamentado cientificamente.",
        "user": """O público analisado está preso no 'pensamento mágico' para salvar seus negócios. Nossa marca venderá palestras e empreendedorismo real, pragmático e estratégico. Precisamos ser o antídoto, a cura para a ilusão, sem ofender a fé da persona, mas chamando-a para a responsabilidade.
Crie o Manual de Branding Definitivo (10 páginas equivalentes) contendo:

## I. O Arquétipo da Marca e o Tom de Voz
Qual arquétipo devemos assumir? (Ex: O Sábio Pragmático, O Herói Estrategista). Defina a temperatura emocional da nossa comunicação. Como falar verdades duras sem gerar repulsa?

## II. O Manifesto da Marca (A Declaração de Guerra)
Escreva um manifesto longo e visceral que declare guerra à mediocridade e à inércia. Este texto será a bússola interna de toda a equipe.

## III. O Código de Conduta Visual e Semiótico
Quais cores, texturas, tipografias e imagens devem ser usadas para transmitir segurança, autoridade e método em contraposição ao misticismo colorido dos 'gurus' da internet?

## IV. A Promessa Única de Valor (Unique Value Proposition)
O que nós entregamos que o mercado do 'dinheiro fácil' não consegue entregar? Estruture o nosso núcleo de valor em 5 pilares inegociáveis.

## V. O Ritual de Pertencimento
Como transformaremos nossos clientes em uma tribo defensora da marca? Crie rituais simbólicos de entrada, ascensão e pertencimento para nossa comunidade.

*Restrição Tática:* Proibido o uso de jargões clichês. Quero estratégia pura, madura e pronta para ser implementada por uma equipe de design e diretores de arte. NÃO USE BLOCOS ```markdown."""
    },
    {
        "id": "market",
        "title": "3. DIMENSÃO: MERCADO E POSICIONAMENTO COMPETITIVO",
        "system": "Você é o Head de Inteligência Competitiva e Estratégia de Mercado (CSO). Você pensa em fatias de mercado, elasticidade de preços, barreiras de entrada e diferenciação tática. Seu objetivo é esmagar a concorrência através do reposicionamento inteligente e da Matriz ERRC. Gere relatórios executivos de profundidade máxima.",
        "user": """Analise o mercado em que estamos entrando. Nossos concorrentes indiretos não são apenas outros palestrantes, mas sim os 'vendedores de atalhos' (áudios subliminares, gurus de lei da atração financeira).
Desenvolva um Plano de Posicionamento de Mercado denso (10 páginas equivalentes) com as seguintes diretrizes:

## I. Mapeamento de Terreno e Concorrência Invisível
Quem realmente disputa o dinheiro e a atenção dessa persona? Desenvolva um quadro comparativo profundo entre o nosso método empírico e a oferta de atalhos mágicos.

## II. A Matriz ERRC (Oceano Azul)
Especifique com detalhes acadêmicos: O que devemos ELIMINAR da indústria tradicional de palestras? O que devemos REDUZIR drásticamente? O que devemos ELEVAR muito além do padrão da indústria? O que devemos CRIAR que não existe no mercado atual?

## III. A Psicologia de Precificação (Pricing Strategy)
Como cobrar um valor premium (High Ticket) de pessoas que atualmente buscam soluções gratuitas no YouTube? Qual é a escada de valor lógica para educar o bolso desse consumidor?

## IV. A Ineficiência do Mercado (Market Gaps)
Identifique 5 brechas gigantescas que os grandes players do mercado estão ignorando em relação à 'Economia da Solidão Empreendedora'.

## V. Barreiras de Entrada e Fossos Defensivos (Moats)
Como construiremos um fosso ao redor do nosso negócio para que a nossa oferta se torne impossível de ser copiada em menos de 2 anos?

*Restrição Tática:* Quero pragmatismo de mercado. Use lógicas de economia comportamental e estratégia militar competitiva. NÃO USE BLOCOS ```markdown."""
    },
    {
        "id": "copywriting",
        "title": "4. DIMENSÃO: COPYWRITING E CONVERSÃO",
        "system": "Você é um Copywriter Sênior de Direct Response, discípulo de Gary Halbert e Eugene Schwartz. Você domina a arte da persuasão em textos longos, ancoragem de preços e ativação de gatilhos instintivos de sobrevivência. Sua escrita não é poética; ela é uma engenharia projetada para extrair o cartão de crédito do bolso do cliente através da verdade e da conexão emocional profunda.",
        "user": """O público está descrente, endividado e anestesiado por promessas falsas. Precisamos tirá-los da letargia.
Crie a Bíblia de Copywriting para este projeto (10 páginas equivalentes) englobando:

## I. A Jornada de Níveis de Consciência (Eugene Schwartz)
Crie a matriz exata de como vamos mover essa persona do Nível 1 (Inconsciente da verdadeira causa do seu fracasso) até o Nível 5 (Totalmente consciente e pronta para comprar de nós). Especifique as mensagens para cada transição.

## II. O Arsenal de Ganchos (Hooks de Quebra de Padrão)
Escreva 20 ganchos cirúrgicos (para anúncios de vídeo e texto) focados na Aversão à Perda e na Quebra de Dissonância Cognitiva. Eles devem causar um 'choque de realidade' sem humilhar o prospect.

## III. O Dicionário de Gatilhos Avançados
Vá além da 'escassez' e 'urgência'. Como aplicaremos o Gatilho da Comunidade, o Gatilho da Culpa Transferida e o Gatilho do Inimigo Comum (o mercado que os ilude)? Dê exemplos práticos de redação.

## IV. Scripts de Contorno de Objeções Obscuras
Mapeie as objeções que eles *não* falam ('Tenho vergonha de tentar de novo e minha família rir de mim', 'Acho que Deus não quer que eu prospere') e crie os parágrafos exatos para destruir essas objeções na Landing Page.

## V. A Estrutura da Master Sales Letter (VSL/Página de Vendas)
Forneça o esqueleto completo (Lead, Story, Mechanism, Offer, Risk Reversal, FAQ) com as diretrizes psicológicas detalhadas de cada bloco.

*Restrição Tática:* Quero textos agressivos na persuasão, éticos na entrega e com domínio absoluto da dor identificada. NÃO USE BLOCOS ```markdown."""
    },
    {
        "id": "content",
        "title": "5. DIMENSÃO: LINHA EDITORIAL E FUNIL DE CONTEÚDO",
        "system": "Você é o Diretor Chefe de Conteúdo e Ecossistema Digital (CCO). Você arquiteta matrizes editoriais complexas que capturam atenção, geram retenção e conduzem invariavelmente à venda. Você sabe como operar funis de ToFu (Topo), MoFu (Meio) e BoFu (Fundo) transformando conteúdo gratuito em necessidade absoluta do produto pago.",
        "user": """Para sustentar e escalar a campanha aos oito dígitos, precisamos de uma máquina de conteúdo que desprograme a dependência de soluções mágicas da persona e a reprograme para comprar nosso método.
Estruture a Matriz da Linha Editorial Definitiva (10 páginas equivalentes) abordando:

## I. A Árvore de Pilares Editoriais
Defina os 4 pilares centrais de conteúdo (Macro-temas). Para cada pilar, crie 10 linhas secundárias de argumentação. (Ex: Pilar: A Verdade sobre o Empreendedorismo; Linha Secundária: Por que a esperança passiva destrói o caixa da sua empresa).

## II. A Engenharia do Funil (ToFu, MoFu, BoFu)
* ToFu (Atrair): Quais formatos e temáticas usar para capturar quem está buscando milagres no YouTube/Instagram?
* MoFu (Reter e Educar): Como elevar a sofisticação do lead? Como explicar que o que falta é processo e não sorte?
* BoFu (Converter): Qual o conteúdo exato de fundo de funil para o momento de oferta?

## III. A Dinâmica de Plataformas (Omnichannel)
Defina a linguagem, frequência e tipo de mídia estrita para: Instagram (Reels vs Stories vs Feed), YouTube (Long-form vs Shorts), E-mail Marketing (O formato das newsletters) e TikTok.

## IV. A Linha Tênue (O que NUNCA fazer ou dizer)
Crie o manual de restrições editoriais. Quais palavras estão proibidas? Quais formatos banalizam nossa marca? Como evitar soarmos como os gurus que estamos combatendo?

## V. Calendário de Instalação de Crenças (30 Dias)
Desenvolva um roteiro macro estratégico de 30 dias de conteúdo, mostrando como levar a audiência da apatia total até o pico de desejo de compra para a abertura de um carrinho de vendas.

*Restrição Tática:* O planejamento deve ser monumental, estruturado em tabelas virtuais e descritivos profundos. Nada de dicas rasas de rede social. NÃO USE BLOCOS ```markdown."""
    }
]

async def generate_dimension(dim, voc_str):
    print(f"  -> Solicitando {dim['title']} ao GPT-4o...")
    
    prompt = f"{dim['user']}\n\nDADOS EMPÍRICOS BASE (VOC):\n{voc_str}"
    
    response = await aclient.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": dim["system"]},
            {"role": "user", "content": prompt}
        ],
        temperature=0.3,
        max_tokens=16384 # Maximum output length to allow up to 10 pages (~8000 words)
    )
    
    text = response.choices[0].message.content
    if text.startswith("```markdown"): text = text[11:]
    if text.endswith("```"): text = text[:-3]
    print(f"  ✅ {dim['title']} Concluída! ({len(text)} caracteres)")
    return f"# {dim['title']}\n\n{text.strip()}\n\n"

async def run_v5_pipeline():
    voc_path = "output/v4_voc_consolidated.json"
    if not os.path.exists(voc_path):
        print("❌ ERRO: Arquivo VoC não encontrado. Rode o pipeline V4 primeiro para extrair a VoC.")
        sys.exit(1)
        
    print("📂 Carregando VoC (Dados Brutos)...")
    with open(voc_path, "r", encoding="utf-8") as f:
        voc_data = json.load(f)
        
    voc_str = json.dumps(voc_data, ensure_ascii=False, indent=2)
    
    print(f"\n🧠 INICIANDO A ESTEIRA DE ALTA DENSIDADE (DEEP-DIVE PIPELINE - V5)")
    print("Processando 5 dimensões em paralelo para profundidade máxima...")
    
    tasks = [generate_dimension(dim, voc_str) for dim in DIMENSIONS]
    results = await asyncio.gather(*tasks)
    
    print("\n📜 Juntando os módulos no MASTER DOCUMENT...")
    final_md = "# DEEP-DIVE PIPELINE: ECOSSISTEMA DE 8 DÍGITOS\n\n" + "".join(results)
    
    md_path = "output/ESTUDO_FINAL_v5_Deep_Dive.md"
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(final_md)
        
    print("\n📄 Gerando PDF VRTICE de Alta Densidade...")
    pdf_engine = PersonaPDFEngine()
    pdf_path = os.path.join(pdf_engine.output_dir, "Master Marketing Intelligence - Ecossistema De 8 Digitos.pdf")
    pdf_engine.generate_dossier_pdf(dossier_md_path=md_path, niche_name="Ecossistema de 8 Digitos")
    print(f"✅ PDF Final salvo em {pdf_path}")

if __name__ == "__main__":
    asyncio.run(run_v5_pipeline())
