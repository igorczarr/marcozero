"""
PIPELINE V8: EXTRAÇÃO MASSIVA + SWIPE FILE + 5 PDFs INTEGRADOS (PORTRAIT)
===========================================================================
Fluxo End-to-End:
1. Lê o Formulário V6 preenchido
2. Extrai Keywords automaticamente do Bloco 8
3. Raspa comentários reais do YouTube (Voice of Customer)
4. Lê e seleciona a copy lendária mais relevante do Swipe File
5. Gera 20 módulos INTEGRADOS via GPT-4o (Fractal Prompting)
6. Produz 5 PDFs verticais (Portrait) coerentes:
   - PDF 1: Persona & Psicografia
   - PDF 2: Branding & Posicionamento
   - PDF 3: Mercado & Competitividade
   - PDF 4: Copywriting & Arsenal de Vendas (com referência ao Swipe File)
   - PDF 5: Linha Editorial & Conteúdo
"""
import os
import sys
import json
import asyncio
import re
import glob
from openai import AsyncOpenAI
from dotenv import load_dotenv

sys.stdout.reconfigure(encoding='utf-8')
load_dotenv()

from modules.persona_engine.extractors.youtube_massive_extractor import YoutubeMassiveExtractorV3
from modules.exports.persona_pdf_engine import PersonaPDFEngine

aclient = AsyncOpenAI()

# ============================================================================
# SWIPE FILE READER
# ============================================================================
def load_swipe_files(swipe_dir="database/swipefile"):
    """Lê os arquivos de comentários (.txt) do swipe file para usar como referência."""
    swipe_entries = []
    
    if not os.path.exists(swipe_dir):
        print(f"  ⚠️ Diretório de Swipe File não encontrado: {swipe_dir}")
        return swipe_entries
    
    # Busca os arquivos de comentários (análises das copies)
    txt_files = glob.glob(os.path.join(swipe_dir, "**", "*Comment*.txt"), recursive=True)
    
    for txt_path in txt_files:
        try:
            with open(txt_path, 'r', encoding='utf-8', errors='replace') as f:
                content = f.read().strip()
            
            category = os.path.basename(os.path.dirname(txt_path))
            filename = os.path.basename(txt_path)
            # Extract the copy name from filename (e.g., "1.1. The Wall Street Journal Letter_Comments.txt")
            copy_name = filename.split("_Comment")[0].split("_comment")[0]
            # Remove numbering prefix
            copy_name = re.sub(r'^\d+\.\d*\.?\s*', '', copy_name).strip()
            
            swipe_entries.append({
                "name": copy_name,
                "category": category,
                "analysis": content,
                "path": txt_path
            })
        except Exception as e:
            continue
    
    # Also try to read PDF titles from the Hall of Fame
    pdf_files = glob.glob(os.path.join(swipe_dir, "1. Filtro_ Hall da Fama", "*.pdf"), recursive=False)
    hall_of_fame_names = []
    for pdf_path in pdf_files:
        name = os.path.basename(pdf_path).replace('.pdf', '')
        name = re.sub(r'^\d+\.?\d*\.?\s*', '', name).strip()
        if '_PTBR' not in name and '_Comment' not in name:
            hall_of_fame_names.append(name)
    
    return swipe_entries, hall_of_fame_names

