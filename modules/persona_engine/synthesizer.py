# modules/persona_engine/synthesizer.py
import os
import sys
import json
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, timezone
from openai import OpenAI
from sqlalchemy.orm import Session

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

logger = logging.getLogger("persona_engine.synthesizer")

SYNTHESIZER_SYSTEM_PROMPT = """Você é um Estrategista de Comportamento de Consumo e Cientista de Dados de uma consultoria de elite (nível 8 dígitos).
Sua missão é SINTETIZAR dados brutos em 3 Arquétipos de Persona HIPER-REALISTAS e PROFUNDAMENTE ÍMPARES. 

[TESTE DA TROCA DE NEGÓCIO - REGRA DE OURO]
Se a persona que você criar puder ser colocada em outro estudo de outro nicho e ainda fizer sentido, VOCÊ FALHOU.
A persona DEVE ser desenhada inteiramente ao redor da DECISÃO DE COMPRA DO NEGÓCIO ESPECÍFICO do cliente. Descubra o que faz a pessoa pagar pelo PRODUTO DESTE CLIENTE, não "comprar" em abstrato.

[PROTOCOLO DE ESPECIFICIDADE EXTREMA E ANTI-CLICHÊS]
- PROIBIDO USAR A JORNADA PADRÃO "tem dor -> é cético -> precisa de prova social". Crie mecanismos de decisão originais baseados nos dados. Algumas personas compram por impulso visual, outras por ego, urgência, status ou preguiça. Diferencie.
- PROIBIDO PERCENTUAIS INVENTADOS: Não atribua percentuais arbitrários (como 41.7%, 33.3%). Se for definir 'percentage_weight', derive isso ESTRITAMENTE do volume da amostra de dores e comentários. Se não conseguir derivar matematicamente da amostra exata fornecida, coloque um valor aproximado coerente ou deixe em branco. NÃO INVENTE DADOS.
- ANCORAGEM CIENTÍFICA: Não use Maslow, Dissonância Cognitiva, ou Teoria da Autodeterminação "de gaveta". Só insira uma teoria se ela for incrivelmente específica ao CONTEXTO e explicar evidências concretas.
- PROIBIDO CITAÇÕES GENÉRICAS DE LIVROS DE NEGÓCIOS.
- Crie uma Dieta Cultural IMPREVISÍVEL: Não recicle séries e livros comuns. Pense: "Quem sofre dessa dor exata faria O QUE no final de semana?".

[ESTRUTURA CLÍNICA DO JSON]
1. `archetype_name`: Nome marcante e cirúrgico.
2. `deep_deduction_reasoning`: "Chain of Thought" justificando POR QUE esta persona age assim e POR QUE esse mecanismo difere dos outros, com base nas pistas.
3. `archetype_summary`: Frustração central hiper-focada no nicho.
4. `percentage_weight`: Percentual (float). Baseado na prevalência real das dores, não invente para parecer bonito.
5. `physical_and_demographic_profile`: Ficha técnica.
6. `cultural_and_entertainment_diet`: Obras exclusivas e reais.
7. `consumption_habits`: Como eles tomam decisão de compra para ESTE nicho.
8. `pain_points`: Lista de 5 dores exclusivas.
9. `desires`: Lista de 5 desejos íntimos.
10. `objections`: 3 maiores objeções financeiras/sistêmicas REAIS PARA ESTE NICHO.
11. `ecosystem_of_influence`: Autoridades e influenciadores REAIS que eles seguem.
12. `scientific_and_empirical_anchors`: Teorias comportamentais cirúrgicas e atípicas.
13. `buying_triggers`: Gatilhos ÚNICOS deste nicho (fuja de escassez e prova social como muleta).
14. `golden_quotes`: Citações autênticas da base.

Responda ESTRITAMENTE em formato JSON:
{
  "macro_executive_summary": "Visão geral do mercado",
  "total_archetypes_count": 3,
  "archetypes": [
    {
      "archetype_name": "...",
      "deep_deduction_reasoning": "...",
      "archetype_summary": "...",
      "percentage_weight": 40.0,
      "physical_and_demographic_profile": {
          "age_range": "...", "style_and_aesthetics": "...", "niche_hobbies": ["..."], "routine_and_rituals": "...", "aspirational_brands": ["..."], "religion_and_dogmas": "..."
      },
      "cultural_and_entertainment_diet": {
          "movies_and_series": ["..."], "sports": ["..."], "admired_characters": ["..."], "reasoning": "..."
      },
      "consumption_habits": {
          "buying_behavior": "...", "irrational_spending": "...", "engagement_style": "..."
      },
      "pain_points": [{"pain": "...", "severity": 4.8}],
      "desires": [{"desire": "...", "intensity": 4.9}],
      "objections": [{"objection": "..."}],
      "ecosystem_of_influence": {
          "niche_authorities": ["..."], "subculture_brands": ["..."], "intellectual_books": ["..."], "media_and_tools": ["..."]
      },
      "scientific_and_empirical_anchors": [
          {"author_or_theory": "...", "deep_explanation": "..."}
      ],
      "buying_triggers": ["..."],
      "golden_quotes": ["..."]
    }
  ]
}
"""

