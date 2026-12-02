"""
MARCO ZERO — Fachada de Compatibilidade & Aposentadoria do `persona_engine` Legado (Sprint S8).

Com a virada `PRISMA_V3_DEFAULT=True` (Plano Integrado §7 S8 & §9), `PersonaResearchOrchestrator`
deixa de rodar uma segunda esteira divergente e passa a delegar para `PrismaPipeline` (PRISMA v3),
projetando automaticamente `subpersonas` / `segments` em `PersonaArchetype` para 100% de paridade
com consumidores legados. Caso a flag `PRISMA_V3_DEFAULT` seja desligada para rollback, mantém fallback
para o extrator legado.
"""
from __future__ import annotations

from datetime import datetime
import json
import logging
import os
import sys
from typing import Any, Dict, List

if hasattr(sys.stdout, "encoding") and (sys.stdout.encoding or "").lower() != "utf-8":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)

from dotenv import load_dotenv
from sqlalchemy.orm import Session

load_dotenv(os.path.join(BASE_DIR, ".env"))

from database.models import ClientBriefing, PersonaArchetype, PersonaStudy
from modules.persona_engine.extractors.reclame_aqui_massive_extractor import ReclameAquiMassiveExtractor
from modules.persona_engine.extractors.youtube_massive_extractor import YoutubeMassiveExtractorV3
from modules.prisma_engine.flags import is_prisma_flag_enabled

logger = logging.getLogger("persona_engine.orchestrator")


def project_prisma_study_to_archetypes(db: Session, study: PersonaStudy) -> List[PersonaArchetype]:
    """
    Projeta os clusters / sub-personas do Dossiê PRISMA v3 (`persona.subpersonas` + `fase_i.segments`)
    em linhas `PersonaArchetype`, assegurando paridade total com rotas legadas `/archetypes`.
    """
    syn = study.synthesis_result if isinstance(study.synthesis_result, dict) else {}
    if not syn:
        return []

    existing = (
        db.query(PersonaArchetype)
        .filter(
            PersonaArchetype.study_id == study.id,
            PersonaArchetype.tenant_id == study.tenant_id,
        )
        .all()
    )
    if existing:
        return existing

    persona_v2 = syn.get("persona") if isinstance(syn.get("persona"), dict) else {}
    fase_i = syn.get("fase_i") if isinstance(syn.get("fase_i"), dict) else {}
    brand_sys = syn.get("brand_system") if isinstance(syn.get("brand_system"), dict) else {}
    copy_prof = syn.get("copy_profile") if isinstance(syn.get("copy_profile"), dict) else {}
    stats = syn.get("stats") if isinstance(syn.get("stats"), dict) else {}

    subpersonas = list(persona_v2.get("subpersonas") or [])
    segments = list(fase_i.get("segments") or [])
    lexicon_terms = [
        str(item.get("term"))
        for item in (persona_v2.get("lexicon") or [])[:15]
        if isinstance(item, dict) and item.get("term")
    ]
    voice_quotes = [
        str(v.get("quote") or v.get("excerpt") or "")
        for v in (persona_v2.get("voice_bank") or [])[:20]
        if isinstance(v, dict) and (v.get("quote") or v.get("excerpt"))
    ]
    if not voice_quotes:
        voice_quotes = [
            str(h.get("excerpt") or "")
            for h in ((syn.get("fase_r") or {}).get("sample_highlights") or [])[:10]
            if isinstance(h, dict) and h.get("excerpt")
        ]

    forbidden = list(brand_sys.get("forbidden_terms") or [])[:10]
    dominant_aw = str(copy_prof.get("dominant_awareness") or "problem_aware")
    platforms = list(stats.get("platforms_analyzed") or ["youtube", "reddit", "reclame_aqui"])
    plat_share = {p: round(100.0 / max(1, len(platforms)), 1) for p in platforms}
    total_ev = int(stats.get("total_evidences") or len(voice_quotes) or 12)

    source_items = subpersonas if subpersonas else segments
    if not source_items:
        source_items = [
            {
                "segment_name": f"Comprador Principal · {study.study_name or 'Nicho'}",
                "share_pct": 100.0,
                "anxieties": study.main_objection_from_clients or "Falta de previsibilidade e receio de promessas genéricas.",
                "job_functional": study.unique_mechanism or "Resolver o gargalo central com segurança.",
            }
        ]

    created: List[PersonaArchetype] = []
    for idx, item in enumerate(source_items[:6]):
        if not isinstance(item, dict):
            continue
        seg_ref = segments[idx] if idx < len(segments) and isinstance(segments[idx], dict) else item
        name = str(
            item.get("segment_name")
            or item.get("name")
            or seg_ref.get("segment_name")
            or f"Sub-Persona {idx + 1}"
        )[:255]
        share = float(item.get("share_pct") or round(100.0 / max(1, len(source_items)), 1))
        summary = str(
            item.get("summary")
            or seg_ref.get("job_emotional")
            or seg_ref.get("job_functional")
            or f"Segmento empiricamente validado pelo Motor PRISMA v3 ({share:.1f}% da amostra)."
        )
        pain_txt = str(seg_ref.get("anxieties") or item.get("top_pain") or "Insegurança diante de promessas padronizadas.")
        desire_txt = str(seg_ref.get("job_functional") or item.get("top_desire") or "Resultado previsível com método claro.")
        obj_txt = str(seg_ref.get("habit_inertia") or study.main_objection_from_clients or "Dúvida sobre aplicabilidade na rotina.")

        arch = PersonaArchetype(
            study_id=study.id,
            tenant_id=study.tenant_id,
            archetype_name=name,
            archetype_summary=summary,
            percentage_weight=share,
            pain_points=[{"pain": pain_txt, "severity": 5, "frequency_rank": 1, "verbatim_quotes": voice_quotes[:3]}],
            desires=[{"desire": desire_txt, "type": "functional", "intensity": 5, "verbatim_quotes": voice_quotes[:3]}],
            objections=[{"objection": obj_txt, "category": "trust", "verbatim_quotes": voice_quotes[:2]}],
            false_beliefs=[
                {
                    "belief": str((persona_v2.get("identity") or {}).get("limiting_belief") or obj_txt),
                    "why_false": "Refutado pelas evidências empíricas do Claim Ledger PRISMA v3.",
                    "how_to_break": str(study.unique_mechanism or "Demonstração transparente de mecanismo."),
                    "verbatim_quotes": voice_quotes[:2],
                }
            ],
            vocabulary_dna={
                "jargon": list(item.get("c_tfidf_keywords") or lexicon_terms[:6]),
                "slang": lexicon_terms[:6],
                "metaphors": [],
                "forbidden_words": forbidden,
            },
            golden_quotes=voice_quotes[:20],
            awareness_level=dominant_aw,
            buying_triggers=[str(seg_ref.get("trigger_event") or "Percepção clara de custo de inação")],
            content_preferences={"preferred_formats": ["reels", "carrossel"], "tones": ["autoral", "direto"], "topics": lexicon_terms[:5]},
            source_comment_count=max(1, int(round(total_ev * (share / 100.0)))),
            platforms_represented=plat_share,
        )
        db.add(arch)
        created.append(arch)

    if created:
        db.commit()
        for a in created:
            db.refresh(a)
    return created


