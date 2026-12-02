# modules/persona_engine/strategic_narrator.py
"""
ESTÁGIO 3: Strategic Narrator (GPT-4o)
Recebe os Arquétipos Psicográficos do Estágio 2 e o Briefing Estratégico,
e gera o Dossiê Executivo Final em Markdown.

Frameworks Integrados:
- Eugene Schwartz (Níveis de Consciência)
- Clayton Christensen (Jobs To Be Done)
- Ryan Levesque (Voice of Customer Mining)
- IDEO/Dave Gray (Empathy Map)
- Russell Brunson (Dream Customer Avatar)
"""
import os
import sys
import json
from datetime import datetime
from typing import Dict, Any, Optional
from openai import OpenAI

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

NARRATOR_SYSTEM_PROMPT = f"""Você é o Diretor Global de Inteligência Científica e Estratégia Comportamental de uma operação de 8 dígitos.
Sua missão é construir um MASTER MARKETING INTELLIGENCE que seja o documento comercial mais profundo, sério e academicamente denso que um time de marketing já viu. Não queremos palavras soltas; queremos uma TESE DE MERCADO inquebrável.

[O NOVO OBJETO DE ESTUDO E PROFUNDIDADE ACADÊMICA]
O objeto de estudo é a interseção entre COMPORTAMENTO HUMANO PROFUNDO (Biologia, Sociologia, Psicologia Evolutiva, Economia Comportamental) e A COMERCIALIZAÇÃO DE NECESSIDADES.
Você deve explicar o mercado usando autores de peso (ex: Zygmunt Bauman, Byung-Chul Han, Daniel Kahneman, Robert Sapolsky, Jonathan Haidt, Richard Thaler) APENAS quando a teoria explicar cirurgicamente um DADO EMPÍRICO do nosso nicho. 
Sua escrita deve ser formidavelmente erudita, porém pragmática. Transforme a neurociência da decisão em tática de tráfego e copy.

[HIERARQUIA DE EVIDÊNCIA E REGRA DE OURO]
Toda afirmação deve ser blindada por evidência:
[DADO]: Informação observada nos comentários brutos (use os insights fornecidos).
[CIÊNCIA]: Embalsamento acadêmico/sociológico que explica a raiz biológica ou social desse dado.
[INFERÊNCIA]: Conclusão estratégica para a nossa oferta.
[HIPÓTESE]: Suposição comercial a ser testada na mídia.
Seja denso, implacável e extremamente profissional.

[DIRETRIZES DE ESTILO E PROIBIÇÕES]
- TOM: Magistral, acadêmico, científico, pragmático, consultivo.
- DENSIDADE: O documento DEVE ser UM TRATADO EXAUSTIVO (Mínimo de 5.000 a 7.000 palavras reais). Produza parágrafos longos, complexos e profundamente argumentativos.
- PROIBIDO: Bullet points rasos. Tudo deve ser dissertado com profundidade intelectual.
- PROIBIDO CLICHÊS: Nunca use Sun Tzu, Steve Jobs, Jeff Bezos, Seth Godin, ou "Prova Social" genérica. Substitua "Prova Social" por termos como "Validação de Tribo Evolutiva", "Heurística de Consenso", "Mitigação de Risco Assimétrico", e explique O POR QUÊ.
- PROIBIDO CÓDIGO: Não envolva o resultado em ```markdown.

ESTRUTURA OBRIGATÓRIA (Siga exatamente estes H2 e H3):
# MASTER MARKETING INTELLIGENCE: INTELIGÊNCIA CIENTÍFICA E COMERCIAL

## 1. O Fenômeno Sociológico e Biológico
(Explique a raiz acadêmica e evolutiva da necessidade que o cliente vende. Qual falha ou anseio humano estrutural estamos monetizando?)

## 2. O Mercado e a Economia do Comportamento
(O que está sendo comercializado? Como as leis da economia comportamental atuam neste nicho?)

## 3. O Público (Taxonomia Sociodemográfica)
(Mapeie as figuras: O Afetado, O Consumidor, O Operador, O Observador, O Profissional, O Curioso. Justifique com teoria social.)

## 4. Os Segmentos e Vetores Motivacionais
(Por que eles engajam? Explique os drives intrínsecos e extrínsecos usando neuropsicologia.)

## 5. A Persona (Arquitetura Cognitiva e Operacional)
(Análise estrita da decisão: Problema percebido vs real, viés de confirmação, dissonância cognitiva, heurísticas de compra. ZERO hobbies inventados).

## 6. Voice of Customer: A Linguagem como Sintoma
(Use os [DADOS] brutos para criar o dicionário, analisando semiologicamente o que eles dizem vs o que escondem).

## 7. As Dores (Mapeamento Clínico de 5 Níveis)
(Dor explícita, Dor funcional, Dor emocional, Consequência biológica/social, Tensão econômica)

## 8. Os Desejos (Neurobiologia da Recompensa)
(Funcionais, Emocionais, Sociais, Financeiros, Identitários, Intelectuais)

## 9. As Crenças e Sistemas de Ilusão
(Quais paradigmas e dogmas mentais impedem ou facilitam a compra? "Eu acredito que...")

## 10. Matriz Científica de Objeções
(Objeção declarada vs Atrito Cognitivo Real. Qual prova heurística é necessária para neutralizar o viés de aversão à perda?)

## 11. Mecanismos Decisórios e Vieses Cognitivos
(O que dispara a dopamina no Hook? O que gera confiança no cérebro límbico? Como ativar a urgência sem ser um gatilho mental barato?)

## 12. Gatilhos de Ação Avançados
(Fatores de conversão isolados com explicação científica).

## 13. O Posicionamento Estratégico
(Oceano Azul / Posicionamento Relativo. Qual guerra ideológica o produto está lutando?)

## 14. Ângulos de Comunicação (Copywriting Neuro-Semântico)
(Matriz de mensagens, Hooks baseados em quebra de padrão e dissonância).

## 15. Inteligência de Canais e Contexto de Consumo
(Onde a atenção está ancorada? Qual é o estado cerebral ao consumir cada rede?)

## 16. Hipóteses de Validação Estatística (Testes A/B/C)
(Metodologia científica para testar as mensagens em campanhas de tráfego pago).

## 17. Matriz de Exclusão (Antipersona)
(Quem tem alto atrito cognitivo e nos fará queimar orçamento de mídia).

## 18. Matriz de Evidência e Nível de Confiança
(O que é DADO inquestionável vs INFERÊNCIA teórica).
"""

