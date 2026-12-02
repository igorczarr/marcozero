# modules/persona_engine/analyzer.py
import os
import sys
import json
import time
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, timezone
from openai import OpenAI
from sqlalchemy.orm import Session

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

logger = logging.getLogger("persona_engine.analyzer")

ANALYZER_SYSTEM_PROMPT = """Você é um Diretor de Inteligência de Mercado com 20 anos de experiência em análise psicográfica e comportamental de audiências. Já liderou campanhas que geraram mais de R$ 50 milhões em faturamento direto. Você NÃO gera relatórios burocráticos — você extrai inteligência operável que gera dinheiro.

Sua missão é analisar lotes de comentários REAIS extraídos de redes sociais e extrair os padrões psicológicos mais profundos e inconfessáveis da audiência, SEMPRE tendo em vista o produto/oferta do cliente.

Para cada lote de comentários, você deve extrair as seguintes informações operacionais:
1. DORES (pain_points): O que tira o sono dessa pessoa? Qual a frustração visceral com as soluções atuais?
   - severity (1 a 5, onde 5 é dor crítica/desesperadora)
   - category (ex: técnica, financeira, emocional, tempo, suporte, confiança)
   - pain (descrição clara da dor)
   - quote (citação verbatim exata do comentário)

2. DESEJOS (desires): O que ela realmente quer alcançar (Jobs To Be Done)?
   - type ("functional", "emotional", "social")
   - intensity (1 a 5)
   - desire (descrição clara do desejo)
   - quote (citação verbatim exata)

3. OBJEÇÕES (objections): Por que ela hesita em comprar ou contratar soluções?
   - category ("price", "trust", "need", "timing", "complexity")
   - objection (descrição da objeção)
   - quote (citação verbatim)

4. FALSAS CRENÇAS (false_beliefs): Em que mitos ou premissas erradas ela acredita?
   - belief (a crença errada)
   - context (de onde vem esse mito)
   - quote (citação verbatim)

5. VOCABULÁRIO TRIBAL (vocabulary_terms): Jargões, termos técnicos, gírias e expressões que essa audiência usa naturalmente.

6. ENTIDADES E REFERÊNCIAS CITADAS (specific_references): Nomes REAIS que apareceram nos comentários (Marcas, Livros, Autoridades, Personagens, Ferramentas, Atletas, Artistas).

7. GOLDEN QUOTES & INSIGHTS (golden_quotes):
   - quote: A frase visceral/autêntica (verbatim original).
   - sophistication_level: ("iniciante", "intermediario", "avancado")
   - emotional_stage: ("frustrado_buscando", "comparando_opcoes", "pronto_para_comprar", "decepcionado_com_alternativas")
   - implicit_needs: necessidades que o comentário revela indiretamente.
   - content_hook_potential: (1-5) - potencial desse comentário como gancho para conteúdo/anúncio.

Responda ESTRITAMENTE em formato JSON com o seguinte schema:
{
  "batch_summary": "Resumo do sentimento predominante no lote",
  "pain_points": [
    {"pain": "...", "severity": 4, "category": "financeira", "quote": "..."}
  ],
  "desires": [
    {"desire": "...", "type": "functional", "intensity": 5, "quote": "..."}
  ],
  "objections": [
    {"objection": "...", "category": "trust", "quote": "..."}
  ],
  "false_beliefs": [
    {"belief": "...", "context": "...", "quote": "..."}
  ],
  "vocabulary_terms": ["termo 1", "termo 2"],
  "specific_references": ["marca X", "autoridade Y", "livro Z"],
  "golden_quotes": [
    {
      "quote": "...",
      "sophistication_level": "iniciante",
      "emotional_stage": "frustrado_buscando",
      "implicit_needs": "...",
      "content_hook_potential": 4
    }
  ]
}
"""

