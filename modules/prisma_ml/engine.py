"""
MARCO ZERO — Orquestrador Principal `PersonaMLEngine` (`modules/prisma_ml/engine.py`).

Integra todos os componentes científicos do Sprint S3:
1. Léxico distintivo (Monroe et al. log-odds com prior informativo de Dirichlet) + Vocabulário de Status.
2. Taxonomia emocional granular (10 emoções + intensidade) + Arco Narrativo JTBD Switch + Não-Dito.
3. Segmentação latente de Sub-Personas (`HDBSCAN` + `c-TF-IDF`) + ODI Quantitativo (Ulwick).
4. Psicometria textual Big Five & Valores de Schwartz com IC 95% via Bootstrap (`inferred=True`).
5. Banco de Voz auditável (`voice_bank`) + Distribuição empírica de Consciência (`copy_profile`).
6. Validação científica (`split_half >= 0.85`, `specificity_score >= 0.85`) e registro no `PrismaModelRegistry`.
"""
from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Sequence, Tuple

from sqlalchemy.orm import Session

from database.marco_zero_models import PrismaEvidence, PrismaModelRegistry
from modules.prisma_engine.lake import PrismaDataLake, slugify_niche

from .clustering_odi import (
    build_voice_bank_and_awareness,
    cluster_subpersonas,
    compute_persona_validation_metrics,
    compute_quantitative_odi,
    estimate_psychometrics_with_ci,
)
from .emotions import (
    analyze_corpus_emotions,
    extract_jtbd_narrative_arcs,
    mine_unspoken_thoughts,
)
from .lexicon import extract_distinctive_lexicon, extract_status_vocabulary

logger = logging.getLogger("prisma.ml.persona")

PERSONA_ML_VERSION = "prisma-persona-ml-3.0"


