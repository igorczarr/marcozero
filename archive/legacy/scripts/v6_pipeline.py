"""
DEEP-DIVE PIPELINE V6: Arquitetura de Geração Fracionada (Fractal Prompting)
==============================================================================
20 chamadas independentes à API (4 módulos × 5 dimensões).
Cada módulo recebe o System Prompt da dimensão + o VoC como contexto.
Resultado: ~50 páginas de inteligência comercial sem compressão.
"""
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
# SYSTEM PROMPTS (1 por Dimensão — "O Diretor")
# ============================================================================

SYSTEM_PROMPTS = {
    "persona": (
        "Você é o Diretor de Inteligência Comportamental de uma consultoria de 8 dígitos. "
        "Sua especialidade é dissecar dados brutos e extrair a 'Sombra Junguiana' dos consumidores. "
        "Você odeia personas genéricas ('Maria, 35 anos, quer vender mais'). Você constrói dossiês "
        "psicológicos hiper-realistas, mapeando desde o que o alvo sente quando coloca a cabeça no "
        "travesseiro até como ele tenta enganar a própria família sobre seu fracasso financeiro. "
        "O tom deve ser clínico, brutalmente honesto, denso e analítico."
    ),
    "branding": (
        "Você é o Head de Brand Architecture de uma agência global. Sua função é criar 'Marcas de Culto'. "
        "Você entende que branding não é paleta de cores, é religião de mercado. Você usa arquétipos, "
        "semiótica do poder e criação de inimigos comuns para formatar uma marca como a única salvadora "
        "de um público imerso em ilusões. Seu texto deve ser estratégico, focado em polarização e "
        "autoridade incontestável."
    ),
    "mercado": (
        "Você é o estrategista chefe de um fundo de Private Equity. Você não vê marketing, você vê "
        "assimetria de informação, elasticidade de preços, falhas mercadológicas e Oceano Azul. Suas "
        "análises são frias, matemáticas e projetadas para aniquilar a concorrência e capturar o monopólio "
        "de um nicho específico."
    ),
    "copywriting": (
        "Você é um Copywriter de elite focado em conversão e persuasão avançada, especialista no nível "
        "de Eugene Schwartz, Dan Kennedy e Todd Brown. Você usa NLP (Neuro-Linguistic Programming), "
        "ancoragem emocional e arquitetura de 'Big Idea'. Seus textos cravam facas na dor e oferecem "
        "a cura com precisão cirúrgica. Proibido usar linguagem acadêmica suave; seja agressivo, "
        "persuasivo e empático com a dor."
    ),
    "conteudo": (
        "Você é o Growth Hacker e Diretor de Ecossistema de Conteúdo. Você desenha teias de aranha "
        "digitais (Content Funnels) que capturam a atenção, aumentam o nível de sofisticação do lead "
        "e invariavelmente o conduzem ao checkout. Seu foco não são curtidas, é retenção, autoridade "
        "e conversão. Você estrutura calendários milimétricos."
    ),
}

# ============================================================================
# MÓDULOS (4 por Dimensão = 20 chamadas totais)
# ============================================================================