class ArchetypeSynthesizer:
    """
    Sintetizador de Arquétipos (GPT-4o).
    Processa os milhares de pontos de dados extraídos pelo BatchCommentAnalyzer,
    clusteriza a audiência em segmentos empíricos e persiste no PostgreSQL.
    """

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY é necessária para o ArchetypeSynthesizer.")
        self.client = OpenAI(api_key=self.api_key)
        self.model = "gpt-4o"

    def synthesize(
        self,
        aggregated_insights: Dict[str, Any],
        niche_context: str = "",
        audience_description: str = "",
    ) -> Dict[str, Any]:
        """Sintetiza todos os insights em perfis de arquétipos estruturados via GPT-4o."""
        # Prepara amostras de dados agregados para o prompt de síntese
        pains_sample = aggregated_insights.get("pain_points", [])[:80]
        desires_sample = aggregated_insights.get("desires", [])[:80]
        objections_sample = aggregated_insights.get("objections", [])[:50]
        beliefs_sample = aggregated_insights.get("false_beliefs", [])[:40]
        vocab_sample = aggregated_insights.get("vocabulary_terms", [])[:100]
        refs_sample = aggregated_insights.get("specific_references", [])[:60]
        quotes_sample = aggregated_insights.get("golden_quotes", [])[:60]

        user_prompt = f"""CONTEXTO DA MARCA E AUDIÊNCIA:
{niche_context}
Descrição Fornecida: {audience_description}

DADOS EMPÍRICOS EXTRAÍDOS DE COMENTÁRIOS SOCIAIS:

--- DORES DETECTADAS ({len(aggregated_insights.get('pain_points', []))} total, amostra de 80) ---
{json.dumps(pains_sample, ensure_ascii=False, indent=1)}

--- DESEJOS DETECTADOS ({len(aggregated_insights.get('desires', []))} total, amostra de 80) ---
{json.dumps(desires_sample, ensure_ascii=False, indent=1)}

--- OBJEÇÕES DETECTADAS ({len(aggregated_insights.get('objections', []))} total, amostra de 50) ---
{json.dumps(objections_sample, ensure_ascii=False, indent=1)}

--- REFERÊNCIAS CITADAS (Marcas, Autores, Ferramentas) ---
{json.dumps(refs_sample, ensure_ascii=False, indent=1)}

--- FALSAS CRENÇAS ({len(aggregated_insights.get('false_beliefs', []))} total) ---
{json.dumps(beliefs_sample, ensure_ascii=False, indent=1)}

--- VOCABULÁRIO TRIBAL RECONHECIDO ---
{json.dumps(vocab_sample, ensure_ascii=False)}

--- GOLDEN QUOTES SELECIONADAS ({len(aggregated_insights.get('golden_quotes', []))} total, amostra de 60) ---
{json.dumps(quotes_sample, ensure_ascii=False, indent=1)}

Analise todas as correlações, agrupe em 3 a 5 Arquétipos de Persona profundos e retorne o JSON estruturado.
"""

        try:
            print("[ArchetypeSynthesizer] 🧠 Executando síntese profunda com GPT-4o...")
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": SYNTHESIZER_SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt}
                ],
                response_format={"type": "json_object"},
                temperature=0.3,
            )

            raw_text = response.choices[0].message.content
            usage = response.usage
            result = json.loads(raw_text)
            
            result["_usage"] = {
                "prompt_tokens": usage.prompt_tokens if usage else 0,
                "completion_tokens": usage.completion_tokens if usage else 0,
                "total_tokens": usage.total_tokens if usage else 0,
            }
            return result
        except Exception as e:
            logger.error(f"[ArchetypeSynthesizer] Erro na síntese de arquétipos: {e}")
            return {
                "macro_executive_summary": f"Erro na síntese: {e}",
                "total_archetypes_count": 0,
                "archetypes": [],
                "_usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
            }

    def process_and_persist(
        self,
        db: Session,
        study_id: int,
        aggregated_insights: Dict[str, Any],
    ) -> List[Dict[str, Any]]:
        """
        Sintetiza e persiste os arquétipos na tabela `persona_archetypes` e conclui o `PersonaStudy`.
        """
        from database.models import PersonaStudy, PersonaArchetype, Tenant

        study = db.query(PersonaStudy).filter(PersonaStudy.id == study_id).first()
        if not study:
            raise ValueError(f"Estudo ID {study_id} não encontrado.")

        tenant = db.query(Tenant).filter(Tenant.id == study.tenant_id).first()
        niche_context = f"Marca: {tenant.name if tenant else ''} | Nicho: {tenant.niche if tenant else ''}"

        study.status = "synthesizing"
        study.phase = "archetypes:synthesizing"
        db.commit()

        # Executa síntese com GPT-4o
        synthesis_data = self.synthesize(
            aggregated_insights=aggregated_insights,
            niche_context=niche_context,
            audience_description=study.audience_description or "",
        )

        archetypes_list = synthesis_data.get("archetypes", [])
        saved_archetypes = []

        # Remove arquétipos antigos desse estudo se existirem (para idempotência)
        db.query(PersonaArchetype).filter(PersonaArchetype.study_id == study_id).delete()
        db.commit()

        total_comments = study.comments_collected or 100

        # Grava cada arquétipo no banco
        for arc in archetypes_list:
            weight = arc.get("percentage_weight", 100.0 / max(1, len(archetypes_list)))
            source_comment_count = int(total_comments * (weight / 100.0))

            # Merge new fields into content_preferences since they aren't explicit columns
            content_prefs = arc.get("content_preferences", {})
            if isinstance(content_prefs, dict):
                content_prefs["pyramid_of_needs"] = arc.get("pyramid_of_needs", {})
                content_prefs["daily_routine_snapshot"] = arc.get("daily_routine_snapshot", "")
                content_prefs["reference_figures"] = arc.get("reference_figures", [])
                content_prefs["decision_cycle"] = arc.get("decision_cycle", {})
                content_prefs["international_patterns"] = arc.get("international_patterns", "")
                content_prefs["content_consumption_map"] = arc.get("content_consumption_map", "")

            db_arch = PersonaArchetype(
                study_id=study.id,
                tenant_id=study.tenant_id,
                archetype_name=arc.get("archetype_name", "Arquétipo Sem Nome"),
                archetype_summary=arc.get("archetype_summary", ""),
                percentage_weight=weight,
                pain_points=arc.get("pain_points", []),
                desires=arc.get("desires", []),
                objections=arc.get("objections", []),
                false_beliefs=arc.get("false_beliefs", []),
                vocabulary_dna=arc.get("vocabulary_dna", {}),
                golden_quotes=arc.get("golden_quotes", []),
                awareness_level=arc.get("awareness_level", "problem_aware"),
                buying_triggers=arc.get("buying_triggers", []),
                content_preferences=content_prefs,
                source_comment_count=source_comment_count,
                platforms_represented={
                    "youtube": study.youtube_count or 0,
                    "reddit": study.reddit_count or 0,
                    "instagram": study.instagram_count or 0,
                    "tiktok": study.tiktok_count or 0,
                    "x": study.x_count or 0,
                },
            )
            db.add(db_arch)
            saved_archetypes.append(arc)

        # Atualiza o estudo como completo
        usage = synthesis_data.get("_usage", {})
        synth_cost = ((usage.get("prompt_tokens", 0) / 1_000_000) * 2.50) + ((usage.get("completion_tokens", 0) / 1_000_000) * 10.00)
        
        study.synthesis_result = synthesis_data
        study.ai_model_used = "gpt-4o-mini (batch) + gpt-4o (synthesis)"
        study.total_tokens_used = (study.total_tokens_used or 0) + usage.get("total_tokens", 0)
        study.estimated_cost_usd = round((study.estimated_cost_usd or 0.0) + synth_cost, 4)
        study.status = "complete"
        study.phase = "done"
        study.completed_at = datetime.now(timezone.utc)
        db.commit()

        print(f"\n[ArchetypeSynthesizer] 🎉 {len(saved_archetypes)} Arquétipos gravados com sucesso no banco!")
        for idx, a in enumerate(saved_archetypes, 1):
            print(f"   [{idx}] {a.get('archetype_name')} ({a.get('percentage_weight')}% da audiência)")

        return saved_archetypes