class PersonaMLEngine:
    """Motor unificado de Machine Learning e Antropologia Quantitativa de Persona (S3)."""

    def __init__(self, db: Optional[Session] = None, lake: Optional[PrismaDataLake] = None):
        self.db = db
        self.lake = lake or PrismaDataLake()

    def _load_out_of_niche_contrast(self, current_niche: str, max_docs: int = 80) -> List[str]:
        """Carrega amostras anonimizadas de outros nichos no Data Lake Silver para calibrar log-odds e specificity."""
        cur_slug = slugify_niche(current_niche)
        silver_root = self.lake.lake_dir / "silver"
        if not silver_root.exists():
            return []
        contrast: List[str] = []
        try:
            for child in sorted(silver_root.iterdir()):
                if not child.is_dir() or not child.name.startswith("niche="):
                    continue
                n_slug = child.name.split("niche=", 1)[-1]
                if n_slug == cur_slug:
                    continue
                sigs = self.lake.read_niche_silver(n_slug, limit=25)
                for s in sigs:
                    if s.text:
                        contrast.append(s.text)
                    if len(contrast) >= max_docs:
                        return contrast
        except Exception as exc:
            logger.debug("[PersonaMLEngine] Aviso ao ler partições de contraste: %s", exc)
        return contrast

    def analyze(
        self,
        *,
        evidences: Sequence[Any],
        briefing: Optional[Dict[str, Any]] = None,
        persist_evidence_emotions: bool = True,
        register_model_run: bool = True,
    ) -> Dict[str, Any]:
        """
        Executa a modelagem antropológica completa sobre `evidences` (`PrismaEvidence` ou dicts)
        e devolve:
        - `persona`: bloco v2 completo (`identity`, `lexicon`, `status_vocabulary`, `emotions`,
          `narrative_arc`, `unspoken`, `psychometrics`, `subpersonas`, `odi_outcomes`, `voice_bank`, `validation`).
        - `copy_profile`: perfil empírico de consciência e ganchos sugeridos para o Estúdio (B9).
        - `v1_fase_i_enrichment`: `segments`, `odi_outcomes` e `forces_of_progress` retrocompatíveis com `fase_i`.
        """
        b = briefing or {}
        niche_name = str(b.get("study_name") or "geral").strip()

        items: List[Dict[str, Any]] = []
        evidence_objs_by_code: Dict[str, PrismaEvidence] = {}

        for idx, ev in enumerate(evidences or []):
            if isinstance(ev, dict):
                code = str(ev.get("code") or f"E{idx + 1:03d}")
                items.append({
                    "code": code,
                    "text": str(ev.get("excerpt") or ev.get("text") or ""),
                    "platform": str(ev.get("platform") or "web"),
                    "territory": str(ev.get("territory") or "voz_consumidor"),
                    "evidence_type": str(ev.get("evidence_type") or "dor"),
                    "weight": int(ev.get("weight") or ev.get("engagement") or 0),
                    "licence_basis": str(ev.get("licence_basis") or "public_osint_lgpd_anonymized"),
                })
            else:
                code = str(getattr(ev, "code", None) or f"E{idx + 1:03d}")
                evidence_objs_by_code[code] = ev
                items.append({
                    "code": code,
                    "text": str(getattr(ev, "excerpt", "") or ""),
                    "platform": str(getattr(ev, "platform", "web") or "web"),
                    "territory": str(getattr(ev, "territory", "voz_consumidor") or "voz_consumidor"),
                    "evidence_type": str(getattr(ev, "evidence_type", "dor") or "dor"),
                    "weight": int(getattr(ev, "weight", 0) or 0),
                    "licence_basis": str(getattr(ev, "licence_basis", None) or "public_osint_lgpd_anonymized"),
                })

        contrast_texts = self._load_out_of_niche_contrast(niche_name)

        # 1. Léxico Distintivo (Monroe et al.) & Vocabulário de Status
        lexicon = extract_distinctive_lexicon(items, contrast_texts=contrast_texts, top_k=24)
        status_vocab = extract_status_vocabulary(items)

        # 2. Emoções Granulares, Arco JTBD Switch & Pensamentos Não-Ditos
        emotions_summary, per_evidence_emotions = analyze_corpus_emotions(items)
        narrative_arc = extract_jtbd_narrative_arcs(items)
        unspoken = mine_unspoken_thoughts(items)

        if persist_evidence_emotions and evidence_objs_by_code:
            for code, emo_payload in per_evidence_emotions.items():
                ev_obj = evidence_objs_by_code.get(code)
                if ev_obj is not None:
                    ev_obj.emotion_json = emo_payload

        # 3. Sub-Personas (HDBSCAN + c-TF-IDF) & ODI Quantitativo (Ulwick)
        clustering = cluster_subpersonas(items, briefing=b)
        subpersonas = clustering["segments"]
        odi_outcomes = compute_quantitative_odi(items, subpersonas, briefing=b)

        # 4. Psicometria Textual com IC 95% (Bootstrap)
        psychometrics = estimate_psychometrics_with_ci(items, n_bootstrap=200)

        # 5. Banco de Voz Auditável & Distribuição Empírica de Consciência (B9)
        voice_bank, awareness_profile = build_voice_bank_and_awareness(items, lexicon, max_quotes=60)

        # 6. Validação Científica (`split_half` & `specificity_score`)
        validation = compute_persona_validation_metrics(
            items,
            lexicon,
            extra_contrast_corpora=contrast_texts[:10] if contrast_texts else None,
        )

        # 7. Identidade Sintética Antropológica (para alimentar Meu Negócio, Estúdio e Dossiê)
        dom_seg = subpersonas[0] if subpersonas else {}
        top_lex_words = [x["term"] for x in lexicon[:8]]
        daily_symptoms = self._synthesize_daily_symptoms(dom_seg, emotions_summary, lexicon)
        false_belief = self._synthesize_false_belief(unspoken, dom_seg, b)
        buyer_role, demographics = self._infer_role_and_demographics(items, b, dom_seg)

        if isinstance(psychometrics, dict):
            psychometrics = {
                **psychometrics,
                "deprecated_for_commercial_diagnosis": True,
                "epistemic_level": "E4_hypothesis",
                "notice": (
                    "Big Five inferido de comentários foi rebaixado na metodologia PRISMA 2.0 "
                    "e não é utilizado como fundamento de segmentação ou decisão comercial."
                ),
            }

        identity = {
            "dominant_archetype_label": dom_seg.get("segment_name") or f"Decisor em {niche_name}",
            "target_buyer_role": buyer_role,
            "demographics_inferred": demographics,
            "daily_symptoms": daily_symptoms,
            "limiting_belief": false_belief,
            "core_pain": dom_seg.get("anxieties") or "",
            "core_desire": (odi_outcomes[0]["outcome"] if odi_outcomes else dom_seg.get("job_functional") or ""),
            "primary_objection": dom_seg.get("habit_inertia") or str(b.get("main_objection_from_clients") or ""),
            "temperament": psychometrics["temperament_summary"],
            "distinctive_terms_preview": top_lex_words,
        }

        persona_v2 = {
            "model_version": PERSONA_ML_VERSION,
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "identity": identity,
            "lexicon": lexicon,
            "status_vocabulary": status_vocab,
            "emotions": emotions_summary,
            "narrative_arc": narrative_arc,
            "unspoken": unspoken,
            "psychometrics": psychometrics,
            "clustering_meta": {
                "method": clustering["method"],
                "n_clusters": clustering["n_clusters"],
                "silhouette_score": clustering["silhouette_score"],
                "bootstrap_stability": clustering["bootstrap_stability"],
            },
            "subpersonas": subpersonas,
            "odi_outcomes": odi_outcomes,
            "voice_bank": voice_bank,
            "validation": validation,
        }

        copy_profile_v2 = {
            "awareness": awareness_profile,
            "dominant_emotions": emotions_summary.get("dominant_triad", []),
            "lexical_triggers": top_lex_words,
            "authority_posture": status_vocab.get("recommended_authority_posture", ""),
            "recommended_hooks_from_lexicon": self._build_lexicon_hooks(niche_name, top_lex_words, dom_seg, odi_outcomes),
        }

        forces_of_progress = {
            "push": dom_seg.get("anxieties") or daily_symptoms,
            "pull": (odi_outcomes[0]["outcome"] if odi_outcomes else dom_seg.get("job_functional") or ""),
            "anxiety": false_belief,
            "habit": dom_seg.get("habit_inertia") or "Manter soluções paliativas conhecidas por receio de errar na troca.",
        }

        if register_model_run and self.db is not None:
            self._register_model_metrics(niche_name, validation, clustering)

        return {
            "persona": persona_v2,
            "copy_profile": copy_profile_v2,
            "v1_fase_i_enrichment": {
                "segments": subpersonas,
                "odi_outcomes": odi_outcomes,
                "forces_of_progress": forces_of_progress,
            },
        }

    @staticmethod
    def _synthesize_daily_symptoms(
        dom_seg: Dict[str, Any],
        emotions_summary: Dict[str, Any],
        lexicon: Sequence[Dict[str, Any]],
    ) -> str:
        triad = ", ".join(emotions_summary.get("dominant_triad") or ["frustração", "ansiedade"])
        terms = ", ".join(f"'{x['term']}'" for x in lexicon[:4]) if lexicon else "alternativas genéricas"
        trig = dom_seg.get("trigger_event") or "Acúmulo de tentativas frustradas no dia a dia"
        return f"{trig} — marcado por {triad} recorrente ao lidar com {terms}."

    @staticmethod
    def _synthesize_false_belief(
        unspoken: Dict[str, Any],
        dom_seg: Dict[str, Any],
        briefing: Dict[str, Any],
    ) -> str:
        contradictions = unspoken.get("contradictions") or []
        if contradictions:
            return str(contradictions[0].get("latent_truth") or "")[:260]
        unspoken_items = unspoken.get("unspoken_items") or []
        if unspoken_items:
            return str(unspoken_items[0].get("thought") or "")[:260]
        return str(dom_seg.get("habit_inertia") or briefing.get("main_objection_from_clients") or "")[:260]

    @staticmethod
    def _infer_role_and_demographics(
        items: Sequence[Dict[str, Any]],
        briefing: Dict[str, Any],
        dom_seg: Dict[str, Any],
    ) -> Tuple[str, str]:
        declared_profile = str(briefing.get("desired_audience_profile") or "").strip()
        b_type = str(briefing.get("business_type") or "").lower()
        target_mkt = str(briefing.get("target_market_type") or "B2C").upper()
        corpus_low = " ".join(str(it.get("text") or "").lower() for it in items[:40])

        if target_mkt == "B2B" or any(w in corpus_low for w in ("escritório", "clínica", "empresa", "sócios", "cnpj", "equipe", "faturamento")) or "b2b" in b_type:
            role = "Titulares, Sócios e Decisores Operacionais de Negócios de Serviço/Especialidade"
            demo = declared_profile or "28 a 55 anos, profissionais liberais ou gestores com operação ativa e aversão a soluções amadoras"
        elif "saude" in b_type or any(w in corpus_low for w in ("paciente", "médico", "cirurgia", "consulta", "exame", "procedimento", "dor")):
            role = "Pacientes Particulares Criteriosos em Decisão de Tratamento Especializado"
            demo = declared_profile or "30 a 60 anos, público economicamente ativo que prioriza segurança clínica, naturalidade e acompanhamento médico"
        else:
            role = dom_seg.get("segment_name") or "Compradores Ativos Comparando Critérios de Confiança"
            demo = declared_profile or "25 a 50 anos, consumidores digitalmente ativos pesquisando provas reais antes da compra"
        return role[:180], demo[:220]

    @staticmethod
    def _build_lexicon_hooks(
        niche_name: str,
        top_terms: Sequence[str],
        dom_seg: Dict[str, Any],
        odi_outcomes: Sequence[Dict[str, Any]],
    ) -> List[Dict[str, str]]:
        t1 = top_terms[0] if len(top_terms) >= 1 else niche_name
        t2 = top_terms[1] if len(top_terms) >= 2 else "o método tradicional"
        t3 = top_terms[2] if len(top_terms) >= 3 else "resultado previsível"
        top_outcome = odi_outcomes[0]["outcome"] if odi_outcomes else f"resolver {t1} com segurança"

        return [
            {
                "hook": f"O que ninguém te explica com honestidade sobre {t1} (e por que {t2} trava tanta gente)",
                "lexical_anchor": t1,
                "awareness_target": "problem_aware",
            },
            {
                "hook": f"Antes de decidir sobre {t1}, faça este teste de critério para não cair na armadilha de {t2}",
                "lexical_anchor": t2,
                "awareness_target": "solution_aware",
            },
            {
                "hook": f"Como estruturamos {t3} na prática para {top_outcome[:90].lower()}",
                "lexical_anchor": t3,
                "awareness_target": "product_aware",
            },
        ]

    def _register_model_metrics(
        self,
        niche_name: str,
        validation: Dict[str, Any],
        clustering: Dict[str, Any],
    ) -> None:
        if self.db is None:
            return
        try:
            row = PrismaModelRegistry(
                name="persona_anthropological_ml",
                version=PERSONA_ML_VERSION,
                niche=niche_name[:120],
                metrics_json={
                    "split_half": validation.get("split_half"),
                    "specificity_score": validation.get("specificity_score"),
                    "sample_size": validation.get("sample_size"),
                    "n_clusters": clustering.get("n_clusters"),
                    "silhouette_score": clustering.get("silhouette_score"),
                    "bootstrap_stability": clustering.get("bootstrap_stability"),
                },
                artifact_path="modules/prisma_ml/engine.py",
                is_active=True,
            )
            self.db.add(row)
            self.db.flush()
        except Exception as exc:
            logger.debug("[PersonaMLEngine] Não foi possível registrar execução em PrismaModelRegistry: %s", exc)
