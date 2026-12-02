import os
import sys
import json
from datetime import datetime
from openai import OpenAI
from modules.exports.persona_pdf_engine import PersonaPDFEngine

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

from dotenv import load_dotenv
load_dotenv('.env')

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def generate_master_intelligence(insights_path, output_md_path):
    print("📂 Carregando base de inteligência bruta (Insights Empíricos)...")
    with open(insights_path, 'r', encoding='utf-8') as f:
        insights = json.load(f)
        
    # Truncate slightly if too big, but insights usually fit well within 128k
    insights_str = json.dumps(insights, ensure_ascii=False)
    
    system_prompt = """Você é o Chefe de Inteligência de Mercado e Estratégia de uma operação de 8 dígitos.
Sua missão é erradicar o conceito de "persona bonitinha" (cheia de hobbies inventados) e construir um SISTEMA DE DECISÃO DE MARKETING implacável.

[O NOVO OBJETO DE ESTUDO]
O objeto de estudo NÃO É "Pessoas solitárias interessadas em empreendedorismo".
O objeto de estudo é A COMERCIALIZAÇÃO DE NECESSIDADES HUMANAS ASSOCIADAS À SOLIDÃO.
Como necessidades (companhia, conexão, pertencimento, atenção, validação) se transformam em produtos, serviços, plataformas e negócios. O Evento "A Nova Moeda" vende EXATAMENTE o conhecimento para monetizar ou navegar nesse fenômeno.

[HIERARQUIA DE EVIDÊNCIA E REGRA DE OURO]
Toda afirmação importante deve ter uma origem clara. Use tags no texto para classificar as informações:
[DADO]: Informação observada nos comentários.
[PADRÃO]: Comportamento repetido.
[INFERÊNCIA]: Conclusão lógica.
[HIPÓTESE]: Suposição a ser testada.
NUNCA invente filmes favoritos, hobbies ou marcas a menos que haja DADO real provando que afeta a decisão de compra deste evento.

[DIRETRIZES DE ESTILO]
- TOM: Direto, consultivo, pragmático, voltado a Vendas, Copy e Tráfego.
- TEXTO CONTÍNUO NOS TÓPICOS: Não faça listas rasas. Aprofunde a explicação de cada mecanismo.
- DENSIDADE: O documento DEVE ser GIGANTESCO e EXAUSTIVO (Mínimo de 4.000 a 6.000 palavras).
- PROIBIDO: Usar a palavra "Prova Social" de forma genérica. Especifique QUAL tipo de prova.
- PROIBIDO: Envolver o resultado em blocos de código ```markdown.

ESTRUTURA OBRIGATÓRIA (Siga exatamente estes H2 e H3):
# A NOVA MOEDA: MASTER MARKETING INTELLIGENCE

## 1. O Fenômeno
(A transformação de necessidades de conexão humana em oportunidades econômicas)

## 2. O Mercado
(O que está sendo comercializado? Quem paga? Como é monetizado? Use as categorias de comercialização: relacionamento, companhia artificial, saúde, conteúdo, etc.)

## 3. O Público (Relação com o Fenômeno)
(O Afetado, O Consumidor, O Operador, O Observador, O Profissional, O Curioso)

## 4. Os Segmentos (Motivação)
(Quero Entender, Quero Me Antecipar, Quero Aplicar, Quero Questionar, Quero Descobrir)

## 5. A Persona (Ficha Operacional)
(Apenas o que afeta a compra: Identidade funcional, problema percebido vs real, desejo, medo, crenças, comportamento de compra, barreira prática. ZERO hobbies inventados).

## 6. A Linguagem (Voice of Customer)
(Use os [DADOS] das 'golden quotes' e vocabulário para criar um banco de frases reais e jargões da tribo)

## 7. As Dores (Mapa de 5 Níveis)
(Dor explícita, Dor funcional, Dor emocional, Consequência, Tensão econômica)

## 8. Os Desejos (Mapa Classificado)
(Funcionais, Emocionais, Sociais, Financeiros, Identitários, Intelectuais)

## 9. As Crenças (Mapa de Crenças)
("Eu acredito que...", "Eu desconfio que...", "Eu tenho medo de...")

## 10. As Objeções (Matriz de Objeção)
(Objeção declarada, Objeção real, Prova necessária, Resposta de copy, Evidência)

## 11. Os Mecanismos de Decisão
(O que faz parar/hook? O que faz identificar? O que faz acreditar/prova? O que faz desejar/promessa? O que faz agir/urgência?)

## 12. Os Gatilhos
(Fatores de conversão isolados)

## 13. O Posicionamento
(O que o evento é e não é. Qual problema intelectual aborda. Por que importa agora)

## 14. Os Ângulos de Comunicação e Copy
(Matriz de mensagens por segmento. Hooks, Tensões, Perguntas provocativas)

## 15. Os Canais e Inteligência de Mídia
(Onde estão, o que consomem, intenção do canal, não confundir conteúdo viral com intenção de compra)

## 16. As Hipóteses de Mídia (Testes A/B/C)
(O público responde mais a X ou Y? Evidência -> Hipótese -> Teste -> Métrica)

## 17. A Matriz de Fit e Exclusão
(Quem não devemos priorizar de jeito nenhum e por quê)

## 18. As Evidências e Limitações
(O que sabemos vs o que inferimos)
"""

    user_prompt = f"DADOS EMPÍRICOS EXTRAÍDOS (Use estritamente como base empírica):\n\n{insights_str}\n\nEscreva o Master Marketing Intelligence agora."
    
    print("🧠 Solicitando ao GPT-4o a redação do Master Marketing Intelligence...")
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.3,
        max_tokens=10000
    )
    
    md_text = response.choices[0].message.content
    
    if md_text.startswith("```markdown"):
        md_text = md_text[11:]
    if md_text.endswith("```"):
        md_text = md_text[:-3]
        
    with open(output_md_path, 'w', encoding='utf-8') as f:
        f.write(md_text.strip())
    
    print(f"✅ Markdown Master salvo em {output_md_path}")
    return md_text

def main():
    insights_path = "output/insights_consolidado_palestras_e_empreendedorismo_nova_moeda.json"
    md_path = "output/Master_Intelligence_Nova_Moeda.md"
    pdf_path = "output/Master Marketing Intelligence - A Nova Moeda.pdf"
    
    md_content = generate_master_intelligence(insights_path, md_path)
    
    print("📄 Gerando PDF VRTICE...")
    pdf_engine = PersonaPDFEngine()
    pdf_engine.generate_dossier_pdf(
        markdown_content=md_content,
        output_path=pdf_path,
        company_name="A Nova Moeda",
        study_title="Master Marketing Intelligence",
        primary_color="#0F172A"
    )
    print(f"✅ PDF Master finalizado e salvo em {pdf_path}")

if __name__ == "__main__":
    main()