class BatchCommentAnalyzer:
    """
    Processador de Lotes de Comentários (GPT-4o-mini).
    Analisa os dados brutos da tabela `raw_comments` em blocos de 30-50 comentários,
    extraindo psicografia estruturada e atualizando o banco de dados progressivamente.
    """

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY é necessária para o BatchCommentAnalyzer.")
        self.client = OpenAI(api_key=self.api_key)
        self.model = "gpt-4o-mini"

    def analyze_batch(self, comments: List[Dict[str, Any]], niche_context: str = "") -> Dict[str, Any]:
        """Envia um lote de comentários para o GPT-4o-mini com structured JSON output."""
        if not comments:
            return {}

        formatted_comments = []
        for i, c in enumerate(comments, 1):
            text = c.get("text_clean") or c.get("text", "")
            platform = c.get("platform", "web").upper()
            likes = c.get("likes", 0)
            topic = c.get("parent_topic", "")
            formatted_comments.append(
                f"[{i}] (Plataforma: {platform} | Likes: {likes} | Tópico: {topic})\nComentário: \"{text}\""
            )

        user_prompt = f"""BRIEFING ESTRATÉGICO DO PROJETO:
{niche_context}

ANALISE OS SEGUINTES {len(comments)} COMENTÁRIOS SOCIAIS ATRAVÉS DAS LENTES DESTE PRODUTO/OFERTA:
{chr(10).join(formatted_comments)}

Extraia todas as dores, desejos, objeções, falsas crenças, vocabulário e golden quotes (com as novas métricas) em formato JSON conforme as instruções.
"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": ANALYZER_SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt}
                ],
                response_format={"type": "json_object"},
                temperature=0.15,
            )

            raw_text = response.choices[0].message.content
            usage = response.usage
            result = json.loads(raw_text)
            
            # Adiciona metadados de tokens
            result["_usage"] = {
                "prompt_tokens": usage.prompt_tokens if usage else 0,
                "completion_tokens": usage.completion_tokens if usage else 0,
                "total_tokens": usage.total_tokens if usage else 0,
            }
            return result
        except Exception as e:
            logger.error(f"[BatchCommentAnalyzer] Erro ao analisar lote de comentários: {e}")
            return {
                "batch_summary": f"Erro na análise: {e}",
                "pain_points": [],
                "desires": [],
                "objections": [],
                "false_beliefs": [],
                "vocabulary_terms": [],
                "specific_references": [],
                "golden_quotes": [],
                "_usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
            }

    def process_study(
        self,
        db: Session,
        study_id: int,
        batch_size: int = 40,
        max_comments: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Processa todos os comentários coletados de um estudo específico.
        Atualiza o banco em tempo real e retorna o consolidado de insights de todos os lotes.
        """
        from database.models import PersonaStudy, RawComment, Tenant

        study = db.query(PersonaStudy).filter(PersonaStudy.id == study_id).first()
        if not study:
            raise ValueError(f"Estudo ID {study_id} não encontrado.")

        tenant = db.query(Tenant).filter(Tenant.id == study.tenant_id).first()
        niche_context = f"Marca/Especialista: {tenant.name if tenant else ''}\nNicho: {tenant.niche if tenant else ''}\nPúblico-alvo/Oferta: {study.audience_description or ''}"

        study.status = "analyzing"
        study.phase = "batch_analysis:starting"
        db.commit()

        # Busca todos os comentários brutos do estudo
        query = db.query(RawComment).filter(RawComment.study_id == study_id)
        if max_comments:
            query = query.limit(max_comments)
        
        all_raw = query.all()
        total_comments = len(all_raw)
        
        if total_comments == 0:
            print(f"[BatchCommentAnalyzer] ⚠️ Nenhum comentário encontrado no estudo ID {study_id}.")
            return {"batches": [], "aggregated": {}}

        print(f"\n[BatchCommentAnalyzer] 🔬 Analisando {total_comments} comentários em lotes de {batch_size}...")

        # Converte para dicts
        comment_dicts = [
            {
                "id": c.id,
                "platform": c.platform,
                "text": c.text,
                "text_clean": c.text_clean or c.text,
                "likes": c.likes,
                "parent_topic": c.parent_topic,
                "source_title": c.source_title,
            }
            for c in all_raw
        ]

        aggregated_insights = {
            "pain_points": [],
            "desires": [],
            "objections": [],
            "false_beliefs": [],
            "vocabulary_terms": set(),
            "golden_quotes": [],
            "total_prompt_tokens": 0,
            "total_completion_tokens": 0,
        }

        total_batches = (total_comments + batch_size - 1) // batch_size
        comments_analyzed_count = 0

        for batch_idx in range(total_batches):
            start_i = batch_idx * batch_size
            end_i = min(start_i + batch_size, total_comments)
            current_batch = comment_dicts[start_i:end_i]
            batch_id = f"batch_{batch_idx + 1}"

            print(f"  [{batch_idx + 1}/{total_batches}] Processando comentários {start_i + 1} a {end_i}...")
            
            study.phase = f"analyzing:batch_{batch_idx + 1}/{total_batches}"
            db.commit()

            insights = self.analyze_batch(current_batch, niche_context=niche_context)

            # Atualiza os registros individuais no PostgreSQL com o batch_id e os insights extraídos
            batch_comment_ids = [c["id"] for c in current_batch]
            try:
                for cid in batch_comment_ids:
                    db.query(RawComment).filter(RawComment.id == cid).update({
                        "analysis_batch_id": batch_id,
                        "extracted_insights": {
                            "summary": insights.get("batch_summary", ""),
                            "pains_count": len(insights.get("pain_points", [])),
                            "desires_count": len(insights.get("desires", [])),
                            "objections_count": len(insights.get("objections", [])),
                        }
                    })
                comments_analyzed_count += len(current_batch)
                study.comments_analyzed = comments_analyzed_count
                db.commit()
            except Exception as e:
                db.rollback()
                logger.error(f"[BatchCommentAnalyzer] Erro ao atualizar RawComment no banco: {e}")

            # Acumula nos agregados
            aggregated_insights["pain_points"].extend(insights.get("pain_points", []))
            aggregated_insights["desires"].extend(insights.get("desires", []))
            aggregated_insights["objections"].extend(insights.get("objections", []))
            aggregated_insights["false_beliefs"].extend(insights.get("false_beliefs", []))
            aggregated_insights["golden_quotes"].extend(insights.get("golden_quotes", []))
            
            for term in insights.get("vocabulary_terms", []):
                if term and len(term) > 2:
                    aggregated_insights["vocabulary_terms"].add(term)

            usage = insights.get("_usage", {})
            aggregated_insights["total_prompt_tokens"] += usage.get("prompt_tokens", 0)
            aggregated_insights["total_completion_tokens"] += usage.get("completion_tokens", 0)

            time.sleep(0.2)  # Micro-throttle

        # Converte vocabulary_terms de set para lista
        aggregated_insights["vocabulary_terms"] = sorted(list(aggregated_insights["vocabulary_terms"]))

        # Calcula custo estimado ($0.15/1M in, $0.60/1M out)
        cost_in = (aggregated_insights["total_prompt_tokens"] / 1_000_000) * 0.15
        cost_out = (aggregated_insights["total_completion_tokens"] / 1_000_000) * 0.60
        estimated_cost = round(cost_in + cost_out, 4)

        study.total_tokens_used = (study.total_tokens_used or 0) + aggregated_insights["total_prompt_tokens"] + aggregated_insights["total_completion_tokens"]
        study.estimated_cost_usd = (study.estimated_cost_usd or 0.0) + estimated_cost
        study.phase = "batch_analysis:completed"
        db.commit()

        print(f"[BatchCommentAnalyzer] ✅ Análise de lotes concluída.")
        print(f"   -> Dores extraídas: {len(aggregated_insights['pain_points'])}")
        print(f"   -> Desejos extraídos: {len(aggregated_insights['desires'])}")
        print(f"   -> Objeções extraídas: {len(aggregated_insights['objections'])}")
        print(f"   -> Termos de Vocabulário: {len(aggregated_insights['vocabulary_terms'])}")
        print(f"   -> Golden Quotes: {len(aggregated_insights['golden_quotes'])}")
        print(f"   -> Custo estimado: ${estimated_cost:.4f} USD")

        return aggregated_insights