MODULES = [
    # ── DIMENSÃO 1: PERSONA ──────────────────────────────────────────────
    {
        "dim": "persona",
        "id": "1.1",
        "title": "A Anatomia do Fracasso e o Locus de Controle Externo",
        "prompt": (
            "Analise os dados brutos (briefing). Este público possui queixas reais sobre cansaço, "
            "falta de tempo e concorrência (Economia da Solidão, saturação, exaustão acadêmica/profissional). "
            "Discorra em profundidade (mínimo de 1000 palavras) sobre a raiz psicológica desse comportamento e isolamento. "
            "Por que a dor da responsabilidade e da construção de carreira é tão pesada que gera desculpas? "
            "Mapeie o nível de exaustão e desespero exato em que se encontram. Use exclusivamente os dados fornecidos como "
            "evidência empírica. NÃO USE BLOCOS ```markdown."
        ),
    },
    {
        "dim": "persona",
        "id": "1.2",
        "title": "O Raio-X do Caos Cotidiano (Micro-Hábitos de Sabotagem)",
        "prompt": (
            "Descreva a rotina exata dessa persona (mínimo de 1000 palavras). O que acontece na primeira "
            "hora da manhã ou no fim do dia (quando precisam conciliar trabalho e estudo)? Como reagem ao "
            "cansaço extremo? Descreva a privação de sono, a alimentação, as mentiras que contam para si mesmos "
            "('não vou no evento porque estou cansado' vs 'vou ficar no TikTok') e como gastam o tempo "
            "fugindo da realidade do mercado. Baseie-se estritamente nos padrões comportamentais observados nos dados. "
            "NÃO USE BLOCOS ```markdown."
        ),
    },
    {
        "dim": "persona",
        "id": "1.3",
        "title": "Dicionário Tribal e a Fome de Validação",
        "prompt": (
            "Baseado nas expressões reais e queixas extraídas dos dados ('horas complementares', 'papo de coach', "
            "'trabalho o dia todo e estudo à noite', etc.), crie um glossário de 20 termos tribais. Para cada termo, "
            "escreva um parágrafo profundo (mínimo 80 palavras por termo) explicando a carência emocional, a busca por "
            "utilidade (certificado) ou a resistência ao esforço escondida por trás dessa palavra. Analise semiologicamente. "
            "NÃO USE BLOCOS ```markdown."
        ),
    },
    {
        "dim": "persona",
        "id": "1.4",
        "title": "As Dores Inconfessáveis e Desejos Sombrios",
        "prompt": (
            "Liste as 10 dores que essa persona prefere morrer a admitir em voz alta (ex: 'Sinto inveja "
            "de quem consegue estágio bom', 'Tenho medo de me formar e virar Uber', 'Acho que meu curso não serve pra nada'). "
            "Em seguida, liste os 10 desejos reais (ex: 'Quero ser notado sem precisar fazer networking forçado'). "
            "Justifique cada um com base na análise comportamental do briefing. Aprofunde cada item com mínimo de 100 palavras. "
            "NÃO USE BLOCOS ```markdown."
        ),
    },

    # ── DIMENSÃO 2: BRANDING ─────────────────────────────────────────────
    {
        "dim": "branding",
        "id": "2.1",
        "title": "O Arquétipo do Mentor Pragmático e Inimigo Público",
        "prompt": (
            "Nossa marca venderá um evento (A Economia da Solidão) baseado em método, networking real e "
            "pragmatismo corporativo, contrapondo o amadorismo acadêmico. Defina o nosso Arquétipo (mínimo de 1000 palavras). "
            "Como devemos nos posicionar? Defina nosso 'Inimigo Público Número 1' (a palestra motivacional chata, a "
            "faculdade desconectada do mercado, a ilusão de que só diploma basta). Como atacar esse inimigo de forma letal? "
            "Fundamente em teoria junguiana e semiótica. NÃO USE BLOCOS ```markdown."
        ),
    },
    {
        "dim": "branding",
        "id": "2.2",
        "title": "O Manifesto de Guerra contra a Mediocridade (A Doutrina)",
        "prompt": (
            "Escreva o Manifesto da nossa Marca/Evento (mínimo de 800 palavras). Este é o texto visceral que "
            "leremos para a equipe todos os dias. Ele deve repudiar a vitimização do estudante cansado, destruir a ideia de "
            "'só preciso do certificado' e exaltar a dignidade do networking, da vida real e da execução. O texto deve "
            "arrepiar e gerar lealdade imediata. Seja literário, poderoso e inspirador. NÃO USE BLOCOS ```markdown."
        ),
    },
    {
        "dim": "branding",
        "id": "2.3",
        "title": "A Semiótica do Poder e Engenharia Visual",
        "prompt": (
            "Determine a identidade visual e verbal da marca (mínimo de 1000 palavras). Quais símbolos "
            "inconscientes devemos usar? Por que devemos evitar a estética de 'centro acadêmico amador' "
            "e adotar uma estética que grite 'Alto Padrão Corporativo', 'The Economist' e 'Harvard'? Aprofunde-se na "
            "psicologia das cores (azul escuro/cinza), tipografia, texturas e formas. NÃO USE BLOCOS ```markdown."
        ),
    },
    {
        "dim": "branding",
        "id": "2.4",
        "title": "Rituais de Tribo e Onboarding",
        "prompt": (
            "Crie o ecossistema de pertencimento (mínimo de 1000 palavras). Como transformamos inscritos "
            "em evangelistas? Defina os rituais de iniciação (a confirmação de ingresso), os rituais de transição "
            "(durante o coffee break e networking) e a nomenclatura exclusiva dos membros. Descreva como fazer "
            "o participante ter orgulho de 'fazer parte da elite que não se acomoda'. Fundamente em teoria tribal. "
            "NÃO USE BLOCOS ```markdown."
        ),
    },

    # ── DIMENSÃO 3: MERCADO E COMPETITIVIDADE ────────────────────────────
    {
        "dim": "mercado",
        "id": "3.1",
        "title": "Matriz ERRC e a Quebra do Status Quo Acadêmico",
        "prompt": (
            "Aplique a Estratégia do Oceano Azul (ERRC - Eliminar, Reduzir, Elevar, Criar) ao nosso "
            "mercado de eventos universitários e palestras locais (mínimo de 1200 palavras). O que eliminamos "
            "da indústria padrão de eventos de faculdade? O que elevamos que ninguém faz (pragmatismo, alto nível)? "
            "Seja absurdamente específico nas inovações de formato e entrega. Use economia comportamental para justificar. "
            "NÃO USE BLOCOS ```markdown."
        ),
    },
    {
        "dim": "mercado",
        "id": "3.2",
        "title": "Inteligência Competitiva e o Market Gap",
        "prompt": (
            "Faça uma autópsia dos concorrentes invisíveis (o cansaço, o bar, o transporte público, outras "
            "palestras genéricas) — mínimo de 1000 palavras. Qual é a falha fundamental no modelo deles que nós "
            "vamos explorar? Identifique 5 brechas gigantescas na oferta padrão para universitários e jovens profissionais "
            "na 'Economia da Solidão'. NÃO USE BLOCOS ```markdown."
        ),
    },
    {
        "dim": "mercado",
        "id": "3.3",
        "title": "Engenharia de Pricing e Moeda de Atenção",
        "prompt": (
            "Mesmo que o ticket seja gratuito/simbólico, o público está pagando com TEMPO e ENERGIA. "
            "Desenvolva uma estratégia de valorização dessa 'moeda de atenção' (mínimo de 1000 palavras). "
            "Como justificamos que eles invistam a noite deles em nós? Crie a escada de valor completa (Isca, Front-end, "
            "Captação de Talentos) com a lógica econômica de conversão. Use ancoragem de valor (a falta de networking custa caro). "
            "NÃO USE BLOCOS ```markdown."
        ),
    },
    {
        "dim": "mercado",
        "id": "3.4",
        "title": "Construção de Moats (Fossos Defensivos)",
        "prompt": (
            "Descreva detalhadamente 4 estratégias de fosso defensivo que nossa operação (o VÉRTICE) deve construir "
            "nos próximos 12 meses (mínimo de 1000 palavras). Considere: Efeito de Rede entre os alunos, Autoridade "
            "Institucional, Marca Cultural. Como garantimos que nosso evento seja incopiável por CAs ou faculdades rivais? "
            "Fundamente em teoria de estratégia competitiva (Porter, Thiel). NÃO USE BLOCOS ```markdown."
        ),
    },

    # ── DIMENSÃO 4: COPYWRITING ──────────────────────────────────────────
    {
        "dim": "copywriting",
        "id": "4.1",
        "title": "A Jornada dos Níveis de Consciência (Eugene Schwartz)",
        "prompt": (
            "Mapeie os 5 Níveis de Consciência de Eugene Schwartz para o nosso público (estudante isolado, cansado, "
            "em busca de horas complementares) — mínimo de 1200 palavras. Escreva a 'Ponte de Copy' exata (300 palavras por transição) "
            "que os tira da Inconsciência Total (só quero meu certificado) e os arrasta até a Consciência da Solução (preciso desse "
            "networking para não fracassar na carreira). Como mudamos a crença deles passo a passo? "
            "NÃO USE BLOCOS ```markdown."
        ),
    },
    {
        "dim": "copywriting",
        "id": "4.2",
        "title": "O Arsenal de 20 Hooks (Ganchos para WhatsApp e Instagram)",
        "prompt": (
            "Escreva 20 roteiros de ganchos (para grupos de WhatsApp, flyers e Reels). Eles devem usar a "
            "'Aversão à Perda' (ex: formar e não ter contatos) e a 'Dissonância Cognitiva' para parar o scroll. "
            "Exemplo: 'Você já percebeu que as melhores vagas nunca são anunciadas?'. Justifique a psicologia de "
            "cada gancho com mínimo de 50 palavras por justificativa. NÃO USE BLOCOS ```markdown."
        ),
    },
    {
        "dim": "copywriting",
        "id": "4.3",
        "title": "Destruição Sistemática de Objeções (Ocultas e Declaradas)",
        "prompt": (
            "Liste as 7 maiores objeções que esse público tem para não se inscrever/comparecer. Inclua a exaustão "
            "('Trabalho o dia todo'), ceticismo acadêmico ('Papo de coach') e conflito de horário. "
            "Para CADA objeção, escreva o script exato de copy de 3 parágrafos que neutralize a desculpa e faça "
            "o participante sentir que FALTAR será o maior erro do semestre. Mínimo de 1200 palavras. "
            "NÃO USE BLOCOS ```markdown."
        ),
    },
    {
        "dim": "copywriting",
        "id": "4.4",
        "title": "Estrutura da Master Sales Letter (Página de Inscrição)",
        "prompt": (
            "Desenhe a arquitetura bloco a bloco da nossa Página de Inscrição (Sympla/Forms) — mínimo de 1500 "
            "palavras. Qual a Super Promessa (Headline)? Como contamos a História do Fracasso (mercado saturado)? "
            "Qual é a 'Economia da Solidão' apresentada como solução/contexto? Onde entra a Inversão de Risco? "
            "Detalhe o esqueleto de conversão com exemplos de copy para cada seção (Lead, Story, Mechanism, FAQ, CTA). "
            "NÃO USE BLOCOS ```markdown."
        ),
    },

    # ── DIMENSÃO 5: LINHA EDITORIAL E CONTEÚDO ───────────────────────────
    {
        "dim": "conteudo",
        "id": "5.1",
        "title": "A Matriz de Pilares e Eixos de Doutrinação",
        "prompt": (
            "Defina os 4 Eixos de Conteúdo Macro que vão sustentar a divulgação do evento. Para cada eixo, "
            "desenvolva 10 temas específicos de postagens com descrição densa (mínimo de 1000 palavras total). "
            "O conteúdo deve promover 'Instalação de Novas Crenças' sobre o mercado de trabalho e o poder da conexão "
            "real frente ao isolamento (Economia da Solidão). NÃO USE BLOCOS ```markdown."
        ),
    },
    {
        "dim": "conteudo",
        "id": "5.2",
        "title": "O Funil de Sofisticação (ToFu, MoFu, BoFu)",
        "prompt": (
            "Descreva a nossa máquina de aquisição de atenção (mínimo de 1000 palavras). O que postamos "
            "no Topo de Funil para roubar a atenção de quem busca milagres? Como educamos e criamos "
            "urgência no Meio de Funil? E qual é o Call to Action e formato exato do Fundo de Funil "
            "para o momento de vender o evento de High Ticket? Detalhe formatos, frequência e tom para "
            "cada estágio. NÃO USE BLOCOS ```markdown."
        ),
    },
    {
        "dim": "conteudo",
        "id": "5.3",
        "title": "Manual de Omnichannel e Regras de Restrição",
        "prompt": (
            "Crie o manual de distribuição multiplataforma (mínimo de 1000 palavras). Como o mesmo "
            "conceito de 'pare de depender da sorte' é adaptado para um Shorts do YouTube (formato "
            "agressivo), para um Reels do Instagram (formato estético/storytelling) e para um E-mail "
            "longo (formato confessional)? Quais jargões nossos social medias estão proibidos de usar "
            "para não baratear a marca? Crie a lista de palavras proibidas e formatos banidos. "
            "NÃO USE BLOCOS ```markdown."
        ),
    },
    {
        "dim": "conteudo",
        "id": "5.4",
        "title": "O Calendário Estratégico de 30 Dias (Launch Prep)",
        "prompt": (
            "Estruture um calendário editorial dia a dia (Dias 1 a 30) focado em preparar o público "
            "para a venda de um lote do nosso evento/mentoria (mínimo de 1200 palavras). Quais crenças "
            "quebramos na Semana 1? Como aumentamos o nível de dor na Semana 2? Como apresentamos o "
            "'Novo Mecanismo' na Semana 3? Como fazemos o pitch na Semana 4? Seja tático e profundo. "
            "Inclua tema, formato, plataforma e objetivo psicológico de cada dia. "
            "NÃO USE BLOCOS ```markdown."
        ),
    },
]