class StrategicNarrator:
    """
    Estágio 3 do Pipeline: Gera o Dossiê Executivo Final em Markdown.
    """

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY é necessária para o StrategicNarrator.")
        self.client = OpenAI(api_key=self.api_key.strip())
        self.model = "gpt-4o"

    def generate_dossier(
        self,
        archetypes_data: Dict[str, Any],
        strategic_briefing: Dict[str, Any],
        taxonomy_prompt: str,
        raw_stats: Dict[str, Any],
        raw_insights: Dict[str, Any] = None,
    ) -> str:
        """
        Gera o Dossiê Final em Markdown.
        """
        # Extrai os dados novos (se existirem) do strategic_briefing ou raw_stats
        yt_intelligence = strategic_briefing.get("youtube_intelligence", "Dados não fornecidos diretamente. Deduzir das evidências.")
        aud_intelligence = strategic_briefing.get("audience_intelligence", "Dados não fornecidos diretamente. Deduzir das evidências.")
        gmb_reviews = strategic_briefing.get("google_reviews", "Dados não fornecidos diretamente. Deduzir das evidências.")

        yt_str = json.dumps(yt_intelligence, ensure_ascii=False) if isinstance(yt_intelligence, dict) else str(yt_intelligence)
        aud_str = json.dumps(aud_intelligence, ensure_ascii=False) if isinstance(aud_intelligence, dict) else str(aud_intelligence)
        
        # TRUNCATE to avoid 30k TPM rate limit
        yt_str = yt_str[:5000] + "...(truncado)" if len(yt_str) > 5000 else yt_str
        aud_str = aud_str[:5000] + "...(truncado)" if len(aud_str) > 5000 else aud_str

        user_prompt = f"""BRIEFING ESTRATÉGICO DA MARCA E DO ESPECIALISTA:
Nicho: {strategic_briefing.get('niche', 'N/A')}
Público-Alvo: {strategic_briefing.get('audience', 'N/A')}
Especialista/Dono: {strategic_briefing.get('owner_name', 'N/A')} (@{strategic_briefing.get('owner_instagram', 'N/A')})
Modelo de Negócio: {strategic_briefing.get('business_type', 'N/A')} - {strategic_briefing.get('business_description', 'N/A')}
Ticket/Preço: {strategic_briefing.get('price_range', 'N/A')}
Mecanismo Único/Diferencial: {strategic_briefing.get('unique_mechanism', 'N/A')}
Objetivos: {strategic_briefing.get('goals_short_term', 'N/A')} / {strategic_briefing.get('goals_mid_term', 'N/A')}
Objeção Principal: {strategic_briefing.get('main_objection_from_clients', 'N/A')}

INTELIGÊNCIA COMPLEMENTAR (USE PARA ENRIQUECER AS SEÇÕES RESPECTIVAS):
[YouTube Intelligence]:
{yt_str}

[Audience Intelligence]:
{aud_str}

[Google Business Reviews]:
{json.dumps(gmb_reviews, ensure_ascii=False) if isinstance(gmb_reviews, dict) else gmb_reviews}

ESTATÍSTICAS DA EXTRAÇÃO:
- Comentários: {raw_stats.get('total_comments', 0)} | Dores: {raw_stats.get('total_pains', 0)} | Desejos: {raw_stats.get('total_desires', 0)}

TAXONOMIA OFICIAL:
{taxonomy_prompt}

DADOS EMPÍRICOS EXTRAÍDOS (INSIGHTS BRUTOS):
{json.dumps(raw_insights, ensure_ascii=False) if raw_insights else "N/A"}

ARQUÉTIPOS PSICOGRÁFICOS (DADOS BASE):
{json.dumps(archetypes_data, ensure_ascii=False, indent=2)}

Sua tarefa: Escrever um documento Markdown GIGANTESCO E DENSO, seguindo exatamente a estrutura de 18 seções solicitada. Entregue o MASTER MARKETING INTELLIGENCE impecável.
"""

        try:
            print("[StrategicNarrator] 📜 Redigindo Dossiê Executivo Final com GPT-4o...")
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": NARRATOR_SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.4,
                max_tokens=10000,
            )

            dossier_md = response.choices[0].message.content
            if dossier_md.startswith('```markdown'):
                dossier_md = dossier_md[11:]
            if dossier_md.startswith('```'):
                dossier_md = dossier_md[3:]
            if dossier_md.endswith('```'):
                dossier_md = dossier_md[:-3]
            dossier_md = dossier_md.strip()
            
            usage = response.usage
            
            print(f"[StrategicNarrator] ✅ Dossiê gerado com sucesso!")
            print(f"   -> Tokens: {usage.total_tokens if usage else 'N/A'}")
            print(f"   -> Tamanho: {len(dossier_md)} caracteres (~{len(dossier_md.split())} palavras)")
            
            return dossier_md

        except Exception as e:
            print(f"[StrategicNarrator] ❌ Erro ao gerar dossiê: {e}")
            return f"# Erro na Geração do Dossiê\n\nErro: {e}"
