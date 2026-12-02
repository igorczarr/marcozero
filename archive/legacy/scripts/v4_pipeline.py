import os
import sys
import json
import asyncio
from datetime import datetime
from openai import OpenAI
from modules.exports.persona_pdf_engine import PersonaPDFEngine
from dotenv import load_dotenv

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

load_dotenv('.env')
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# -----------------------------------------------------------------------------
# PROMPT 1: Extração Psicológica e Voice of Customer (VoC)
# -----------------------------------------------------------------------------
VOC_SYSTEM_PROMPT = """Você é um Analista Comportamental e Psicanalista de Consumo Sênior. Sua função é analisar dados brutos (comentários de internet) e extrair as verdades humanas mais profundas, ignorando o ruído. Você não julga, você diagnostica. Foco extremo na dor funcional, dor emocional e desejos inconfessáveis."""

VOC_USER_PROMPT_TEMPLATE = """Analise o lote de comentários fornecido. Ignorando a formatação e os erros de português, extraia os seguintes elementos e retorne ESTRITAMENTE em formato JSON:
1. "dores_ocultas": Quais são as frustrações financeiras e emocionais reais dessas pessoas? (Ex: desespero para pagar boletos, solidão, negócios falindo). Lista de strings.
2. "desejos_inconfessaveis": O que elas *realmente* querem? (Ex: atalhos, validação social, dinheiro rápido sem esforço). Lista de strings.
3. "falsas_crencas": Em quais ilusões elas acreditam? (Ex: que apenas ouvir um áudio ou fazer uma oração trará clientes magicamente, sem mudança de processo). Lista de strings.
4. "dicionario_tribal": Liste as palavras ou expressões exatas que elas mais repetem. Lista de strings.
5. "golden_quotes": Selecione as frases mais carregadas de emoção e desespero/esperança que representem o sentimento coletivo da amostra. Lista de strings.

Retorne APENAS o JSON válido, sem formatação markdown.
LOTE DE COMENTÁRIOS:
{batch}
"""

def extract_voc(comments_batch):
    batch_text = "\n".join([c.get('text', '') for c in comments_batch])
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": VOC_SYSTEM_PROMPT},
            {"role": "user", "content": VOC_USER_PROMPT_TEMPLATE.format(batch=batch_text)}
        ],
        temperature=0.2,
        response_format={"type": "json_object"}
    )
    return json.loads(response.choices[0].message.content)

# -----------------------------------------------------------------------------
# PROMPT 2: Síntese de Arquétipos (A Criação da Persona)
# -----------------------------------------------------------------------------
ARCHETYPE_SYSTEM_PROMPT = """Você é um Estrategista de Branding e Marketing Direto de nível global. Sua especialidade é criar 'Arquétipos de Consumo' baseados em dados empíricos para campanhas de 8 dígitos. Você entende a Teoria dos Níveis de Consciência de Eugene Schwartz e a Economia Comportamental de Kahneman."""

ARCHETYPE_USER_PROMPT_TEMPLATE = """Com base na pesquisa de Voice of Customer (VoC) fornecida, construa 3 Arquétipos Comportamentais distintos que compõem este público. Para cada arquétipo, forneça:
1. Nome do Arquétipo (Ex: O Cético Desesperado, O Místico Iludido, O Trabalhador Exausto).
2. Porcentagem Estimada: Qual o tamanho desse grupo na amostra geral?
3. Nível de Consciência (Eugene Schwartz): Ele sabe que tem um problema? Ele conhece soluções?
4. A Dissonância Cognitiva: Qual é o atrito entre o que ele sonha e o que ele faz na prática?
5. Mecanismo de Fuga: O que ele faz para evitar encarar a realidade do seu negócio?
6. Gatilho de Conversão: O que precisa ser dito para que ele pare de buscar soluções mágicas e compre o nosso produto/palestra de empreendedorismo?

Entregue em formato JSON estruturado assim:
{{
  "arquétipos": [
     {{
        "nome": "",
        "porcentagem": "",
        "nivel_consciencia": "",
        "dissonancia_cognitiva": "",
        "mecanismo_fuga": "",
        "gatilho_conversao": ""
     }}
  ]
}}

DADOS VoC:
{voc_data}
"""

def synthesize_archetypes(voc_data):
    voc_str = json.dumps(voc_data, ensure_ascii=False)
    # Truncate to avoid context limits if necessary, though typical VoC consolidated fits easily
    voc_str = voc_str[:30000] 
    
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": ARCHETYPE_SYSTEM_PROMPT},
            {"role": "user", "content": ARCHETYPE_USER_PROMPT_TEMPLATE.format(voc_data=voc_str)}
        ],
        temperature=0.3,
        response_format={"type": "json_object"}
    )
    return json.loads(response.choices[0].message.content)

# -----------------------------------------------------------------------------
# PROMPT 3: Matriz de Objeções e Ângulos de Vendas
# -----------------------------------------------------------------------------
NARRATOR_SYSTEM_PROMPT = """Você é um Copywriter Direto Sênior (estilo Dan Kennedy / Gary Halbert). Sua missão é transformar perfis psicológicos em argumentos de vendas impossíveis de serem ignorados. Seu foco é a conversão, utilizando a linguagem exata do público para quebrar objeções."""