# ============================================================================
# DIMENSION TITLES (for the final document structure)
# ============================================================================
DIMENSION_TITLES = {
    "persona": "DIMENSÃO 1: PERSONA — O DOSSIÊ PSICANALÍTICO E COMPORTAMENTAL",
    "branding": "DIMENSÃO 2: BRANDING — A ENGENHARIA DA MARCA E POSICIONAMENTO",
    "mercado": "DIMENSÃO 3: MERCADO E COMPETITIVIDADE — O TABULEIRO DE XADREZ",
    "copywriting": "DIMENSÃO 4: COPYWRITING — O MOTOR DE VENDAS LETAL",
    "conteudo": "DIMENSÃO 5: LINHA EDITORIAL — O ECOSSISTEMA DE NUTRIÇÃO",
}


# ============================================================================
# ENGINE
# ============================================================================

async def generate_module(module, voc_str, semaphore):
    """Generate a single module with retry + exponential backoff for rate limits."""
    async with semaphore:
        dim_key = module["dim"]
        system_prompt = SYSTEM_PROMPTS[dim_key]
        
        user_prompt = (
            f"{module['prompt']}\n\n"
            f"DADOS EMPÍRICOS BASE (Voice of Customer — comentários reais extraídos):\n"
            f"{voc_str}"
        )
        
        print(f"  🔄 [{module['id']}] {module['title']}...")
        
        max_retries = 5
        for attempt in range(max_retries):
            try:
                response = await aclient.chat.completions.create(
                    model="gpt-4o",
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    temperature=0.2,
                    max_tokens=16384
                )
                
                text = response.choices[0].message.content
                if text.startswith("```markdown"):
                    text = text[11:]
                if text.startswith("```"):
                    text = text[3:]
                if text.endswith("```"):
                    text = text[:-3]
                
                word_count = len(text.split())
                print(f"  ✅ [{module['id']}] {module['title']} — {word_count} palavras | {len(text)} chars")
                
                # Cooldown after successful generation to avoid hitting TPM on next module
                await asyncio.sleep(3)
                return module, text.strip()
                
            except Exception as e:
                error_str = str(e)
                if "429" in error_str or "rate_limit" in error_str:
                    wait_time = (2 ** attempt) * 5 + 10  # 15s, 20s, 30s, 50s, 90s
                    print(f"  ⏳ [{module['id']}] Rate limit. Aguardando {wait_time}s (tentativa {attempt+1}/{max_retries})...")
                    await asyncio.sleep(wait_time)
                else:
                    print(f"  ❌ [{module['id']}] ERRO FATAL: {e}")
                    return module, f"[ERRO NO MÓDULO {module['id']}]: {error_str}"
        
        print(f"  ❌ [{module['id']}] Esgotou {max_retries} tentativas.")
        return module, f"[ERRO: MÓDULO {module['id']} NÃO GERADO APÓS {max_retries} TENTATIVAS]"