def select_best_swipe_reference(swipe_entries, hall_of_fame_names, briefing_text):
    """Selects the most relevant swipe file copy for this project."""
    # For an academic event about 'Economia da Solidão' targeting university students:
    # - The Wall Street Journal Letter is the GOAT of "two paths" narrative (perfect for before/after transformation)
    # - The Economist copy is about intellectual positioning (perfect for academic credibility)
    # - Newsweek is about social proof and urgency
    
    # We'll use The Wall Street Journal Letter as primary reference (two graduates, same school, different outcomes)
    # and The Economist as secondary (intellectual positioning)
    
    primary_ref = {
        "name": "The Wall Street Journal Letter",
        "reason": "A copy mais lucrativa da história (US$ 1 bilhão). Usa a estrutura 'Dois Caminhos': dois profissionais com o mesmo ponto de partida, destinos opostos. Perfeita para o Orion — dois negócios similares, um usa ferramentas amadoras, outro usa Orion.",
        "structure": "1. Abertura com dois personagens similares (mesmo ponto de partida). 2. Passagem do tempo. 3. Revelação da diferença de resultado. 4. A variável que separou os dois (a estrutura digital). 5. CTA.",
        "adaptation": "Adaptar para: 'Dois empreendedores no mesmo nicho. Mesma qualidade de serviço. Um perdia clientes num Linktree genérico. O outro converteu visitantes em compradores com o Orion.' Revelar a diferença na percepção de valor."
    }
    
    secondary_ref = {
        "name": "The Economist",
        "reason": "Copy de posicionamento premium. Usa fascinations (bullets de curiosidade irresistível). Perfeita para vender o Orion não como ferramenta, mas como infraestrutura inteligente de elite.",
        "structure": "Lista de fascinations que provocam curiosidade sobre o que o leitor NÃO sabe mas deveria saber."
    }
    
    return primary_ref, secondary_ref


# ============================================================================
# BRIEFING PARSER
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
            matches = re.findall(r'#(\w+)', line)
            for kw in matches:
                clean_kw = kw.strip()
                if clean_kw and clean_kw not in keywords:
                    keywords.append(clean_kw)
    
    return keywords


# ============================================================================
# SYSTEM PROMPTS (5 DIRETORES)
# ============================================================================
SYSTEM_PROMPTS = {
    "persona": (
        "Você é o maior psicanalista e estrategista de audiência do Brasil, mestre em behavioral economics. "
        "Você analisa DADOS REAIS (comentários de redes sociais + briefing do cliente) e descobre a dor profunda que "
        "ninguém mais vê. Você nunca usa clichês de marketing. Você não julga o público, você o disseca "
        "com frieza cirúrgica e empatia letal. Entregue profundidade máxima. "
        "IMPORTANTE: Você faz parte de um dossiê integrado de 5 volumes. Este é o Volume 1 (Persona & Psicografia). "
        "Suas conclusões serão referenciadas pelos volumes de Branding, Mercado, Copy e Conteúdo. "
        "Seja denso, fundamentado e específico para ESTE público. NÃO USE BLOCOS ```markdown."
    ),
    "branding": (
        "Você é o Chief Strategy Officer (CSO) mais caro e letal do mercado de Private Equity e Branding de Alto Luxo. "
        "Sua missão é pegar os insights do Volume 1 (Persona) e desenhar uma Marca e Posicionamento "
        "que domine a categoria de forma absoluta. Você constrói seitas, cultos de marca e rituais inquebráveis baseados "
        "em semiótica avançada e arquetipia junguiana. "
        "IMPORTANTE: Você faz parte de um dossiê integrado de 5 volumes. Este é o Volume 2 (Branding & Posicionamento). "
        "Referencie explicitamente as dores e termos tribais identificados no Volume 1. "
        "Seja denso, fundamentado e específico. NÃO USE BLOCOS ```markdown."
    ),
    "mercado": (
        "Você é um engenheiro de modelos de negócio focado em Oceano Azul e Vantagem Injusta (Moats). "
        "Você ignora 'o que todo mundo faz' e desenha estruturas comerciais, de pricing e de diferenciação "
        "que aniquilam a concorrência antes mesmo dela perceber. Usa teoria dos jogos, Porter e Kahneman. "
        "IMPORTANTE: Você faz parte de um dossiê integrado de 5 volumes. Este é o Volume 3 (Mercado & Competitividade). "
        "Referencie as tensões psicológicas do Volume 1 e o posicionamento definido no Volume 2. "
        "Seja denso, fundamentado e específico. NÃO USE BLOCOS ```markdown."
    ),
    "copywriting": (
        "Você é Eugene Schwartz encontra David Ogilvy encontra Gary Halbert. Um copywriter de Resposta Direta focado "
        "puramente em conversão, destruição de objeções e persuasão científica. "
        "IMPORTANTE: Você faz parte de um dossiê integrado de 5 volumes. Este é o Volume 4 (Copywriting & Arsenal de Vendas). "
        "Referencie as dores e falsas crenças do Volume 1, o tom de voz do Volume 2, e as brechas de mercado do Volume 3. "
        "Você receberá uma COPY LENDÁRIA DE REFERÊNCIA do nosso Swipe File. Use sua estrutura como inspiração, "
        "mas adapte cirurgicamente para o público e oferta deste projeto. "
        "Seja denso, fundamentado e específico. NÃO USE BLOCOS ```markdown."
    ),
    "conteudo": (
        "Você é o Diretor de Content Growth mais sênior da América Latina, focado em doutrinação de massa. "
        "Você cria Linhas Editoriais que instalam crenças fundamentais no público, preparando-os para a ação. "
        "IMPORTANTE: Você faz parte de um dossiê integrado de 5 volumes. Este é o Volume 5 (Linha Editorial & Conteúdo). "
        "Referencie os gatilhos emocionais do Volume 1, os pilares de marca do Volume 2, "
        "as vantagens competitivas do Volume 3 e os hooks do Volume 4. "
        "Seu conteúdo deve ser a cola que conecta todos os outros volumes. "
        "Seja denso, fundamentado e específico. NÃO USE BLOCOS ```markdown."
    )
}

