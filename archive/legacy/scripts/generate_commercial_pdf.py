import os
import sys
import json
from datetime import datetime
from openai import OpenAI
from modules.exports.persona_pdf_engine import PersonaPDFEngine

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

# Ensure we have the OpenAI API Key
from dotenv import load_dotenv
load_dotenv('.env')

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def generate_commercial_markdown(archetypes_path, output_md_path):
    print("📂 Carregando arquétipos...")
    with open(archetypes_path, 'r', encoding='utf-8') as f:
        archetypes = json.load(f)
        
    system_prompt = """Você é o Diretor de Mídia e Estratégia de Conversão de uma agência de 8 dígitos.
Sua tarefa é criar um documento de INTELIGÊNCIA COMERCIAL & TESTE DE HIPÓTESES focado EXCLUSIVAMENTE em VENDAS, TRÁFEGO E CONVERSÃO.
O documento anterior serviu como Hipótese Comportamental. Este será o Mapa de Batalha Comercial.

[REGRAS DE ESCRITA]
- FOCO TOTAL NO PRODUTO: A Nova Moeda (Palestra sobre a Economia da Solidão, alvo: universitários e microempreendedores que acham que não têm tempo).
- SEJA EXTREMAMENTE PRAGMÁTICO. Sem teorias sociológicas ou psicológicas. Apenas Tráfego, Conversão, CAC, Objeção e Hipóteses de Copy.
- O texto deve ser contínuo dentro dos H2, sem usar bullet points vazios ou clichês.

ESTRUTURA OBRIGATÓRIA (Mantenha os H2 exatamente como abaixo):
## 1. Capa e Metadados
(Gere a capa com Data do Relatório e título: Inteligência Comercial & Testes de Validação - A Nova Moeda)
## 2. O Público e a Matriz do Problema
(Definição pragmática de quem atingir e qual problema exato eles reconhecem em si mesmos)
## 3. O Desejo e o Contexto de Compra
(O que eles querem obter comprando o ingresso e em que situação de vida percebem isso)
## 4. A Barreira Financeira e de Tempo
(Por que não comprariam? Quanto estão dispostos a pagar? Qual preço gera resistência e qual quebra a barreira?)
## 5. A Prova e a Oferta Efetiva
(O que precisam ver para acreditar? O que EXATAMENTE estamos vendendo para eles?)
## 6. O Canal e a Jornada de Conversão
(Onde estão e qual o momento exato em que decidem comprar)
## 7. Mensagem e Hipóteses de Tráfego
(Crie 3 Hipóteses de Copy de Mídia Paga para teste A/B, mostrando como cada mensagem isola um fator de conversão)
## 8. Validação e Métrica de Sucesso
(Como vamos saber se a hipótese da persona estava certa analisando o tráfego e CPA)
"""

    user_prompt = f"Aqui estão os arquétipos mapeados (Hipótese Comportamental):\n\n{json.dumps(archetypes, ensure_ascii=False)}\n\nEscreva o Dossiê de Inteligência Comercial em Markdown agora."
    
    print("🧠 Solicitando ao GPT-4o a redação do Dossiê Comercial...")
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.3,
        max_tokens=6000
    )
    
    md_text = response.choices[0].message.content
    
    if md_text.startswith("```markdown"):
        md_text = md_text[11:]
    if md_text.endswith("```"):
        md_text = md_text[:-3]
        
    with open(output_md_path, 'w', encoding='utf-8') as f:
        f.write(md_text.strip())
    
    print(f"✅ Markdown Comercial salvo em {output_md_path}")
    return md_text

def main():
    archetypes_path = "output/archetypes_palestras_e_empreendedorismo_nova_moeda.json"
    md_path = "output/Inteligencia_Comercial_Nova_Moeda.md"
    pdf_path = "output/Inteligencia Comercial - A Nova Moeda.pdf"
    
    md_content = generate_commercial_markdown(archetypes_path, md_path)
    
    print("📄 Gerando PDF VRTICE...")
    pdf_engine = PersonaPDFEngine()
    pdf_engine.generate_dossier_pdf(
        markdown_content=md_content,
        output_path=pdf_path,
        company_name="A Nova Moeda",
        study_title="Inteligência Comercial & Validação",
        primary_color="#1E293B"
    )
    print(f"✅ PDF Comercial finalizado e salvo em {pdf_path}")

if __name__ == "__main__":
    main()