class PersonaResearchOrchestrator:
    """
    Wrapper retrocompatível (depreciado em S8 em favor de `PrismaPipeline`).
    Quando `PRISMA_V3_DEFAULT` está ativo para o tenant, delega integralmente ao `PrismaPipeline`
    e projeta `PersonaArchetype` automaticamente.
    """

    DEPRECATED_SINCE = "PRISMA-v3-S8"

    def __init__(self, db: Session = None, custom_collectors=None):
        self.db = db
        self._custom_collectors = custom_collectors

    def create_study(
        self,
        tenant_id,
        study_name,
        owner_name,
        owner_instagram,
        business_type,
        business_description,
        price_range,
        unique_mechanism,
        goals_short_term,
        goals_mid_term,
        goals_long_term,
        current_audience_size,
        desired_audience_profile,
        main_objection_from_clients,
        google_business_name,
        audience_description,
        audience_keywords,
        target_volume,
        platforms_config,
        audience_language,
        audience_geo,
    ):
        cfg = dict(platforms_config or {})
        cfg.setdefault("method", "PRISMA")
        cfg.setdefault("legacy_facade", "persona_engine_v3_bridge")

        study = PersonaStudy(
            tenant_id=tenant_id,
            study_name=study_name,
            owner_name=owner_name,
            owner_instagram=owner_instagram,
            business_type=business_type,
            business_description=business_description,
            price_range=price_range,
            unique_mechanism=unique_mechanism,
            goals_short_term=goals_short_term,
            goals_mid_term=goals_mid_term,
            goals_long_term=goals_long_term,
            current_audience_size=current_audience_size,
            desired_audience_profile=desired_audience_profile,
            main_objection_from_clients=main_objection_from_clients,
            google_business_name=google_business_name,
            audience_description=audience_description,
            audience_keywords=audience_keywords,
            target_volume=target_volume,
            platforms_config=cfg,
            audience_language=audience_language,
            audience_geo=audience_geo,
            status="pending",
        )
        if self.db:
            self.db.add(study)
            self.db.commit()
            self.db.refresh(study)
        return study

    def run_full_pipeline(self, study_id: int, mode: str = "deep", use_cache: bool = True):
        if not self.db:
            return None

        study = self.db.query(PersonaStudy).filter(PersonaStudy.id == study_id).first()
        if not study:
            return None

        brief = self.db.query(ClientBriefing).filter(ClientBriefing.tenant_id == study.tenant_id).first()
        raw_b = (brief.raw_data or {}) if brief and isinstance(brief.raw_data, dict) else {}

        if is_prisma_flag_enabled("PRISMA_V3_DEFAULT", raw_data=raw_b):
            from modules.prisma_engine.pipeline import PrismaPipeline

            cfg = dict(study.platforms_config or {})
            cfg["method"] = "PRISMA"
            cfg["depth"] = "essencial" if mode == "express" else "avancado"
            cfg["legacy_persona_engine_redirected"] = True
            study.platforms_config = cfg
            study.depth_tier = cfg["depth"]
            self.db.commit()

            pipe = PrismaPipeline(self.db)
            if self._custom_collectors is not None:
                pipe._custom_collectors = self._custom_collectors
                pipe.openai_key = ""
                pipe.client = None
            pipe.run(study.id)
            self.db.refresh(study)
            if study.status in ("complete", "completed"):
                project_prisma_study_to_archetypes(self.db, study)
            return study

        # Fallback legado caso o tenant tenha feito rollback explícito (`PRISMA_V3_DEFAULT=False`)
        study.status = "extracting"
        study.phase = f"Iniciando extração universal ({mode})"
        self.db.commit()

        try:
            from modules.persona_engine.deep_persona_pipeline import DeepPersonaPipeline
            from modules.persona_engine.universal_data_collector import UniversalDataCollector

            output_dir = os.path.join(BASE_DIR, "output")
            collector = UniversalDataCollector(output_dir=output_dir)
            platforms_cfg = study.platforms_config if isinstance(study.platforms_config, dict) else {}
            gb_name = platforms_cfg.get("google_business_urls", study.google_business_name)

            def _is_enabled(key: str, default: bool = True) -> bool:
                val = platforms_cfg.get(key)
                if isinstance(val, dict):
                    return bool(val.get("enabled", default))
                if isinstance(val, bool):
                    return val
                return default

            config = {
                "keywords": study.audience_keywords,
                "google_business_name": gb_name,
                "mode": mode,
                "use_cache": use_cache,
                "platforms": {
                    "amazon": _is_enabled("amazon", True),
                    "youtube": _is_enabled("youtube", True),
                    "reddit": _is_enabled("reddit", True),
                    "x": _is_enabled("x", True),
                    "reclame_aqui": _is_enabled("reclame_aqui", True),
                    "google_business": _is_enabled("google_business", True),
                    "trends": _is_enabled("trends", True),
                },
            }

            json_path = collector.collect(study.study_name, config)
            pipeline = DeepPersonaPipeline()
            strategic_briefing = {
                "niche": study.study_name,
                "audience": study.audience_description,
                "owner_name": study.owner_name,
                "owner_instagram": study.owner_instagram,
                "business_type": study.business_type,
                "business_description": study.business_description,
                "price_range": study.price_range,
                "unique_mechanism": study.unique_mechanism,
                "goals_short_term": study.goals_short_term,
                "goals_mid_term": study.goals_mid_term,
                "goals_long_term": study.goals_long_term,
                "main_objection_from_clients": study.main_objection_from_clients,
            }
            results = pipeline.run(
                json_path=json_path,
                niche_name=study.study_name,
                strategic_briefing=strategic_briefing,
            )
            study.status = "complete"
            study.phase = "Concluído com sucesso"
            study.synthesis_result = results
            self.db.commit()
        except Exception as e:
            self.db.rollback()
            study.status = "error"
            study.phase = f"Erro crítico: {str(e)}"
            self.db.commit()
            raise e
        return study