# ============================================================================
# 20 MÓDULOS (4 por Dimensão)
# ============================================================================
MODULES = [
    # DIMENSÃO 1: PERSONA
    {"dim": "persona", "id": "1.1", "title": "A Anatomia do Fracasso e o Locus de Controle Externo",
     "prompt": "Analise os dados brutos (briefing + comentários raspados do YouTube). Discorra em profundidade (mínimo de 1000 palavras) sobre a raiz psicológica das queixas do público. Qual é a barreira real e por que a dor da responsabilidade gera desculpas? Mapeie o nível de exaustão e desespero. Use exclusivamente os dados empíricos como base."},
    {"dim": "persona", "id": "1.2", "title": "O Raio-X do Caos Cotidiano (Micro-Hábitos de Sabotagem)",
     "prompt": "Descreva a rotina exata dessa persona (mínimo de 1000 palavras). O que acontece na primeira hora da manhã ou no fim do dia? Descreva a privação de sono, as mentiras que contam para si mesmos e como gastam o tempo fugindo da realidade. Baseie-se nos padrões comportamentais dos comentários."},
    {"dim": "persona", "id": "1.3", "title": "Dicionário Tribal e a Fome de Validação",
     "prompt": "Baseado nas expressões reais dos comentários do YouTube, crie um glossário de 20 termos tribais. Para cada termo, escreva um parágrafo profundo explicando a carência emocional ou resistência escondida por trás dessa palavra. Analise semiologicamente."},
    {"dim": "persona", "id": "1.4", "title": "As Dores Inconfessáveis e Desejos Sombrios",
     "prompt": "Liste as 10 dores que essa persona prefere morrer a admitir. Em seguida, liste os 10 desejos reais. Justifique cada um com base nos comentários raspados e no briefing. Aprofunde cada item com mínimo de 100 palavras."},
    
    # DIMENSÃO 2: BRANDING
    {"dim": "branding", "id": "2.1", "title": "O Arquétipo do Especialista e o Inimigo Público",
     "prompt": "Com base na oferta do briefing e nas dores identificadas nos comentários, defina o nosso Arquétipo (mínimo de 1000 palavras). Como devemos nos posicionar? Defina nosso 'Inimigo Público Número 1'. Fundamente em teoria junguiana e semiótica."},
    {"dim": "branding", "id": "2.2", "title": "O Manifesto de Guerra (A Doutrina)",
     "prompt": "Escreva o Manifesto da nossa Marca/Projeto (mínimo de 800 palavras). Texto visceral que repudia a vitimização e exalta a dignidade da solução pragmática. Deve arrepiar e gerar lealdade imediata."},
    {"dim": "branding", "id": "2.3", "title": "A Semiótica do Poder e Engenharia Visual",
     "prompt": "Determine a identidade visual e verbal da marca (mínimo de 1000 palavras). Símbolos inconscientes, psicologia das cores, tipografia, texturas e formas. Adapte às aspirações reveladas nos comentários raspados."},
    {"dim": "branding", "id": "2.4", "title": "Rituais de Tribo e Onboarding",
     "prompt": "Crie o ecossistema de pertencimento (mínimo de 1000 palavras). Rituais de iniciação, transição e nomenclatura exclusiva. Como o participante sente orgulho de pertencer. Fundamente em teoria tribal."},
    
    # DIMENSÃO 3: MERCADO
    {"dim": "mercado", "id": "3.1", "title": "Matriz ERRC e a Quebra do Status Quo",
     "prompt": "Aplique a Estratégia do Oceano Azul (ERRC) ao mercado apresentado no briefing (mínimo de 1200 palavras). Use economia comportamental para justificar cada decisão."},
    {"dim": "mercado", "id": "3.2", "title": "Inteligência Competitiva e o Market Gap",
     "prompt": "Autópsia dos concorrentes diretos e indiretos citados no briefing e revelados nos comentários — mínimo de 1000 palavras. Identifique 5 brechas gigantescas no mercado."},
    {"dim": "mercado", "id": "3.3", "title": "Engenharia de Pricing e Moeda de Atenção",
     "prompt": "Mesmo que o ticket seja gratuito, o público paga com TEMPO e ENERGIA. Estratégia de valorização dessa moeda (mínimo de 1000 palavras). Escada de valor completa. Ancoragem de valor."},
    {"dim": "mercado", "id": "3.4", "title": "Construção de Moats (Fossos Defensivos)",
     "prompt": "4 estratégias de fosso defensivo para os próximos 12 meses (mínimo de 1000 palavras). Efeito de Rede, Autoridade, Marca Cultural. Fundamente em Porter e Thiel."},
    
    # DIMENSÃO 4: COPYWRITING (COM SWIPE FILE)
    {"dim": "copywriting", "id": "4.1", "title": "A Jornada dos Níveis de Consciência (Eugene Schwartz)",
     "prompt": "Mapeie os 5 Níveis de Consciência de Schwartz para o público empírico (mínimo de 1200 palavras). Escreva a 'Ponte de Copy' exata (300 palavras por transição)."},
    {"dim": "copywriting", "id": "4.2", "title": "O Arsenal de 20 Hooks (Ganchos Viscerais)",
     "prompt": "20 roteiros de ganchos para redes sociais e WhatsApp. Aversão à Perda e Dissonância Cognitiva. Justifique a psicologia de cada gancho (50+ palavras por justificativa)."},
    {"dim": "copywriting", "id": "4.3", "title": "Destruição Sistemática de Objeções (Ocultas e Declaradas)",
     "prompt": "7 maiores objeções baseadas no briefing e nos comentários raspados. Para CADA uma, script de 3 parágrafos que neutralize a desculpa e gere urgência absoluta. Mínimo de 1200 palavras."},
    {"dim": "copywriting", "id": "4.4", "title": "A Master Sales Letter (Adaptação da Copy Lendária)",
     "prompt": "ATENÇÃO: Você receberá como referência a estrutura da 'Wall Street Journal Letter' (a copy mais lucrativa da história — US$ 1 bilhão). Sua missão é ADAPTAR essa estrutura para o nosso projeto. A WSJ Letter usa a narrativa de 'Dois Caminhos': duas pessoas com o mesmo ponto de partida, destinos diferentes. A variável que os separou foi UMA DECISÃO. Adapte cirurgicamente: 'Dois profissionais liberais/empreendedores. Mesmo nicho. Mesma dedicação. Um perde clientes diariamente porque usa um Linktree amador que destrói sua autoridade. O outro usa uma infraestrutura autoral do Orion.' Revele a diferença em vendas e prestígio. Escreva a COPY COMPLETA (mínimo 1500 palavras) pronta para usar na página de vendas do Orion. Inclua: Lead, Story, Mechanism, Offer, Risk Reversal, FAQ, CTA."},
    
    # DIMENSÃO 5: CONTEÚDO
    {"dim": "conteudo", "id": "5.1", "title": "A Matriz de Pilares e Eixos de Doutrinação",
     "prompt": "4 Eixos de Conteúdo Macro. Para cada, 10 temas específicos com descrição densa (mínimo de 1000 palavras total). Conteúdo que promove 'Instalação de Novas Crenças'."},
    {"dim": "conteudo", "id": "5.2", "title": "O Funil de Sofisticação (ToFu, MoFu, BoFu)",
     "prompt": "Ecossistema de aquisição e retenção para este nicho (mínimo de 1000 palavras). Como ToFu, MoFu e BoFu conversam para cercar a audiência. Dosagem de canais."},
    {"dim": "conteudo", "id": "5.3", "title": "Manual de Omnichannel e Regras de Restrição",
     "prompt": "O que NÃO podemos falar (mínimo de 800 palavras). 10 palavras/abordagens PROIBIDAS. Como manter o tom impecável em todos os canais."},
    {"dim": "conteudo", "id": "5.4", "title": "O Calendário Estratégico de Lançamento (Launch Prep)",
     "prompt": "Cadência exata dos últimos 15 a 30 dias pré-evento (mínimo de 1500 palavras). O que sai cada dia, qual o foco de cada semana. Ângulos de conteúdo para antecipação, urgência e prova social."}
]