NARRATOR_USER_PROMPT_TEMPLATE = """Atuaremos no nicho de 'Palestras e Empreendedorismo' para este público. Eles estão buscando dinheiro rápido através de fé, mantras e subliminares, mas nós venderemos método, conhecimento e networking real.
Com base nos Arquétipos fornecidos, crie o seguinte arsenal para a equipe de marketing:

## 1. Matriz ERRC (Eliminar, Reduzir, Elevar, Criar)
Como o nosso produto/mensagem deve se posicionar em relação aos 'gurus' do mercado?

## 2. Contorno de Objeções
Liste as 3 maiores objeções financeiras e de tempo que esse público terá, e escreva o script exato de como o Copywriter deve quebrá-las na Landing Page.

## 3. Ângulos de Anúncios (Hooks)
* Ângulo 1 (Aversão à Perda): Focado no que ele perde se continuar acreditando em soluções mágicas.
* Ângulo 2 (Acolhimento/Validação): Focado em validar o cansaço dele e oferecer uma comunidade real.
* Ângulo 3 (Prova Incontestável): Focado em lógica, quebrando o ceticismo.

## 4. Estrutura da Landing Page
Quais blocos a página deve ter (nessa ordem exata) para converter o público desde o clique até o checkout?

Entregue um documento Markdown tático, direto ao ponto e pronto para ser executado pela equipe de design e copy. NUNCA USE BLOCOS DE CÓDIGO ```markdown, RETORNE TEXTO PURO.

ARQUÉTIPOS:
{archetypes}
"""

def generate_sales_arsenal(archetypes):
    archetypes_str = json.dumps(archetypes, ensure_ascii=False)
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": NARRATOR_SYSTEM_PROMPT},
            {"role": "user", "content": NARRATOR_USER_PROMPT_TEMPLATE.format(archetypes=archetypes_str)}
        ],
        temperature=0.4
    )
    md = response.choices[0].message.content
    if md.startswith("```markdown"): md = md[11:]
    if md.endswith("```"): md = md[:-3]
    return md.strip()

# -----------------------------------------------------------------------------
# PIPELINE EXECUTION
# -----------------------------------------------------------------------------
def run_v4_pipeline():
    data_path = "output/UNIVERSAL_data_Palestras_e_Empreendedorismo_Nova_Moeda_RESCUED.json"
    print("📂 Carregando dados brutos...")
    with open(data_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
        
    comments = []
    if 'youtube_br' in data:
        if isinstance(data['youtube_br'], dict):
            comments.extend(data['youtube_br'].get('all_comments', []))
        elif isinstance(data['youtube_br'], list):
            for video in data['youtube_br']:
                if isinstance(video, dict):
                    comments.extend(video.get('all_comments', []))
    
    if len(comments) > 1000:
        print(f"⚠️ Reduzindo de {len(comments)} para 1000 comentários para mineração focada.")
        comments = comments[:1000]

    # STAGE 1: VOC Extraction
    voc_path = "output/v4_voc_consolidated.json"
    if os.path.exists(voc_path):
        print("\n🔬 ESTÁGIO 1: Pulando Extração VoC (Usando cache local)...")
        with open(voc_path, "r", encoding="utf-8") as f:
            voc_consolidated = json.load(f)
    else:
        print("\n🔬 ESTÁGIO 1: Extração Psicológica VoC (GPT-4o-mini)")
        batch_size = 50
        voc_consolidated = {
            "dores_ocultas": [],
            "desejos_inconfessaveis": [],
            "falsas_crencas": [],
            "dicionario_tribal": [],
            "golden_quotes": []
        }
        
        for i in range(0, len(comments), batch_size):
            batch = comments[i:i+batch_size]
            print(f"  -> Processando lote {i//batch_size + 1} de {(len(comments)-1)//batch_size + 1}...")
            try:
                voc = extract_voc(batch)
                for k in voc_consolidated:
                    voc_consolidated[k].extend(voc.get(k, []))
            except Exception as e:
                print(f"  ❌ Erro no lote: {e}")
                
        # Deduplicate and limit to top items
        for k in voc_consolidated:
            voc_consolidated[k] = list(set(voc_consolidated[k]))[:100]

        with open(voc_path, "w", encoding="utf-8") as f:
            json.dump(voc_consolidated, f, ensure_ascii=False, indent=2)

    # STAGE 2: Archetypes
    print("\n🧠 ESTÁGIO 2: Síntese de Arquétipos (GPT-4o)")
    archetypes = synthesize_archetypes(voc_consolidated)
    with open("output/v4_archetypes.json", "w", encoding="utf-8") as f:
        json.dump(archetypes, f, ensure_ascii=False, indent=2)

    # STAGE 3: Sales Arsenal
    print("\n📜 ESTÁGIO 3: Matriz de Objeções e Copy (GPT-4o)")
    sales_md = generate_sales_arsenal(archetypes)
    
    # Prepend cover
    final_md = f"# MASTER COPY E ARSENAL DE VENDAS\n\n## 1. Capa e Metadados\nOuro tático derivado do Pipeline Anti-Dialética.\n\n" + sales_md
    
    md_path = "output/ESTUDO_FINAL_v4_anti_dialetica.md"
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(final_md)

    # STAGE 4: PDF
    print("\n📄 ESTÁGIO 4: Gerador de PDF VRTICE")
    pdf_engine = PersonaPDFEngine()
    pdf_path = os.path.join(pdf_engine.output_dir, "Arsenal de Vendas - A Nova Moeda.pdf")
    pdf_engine.generate_dossier_pdf(dossier_md_path=md_path, niche_name="Arsenal de Vendas - Anti Dialética")
    print(f"✅ PDF Final salvo em {pdf_path}")

if __name__ == "__main__":
    run_v4_pipeline()
