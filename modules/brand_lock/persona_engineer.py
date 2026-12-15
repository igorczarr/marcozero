# modules/brand_lock/persona_engineer.py
import os
import json
import re
from typing import Dict, Any
from openai import OpenAI
from sqlalchemy.orm import Session

from database.models import Tenant, SocialInsight

class PersonaEngineer:
    """
    MOTOR 1 (DEFINITIVO): DOXXING PSICOLÓGICO & PERFILAMENTO TÁTICO.
    Utiliza amostragem ponderada de dores sociais e frameworks de psicanálise
    (Sombras de Jung, Mapa de Empatia, Job-to-be-Done) para forjar a Persona.
    """
    def __init__(self, db_session: Session):
        self.db = db_session
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.client = OpenAI(api_key=self.api_key) if self.api_key else None

    def _extract_numeric_intensity(self, intensity_str: str) -> int:
        """Limpa strings como '1.5k', '100 likes' para ordenação matemática real."""
        if not intensity_str:
            return 0
        try:
            clean_str = str(intensity_str).lower().replace(',', '.')
            if 'k' in clean_str:
                num = float(re.sub(r'[^0-9.]', '', clean_str))
                return int(num * 1000)
            if 'm' in clean_str:
                num = float(re.sub(r'[^0-9.]', '', clean_str))
                return int(num * 1000000)
            return int(re.sub(r'[^0-9]', '', clean_str))
        except Exception:
            return 0

    def _prepare_social_data(self, tenant_id: int) -> str:
        """
        [SÊNIOR] Não injetamos tudo cega-mente. Lemos o banco, ordenamos pelo
        peso matemático da dor (intensidade/likes) e pegamos o "Top 1%".
        """
        raw_insights = self.db.query(SocialInsight).filter(SocialInsight.tenant_id == tenant_id).all()
        
        if not raw_insights:
            return "NENHUM DADO SOCIAL ESPECÍFICO COLETADO. BASEAR-SE NA HEURÍSTICA DE MERCADO DA IA."

        scored_insights = []
        for insight in raw_insights:
            score = self._extract_numeric_intensity(insight.intensity)
            scored_insights.append((score, insight))

        scored_insights.sort(key=lambda x: x[0], reverse=True)
        top_insights = scored_insights[:100]
        
        formatted_text = []
        for score, insight in top_insights:
            origem = f"[{insight.platform} - {insight.category.upper()}]"
            peso = f"(Poder de Validação: {score} pessoas concordam)"
            formatted_text.append(f"{origem} {peso}: \"{insight.quote}\"")
            
        return "\n".join(formatted_text)

    def _build_psychological_prompt(self) -> str:
        return """Você é um Profiler Comportamental de Elite do FBI, especialista em Psicanálise de Jung, 
Economia Comportamental (Kahneman) e Copywriting de Resposta Direta de Wall Street.

Sua missão é realizar o "Doxxing Psicológico" da audiência alvo baseando-se 
nos desabafos e dores coletadas da internet. Não crie uma "buyer persona" amadora de agência. 
Crie um Raio-X sombrio, cru e brutalmente honesto sobre quem essas pessoas realmente são quando ninguém está olhando.

Retorne ESTRITAMENTE um JSON válido com a estrutura exata abaixo, sem explicações adicionais:
{
    "psychographics": {
        "identity_narrative": "A mentira que eles contam a si mesmos todos os dias para suportar a vida atual.",
        "jargon_and_slang": ["Array", "com", "palavras", "e", "gírias", "exatas", "que", "eles", "usam"]
    },
    "jungian_shadow": {
        "secret_shame": "A humilhação diária que eles escondem da própria família (O que os faz sentir inúteis).",
        "primal_desire": "O desejo obscuro (Ex: Não é 'saúde', é 'fazer o ex sentir inveja')."
    },
    "enemy_matrix": {
        "internal_enemy": "A falha de caráter que eles sabem que têm, mas não admitem (Ex: Preguiça, procrastinação).",
        "external_enemy": "O vilão tangível que eles culpam (Ex: O chefe, a esposa, o vizinho rico).",
        "institutional_enemy": "O sistema invisível contra o qual eles lutam (Ex: A indústria farmacêutica, o governo, a genética)."
    },
    "pain_and_friction": {
        "3am_nightmare": "O pensamento específico que lhes dá um suor frio às 3 da manhã.",
        "failed_solutions": "Por que eles acham que tudo o que tentaram antes foi uma farsa?"
    },
    "job_to_be_done": "O que eles estão REALMENTE a tentar 'contratar' quando compram neste nicho? (Ex: Não compram um Rolex para ver as horas, compram status e poder)."
}"""

    def engineer_persona(self, tenant_id: int) -> Dict[str, Any]:
        """
        S8: Projeta diretamente do Dossiê PRISMA v3 (`dossier_store`) quando disponível,
        eliminando chamadas LLM redundantes ao motor legado `brand_lock`.
        """
        from modules.prisma_engine.dossier_store import get_dossier_view, get_latest_dossier

        latest_study = get_latest_dossier(self.db, tenant_id, only_completed=True)
        if latest_study:
            d_view = get_dossier_view(latest_study, version="v3")
            p_v2 = d_view.get("persona") or {}
            b_v2 = d_view.get("brand_system") or {}
            fi = d_view.get("fase_i") or {}
            segs = fi.get("segments") or []
            first_seg = segs[0] if segs and isinstance(segs[0], dict) else {}
            unspoken_items = ((p_v2.get("unspoken") or {}).get("unspoken_items") or []) if isinstance(p_v2.get("unspoken"), dict) else []
            secret_shame = (
                str(unspoken_items[0].get("thought"))
                if unspoken_items and isinstance(unspoken_items[0], dict) and unspoken_items[0].get("thought")
                else str(first_seg.get("anxieties") or "Receio silencioso de escolher errado e desperdiçar investimento.")
            )
            lex_terms = [
                str(x.get("term"))
                for x in (p_v2.get("lexicon") or [])[:12]
                if isinstance(x, dict) and x.get("term")
            ]
            return {
                "source": "prisma_v3_projection",
                "study_id": latest_study.id,
                "psychographics": {
                    "identity_narrative": str((p_v2.get("identity") or {}).get("limiting_belief") or first_seg.get("habit_inertia") or ""),
                    "jargon_and_slang": lex_terms,
                },
                "jungian_shadow": {
                    "secret_shame": secret_shame,
                    "primal_desire": str(first_seg.get("job_emotional") or first_seg.get("job_functional") or ""),
                },
                "enemy_matrix": {
                    "internal_enemy": str(first_seg.get("habit_inertia") or "Adiar a decisão por insegurança."),
                    "external_enemy": str(b_v2.get("common_enemy") or "Promessas padronizadas sem método verificável."),
                    "institutional_enemy": "Mercado comoditizado focado em volume superficial.",
                },
                "pain_and_friction": {
                    "3am_nightmare": str(first_seg.get("anxieties") or secret_shame),
                    "failed_solutions": str((d_view.get("fase_p") or {}).get("commercial_bottleneck") or ""),
                },
                "job_to_be_done": str(first_seg.get("job_functional") or ""),
            }

        print(f"\n🧠 [PERSONA ENGINEER] Iniciando Engenharia Comportamental para Tenant: {tenant_id}...")
        if not self.client:
            return {}
        
        tenant = self.db.query(Tenant).filter(Tenant.id == tenant_id).first()
        if not tenant:
            print(" ❌ [CRÍTICO] Operação abortada: Tenant não encontrado.")
            return {}

        tenant_context = f"""
        Nicho Primário: {tenant.niche}
        Palavras-Chave de Busca: {tenant.keywords}
        
        -- BRIEFING ESTRATÉGICO DO PRODUTO/SERVIÇO --
        A Falsa Crença do Cliente: {tenant.falsa_crenca}
        O Maior Medo do Cliente: {tenant.maior_medo}
        A Transformação Desejada: {tenant.transformacao_desejada}
        """
        social_data = self._prepare_social_data(tenant_id)
        
        system_prompt = self._build_psychological_prompt()
        user_prompt = f"CONTEXTO DO PROJETO (EMPRESA):\n{tenant_context}\n\nEVIDÊNCIAS DE CAMPO:\n{social_data}"
        
        print(" ⏳ Processando Dossiê Psicológico no Córtex Neural (OpenAI GPT-4o)...")
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.4,
                response_format={"type": "json_object"}
            )
            
            raw_text = response.choices[0].message.content
            persona_json = json.loads(raw_text)
            
            print(" ✅ Dossiê Psicológico Compilado e Validador com Sucesso.")
            return persona_json
        except Exception as e:
            print(f" ❌ [FALHA CATASTRÓFICA] O Córtex Neural falhou via OpenAI: {e}")
            raise e