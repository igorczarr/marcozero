import os
import sys
import json
import asyncio
import re
from openai import AsyncOpenAI

sys.stdout.reconfigure(encoding='utf-8')

# Import the extractor we created earlier
from modules.persona_engine.extractors.youtube_massive_extractor import YoutubeMassiveExtractorV3
from modules.exports.persona_pdf_engine import PersonaPDFEngine
from dotenv import load_dotenv
load_dotenv()

aclient = AsyncOpenAI()

# ============================================================================
# PARSER DO BRIEFING
# ============================================================================
def extract_keywords_from_briefing(md_path: str) -> list:
    """Extrai as keywords do Bloco 8 do briefing."""
    keywords = []
    with open(md_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    lines = content.split('\n')
    in_block_8 = False
    for line in lines:
        if "BLOCO 8" in line:
            in_block_8 = True
        elif "BLOCO 9" in line:
            in_block_8 = False
            
        if in_block_8 and '#' in line:
            # Encontra todas as palavras que começam com # na linha
            import re
            matches = re.findall(r'#(\w+)', line)
            for kw in matches:
                clean_kw = kw.strip()
                if clean_kw and clean_kw not in keywords:
                    keywords.append(clean_kw)
    
    return keywords

# ============================================================================
# MÓDULOS DO PIPELINE V6 (FRACTAL PROMPTING) - COM TEXTO ADAPTÁVEL
# ============================================================================

SYSTEM_PROMPTS = {
    "persona": (
        "Você é o maior psicanalista e estrategista de audiência do Brasil, mestre em behavioral economics. "
        "Você analisa DADOS REAIS (comentários de redes sociais + briefing do cliente) e descobre a dor profunda que "
        "ninguém mais vê. Você nunca usa clichês de marketing. Você não julga o público, você o disseca "
        "com frieza cirúrgica e empatia letal. Siga a estrutura de saída rigorosamente e entregue profundidade máxima."
    ),
    "branding": (
        "Você é o Chief Strategy Officer (CSO) mais caro e letal do mercado de Private Equity e Branding de Alto Luxo. "
        "Sua missão é pegar o caos comportamental do público e desenhar uma Marca e um Posicionamento (O Especialista) "
        "que domine a categoria de forma absoluta. Você constrói seitas, cultos de marca e rituais inquebráveis baseados "
        "em semiótica avançada e arquetipia junguiana. Siga a estrutura de saída rigorosamente e entregue profundidade máxima."
    ),
    "mercado": (
        "Você é um engenheiro de modelos de negócio focado em Oceano Azul e Vantagem Injusta (Moats). "
        "Você ignora 'o que todo mundo faz' e desenha estruturas comerciais, de pricing e de diferenciação "
        "que aniquilam a concorrência antes mesmo dela perceber. Você usa teoria dos jogos, estratégia de Porter "
        "e economia comportamental (Kahneman) para cada decisão. Siga a estrutura de saída rigorosamente."
    ),
    "copywriting": (
        "Você é Eugene Schwartz encontra David Ogilvy. Um copywriter de Resposta Direta focado puramente em "
        "conversão, destruição de objeções e persuasão científica. Você não escreve 'textinhos', você escreve "
        "arquiteturas de conversão que geram R$ 100 milhões. Você usa gatilhos reais baseados no Locus de Controle "
        "e níveis de sofisticação do mercado. Siga a estrutura de saída rigorosamente."
    ),
    "conteudo": (
        "Você é o Diretor de Content Growth mais sênior da América Latina, focado em doutrinação de massa. "
        "Você não acredita em 'dicas de Instagram' ou dancinhas. Você cria Linhas Editoriais que instalam "
        "crenças fundamentais no público, preparando-os como snipers para a compra. Seu conteúdo quebra objeções "
        "ocultas semanas antes da oferta existir. Siga a estrutura de saída rigorosamente e entregue profundidade máxima."
    )
}

# (Reutilizamos os 20 módulos do v6, eles já estão parametrizados para analisar "os dados empíricos")
# Vamos carregar os módulos definidos anteriormente, mas agora com o contexto dinâmico do VoC extraído.

MODULES = [
    {
        "dim": "persona",
        "id": "1.1",
        "title": "A Anatomia do Fracasso e o Locus de Controle Externo",
        "prompt": "Analise os dados brutos (briefing + comentários raspados). Discorra em profundidade (mínimo de 1000 palavras) sobre a raiz psicológica das queixas do público. Qual é a barreira real e por que a dor da responsabilidade gera desculpas? Mapeie o nível de exaustão e desespero. Use exclusivamente os dados empíricos como base. NÃO USE BLOCOS ```markdown."
    },
    {
        "dim": "persona",
        "id": "1.2",
        "title": "O Raio-X do Caos Cotidiano (Micro-Hábitos de Sabotagem)",
        "prompt": "Descreva a rotina exata dessa persona (mínimo de 1000 palavras). O que acontece na primeira hora da manhã ou no fim do dia? Descreva a privação de sono, a alimentação, as mentiras que contam para si mesmos e como gastam o tempo fugindo da realidade. Baseie-se estritamente nos padrões comportamentais observados nos comentários raspados. NÃO USE BLOCOS ```markdown."
    },
    {
        "dim": "persona",
        "id": "1.3",
        "title": "Dicionário Tribal e a Fome de Validação",
        "prompt": "Baseado nas expressões reais extraídas dos dados e comentários do YouTube, crie um glossário de 20 termos tribais. Para cada termo, escreva um parágrafo profundo explicando a carência emocional ou resistência escondida por trás dessa palavra. Analise semiologicamente. NÃO USE BLOCOS ```markdown."
    },
    {
        "dim": "persona",
        "id": "1.4",
        "title": "As Dores Inconfessáveis e Desejos Sombrios",
        "prompt": "Liste as 10 dores que essa persona prefere morrer a admitir em voz alta (ex: 'Sinto inveja', 'Tenho medo de fracassar'). Em seguida, liste os 10 desejos reais. Justifique cada um com base na análise comportamental do briefing e comentários. Aprofunde cada item. NÃO USE BLOCOS ```markdown."
    },
    {
        "dim": "branding",
        "id": "2.1",
        "title": "O Arquétipo do Especialista e o Inimigo Público",
        "prompt": "Com base na oferta do briefing, defina o nosso Arquétipo (mínimo de 1000 palavras). Como devemos nos posicionar? Defina nosso 'Inimigo Público Número 1' (a norma padrão do mercado, a mediocridade do setor, etc.). Como atacar esse inimigo de forma letal? Fundamente em teoria junguiana e semiótica. NÃO USE BLOCOS ```markdown."
    },
    {
        "dim": "branding",
        "id": "2.2",
        "title": "O Manifesto de Guerra (A Doutrina)",
        "prompt": "Escreva o Manifesto da nossa Marca/Projeto (mínimo de 800 palavras). Este é o texto visceral que leremos para a equipe. Ele deve repudiar a vitimização e exaltar a dignidade da solução pragmática baseada no briefing. O texto deve arrepiar e gerar lealdade imediata. NÃO USE BLOCOS ```markdown."
    },
    {
        "dim": "branding",
        "id": "2.3",
        "title": "A Semiótica do Poder e Engenharia Visual",
        "prompt": "Determine a identidade visual e verbal da marca (mínimo de 1000 palavras). Quais símbolos inconscientes devemos usar? Qual a estética baseada nas aspirações reveladas nos comentários? Aprofunde-se na psicologia das cores, tipografia, texturas e formas. NÃO USE BLOCOS ```markdown."
    },
    {
        "dim": "branding",
        "id": "2.4",
        "title": "Rituais de Tribo e Onboarding",
        "prompt": "Crie o ecossistema de pertencimento (mínimo de 1000 palavras). Como transformamos clientes/participantes em evangelistas? Defina os rituais de iniciação e transição. Descreva como fazer o participante ter orgulho de pertencer. Fundamente em teoria tribal. NÃO USE BLOCOS ```markdown."
    },
    {
        "dim": "mercado",
        "id": "3.1",
        "title": "Matriz ERRC e a Quebra do Status Quo",
        "prompt": "Aplique a Estratégia do Oceano Azul (ERRC) ao mercado apresentado no briefing (mínimo de 1200 palavras). O que eliminamos da concorrência padrão? O que elevamos que ninguém faz? Seja absurdamente específico nas inovações de formato e entrega. Use economia comportamental. NÃO USE BLOCOS ```markdown."
    },
    {
        "dim": "mercado",
        "id": "3.2",
        "title": "Inteligência Competitiva e o Market Gap",
        "prompt": "Faça uma autópsia dos concorrentes indiretos e invisíveis citados (cansaço, preguiça, consumo rápido, rivais locais) — mínimo de 1000 palavras. Qual é a falha fundamental no modelo deles que nós vamos explorar? Identifique 5 brechas gigantescas no mercado. NÃO USE BLOCOS ```markdown."
    },
    {
        "dim": "mercado",
        "id": "3.3",
        "title": "Engenharia de Pricing e Moeda de Atenção",
        "prompt": "Mesmo que o ticket seja gratuito, o público está pagando com TEMPO e ENERGIA. Desenvolva uma estratégia de valorização dessa moeda (mínimo de 1000 palavras). Crie a escada de valor completa (Isca, Front-end, High-End) com a lógica econômica de conversão. Use ancoragem de valor. NÃO USE BLOCOS ```markdown."
    },
    {
        "dim": "mercado",
        "id": "3.4",
        "title": "Construção de Moats (Fossos Defensivos)",
        "prompt": "Descreva detalhadamente 4 estratégias de fosso defensivo que nossa operação deve construir nos próximos 12 meses (mínimo de 1000 palavras). Considere: Efeito de Rede, Autoridade, Marca Cultural. Como garantimos que nossa solução seja incopiável? Fundamente em teoria de estratégia competitiva. NÃO USE BLOCOS ```markdown."
    },
    {
        "dim": "copywriting",
        "id": "4.1",
        "title": "A Jornada dos Níveis de Consciência (Eugene Schwartz)",
        "prompt": "Mapeie os 5 Níveis de Consciência de Eugene Schwartz para o nosso público empírico (mínimo de 1200 palavras). Escreva a 'Ponte de Copy' exata (300 palavras por transição) que os tira da Inconsciência Total e os arrasta até a Consciência da Solução. Como mudamos a crença deles passo a passo? NÃO USE BLOCOS ```markdown."
    },
    {
        "dim": "copywriting",
        "id": "4.2",
        "title": "O Arsenal de 20 Hooks (Ganchos Viscerais)",
        "prompt": "Escreva 20 roteiros de ganchos (para redes sociais e WhatsApp). Eles devem usar a 'Aversão à Perda' e a 'Dissonância Cognitiva' para parar o scroll do público identificado nos comentários. Justifique a psicologia de cada gancho com mínimo de 50 palavras por justificativa. NÃO USE BLOCOS ```markdown."
    },
    {
        "dim": "copywriting",
        "id": "4.3",
        "title": "Destruição Sistemática de Objeções (Ocultas e Declaradas)",
        "prompt": "Liste as 7 maiores objeções que esse público tem, baseando-se no briefing e nas dores raspadas. Para CADA objeção, escreva o script exato de copy de 3 parágrafos que neutralize a desculpa e faça o prospecto sentir urgência absoluta. Mínimo de 1200 palavras. NÃO USE BLOCOS ```markdown."
    },
    {
        "dim": "copywriting",
        "id": "4.4",
        "title": "Estrutura da Master Sales Letter (Página de Conversão)",
        "prompt": "Desenhe a arquitetura bloco a bloco da nossa Página de Vendas/Inscrição (mínimo de 1500 palavras). Qual a Super Promessa? Como contamos a História do Fracasso e do Novo Mecanismo? Detalhe o esqueleto de conversão com exemplos de copy (Lead, Story, Mechanism, FAQ, CTA). NÃO USE BLOCOS ```markdown."
    },
    {
        "dim": "conteudo",
        "id": "5.1",
        "title": "A Matriz de Pilares e Eixos de Doutrinação",
        "prompt": "Defina os 4 Eixos de Conteúdo Macro que vão sustentar a comunicação baseada no VoC. Para cada eixo, desenvolva 10 temas específicos de postagens com descrição densa (mínimo de 1000 palavras total). O conteúdo deve promover 'Instalação de Novas Crenças'. NÃO USE BLOCOS ```markdown."
    },
    {
        "dim": "conteudo",
        "id": "5.2",
        "title": "O Funil de Sofisticação (ToFu, MoFu, BoFu)",
        "prompt": "Estruture o ecossistema de aquisição e retenção para este nicho específico (mínimo de 1000 palavras). Como o conteúdo de Topo, Meio e Fundo de funil conversam entre si para cercar a audiência de todos os lados? Defina a dosagem de canais. NÃO USE BLOCOS ```markdown."
    },
    {
        "dim": "conteudo",
        "id": "5.3",
        "title": "Manual de Omnichannel e Regras de Restrição",
        "prompt": "Defina o que NÃO podemos falar de jeito nenhum (mínimo de 800 palavras). Baseado no briefing, crie a lista de 10 palavras ou abordagens PROIBIDAS (que nos fariam parecer amadores ou iguais aos concorrentes). Como manter o tom impecável no Instagram, WhatsApp e Ads. NÃO USE BLOCOS ```markdown."
    },
    {
        "dim": "conteudo",
        "id": "5.4",
        "title": "O Calendário Estratégico de Lançamento (Launch Prep)",
        "prompt": "Crie a cadência exata dos últimos 15 a 30 dias pré-evento/carrinho (mínimo de 1500 palavras). O que sai na segunda, terça, quarta? Qual o foco da semana 1 vs semana 4? Especifique ângulos de conteúdo para gerar antecipação, urgência e prova social maciça. NÃO USE BLOCOS ```markdown."
    }
]

async def generate_module(module, context_str, semaphore):
    """Gera um módulo individual, limitando a concorrência e com retry."""
    async with semaphore:
        dim_key = module["dim"]
        system_prompt = SYSTEM_PROMPTS[dim_key]
        
        user_prompt = f"{module['prompt']}\n\n[INÍCIO DOS DADOS EMPÍRICOS (VOC & BRIEFING)]\n{context_str}\n[FIM DOS DADOS EMPÍRICOS]"
        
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
                if text.startswith("```markdown"): text = text[11:]
                if text.startswith("```"): text = text[3:]
                if text.endswith("```"): text = text[:-3]
                
                print(f"  ✅ [{module['id']}] {module['title']} — {len(text.split())} palavras")
                await asyncio.sleep(2)
                return module, text.strip()
                
            except Exception as e:
                error_str = str(e)
                if "429" in error_str or "rate_limit" in error_str:
                    wait_time = (2 ** attempt) * 5 + 5
                    print(f"  ⏳ [{module['id']}] Rate limit. Aguardando {wait_time}s...")
                    await asyncio.sleep(wait_time)
                else:
                    return module, f"[ERRO NO MÓDULO {module['id']}]: {error_str}"
        
        return module, f"[ERRO: FALHA DE RATE LIMIT APÓS {max_retries} TENTATIVAS]"

async def run_v7_master():
    print(f"\n{'='*80}")
    print("🚀 PIPELINE V7: EXTRAÇÃO MASSIVA + GERAÇÃO FRACTAL")
    print(f"{'='*80}\n")

    # 1. Carregar Briefing
    briefing_path = "briefing_economia_solidao.md"
    print(f"📂 Lendo briefing: {briefing_path}")
    with open(briefing_path, "r", encoding="utf-8") as f:
        briefing_text = f.read()

    # 2. Extrair Keywords
    keywords = extract_keywords_from_briefing(briefing_path)
    print(f"🔎 Keywords identificadas no briefing: {keywords}")

    # 3. Extração Massiva do YouTube (Scraping Real-time)
    print("\n🕸️ INICIANDO MOTOR DE EXTRAÇÃO YOUTUBE V3...")
    youtube = YoutubeMassiveExtractorV3()
    # Chama o extrator (ele faz loop nas keywords internamente usando seus parâmetros padrão)
    voc_raw = youtube.extract_multi(keywords, language='pt', market='BR')
    
    # 4. Consolidar o Contexto
    # O pipeline V6 precisa do briefing + comentários extraídos.
    extracted_comments = voc_raw.get("all_comments", [])
    print(f"📦 Foram extraídos {len(extracted_comments)} comentários reais do público para estas keywords.")
    
    # Pegamos uma amostragem dos melhores comentários (para não estourar a janela de contexto de 128k do GPT-4o)
    top_comments = extracted_comments[:150]
    comments_str = "\n".join([f"- {c['text']}" for c in top_comments])

    context_payload = (
        f"=== BRIEFING ESTRATÉGICO ===\n{briefing_text}\n\n"
        f"=== VOICE OF CUSTOMER BRUTA (COMENTÁRIOS DO YOUTUBE) ===\n{comments_str}"
    )

    # 5. Rodar Motor Fractal
    print("\n🧠 INICIANDO MOTOR FRACTAL DE 20 MÓDULOS (GPT-4o)")
    semaphore = asyncio.Semaphore(2)  # Respeita o limite de 30k TPM
    tasks = [generate_module(m, context_payload, semaphore) for m in MODULES]
    results = await asyncio.gather(*tasks)

    # 6. Costurar e Salvar
    dim_results = {}
    for module, text in results:
        dim_key = module["dim"]
        if dim_key not in dim_results: dim_results[dim_key] = []
        dim_results[dim_key].append((module, text))
    
    for key in dim_results:
        dim_results[key].sort(key=lambda x: x[0]["id"])

    final_md = "# DOSSIÊ MASTER DE INTELIGÊNCIA\n\n"
    for dim_key, modules_data in dim_results.items():
        final_md += f"## {dim_key.upper()}\n\n"
        for mod, text in modules_data:
            final_md += f"### [{mod['id']}] {mod['title']}\n\n{text}\n\n"

    md_path = "output/DOSSIE_V7_Economia_da_Solidao.md"
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(final_md)

    print("\n📄 GERANDO PDF DE ALTA DENSIDADE...")
    pdf_engine = PersonaPDFEngine()
    pdf_engine.generate_dossier_pdf(dossier_md_path=md_path, niche_name="Dossie Master V7 - Economia da Solidao")
    
    print("\n🏆 PIPELINE END-TO-END V7 CONCLUÍDO COM SUCESSO!")

if __name__ == "__main__":
    asyncio.run(run_v7_master())