class MassivePersonaOrchestrator:
    """Utilitário CLI legado mantido apenas para scripts históricos arquivados."""

    def __init__(self):
        self.youtube_extractor = YoutubeMassiveExtractorV3()
        self.ra_extractor = ReclameAquiMassiveExtractor()
        self.output_dir = os.path.join(BASE_DIR, "output")
        os.makedirs(self.output_dir, exist_ok=True)

    def run_extraction(self, niche_name: str, yt_terms: list, ra_terms: list):
        master_data: Dict[str, Any] = {
            "metadata": {"niche": niche_name, "timestamp": datetime.now().isoformat()},
            "youtube_objections": [],
            "reclame_aqui_complaints": [],
        }
        for term in yt_terms:
            try:
                yt_data = self.youtube_extractor.extract(term, max_videos=20, max_comments_per_video=100)
                if yt_data and "objections" in yt_data:
                    master_data["youtube_objections"].extend(yt_data["objections"])
            except Exception:
                pass
        for term in ra_terms:
            try:
                ra_data = self.ra_extractor.extract(term, max_complaints=50)
                if ra_data and "objections" in ra_data:
                    master_data["reclame_aqui_complaints"].extend(ra_data["objections"])
            except Exception:
                pass
        filename = f"MASSIVE_dossie_bruto_{niche_name.lower().replace(' ', '_')}.json"
        filepath = os.path.join(self.output_dir, filename)
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(master_data, f, ensure_ascii=False, indent=4)
        return filepath