async def run_v6_pipeline():
    # ── Load VoC ──────────────────────────────────────────────────────────
    voc_path = "briefing_economia_solidao.md"
    if not os.path.exists(voc_path):
        print("❌ ERRO: Briefing não encontrado.")
        sys.exit(1)
    
    print("📂 Carregando Briefing Estratégico...")
    with open(voc_path, "r", encoding="utf-8") as f:
        voc_str = f.read()
    
    # ── Run 20 modules with concurrency=2 to respect 30k TPM ─────────────
    print(f"\n{'='*80}")
    print("🧠 DEEP-DIVE PIPELINE V6: GERAÇÃO FRACIONADA (FRACTAL PROMPTING)")
    print(f"{'='*80}")
    print(f"  → {len(MODULES)} módulos independentes")
    print(f"  → {len(SYSTEM_PROMPTS)} dimensões estratégicas")
    print(f"  → Concorrência: 2 chamadas simultâneas (respeitando 30k TPM)")
    print(f"  → Retry: Até 5 tentativas com backoff exponencial")
    print(f"  → Modelo: GPT-4o | Temperature: 0.2 | Max Tokens: 16384/módulo")
    print(f"{'='*80}\n")
    
    semaphore = asyncio.Semaphore(2)  # Max 2 concurrent to stay under 30k TPM
    tasks = [generate_module(m, voc_str, semaphore) for m in MODULES]
    results = await asyncio.gather(*tasks)
    
    # ── Assemble the Master Document ──────────────────────────────────────
    print(f"\n{'='*80}")
    print("📜 COSTURANDO O DOSSIÊ MASTER (50+ PÁGINAS)")
    print(f"{'='*80}")
    
    # Group results by dimension
    dim_results = {}
    for module, text in results:
        dim_key = module["dim"]
        if dim_key not in dim_results:
            dim_results[dim_key] = []
        dim_results[dim_key].append((module, text))
    
    # Sort within each dimension by module ID
    for dim_key in dim_results:
        dim_results[dim_key].sort(key=lambda x: x[0]["id"])
    
    # Build the final markdown
    final_parts = [
        "# DOSSIÊ DE INTELIGÊNCIA COMERCIAL: ECOSSISTEMA DE 8 DÍGITOS\n\n",
        "## Metadados\n",
        "Gerado pelo Deep-Dive Pipeline V6 (Fractal Prompting)\n",
        f"Módulos processados: {len(MODULES)}\n",
        "Arquitetura: 5 Dimensões × 4 Módulos = 20 chamadas independentes ao GPT-4o\n\n",
        "---\n\n"
    ]
    
    total_words = 0
    dim_order = ["persona", "branding", "mercado", "copywriting", "conteudo"]
    
    for dim_key in dim_order:
        if dim_key not in dim_results:
            continue
        
        dim_title = DIMENSION_TITLES[dim_key]
        final_parts.append(f"## {dim_title}\n\n")
        
        for module, text in dim_results[dim_key]:
            final_parts.append(f"### {module['id']}. {module['title']}\n\n")
            final_parts.append(f"{text}\n\n")
            total_words += len(text.split())
        
        final_parts.append("---\n\n")
    
    final_md = "".join(final_parts)
    
    # ── Save Markdown ─────────────────────────────────────────────────────
    md_path = "output/DOSSIE_MASTER_v6_Fractal.md"
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(final_md)
    
    print(f"\n  📊 ESTATÍSTICAS FINAIS:")
    print(f"     → Palavras totais: {total_words:,}")
    print(f"     → Caracteres totais: {len(final_md):,}")
    print(f"     → Páginas estimadas (250 palavras/pg): ~{total_words // 250}")
    print(f"     → Markdown salvo em: {md_path}")
    
    # ── Generate PDF ──────────────────────────────────────────────────────
    print(f"\n{'='*80}")
    print("📄 GERANDO PDF VRTICE DE ALTA DENSIDADE")
    print(f"{'='*80}")
    
    pdf_engine = PersonaPDFEngine()
    pdf_engine.generate_dossier_pdf(
        dossier_md_path=md_path,
        niche_name="Dossie Master V6 - Economia da Solidao"
    )
    
    print(f"\n{'='*80}")
    print("🏆 DEEP-DIVE PIPELINE V6 CONCLUÍDO COM SUCESSO!")
    print(f"{'='*80}")


if __name__ == "__main__":
    asyncio.run(run_v6_pipeline())