# ============================================================================
# PDF DIMENSION NAMES (for the 5 PDFs)
# ============================================================================
DIMENSION_CONFIG = {
    "persona": {"title": "VOLUME 1: PERSONA & PSICOGRAFIA", "subtitle": "Quem é o público. O que esconde. O que deseja."},
    "branding": {"title": "VOLUME 2: BRANDING & POSICIONAMENTO", "subtitle": "Como a marca deve existir no mundo."},
    "mercado": {"title": "VOLUME 3: MERCADO & COMPETITIVIDADE", "subtitle": "Onde atacar. O que evitar. Como vencer."},
    "copywriting": {"title": "VOLUME 4: COPYWRITING & ARSENAL DE VENDAS", "subtitle": "As palavras que convertem. Baseado na Wall Street Journal Letter."},
    "conteudo": {"title": "VOLUME 5: LINHA EDITORIAL & CONTEÚDO", "subtitle": "O que publicar, quando, onde e por quê."}
}


# ============================================================================
# MODULE GENERATOR (with retry)
# ============================================================================
async def generate_module(module, context_str, semaphore):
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
        return module, f"[ERRO: FALHA APÓS {max_retries} TENTATIVAS]"


# ============================================================================
# MAIN PIPELINE
# ============================================================================
async def run_v8_master():
    print(f"\n{'='*80}")
    print("🚀 PIPELINE V8: EXTRAÇÃO MASSIVA + SWIPE FILE + 5 PDFs INTEGRADOS")
    print(f"{'='*80}\n")

    # ── 1. Carregar Briefing ──────────────────────────────────────────────
    briefing_path = "briefing_orion.md"
    print(f"📂 [1/6] Lendo briefing: {briefing_path}")
    with open(briefing_path, "r", encoding="utf-8") as f:
        briefing_text = f.read()

    # ── 2. Extrair Keywords ───────────────────────────────────────────────
    keywords = extract_keywords_from_briefing(briefing_path)
    print(f"🔎 [2/6] Keywords identificadas: {keywords}")

    # ── 3. Extração Massiva do YouTube ────────────────────────────────────
    print(f"\n🕸️  [3/6] MOTOR DE EXTRAÇÃO YOUTUBE V3...")
    youtube = YoutubeMassiveExtractorV3()
    voc_raw = youtube.extract_multi(keywords, language='pt', market='BR')
    
    extracted_comments = voc_raw.get("all_comments", [])
    print(f"📦 {len(extracted_comments)} comentários reais extraídos.")
    
    top_comments = extracted_comments[:200]
    comments_str = "\n".join([f"- {c['text']}" for c in top_comments])

    # ── 4. Carregar Swipe File ────────────────────────────────────────────
    print(f"\n📚 [4/6] CARREGANDO SWIPE FILE DE COPIES LENDÁRIAS...")
    swipe_entries, hall_of_fame = load_swipe_files()
    primary_ref, secondary_ref = select_best_swipe_reference(swipe_entries, hall_of_fame, briefing_text)
    
    print(f"  📖 Copy Primária: {primary_ref['name']}")
    print(f"     Motivo: {primary_ref['reason'][:100]}...")
    print(f"  📖 Copy Secundária: {secondary_ref['name']}")
    
    swipe_context = (
        f"\n\n=== COPY LENDÁRIA DE REFERÊNCIA (SWIPE FILE) ===\n"
        f"Copy: {primary_ref['name']}\n"
        f"Por que foi escolhida: {primary_ref['reason']}\n"
        f"Estrutura: {primary_ref['structure']}\n"
        f"Adaptação sugerida: {primary_ref['adaptation']}\n"
        f"\nCopy Secundária: {secondary_ref['name']}\n"
        f"Estrutura: {secondary_ref['structure']}\n"
    )

    # ── 5. Montar Contexto Integrado ──────────────────────────────────────
    context_payload = (
        f"=== BRIEFING ESTRATÉGICO ===\n{briefing_text}\n\n"
        f"=== VOICE OF CUSTOMER BRUTA (COMENTÁRIOS DO YOUTUBE — {len(extracted_comments)} extraídos) ===\n{comments_str}"
        f"{swipe_context}"
    )

    # ── 6. Rodar Motor Fractal ────────────────────────────────────────────
    print(f"\n🧠 [5/6] MOTOR FRACTAL DE 20 MÓDULOS (GPT-4o)")
    semaphore = asyncio.Semaphore(2)
    tasks = [generate_module(m, context_payload, semaphore) for m in MODULES]
    results = await asyncio.gather(*tasks)

    # ── 7. Organizar resultados por dimensão ──────────────────────────────
    dim_results = {}
    total_words = 0
    for module, text in results:
        dim_key = module["dim"]
        if dim_key not in dim_results:
            dim_results[dim_key] = []
        dim_results[dim_key].append((module, text))
        total_words += len(text.split())
    
    for key in dim_results:
        dim_results[key].sort(key=lambda x: x[0]["id"])

    print(f"\n  📊 PALAVRAS TOTAIS GERADAS: {total_words:,}")

    # ── 8. Gerar 5 PDFs separados ─────────────────────────────────────────
    print(f"\n📄 [6/6] GERANDO 5 PDFs VERTICAIS (PORTRAIT)...")
    
    pdf_engine = PersonaPDFEngine()
    generated_pdfs = []
    
    dim_order = ["persona", "branding", "mercado", "copywriting", "conteudo"]
    
    for vol_num, dim_key in enumerate(dim_order, 1):
        config = DIMENSION_CONFIG[dim_key]
        modules_data = dim_results.get(dim_key, [])
        
        # Build markdown for this volume
        vol_md = f"# {config['title']}\n\n"
        vol_md += f"> {config['subtitle']}\n\n"
        
        for mod, text in modules_data:
            vol_md += f"## [{mod['id']}] {mod['title']}\n\n{text}\n\n"
        
        # Save markdown
        md_filename = f"output/V8_Volume_{vol_num}_{dim_key}.md"
        with open(md_filename, "w", encoding="utf-8") as f:
            f.write(vol_md)
        
        # Generate PDF
        pdf_name = f"Orion - V8 Vol.{vol_num} - {config['title'].replace(':', ' -')}"
        pdf_path = pdf_engine.generate_dossier_pdf(
            dossier_md_path=md_filename,
            niche_name=pdf_name
        )
        generated_pdfs.append(pdf_path)
    
    # ── 9. Resumo Final ───────────────────────────────────────────────────
    print(f"\n{'='*80}")
    print("🏆 PIPELINE V8 CONCLUÍDO COM SUCESSO!")
    print(f"{'='*80}")
    print(f"\n  📊 ESTATÍSTICAS:")
    print(f"     → Comentários raspados: {len(extracted_comments)}")
    print(f"     → Palavras totais geradas: {total_words:,}")
    print(f"     → Copy de referência: {primary_ref['name']}")
    print(f"     → PDFs gerados: {len(generated_pdfs)}")
    for pdf in generated_pdfs:
        print(f"       📄 {pdf}")


if __name__ == "__main__":
    asyncio.run(run_v8_master())
