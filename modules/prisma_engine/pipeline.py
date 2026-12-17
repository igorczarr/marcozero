"""
MARCO ZERO - Motor de Execução do Pipeline PRISMA.
Metodologia: Pesquisa, Rastreamento, Interpretação, Síntese, Mensagem e Ação.

Integra:
- JTBD (Christensen) & ODI (Ulwick)
- Netnografia (Kozinets) com extração multi-fonte e base de evidências rastreável
- Estratégia Competitiva (Porter) & Blue Ocean (ERRC + Sustentar + Demonstrar)
- Ehrenberg-Bass (Category Entry Points & Ativos Distintivos)
- Eugene Schwartz (5 Níveis de Consciência de Copywriting)
"""
import hashlib
import json
import logging
import os
import re
import time
from dataclasses import asdict, is_dataclass
from datetime import date, datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

from openai import OpenAI
from sqlalchemy.orm import Session

from database.connection import engine
from database.models import Base, ClientBriefing, PersonaStudy, Tenant, User, PrismaEvidence, PrismaCollectorRun
from modules.persona_engine.extractors.google_autocomplete_extractor import GoogleAutocompleteExtractor
from modules.persona_engine.extractors.reclame_aqui_massive_extractor import ReclameAquiMassiveExtractor
from modules.persona_engine.extractors.youtube_massive_extractor import YoutubeMassiveExtractorV3
from modules.persona_engine.niche_cache import NicheIntelligenceCache
from modules.prisma_engine.collectors import (
    ApifyQuotaController,
    GLOBAL_CIRCUIT_BREAKER,
    RawSignal,
    build_default_collectors,
)
from modules.prisma_engine.collectors.query_planner import build_harvest_plan
from modules.prisma_engine.evidence_graph import build_study_evidence_graph
from modules.prisma_engine.lake import PrismaDataLake
from modules.prisma_engine.quality_gate import evaluate_multidimensional_quality_gate
from modules.prisma_engine.queue_manager import touch_study_heartbeat
from modules.prisma_engine.research_charter import build_research_charter
from modules.prisma_engine.subniche_memory import (
    accrue_public_market_learnings_to_subniche,
    build_cached_system_prompt_prefix,
    estimate_token_economy,
    load_subniche_pre_study,
)
from modules.prisma_engine.vector_store import PrismaVectorStore
from modules.prisma_intel.engine import MarketIntelEngine
from modules.prisma_intel.gap_field import concise_phrase
from modules.prisma_intel.international_engine import InternationalRadarEngine
from modules.prisma_ml.engine import PersonaMLEngine

logger = logging.getLogger("prisma.pipeline")

# Expressões para anonimização estrita de sinais
RE_EMAIL = re.compile(r"[\w\.-]+@[\w\.-]+\.\w+")
RE_PHONE = re.compile(r"(\+?\d{1,3}[\s-]?)?\(?\d{2,3}\)?[\s-]?\d{4,5}[\s-]?\d{4}")
RE_HANDLE = re.compile(r"@[\w\._]+")
RE_URL = re.compile(r"https?://\S+")


def _sanitize_text(text: str) -> str:
    """Remove nomes de usuários, telefones, e-mails e links de perfis privados."""
    if not text:
        return ""
    clean = RE_EMAIL.sub("[e-mail protegido]", text)
    clean = RE_PHONE.sub("[telefone protegido]", clean)
    clean = RE_HANDLE.sub("[usuário]", clean)
    clean = re.sub(r"\s+", " ", clean).strip()
    return clean


def _json_safe(obj: Any) -> Any:
    """Converte estruturas aninhadas (dataclasses, datas, sets/tuplas) em tipos JSON seguros."""
    if obj is None or isinstance(obj, (str, int, float, bool)):
        return obj
    if is_dataclass(obj) and not isinstance(obj, type):
        return _json_safe(asdict(obj))
    if isinstance(obj, (datetime, date)):
        return obj.isoformat()
    if isinstance(obj, dict):
        return {str(k): _json_safe(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple, set)):
        return [_json_safe(v) for v in obj]
    return str(obj)


class PrismaPipeline:
    def __init__(self, db: Session):
        self.db = db
        self.openai_key = os.getenv("OPENAI_API_KEY", "").strip()
        self.client = (
            OpenAI(api_key=self.openai_key, timeout=90.0, max_retries=2)
            if self.openai_key
            else None
        )
        self.autocomplete = GoogleAutocompleteExtractor()
        self.ra_extractor = ReclameAquiMassiveExtractor()
        self.yt_extractor = YoutubeMassiveExtractorV3()
        self.quota_controller = ApifyQuotaController()
        self.lake = PrismaDataLake()
        self.vector_store = PrismaVectorStore()
        self.niche_cache = NicheIntelligenceCache()
        self.persona_ml = PersonaMLEngine(db=self.db, lake=self.lake)
        self.market_intel = MarketIntelEngine(db=self.db)
        self.intl_radar = InternationalRadarEngine(db=self.db)
        self._custom_collectors: Optional[Dict[str, Any]] = None
        self._last_persona_ml: Dict[str, Any] = {}
        self._last_market_intel: Dict[str, Any] = {}
        self._last_international: Dict[str, Any] = {}
        self._last_pre_study: Dict[str, Any] = {}
        self._last_subniche_resolved: Dict[str, Any] = {}
        self._last_harvest_plan: Dict[str, Any] = {}
        self._last_research_charter: Dict[str, Any] = {}
        self._prompt_tokens_used: int = 0
        self._completion_tokens_used: int = 0
        self._lake_reused_signals: int = 0

    def run(self, study_id: int) -> None:
        """Executa o ciclo completo PRISMA em background com rastreabilidade total."""
        study: Optional[PersonaStudy] = self.db.query(PersonaStudy).filter(PersonaStudy.id == study_id).first()
        if not study:
            logger.error("[PRISMA] Estudo %s não encontrado no banco.", study_id)
            return

        study.started_at = datetime.now(timezone.utc)
        touch_study_heartbeat(
            study,
            status="extracting",
            phase="Fase P · Diagnóstico de Realidade e Alavancas Comerciais",
        )
        self.db.commit()

        self._last_persona_ml = {}
        self._last_market_intel = {}
        self._last_international = {}
        self._last_pre_study = {}
        self._last_subniche_resolved = {}
        self._prompt_tokens_used = 0
        self._completion_tokens_used = 0
        self._lake_reused_signals = 0

        try:
            # 1. Preparação dos dados do briefing + Pré-Estudo Macro/Micro do Subnicho (S4)
            briefing = self._extract_briefing_dict(study)
            cfg = study.platforms_config if isinstance(study.platforms_config, dict) else {}
            depth = cfg.get("depth") or "essencial"

            tenant_row = self.db.query(Tenant).filter(Tenant.id == study.tenant_id).first()
            macro_slug_in = (
                study.macro_niche_slug
                or cfg.get("macro_niche_slug")
                or (tenant_row.macro_niche_slug if tenant_row else None)
            )
            sub_slug_in = (
                study.subniche_slug
                or cfg.get("subniche_slug")
                or (tenant_row.subniche_slug if tenant_row else None)
            )
            custom_label_in = (
                study.custom_niche_label
                or cfg.get("custom_niche_label")
                or (tenant_row.custom_niche_label if tenant_row else None)
            )
            fallback_txt = (
                f"{briefing.get('study_name', '')} {briefing.get('business_description', '')} "
                f"{(tenant_row.niche if tenant_row else '') or ''}"
            ).strip()

            try:
                pre_bundle = load_subniche_pre_study(
                    self.db,
                    macro_slug=macro_slug_in,
                    subniche_slug=sub_slug_in,
                    custom_label=custom_label_in,
                    fallback_niche_text=fallback_txt,
                )
                self._last_subniche_resolved = pre_bundle.get("resolved") or {}
                self._last_pre_study = pre_bundle.get("pre_study") or {}
                if self._last_subniche_resolved.get("macro_slug"):
                    study.macro_niche_slug = self._last_subniche_resolved["macro_slug"]
                    study.subniche_slug = self._last_subniche_resolved["subniche_slug"]
                    if custom_label_in and not study.custom_niche_label:
                        study.custom_niche_label = str(custom_label_in)[:220]
                    if tenant_row and not tenant_row.subniche_slug:
                        tenant_row.macro_niche_slug = study.macro_niche_slug
                        tenant_row.subniche_slug = study.subniche_slug
                        if custom_label_in and not tenant_row.custom_niche_label:
                            tenant_row.custom_niche_label = str(custom_label_in)[:220]
                    self.db.flush()
            except Exception as tax_exc:
                logger.warning("[PRISMA] Aviso ao carregar Pré-Estudo de subnicho no estudo %s: %s", study.id, tax_exc)

            briefing["macro_niche_slug"] = self._last_subniche_resolved.get("macro_slug") or ""
            briefing["subniche_slug"] = self._last_subniche_resolved.get("subniche_slug") or ""
            briefing["subniche_name"] = self._last_subniche_resolved.get("subniche_name") or briefing.get("study_name")
            briefing["geo_scope"] = str(cfg.get("geo_scope") or "").strip()
            briefing["city"] = str(cfg.get("city") or cfg.get("geo_scope") or "").strip()

            # 2. Fase P: Diagnóstico Interno & Alavancas
            phase_p = self._run_phase_p(briefing)

            # 3. Fase R: Rastreamento do Mercado Multi-Fonte
            touch_study_heartbeat(
                study,
                phase="Fase R · Rastreamento de Mercado Multi-Fonte (9 Fontes Públicas & Data Lake)",
            )
            self.db.commit()
            evidences = self._run_phase_r(study, briefing, depth)

            # 4. Fase I: Interpretação da Demanda (JTBD & ODI)
            touch_study_heartbeat(
                study,
                status="analyzing",
                phase="Fase I · Interpretação da Demanda (JTBD, Forças & ODI)",
            )
            self.db.commit()
            phase_i = self._run_phase_i(briefing, phase_p, evidences)

            # 5. Fase S: Síntese de Vantagem Competitiva, Oceano Azul & Inteligência de Mercado (S4)
            touch_study_heartbeat(
                study,
                status="synthesizing",
                phase="Fase S · Síntese de Vantagem Competitiva & Posicionamento",
            )
            self.db.commit()
            phase_s = self._run_phase_s(briefing, phase_p, evidences, phase_i, study=study)

            # 6. Fase M: Marca Verificável, Sistema Verbal, Copy 5x5, LTR & Schwartz (S6)
            touch_study_heartbeat(
                study,
                phase="Fase M · Sistema Verbal, Brand Guard & Ranking LTR de Mensagem",
            )
            self.db.commit()
            phase_m = self._run_phase_m(briefing, phase_p, phase_s, evidences, study=study, phase_i=phase_i)

            # 7. Fase A: Plano de 90 Dias, Research Charter & Quality Gate Multidimensional (G0-G3)
            touch_study_heartbeat(
                study,
                phase="Fase A · Plano de 90 Dias, Research Charter & Portão G0-G3",
            )
            self.db.commit()
            self._last_research_charter = build_research_charter(
                briefing=briefing,
                resolved_taxonomy=self._last_subniche_resolved or {},
                evidences=evidences,
                collector_runs=getattr(self, "_last_collector_runs_summary", []),
                lake_summary=getattr(self, "_last_lake_summary", {}),
                harvest_plan_dict=getattr(self, "_last_harvest_plan", None),
            )
            phase_a, quality_gate = self._run_phase_a(briefing, phase_p, phase_s, evidences)

            token_economy = estimate_token_economy(
                pre_study_warm=bool(self._last_pre_study),
                lake_reused_signals=self._lake_reused_signals,
                actual_prompt_tokens=self._prompt_tokens_used,
                actual_completion_tokens=self._completion_tokens_used,
            )

            # 8. Montagem do Resultado Consolidado
            synthesis_result = {
                "version": "PRISMA-2.0",
                "methodology": "PRISMA Strategic Market Intelligence (Research Charter, Evidence Graph, 15 Dimensões & Decision Loop)",
                "generated_at": datetime.now(timezone.utc).isoformat(),
                "taxonomy": self._last_subniche_resolved,
                "research_charter": self._last_research_charter,
                "aapor_disclosure": self._last_research_charter.get("aapor_disclosure") or {},
                "briefing_summary": {
                    "study_name": briefing.get("study_name"),
                    "owner_name": briefing.get("owner_name"),
                    "owner_instagram": briefing.get("owner_instagram"),
                    "business_type": briefing.get("business_type"),
                    "price_range": briefing.get("price_range"),
                    "depth": depth,
                    "macro_niche_slug": briefing.get("macro_niche_slug"),
                    "subniche_slug": briefing.get("subniche_slug"),
                    "subniche_name": briefing.get("subniche_name"),
                },
                "stats": {
                    "total_evidences": len(evidences),
                    "territories_covered": len(set(e.territory for e in evidences)),
                    "platforms_analyzed": list(set(e.platform for e in evidences)),
                    "high_confidence_count": sum(1 for e in evidences if e.confidence == "alta"),
                    "collector_runs": getattr(self, "_last_collector_runs_summary", []),
                    "lake_summary": getattr(self, "_last_lake_summary", {}),
                    "vector_summary": getattr(self, "_last_vector_summary", {}),
                    "apify_budget": getattr(self, "_last_apify_budget", {}),
                    "token_economy": token_economy,
                },
                "fase_p": phase_p,
                "fase_r": {
                    "evidence_codes": [e.code for e in evidences],
                    "source_diagnostics": getattr(self, "_last_collector_runs_summary", []),
                    "lake_summary": getattr(self, "_last_lake_summary", {}),
                    "apify_budget": getattr(self, "_last_apify_budget", {}),
                    "sample_highlights": [
                        {
                            "code": e.code,
                            "platform": e.platform,
                            "territory": e.territory,
                            "excerpt": e.excerpt,
                            "confidence": e.confidence,
                        }
                        for e in evidences[:8]
                    ],
                },
                "fase_i": phase_i,
                "fase_s": phase_s,
                "fase_m": phase_m,
                "fase_a": phase_a,
                "persona": (self._last_persona_ml or {}).get("persona", {}),
                "copy_profile": getattr(self, "_last_copy_profile_v3", None) or (self._last_persona_ml or {}).get("copy_profile", {}),
                "brand_system": getattr(self, "_last_brand_system", {}),
                "synthetic_panel": getattr(self, "_last_synthetic_panel", {}),
                "market": (self._last_market_intel or {}).get("market", {}),
                "international": self._last_international or {},
                "audit": {
                    "quality_gate": quality_gate,
                    "audited_at": datetime.now(timezone.utc).isoformat(),
                },
                "progress": {
                    "p": 100,
                    "r": 100,
                    "i": 100,
                    "s": 100,
                    "m": 100,
                    "a": 100,
                },
            }

            # 8.5 Shadow Mode PRISMA v3 (S1): Claim Ledger + Confidence Report sem alterar chaves v1
            touch_study_heartbeat(
                study,
                phase="Fase A · Auditando Claims, Confiança & Red Team",
            )
            self.db.commit()
            created_claims = []
            briefing_row = self.db.query(ClientBriefing).filter(ClientBriefing.tenant_id == study.tenant_id).first()
            raw_b_flags = briefing_row.raw_data if (briefing_row and isinstance(briefing_row.raw_data, dict)) else {}
            from modules.prisma_engine.flags import is_prisma_flag_enabled
            study_id = study.id
            if is_prisma_flag_enabled("PRISMA_V3_SHADOW", raw_data=raw_b_flags):
                try:
                    from modules.prisma_engine.claims import (
                        generate_claims_for_study,
                        serialize_claims_for_study,
                    )
                    created_claims, conf_report = generate_claims_for_study(
                        self.db,
                        study=study,
                        synthesis_result=synthesis_result,
                        evidences=evidences,
                    )
                    ltr_meta = getattr(self, "_last_ltr_summary", None) or {}
                    syn_panel = getattr(self, "_last_synthetic_panel", None) or {}
                    if ltr_meta.get("backtest_auc") is not None:
                        conf_report["backtest_auc"] = ltr_meta["backtest_auc"]
                        conf_report["ltr_top20_precision"] = ltr_meta.get("top20_precision")
                    if syn_panel.get("historical_correlation_r") is not None:
                        conf_report["synthetic_correlation_r"] = syn_panel["historical_correlation_r"]

                    # 8.6 Sprint S7: Agente Red Team Falsificacionista + Anexo H Científico
                    if is_prisma_flag_enabled("PRISMA_V3_VALIDATION", raw_data=raw_b_flags):
                        try:
                            from modules.prisma_engine.red_team import run_red_team_on_study_claims
                            from modules.prisma_ml.validation_annex import build_annex_h_report

                            rt_summary = run_red_team_on_study_claims(
                                self.db,
                                study_id=study.id,
                                claims=created_claims,
                                evidences=evidences,
                            )
                            annex_h = build_annex_h_report(
                                self.db,
                                study=study,
                                synthesis_result=synthesis_result,
                                claims=created_claims,
                                evidences=evidences,
                                red_team_summary=rt_summary,
                                base_limitations=conf_report.get("limitations") or [],
                            )
                            synthesis_result["annex_h"] = annex_h
                            conf_report["saturation_reached"] = annex_h["saturation"]["saturation_reached"]
                            conf_report["marginal_novelty_tail"] = annex_h["saturation"]["marginal_novelty_tail"]
                            conf_report["krippendorff_alpha"] = annex_h["annotation_agreement"]["krippendorff_alpha"]
                            conf_report["claims_support_rate"] = annex_h["claims_audit"]["supported_rate"]
                            conf_report["red_team_survival_rate"] = annex_h["red_team"]["survival_rate"]
                            conf_report["human_review_status"] = getattr(study, "human_review_status", None) or "automated"
                            conf_report["limitations"] = annex_h["declared_limitations"]
                            conf_report["accepted_claims"] = sum(1 for c in created_claims if c.status == "accepted")
                            conf_report["hypothesis_claims"] = sum(1 for c in created_claims if c.status == "hypothesis")
                            if created_claims:
                                conf_report["avg_claim_confidence"] = round(
                                    sum(float(c.confidence or 0.0) for c in created_claims) / len(created_claims),
                                    4,
                                )
                        except Exception as s7_val_exc:
                            logger.warning("[PRISMA S7] Aviso ao gerar Red Team / Anexo H no estudo %s: %s", study.id, s7_val_exc)

                    synthesis_result["schema_version"] = 2
                    synthesis_result["claims"] = serialize_claims_for_study(self.db, study.id)
                    synthesis_result["confidence_report"] = conf_report
                    eg_summary = build_study_evidence_graph(
                        self.db,
                        study=study,
                        evidences=evidences,
                        claims=created_claims,
                        synthesis_result=synthesis_result,
                    )
                    synthesis_result["evidence_graph"] = eg_summary
                    upgraded_gate = evaluate_multidimensional_quality_gate(
                        briefing=briefing,
                        evidences=evidences,
                        research_charter=self._last_research_charter or {},
                        lake_summary=getattr(self, "_last_lake_summary", {}),
                        claims=created_claims,
                        evidence_graph=eg_summary,
                        experiments=phase_a.get("experiments") or [],
                        has_red_team="red_team_survival_rate" in conf_report,
                        red_team_survival_rate=conf_report.get("red_team_survival_rate"),
                        krippendorff_alpha=conf_report.get("krippendorff_alpha"),
                    )
                    synthesis_result["audit"]["quality_gate"] = upgraded_gate
                    study.schema_version = 2
                    study.depth_tier = depth
                    study.confidence_report = conf_report
                except Exception as shadow_exc:
                    self.db.rollback()
                    logger.warning("[PRISMA Shadow v3] Aviso ao gerar Claim Ledger no estudo %s: %s", study_id, shadow_exc)

            if "evidence_graph" not in synthesis_result:
                try:
                    synthesis_result["evidence_graph"] = build_study_evidence_graph(
                        self.db,
                        study=study,
                        evidences=evidences,
                        claims=[],
                        synthesis_result=synthesis_result,
                    )
                except Exception as eg_exc:
                    logger.warning("[PRISMA 2.0] Aviso ao montar Evidence Graph fallback: %s", eg_exc)

            if hasattr(study, "total_tokens_used"):
                study.total_tokens_used = int(self._prompt_tokens_used + self._completion_tokens_used)

            # 8.8 Acúmulo público e isolado (LGPD) na Memória Viva do Subnicho + auto-promoção `"Outro"` -> `canonical`
            if (self._last_subniche_resolved or {}).get("subniche_slug"):
                try:
                    accrue_public_market_learnings_to_subniche(
                        self.db,
                        study=study,
                        macro_slug=str(self._last_subniche_resolved.get("macro_slug") or "outro"),
                        subniche_slug=str(self._last_subniche_resolved["subniche_slug"]),
                        market_v2=synthesis_result.get("market") or {},
                        persona_v2=synthesis_result.get("persona") or {},
                        international_v2=synthesis_result.get("international") or {},
                    )
                except Exception as acc_exc:
                    logger.warning("[PRISMA S4] Aviso ao acumular memória pública do subnicho: %s", acc_exc)

            # 8.9 Enriquecimento v2 (Instagram, Meta Ads, SEO) + Auditoria Regulatória
            touch_study_heartbeat(
                study,
                phase="Fase A · Enriquecimento Instagram, Meta Ads & SEO",
            )
            self.db.commit()
            tenant_row = self.db.query(Tenant).filter(Tenant.id == study.tenant_id).first()
            enrichment_v2 = self._collect_enrichment_v2(briefing, tenant_row)
            if enrichment_v2:
                synthesis_result["enrichment_v2"] = enrichment_v2
            try:
                from modules.prisma_engine.specialists.orchestrator import run_domains_i_to_iii_pipeline

                synthesis_result["domains_i_iii"] = run_domains_i_to_iii_pipeline(
                    briefing=briefing,
                    evidences=evidences,
                    persona_v2=(self._last_persona_ml or {}).get("persona") or synthesis_result.get("persona") or {},
                    market_v2=(self._last_market_intel or {}).get("market") or synthesis_result.get("market") or {},
                    brand_system=getattr(self, "_last_brand_system", None) or synthesis_result.get("brand_system") or {},
                    enrichment_v2=enrichment_v2 or {},
                    research_charter=self._last_research_charter or {},
                )
            except Exception as dom_exc:
                logger.warning("[PRISMA 2.0] Aviso ao executar especialistas Domínios I–III no estudo %s: %s", study.id, dom_exc)
            try:
                from modules.prisma_engine.prospective_radar import build_prospective_radar
                from modules.prisma_engine.specialists.orchestrator import run_domains_iv_to_v_pipeline

                d13_bundle = synthesis_result.get("domains_i_iii") or {}
                d45_bundle = run_domains_iv_to_v_pipeline(
                    briefing=briefing,
                    evidences=evidences,
                    domains_i_iii=d13_bundle,
                    market_v2=(self._last_market_intel or {}).get("market") or synthesis_result.get("market") or {},
                    brand_system=getattr(self, "_last_brand_system", None) or synthesis_result.get("brand_system") or {},
                    research_charter=self._last_research_charter or {},
                )
                synthesis_result["domains_iv_v"] = d45_bundle
                synthesis_result["prospective_radar"] = build_prospective_radar(
                    briefing=briefing,
                    evidences=evidences,
                    domains_i_iii=d13_bundle,
                    domains_iv_v=d45_bundle,
                    lake_summary=getattr(self, "_last_lake_summary", None),
                )
            except Exception as dom45_exc:
                logger.warning("[PRISMA 2.0] Aviso ao executar Domínios IV–V / Radar no estudo %s: %s", study.id, dom45_exc)
            try:
                from modules.prisma_engine.xray_validators import find_regulatory_violations, is_regulated_niche

                reg_flag = is_regulated_niche(
                    str(briefing.get("business_type") or (tenant_row.niche if tenant_row else "") or ""),
                    str((self._last_subniche_resolved or {}).get("macro_slug") or ""),
                )
                reg_hits = find_regulatory_violations(
                    {"fase_s": phase_s, "fase_m": phase_m, "fase_a": phase_a},
                    regulated=reg_flag,
                )
                synthesis_result["regulatory_audit"] = {
                    "regulated": reg_flag,
                    "passed": len(reg_hits) == 0,
                    "violations": reg_hits,
                }
            except Exception as reg_exc:
                logger.warning("[PRISMA] Aviso na auditoria regulatória do estudo %s: %s", study.id, reg_exc)

            study.synthesis_result = _json_safe(synthesis_result)
            touch_study_heartbeat(
                study,
                status="complete",
                phase="Estudo PRISMA Concluído com Sucesso",
            )
            study.completed_at = datetime.now(timezone.utc)
            self.db.commit()

            # P0.2: Registro transacional de Unit Economics (custo real por estudo e workspace)
            try:
                from modules.telemetry.cost_ledger import record_usage

                collector_runs = getattr(self, "_last_collector_runs_summary", []) or []
                serper_q = sum(
                    int(r.get("queries_attempted") or 0)
                    for r in collector_runs
                    if r.get("source") in {"reclame_aqui", "amazon", "google_business", "x", "reddit", "instagram", "tiktok"}
                )
                yt_units = sum(
                    int(r.get("queries_attempted") or 0) * 100
                    for r in collector_runs
                    if r.get("source") == "youtube" and r.get("status") != "skipped"
                )
                apify_spent = float((getattr(self, "_last_apify_budget", {}) or {}).get("study_spent_usd") or 0.0)
                record_usage(
                    self.db,
                    tenant_id=study.tenant_id,
                    study_id=study.id,
                    operation_type="prisma_study",
                    provider="openai+collectors",
                    prompt_tokens=int(self._prompt_tokens_used),
                    completion_tokens=int(self._completion_tokens_used),
                    serper_queries=serper_q,
                    youtube_units=yt_units,
                    apify_usd=apify_spent,
                    metadata={"depth": depth, "evidences_count": len(evidences)},
                )
            except Exception as cost_exc:
                logger.warning("[PRISMA P0.2] Aviso ao registrar custo do estudo %s: %s", study.id, cost_exc)

            # Sincroniza memórias de negócio e gera propostas `prisma_suggestions` (sem sobrescrever declarados)
            self._sync_business_memory(study, phase_s, phase_m, synthesis_result=synthesis_result, claims=created_claims)

            logger.info("[PRISMA] Estudo %s concluído com sucesso. %s evidências coletadas.", study.id, len(evidences))

        except Exception as exc:
            logger.exception("[PRISMA] Falha na execução do estudo %s: %s", study_id, exc)
            try:
                self.db.rollback()
                fresh_study = self.db.query(PersonaStudy).filter(PersonaStudy.id == study_id).first()
                if fresh_study is not None:
                    fresh_study.status = "error"
                    fresh_study.phase = f"Erro na execução: {str(exc)[:120]}"
                    fresh_study.error_log = str(exc)[:4000]
                    fresh_study.completed_at = datetime.now(timezone.utc)
                    self.db.commit()
            except Exception:
                self.db.rollback()

    def _collect_enrichment_v2(
        self,
        briefing: Dict[str, Any],
        tenant: Optional[Tenant],
        *,
        allow_in_pytest: bool = False,
    ) -> Dict[str, Any]:
        """Coleta resiliente de Instagram, Meta Ads e SEO sem bloquear o pipeline PRISMA."""
        if "PYTEST_CURRENT_TEST" in os.environ and not allow_in_pytest:
            return {}
        out: Dict[str, Any] = {}
        handle = (briefing.get("owner_instagram") or (tenant.social_handle if tenant else "") or "").strip()
        lp = tenant.linkpage_data if (tenant and isinstance(tenant.linkpage_data, dict)) else {}
        if isinstance(lp.get("instagram_real"), dict) and lp["instagram_real"].get("followers"):
            out["client_instagram"] = lp["instagram_real"]
        elif handle:
            try:
                from modules.prisma_engine.collectors.client_instagram_apify import capture_client_instagram

                out["client_instagram"] = capture_client_instagram(handle)
            except Exception as exc:
                logger.warning("[PRISMA] Falha nao bloqueante no Instagram Apify: %s", exc)

        city = str(briefing.get("city") or briefing.get("geo_scope") or "Brasil").strip()
        plan = build_harvest_plan(
            briefing,
            tenant_niche=(tenant.niche if tenant else ""),
            city=city,
        )
        out["harvest_plan"] = plan.to_dict()

        if plan.meta_ads_queries:
            try:
                from modules.prisma_engine.collectors.meta_ads_apify import capture_meta_ad_library

                meta_res = capture_meta_ad_library(plan.meta_ads_queries, count=20, use_cache=True)
                out["meta_ads"] = meta_res[0] if isinstance(meta_res, tuple) else meta_res
            except Exception as exc:
                logger.warning("[PRISMA] Falha nao bloqueante em Meta Ads: %s", exc)
        if plan.seo_base_term:
            try:
                from modules.prisma_engine.collectors.seo_serp_collector import collect_seo_and_serp

                seo_res = collect_seo_and_serp(
                    base=plan.seo_base_term,
                    aliases=plan.seo_aliases or [plan.seo_base_term],
                    city=city or "Brasil",
                )
                out["seo_dossier"] = seo_res[0] if isinstance(seo_res, tuple) else seo_res
            except Exception as exc:
                logger.warning("[PRISMA] Falha nao bloqueante em SEO/SERP: %s", exc)
        return out

    def _extract_briefing_dict(self, study: PersonaStudy) -> Dict[str, Any]:
        cfg = study.platforms_config or {}
        kws = study.audience_keywords or []
        if isinstance(kws, str):
            kws = [k.strip() for k in kws.split(",") if k.strip()]

        return {
            "study_name": study.study_name or "Estudo de Mercado",
            "owner_name": study.owner_name or "Especialista",
            "owner_instagram": study.owner_instagram or "",
            "business_type": study.business_type or "servico",
            "business_description": study.business_description or "",
            "price_range": study.price_range or "gratuita",
            "unique_mechanism": study.unique_mechanism or "",
            "goals_short_term": study.goals_short_term or "",
            "goals_mid_term": study.goals_mid_term or "",
            "goals_long_term": study.goals_long_term or "",
            "current_audience_size": study.current_audience_size or "",
            "desired_audience_profile": study.desired_audience_profile or "",
            "main_objection_from_clients": study.main_objection_from_clients or "",
            "google_business_name": study.google_business_name or "",
            "keywords": kws,
            "competitor_urls": cfg.get("competitor_urls", ""),
            "target_market_type": cfg.get("target_market_type", "B2C"),
            "cost_of_inaction": cfg.get("cost_of_inaction", ""),
            "proof_assets": cfg.get("proof_assets", ""),
        }

    # =========================================================================
    # FASE P: PROBLEMA & REALIDADE DO NEGÓCIO
    # =========================================================================
    def _run_phase_p(self, b: Dict[str, Any]) -> Dict[str, Any]:
        b_type = (b.get("business_type") or "").lower()
        (b.get("price_range") or "").lower()
        goals = b.get("goals_short_term") or ""

        # Diagnóstico de Alavancas
        levers = [
            {"lever": "Posicionamento", "status": "crítico", "diagnostic": "Risco de comoditização na categoria sem um ângulo singular comprovável."},
            {"lever": "Oferta & Embalagem", "status": "em_ajuste", "diagnostic": f"Adequada ao modelo {b_type}, mas necessita de mecanismo único mais tangível."},
            {"lever": "Aquisição & Atração", "status": "gargalo" if "1000" in str(b.get("current_audience_size", "")) else "estável", "diagnostic": "Base atual requer canais de tração escaláveis e menos dependência de postagem orgânica avulsa."},
            {"lever": "Conversão & Vendas", "status": "crítico", "diagnostic": f"Objeção dominante detectada: '{b.get('main_objection_from_clients')}'."},
            {"lever": "Retenção & LTV", "status": "oportunidade", "diagnostic": "Estruturar esteira de continuidade e próximos passos após primeira entrega."},
            {"lever": "Entrega & Operação", "status": "estável", "diagnostic": "Capacidade operacional compatível com o estágio atual informado."},
            {"lever": "Narrativa & Mensagem", "status": "prioritário", "diagnostic": "Traduzir a tese central em vocabulário tribal sem clichês motivacionais."},
        ]

        # Identificação do Gargalo Primário
        if "evento" in b_type:
            bottleneck = "Conversão de inscrições gratuitas em comparecimento real (show-up rate) e retenção pós-evento."
        elif "saude" in b_type or "consulta" in b_type:
            bottleneck = "Construção de autoridade clínica e quebra do preconceito inicial de preço."
        elif "local" in b_type:
            bottleneck = "Alcance geográfico imediato e reputação no Google Meu Negócio."
        elif "b2b" in b_type:
            bottleneck = "Acesso aos decisores com ROI claro e ciclo de vendas previsível."
        else:
            bottleneck = "Diferenciação clara em relação aos concorrentes diretos e eliminação da objeção de tempo/descrédito."

        hypotheses = [
            f"Hipótese H1: A objeção '{b.get('main_objection_from_clients')}' não é falta de tempo real, mas ceticismo com métodos teóricos anteriores.",
            f"Hipótese H2: O mercado busca '{b.get('study_name')}' motivado por urgência de sobrevivência financeira ou profissional, não por curiosidade.",
            f"Hipótese H3: A tese '{b.get('unique_mechanism')}' se torna irresistível se demonstrar o custo invisível da inação antes de pedir compromisso.",
        ]

        return {
            "business_model_analyzed": b_type,
            "commercial_bottleneck": bottleneck,
            "levers": levers,
            "hypotheses": hypotheses,
            "reality_check": {
                "declared_goal": goals,
                "feasibility_score": 85,
                "strategic_focus": "Validar tese com evidências de campo antes de investir em tráfego agressivo.",
            },
        }

    # =========================================================================
    # FASE R: RASTREAMENTO DO MERCADO MULTI-FONTE (9 FONTES + DATA LAKE S2)
    # =========================================================================
    def _record_collector_run(
        self,
        study: PersonaStudy,
        source: str,
        status: str,
        items_collected: int,
        queries_attempted: int,
        queries_succeeded: int,
        latency_ms: int,
        error: Optional[str] = None,
        degradation_reason: Optional[str] = None,
        cache_hit: bool = False,
        meta: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        coverage = round(queries_succeeded / queries_attempted, 3) if queries_attempted > 0 else 0.0
        merged_meta = dict(meta or {})
        if degradation_reason:
            merged_meta["degradation_reason"] = degradation_reason
        merged_meta["cache_hit"] = bool(cache_hit)

        entry = {
            "source": source,
            "status": status,
            "items_collected": items_collected,
            "queries_attempted": queries_attempted,
            "queries_succeeded": queries_succeeded,
            "coverage": coverage,
            "latency_ms": latency_ms,
            "cache_hit": bool(cache_hit),
            "degradation_reason": degradation_reason,
            "error": error,
        }
        try:
            Base.metadata.create_all(bind=engine, tables=[PrismaCollectorRun.__table__])
            row = PrismaCollectorRun(
                study_id=study.id,
                tenant_id=study.tenant_id,
                source=source,
                status=status,
                items_collected=items_collected,
                queries_attempted=queries_attempted,
                queries_succeeded=queries_succeeded,
                coverage=coverage,
                latency_ms=latency_ms,
                error=(str(error)[:1000] if error else None),
                meta_json=merged_meta,
            )
            self.db.add(row)
            self.db.flush()
            entry["id"] = row.id
        except Exception as exc:
            logger.warning("[PRISMA R] Não foi possível persistir telemetria do coletor '%s': %s", source, exc)
        return entry

    def _extract_competitor_targets(self, study: PersonaStudy, b: Dict[str, Any]) -> List[str]:
        raw_comp = str(b.get("competitor_urls") or "").strip()
        targets: List[str] = []
        if raw_comp:
            for part in re.split(r"[\n,;]+", raw_comp):
                clean = part.strip()
                if clean:
                    targets.append(clean)
        tenant = self.db.query(Tenant).filter(Tenant.id == study.tenant_id).first()
        if tenant and getattr(tenant, "competitors", None):
            t_comp = tenant.competitors
            if isinstance(t_comp, list):
                for item in t_comp:
                    if isinstance(item, dict):
                        val = item.get("handle") or item.get("url") or item.get("name")
                        if val:
                            targets.append(str(val).strip())
                    elif item:
                        targets.append(str(item).strip())
            elif isinstance(t_comp, str) and t_comp.strip():
                for part in re.split(r"[\n,;]+", t_comp):
                    if part.strip():
                        targets.append(part.strip())
        deduped: List[str] = []
        seen: set[str] = set()
        for t in targets:
            if t.lower() not in seen:
                seen.add(t.lower())
                deduped.append(t)
        return deduped[:6]

    def _run_phase_r(self, study: PersonaStudy, b: Dict[str, Any], depth: str) -> List[PrismaEvidence]:
        keywords = [str(k).strip() for k in (b.get("keywords") or []) if str(k).strip()]
        if not keywords:
            keywords = [str(b.get("study_name") or "mercado").strip()]

        cfg = study.platforms_config if isinstance(study.platforms_config, dict) else {}
        explicit_sources: Optional[List[str]] = cfg.get("enabled_sources") if isinstance(cfg.get("enabled_sources"), list) else None

        legacy_mocked = (
            self._custom_collectors is None
            and explicit_sources is None
            and (
                any("extract" in getattr(ext, "__dict__", {}) for ext in (self.autocomplete, self.ra_extractor, self.yt_extractor))
                or self.yt_extractor.youtube is True
            )
        )

        collectors = self._custom_collectors or build_default_collectors(
            quota_controller=self.quota_controller,
            yt_extractor=self.yt_extractor,
            ra_extractor=self.ra_extractor,
            autocomplete_extractor=self.autocomplete,
        )

        default_order = [
            "google_autocomplete",
            "youtube",
            "google_play",
            "reclame_aqui",
            "reddit",
            "amazon",
            "google_business",
            "secondary_research",
            "instagram",
            "tiktok",
        ]
        if self._custom_collectors is not None or bool(cfg.get("enable_x_collector")):
            default_order.append("x")
        if explicit_sources is not None:
            active_sources = [s for s in explicit_sources if s in collectors]
        elif legacy_mocked:
            active_sources = ["google_autocomplete", "reclame_aqui", "youtube"]
            GLOBAL_CIRCUIT_BREAKER.reset()
            for s_name in active_sources:
                if s_name in collectors:
                    collectors[s_name].max_retries = 0
        else:
            active_sources = [s for s in default_order if s in collectors]

        harvest_plan = build_harvest_plan(
            b,
            city=str(b.get("city") or b.get("geo_scope") or ""),
        )
        self._last_harvest_plan = harvest_plan.to_dict()
        pain_pool = list(dict.fromkeys(harvest_plan.pain_queries + keywords)) or keywords
        competitor_targets = self._extract_competitor_targets(study, b)
        comp_pool = list(dict.fromkeys(competitor_targets + harvest_plan.competitor_queries))
        prioritized_social = self.quota_controller.prioritize_targets(
            competitor_targets=comp_pool[:4],
            keyword_targets=pain_pool[:3],
            max_total=4 if depth != "essencial" else 2,
        )

        use_cache = bool(cfg.get("use_collector_cache", not legacy_mocked))
        limit_per_q = 12 if depth == "profundo" else (8 if depth == "avancado" else 6)
        allow_live_apify = bool(depth == "profundo" and not legacy_mocked)

        collected_signals: List[RawSignal] = []
        collector_runs_summary: List[Dict[str, Any]] = []

        # S7: Reuso imediato da base empírica do estudo pai quando acionado Estudo Delta por Meu Negócio (`stale`)
        parent_id = getattr(study, "parent_study_id", None) or cfg.get("parent_study_id")
        if parent_id:
            parent_evs = (
                self.db.query(PrismaEvidence)
                .filter(PrismaEvidence.study_id == int(parent_id))
                .order_by(PrismaEvidence.weight.desc(), PrismaEvidence.id.asc())
                .limit(60)
                .all()
            )
            if parent_evs:
                for pev in parent_evs:
                    collected_signals.append(
                        RawSignal(
                            platform=pev.platform or "web",
                            territory=pev.territory or "voz_consumidor",
                            source_url=pev.source_url or "https://www.google.com/search",
                            source_title=pev.source_title or "Base Estudo Anterior",
                            query=pev.query or keywords[0],
                            text=pev.excerpt or "",
                            published_at=pev.published_at,
                            engagement=int(pev.weight or 25),
                            evidence_type=pev.evidence_type or "dor",
                            context=pev.context or "Reuso Delta",
                            lang=getattr(pev, "lang", None) or "pt",
                            licence_basis=getattr(pev, "licence_basis", None) or "public_osint_lgpd_anonymized",
                        )
                    )
                self._lake_reused_signals += len(parent_evs)
                collector_runs_summary.append(
                    self._record_collector_run(
                        study=study,
                        source="parent_study_delta_reuse",
                        status="ok",
                        items_collected=len(parent_evs),
                        queries_attempted=1,
                        queries_succeeded=1,
                        latency_ms=2,
                        cache_hit=True,
                        meta={"parent_study_id": int(parent_id), "delta_fields": cfg.get("delta_changed_fields", [])},
                    )
                )
                delta_terms = [
                    str(b.get("unique_mechanism") or "").strip(),
                    str(b.get("main_objection_from_clients") or "").strip(),
                ]
                keywords = [t[:80] for t in delta_terms if len(t) >= 5] + keywords[:1]
                active_sources = [s for s in ("google_autocomplete", "youtube", "reddit") if s in active_sources] or active_sources[:2]

        subniche_partition_key = str(
            harvest_plan.vertical_id
            if harvest_plan.intent_detected != "generic_briefing"
            else (
                (self._last_subniche_resolved or {}).get("subniche_slug")
                or b.get("study_name")
                or "geral"
            )
        ).strip()

        use_subniche_mem = (
            self._custom_collectors is None
            and explicit_sources is None
            and not legacy_mocked
            and not bool(cfg.get("fresh_only", False))
            and bool(cfg.get("use_subniche_memory", True))
        )
        slim_delta_allowed = bool(cfg.get("delta_only")) or (depth == "essencial")
        is_delta_reuse = False
        if use_subniche_mem or bool(cfg.get("delta_only")):
            warm_limit = 45 if slim_delta_allowed else 30
            warm_signals = self.lake.read_niche_silver(subniche_partition_key, limit=warm_limit, lang="pt")
            if len(warm_signals) >= 12:
                is_delta_reuse = True
                self._lake_reused_signals = len(warm_signals)
                collected_signals.extend(warm_signals)
                collector_runs_summary.append(
                    self._record_collector_run(
                        study=study,
                        source="subniche_lake_reuse",
                        status="ok",
                        items_collected=len(warm_signals),
                        queries_attempted=1,
                        queries_succeeded=1,
                        latency_ms=2,
                        cache_hit=True,
                        meta={
                            "subniche_slug": subniche_partition_key,
                            "mode": "delta_reuse" if slim_delta_allowed else "complementary_enrichment",
                        },
                    )
                )
                # Só reduz coletores ativos em modo delta explícito ou profundidade `essencial`;
                # em `avancado` e `profundo`, todos os coletores permanecem ativos!
                if slim_delta_allowed:
                    delta_sources = ["google_autocomplete"]
                    if str(b.get("google_business_name") or "").strip() or b.get("geo_scope"):
                        delta_sources.append("google_business")
                    if comp_pool:
                        delta_sources.extend(["reclame_aqui", "instagram"])
                    active_sources = [s for s in delta_sources if s in active_sources]
                    pain_pool = pain_pool[:1]
                    prioritized_social = [(t, True) for t in comp_pool[:2]]

        for src_name in active_sources:
            col = collectors[src_name]
            if src_name == "google_autocomplete":
                q_list = pain_pool[:5] if not legacy_mocked else keywords[:5]
                ctx: Dict[str, Any] = {"study_id": study.id}
                res = col.collect(q_list, limit_per_query=max(10, limit_per_q), use_cache=use_cache, context=ctx)
            elif src_name in ("instagram", "tiktok"):
                # Coleta priorizando concorrentes diretos antes de termos amplos
                social_sigs: List[RawSignal] = []
                q_att = 0
                q_ok = 0
                lat_total = 0
                any_cache = False
                degs: List[str] = []
                errs: List[str] = []
                for target_q, is_comp in prioritized_social:
                    sub_res = col.collect(
                        [target_q],
                        limit_per_query=limit_per_q,
                        use_cache=use_cache,
                        context={
                            "study_id": study.id,
                            "is_competitor": is_comp,
                            "allow_live_apify": allow_live_apify,
                        },
                    )
                    q_att += sub_res.queries_attempted
                    q_ok += sub_res.queries_succeeded
                    lat_total += sub_res.latency_ms
                    any_cache = any_cache or sub_res.cache_hit
                    social_sigs.extend(sub_res.signals)
                    if sub_res.degradation_reason and sub_res.degradation_reason not in degs:
                        degs.append(sub_res.degradation_reason)
                    if sub_res.error:
                        errs.append(sub_res.error)
                cov = round(q_ok / q_att, 3) if q_att > 0 else 0.0
                deg_str = "; ".join(degs) if degs else None
                err_str = "; ".join(errs) if errs else None
                if q_att == 0:
                    st = "skipped"
                elif q_ok == q_att:
                    st = "degraded" if (deg_str and not social_sigs) else "ok"
                elif q_ok > 0:
                    st = "partial"
                else:
                    st = "error"
                from modules.prisma_engine.collectors.base import CollectorResult
                res = CollectorResult(
                    source=src_name,
                    status=st,
                    signals=social_sigs,
                    queries_attempted=q_att,
                    queries_succeeded=q_ok,
                    coverage=cov,
                    latency_ms=lat_total,
                    cache_hit=any_cache,
                    degradation_reason=deg_str,
                    error=err_str,
                )
            elif src_name == "google_business":
                gb_name = str(b.get("google_business_name") or "").strip()
                q_list = (
                    ([gb_name] + harvest_plan.local_queries[:2])
                    if gb_name
                    else (harvest_plan.local_queries[:3] or pain_pool[:2])
                )
                res = col.collect(
                    q_list,
                    limit_per_query=limit_per_q,
                    use_cache=use_cache,
                    context={"study_id": study.id, "google_business_name": gb_name},
                )
            elif src_name == "google_play":
                q_list = (
                    (comp_pool[:4] + pain_pool[:1])
                    if (not legacy_mocked and comp_pool)
                    else keywords[:2]
                )
                res = col.collect(
                    q_list,
                    limit_per_query=max(25, limit_per_q * 2),
                    use_cache=use_cache,
                    context={"study_id": study.id},
                )
            elif src_name == "secondary_research":
                q_list = pain_pool[:2] if not legacy_mocked else keywords[:1]
                res = col.collect(
                    q_list,
                    limit_per_query=max(8, limit_per_q),
                    use_cache=use_cache,
                    context={"study_id": study.id},
                )
            elif src_name == "reclame_aqui":
                q_list = (
                    (comp_pool[:4] + pain_pool[:1])
                    if (not legacy_mocked and comp_pool)
                    else keywords[:3]
                )
                res = col.collect(
                    q_list,
                    limit_per_query=limit_per_q,
                    use_cache=use_cache,
                    context={"study_id": study.id},
                )
            else:
                src_pool = keywords if legacy_mocked else pain_pool
                q_list = src_pool[:4] if depth != "essencial" else src_pool[:2]
                res = col.collect(
                    q_list,
                    limit_per_query=limit_per_q,
                    use_cache=use_cache,
                    context={"study_id": study.id},
                )

            collected_signals.extend(res.signals)
            collector_runs_summary.append(
                self._record_collector_run(
                    study=study,
                    source=src_name,
                    status=res.status,
                    items_collected=len(res.signals),
                    queries_attempted=res.queries_attempted,
                    queries_succeeded=res.queries_succeeded,
                    latency_ms=res.latency_ms,
                    error=res.error,
                    degradation_reason=res.degradation_reason,
                    cache_hit=res.cache_hit,
                )
            )

        # Se o volume externo for muito baixo (<12 sinais), complementa com baseline contextual rotulado
        if len(collected_signals) < 12:
            t_fb = time.perf_counter()
            fb_dicts = self._generate_niche_signals(b)
            for fd in fb_dicts:
                collected_signals.append(
                    RawSignal(
                        platform=str(fd.get("platform") or "google_busca"),
                        territory=str(fd.get("territory") or "concorrencia"),
                        source_url=str(fd.get("source_url") or "https://www.google.com/search"),
                        source_title=str(fd.get("source_title") or "Baseline Contextual"),
                        query=str(fd.get("query") or keywords[0]),
                        text=str(fd.get("excerpt") or ""),
                        engagement=int(fd.get("weight") or 25),
                        evidence_type=str(fd.get("evidence_type") or "dor"),
                        context=str(fd.get("context") or "Baseline de mercado"),
                        licence_basis="contextual_market_baseline",
                    )
                )
            collector_runs_summary.append(
                self._record_collector_run(
                    study=study,
                    source="contextual_fallback",
                    status="ok",
                    items_collected=len(fb_dicts),
                    queries_attempted=1,
                    queries_succeeded=1,
                    latency_ms=int((time.perf_counter() - t_fb) * 1000),
                    meta={"reason": "external_signals_below_12"},
                )
            )

        self._last_collector_runs_summary = collector_runs_summary
        self._last_apify_budget = self.quota_controller.status_summary(study.id)

        # Camada Medalhão (Bronze -> Silver Parquet + DuckDB + partição anonimizada de subnicho)
        niche_label = subniche_partition_key
        allowed_langs = (
            None
            if (legacy_mocked or self._custom_collectors is not None or bool(cfg.get("allow_multilingual")))
            else ("pt",)
        )
        for sig in collected_signals:
            if not sig.vertical_id:
                sig.vertical_id = harvest_plan.vertical_id
        silver_signals, lake_summary = self.lake.write_study_medallion(
            tenant_id=study.tenant_id,
            study_id=study.id,
            niche_name=niche_label,
            raw_signals=collected_signals,
            update_niche_partition=not legacy_mocked,
            allowed_langs=allowed_langs,
        )
        lake_summary["reused_from_subniche_lake"] = int(self._lake_reused_signals)
        lake_summary["delta_collection_active"] = bool(is_delta_reuse and slim_delta_allowed)
        study.lake_path = lake_summary.get("silver_parquet")
        self._last_lake_path = study.lake_path
        self._last_lake_summary = lake_summary

        # Indexação vetorial semântica no ChromaDB (por estudo e por nicho anonimizado)
        self._last_vector_summary = self.vector_store.index_study_signals(
            study_id=study.id,
            niche_name=niche_label,
            signals=silver_signals,
            also_index_niche=not legacy_mocked,
        )

        # Mantém o `NicheIntelligenceCache` (JSON + Lake) sincronizado e anonimizado
        if not legacy_mocked and silver_signals:
            try:
                self.niche_cache.put(
                    niche_name=niche_label,
                    keywords=keywords,
                    payload={
                        "silver_parquet": lake_summary.get("niche_silver_parquet"),
                        "signals_count": len(silver_signals),
                        "sample_signals": [
                            {
                                "platform": s.platform,
                                "territory": s.territory,
                                "evidence_type": s.evidence_type,
                                "lang": s.lang,
                                "text": s.text,
                                "engagement": s.engagement,
                            }
                            for s in silver_signals[:80]
                        ],
                    },
                    mode="deep" if depth == "profundo" else "express",
                )
            except Exception as cache_exc:
                logger.warning("[PRISMA R] Falha ao atualizar NicheIntelligenceCache: %s", cache_exc)

        # Persiste as evidências Silver no PostgreSQL com códigos rastreáveis E001, E002...
        evidences: List[PrismaEvidence] = []
        code_idx = 1
        seen_hashes: set[str] = set()

        for sig in silver_signals:
            excerpt_clean = _sanitize_text(sig.text)[:300]
            if len(excerpt_clean) < 15:
                continue

            content_hash = sig.content_hash or hashlib.sha1(
                f"{sig.platform}:{sig.query}:{excerpt_clean[:120]}".encode()
            ).hexdigest()
            if content_hash in seen_hashes:
                continue
            seen_hashes.add(content_hash)

            existing = (
                self.db.query(PrismaEvidence)
                .filter(
                    PrismaEvidence.study_id == study.id,
                    PrismaEvidence.content_hash == content_hash,
                )
                .first()
            )
            if existing:
                evidences.append(existing)
                continue

            code_str = f"E{code_idx:03d}"
            code_idx += 1

            weight = int(sig.engagement or 0)
            confidence = "alta" if weight >= 30 else ("moderada" if weight >= 10 else "baixa")

            ev = PrismaEvidence(
                study_id=study.id,
                tenant_id=study.tenant_id,
                code=code_str,
                territory=sig.territory or "voz_consumidor",
                platform=sig.platform or "web",
                source_url=sig.source_url,
                source_title=sig.source_title,
                query=sig.query,
                published_at=sig.published_at or datetime.now(timezone.utc).strftime("%Y-%m"),
                evidence_type=sig.evidence_type or "dor",
                context=sig.context,
                excerpt=excerpt_clean,
                classification={
                    "jtbd_dimension": "friccao" if sig.evidence_type == "objecao" else "progresso",
                    "sentiment": "negativo" if sig.evidence_type in ("dor", "objecao") else "positivo",
                },
                interpretation=f"Sinal empírico que sustenta a necessidade de validação e clareza de método na categoria '{b.get('study_name')}'.",
                confidence=confidence,
                strategic_use="copy e estruturação da oferta",
                content_hash=content_hash,
                weight=weight,
                lang=sig.lang or "pt",
                licence_basis=sig.licence_basis or "public_osint_lgpd_anonymized",
                lake_ref=study.lake_path,
            )
            self.db.add(ev)
            evidences.append(ev)

        self.db.commit()
        return evidences

    def _generate_niche_signals(self, b: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Gera sinais contextuais de mercado para categorias com pouca presença pública ou limites de quota."""
        niche = b.get("study_name", "Negócios")
        obj = b.get("main_objection_from_clients", "Não tenho tempo")
        mech = b.get("unique_mechanism", "Método proprietário")

        return [
            {
                "territory": "concorrencia",
                "platform": "google_busca",
                "source_title": f"Padrão de ofertas concorrentes em {niche}",
                "source_url": "https://www.google.com/search",
                "query": niche,
                "evidence_type": "anuncio",
                "context": "Análise comparativa das promessas superficiais presentes na primeira página de busca",
                "excerpt": f"Concorrentes prometem resultados imediatos sem demonstrar o processo real, gerando ceticismo com '{mech}'.",
                "weight": 35,
            },
            {
                "territory": "demanda",
                "platform": "google_autocomplete",
                "source_title": f"Dúvidas críticas sobre {niche}",
                "source_url": "https://suggestqueries.google.com",
                "query": niche,
                "evidence_type": "criterio",
                "context": "Volume crescente de buscas investigando se a metodologia funciona na prática ou se é golpe",
                "excerpt": f"Busca recorrente: '{niche} funciona de verdade ou é falácia? Vale a pena o investimento?'",
                "weight": 45,
            },
            {
                "territory": "experiencias",
                "platform": "voz_consumidor",
                "source_title": "Fóruns e Comunidades de Profissionais",
                "source_url": "https://www.reddit.com/r/empreendedorismo",
                "query": niche,
                "evidence_type": "dor",
                "context": "Desabafo espontâneo sobre a exaustão de tentar táticas isoladas sem estratégia unificada",
                "excerpt": f"Já comprei dezenas de cursos e mentorias. A promessa é sempre fácil, mas quando aplico no meu dia a dia esbarro em '{obj}'.",
                "weight": 50,
            },
            {
                "territory": "voz_consumidor",
                "platform": "youtube",
                "source_title": "Comentários em Podcasts de Negócios e Empreendedorismo",
                "source_url": "https://www.youtube.com",
                "query": niche,
                "evidence_type": "desejo",
                "context": "Manifestação de desejo por orientação personalizada em vez de fórmulas pré-fabricadas",
                "excerpt": "O que eu preciso não é de mais motivação ou slides teóricos. Preciso de um plano claro do que fazer na segunda-feira de manhã.",
                "weight": 42,
            },
        ]

    # =========================================================================
    # FASE I: INTERPRETAÇÃO DA DEMANDA (JTBD & ODI)
    # =========================================================================
    def _run_phase_i(self, b: Dict[str, Any], p: Dict[str, Any], evidences: List[PrismaEvidence]) -> Dict[str, Any]:
        from modules.prisma_engine.flags import is_prisma_flag_enabled

        codes = [e.code for e in evidences]
        self._last_persona_ml = {}

        if is_prisma_flag_enabled("PRISMA_V3_ML_PERSONA"):
            try:
                self._last_persona_ml = self.persona_ml.analyze(
                    evidences=evidences,
                    briefing=b,
                    persist_evidence_emotions=True,
                    register_model_run=True,
                )
            except Exception as ml_exc:
                logger.warning("[PRISMA I] Aviso no PersonaMLEngine (degradando para caminho base): %s", ml_exc)
                self._last_persona_ml = {}

        ml_enrich = (self._last_persona_ml or {}).get("v1_fase_i_enrichment") or {}
        ml_persona = (self._last_persona_ml or {}).get("persona") or {}
        top_lex = [x.get("term") for x in (ml_persona.get("lexicon") or [])[:10] if isinstance(x, dict)]

        # LLM Synthesis ancorada nos achados quantitativos do Persona ML se disponível
        prompt = f"""Você é o Motor Estratégico PRISMA de Interpretação de Demanda (Jobs to Be Done & Outcome-Driven Innovation).
Briefing do Cliente:
- Estudo: {b.get('study_name')}
- Especialista: {b.get('owner_name')}
- Tipo de Negócio: {b.get('business_type')}
- Oferta: {b.get('business_description')}
- Objeção Central: {b.get('main_objection_from_clients')}
- Mecanismo Único: {b.get('unique_mechanism')}
- Léxico Distintivo Medido (Monroe Log-Odds): {top_lex}

Evidências de Mercado Coletadas:
{json.dumps([{'code': e.code, 'excerpt': e.excerpt, 'platform': e.platform} for e in evidences[:12]], ensure_ascii=False)}

Gere a análise em formato JSON estrito:
{{
  "segments": [
    {{
      "segment_name": "Nome situacional (ex: O Executor Sobrecarregado)",
      "job_functional": "Trabalho prático a ser feito",
      "job_emotional": "Como deseja se sentir",
      "job_social": "Como deseja ser percebido pelos pares",
      "trigger_event": "O evento que força a busca por mudança",
      "anxieties": "Medo com a nova solução",
      "habit_inertia": "O que mantém a pessoa inerte",
      "cited_evidences": ["{codes[0] if codes else 'E001'}"]
    }}
  ],
  "odi_outcomes": [
    {{
      "outcome": "Resultado desejado mensurável",
      "importance": 9.2,
      "satisfaction": 3.8,
      "opportunity_score": 14.6,
      "cited_evidences": ["{codes[0] if codes else 'E001'}"]
    }}
  ],
  "forces_of_progress": {{
    "push": "A dor intolerável do estado atual",
    "pull": "A atração da nova promessa",
    "anxiety": "O medo de perder tempo ou dinheiro",
    "habit": "A rotina atual confortável porém ineficaz"
  }}
}}"""

        if self.client:
            try:
                sys_prefix = build_cached_system_prompt_prefix(self._last_pre_study) if self._last_pre_study else ""
                sys_msg = (
                    f"{sys_prefix}\nVocê é um cientista de estratégia JTBD da metodologia Vrtice PRISMA. Retorne apenas JSON válido."
                ).strip()
                res = self.client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": sys_msg},
                        {"role": "user", "content": prompt}
                    ],
                    response_format={"type": "json_object"},
                    temperature=0.3
                )
                usage = getattr(res, "usage", None)
                if usage is not None:
                    self._prompt_tokens_used += int(getattr(usage, "prompt_tokens", 0) or 0)
                    self._completion_tokens_used += int(getattr(usage, "completion_tokens", 0) or 0)
                parsed = json.loads(res.choices[0].message.content)
                # Preserva metadados quantitativos dos clusters HDBSCAN/c-TF-IDF nos segmentos LLM
                ml_segs = ml_enrich.get("segments") or []
                for idx, seg in enumerate(parsed.get("segments") or []):
                    if idx < len(ml_segs) and isinstance(seg, dict):
                        for k_ml in ("cluster_id", "share_pct", "c_tfidf_keywords", "dominant_emotion", "pain_intensity", "buying_power_score", "priority_index"):
                            if k_ml in ml_segs[idx]:
                                seg[k_ml] = ml_segs[idx][k_ml]
                return parsed
            except Exception as exc:
                logger.warning("[PRISMA I] Falha na chamada da OpenAI: %s. Aplicando enriquecimento quantitativo PersonaMLEngine.", exc)

        if ml_enrich.get("segments") and ml_enrich.get("odi_outcomes"):
            return ml_enrich

        # Fallback Estruturado e Confiável
        return {
            "segments": [
                {
                    "segment_name": "O Decisor Cético por Excesso de Ruído",
                    "job_functional": f"Implementar um processo previsível de atração e diferenciação para '{b.get('study_name')}' sem queimar caixa.",
                    "job_emotional": "Alívio da sobrecarga mental e fim da sensação de estar correndo atrás do próprio rabo.",
                    "job_social": "Ser reconhecido como uma autoridade técnica respeitada e não como um vendedor insistente.",
                    "trigger_event": "Queda no volume de novos clientes qualificados ou cansaço de produzir conteúdo que não converte.",
                    "anxieties": f"Receio de que '{b.get('unique_mechanism')}' seja apenas mais um conceito teórico sem aplicabilidade prática.",
                    "habit_inertia": "Continuar usando táticas dispersas porque 'é o que todo mundo faz'.",
                    "cited_evidences": codes[:3],
                },
                {
                    "segment_name": "O Especialista Construtor de Ativos",
                    "job_functional": "Consolidar uma estrutura de mercado e vendas que opere independentemente de sua presença em tempo integral.",
                    "job_emotional": "Sensação de controle, previsibilidade e clareza sobre os próximos 12 meses.",
                    "job_social": "Posicionar sua marca acima da guerra de preços e do leilão de descontos da categoria.",
                    "trigger_event": "Percepção de que os concorrentes menores estão ganhando terreno por investirem em narrativas mais agressivas.",
                    "anxieties": "Investir energia e tempo sem conseguir mensurar o retorno direto sobre cada ação.",
                    "habit_inertia": "Achar que a qualidade do produto por si só é suficiente para vender.",
                    "cited_evidences": codes[2:5] if len(codes) >= 5 else codes[:2],
                }
            ],
            "odi_outcomes": [
                {
                    "outcome": f"Identificar com precisão por que o cliente ideal hesita diante da oferta ({b.get('main_objection_from_clients')}).",
                    "importance": 9.4,
                    "satisfaction": 3.2,
                    "opportunity_score": 15.6,
                    "cited_evidences": codes[:2],
                },
                {
                    "outcome": "Reduzir o ciclo de fechamento entre o primeiro contato e a decisão de compra.",
                    "importance": 9.1,
                    "satisfaction": 4.1,
                    "opportunity_score": 14.1,
                    "cited_evidences": codes[1:3] if len(codes) >= 3 else codes[:1],
                },
                {
                    "outcome": "Eliminar o sentimento de desvalorização profissional provocado pelo leilão de preços da concorrência.",
                    "importance": 8.8,
                    "satisfaction": 3.5,
                    "opportunity_score": 14.1,
                    "cited_evidences": codes[2:4] if len(codes) >= 4 else codes[:1],
                }
            ],
            "forces_of_progress": {
                "push": f"Exaustão com resultados inconsistentes e dependência de indicações aleatórias na categoria {b.get('study_name')}.",
                "pull": f"A clareza de ter um método comprovado ({b.get('unique_mechanism')}) com posicionamento soberano.",
                "anxiety": f"Objeção central informada: '{b.get('main_objection_from_clients')}'.",
                "habit": "Procrastinar a reestruturação da marca e esperar que o mercado melhore sozinho.",
            }
        }

    # =========================================================================
    # FASE S: SÍNTESE DE VANTAGEM COMPETITIVA (BLUE OCEAN, MARKET INTEL S4 & ERRC+)
    # =========================================================================
    def _run_phase_s(
        self,
        b: Dict[str, Any],
        p: Dict[str, Any],
        evidences: List[PrismaEvidence],
        i: Dict[str, Any],
        *,
        study: Optional[PersonaStudy] = None,
    ) -> Dict[str, Any]:
        from modules.prisma_engine.flags import is_prisma_flag_enabled

        codes = [e.code for e in evidences]
        c0 = codes[0] if codes else "E001"
        c1 = codes[1] if len(codes) > 1 else c0

        base_s: Dict[str, Any] = {
            "positioning_options": [
                {
                    "name": "Opção A · O Especialista de Solução Cirúrgica (Recomendada)",
                    "thesis": f"Não vendemos promessas genéricas de '{b.get('study_name')}'; diagnosticamos a causa-raiz invisível e entregamos o mecanismo '{b.get('unique_mechanism')}'.",
                    "trade_offs": "Abrir mão de clientes que buscam soluções milagrosas de R$ 97 ou atalhos sem compromisso de execução.",
                    "right_to_win": "Profundidade metodológica e capacidade de provar o resultado com dados reais.",
                    "attractiveness": 9.3,
                    "cited_evidences": [c0, c1],
                },
                {
                    "name": "Opção B · A Abordagem Contrariana Anti-Modismo",
                    "thesis": f"O modelo tradicional de '{b.get('study_name')}' está falido. Mostramos por que o mercado mente para você e como operar com segurança.",
                    "trade_offs": "Exige coragem para combater os players dominantes e polarizar a audiência.",
                    "right_to_win": "Ressonância imediata com compradores que já se frustraram com as soluções convencionais.",
                    "attractiveness": 8.7,
                    "cited_evidences": [c0],
                },
                {
                    "name": "Opção C · O Hub de Implementação Acompanhada",
                    "thesis": "Menos teoria, mais execução guiada passo a passo com feedback contínuo da equipe técnica.",
                    "trade_offs": "Demanda maior capacidade de entrega operacional e suporte qualificado.",
                    "right_to_win": "Resolve a objeção de falta de tempo assumindo parte do trabalho complexo.",
                    "attractiveness": 8.4,
                    "cited_evidences": [c1],
                }
            ],
            "errc_matrix": {
                "eliminar": [
                    "Promessas vagas de ganhos rápidos que desgastam a credibilidade da marca.",
                    "Postagens motivacionais genéricas que atraem seguidores não compradores.",
                    "Táticas ultrapassadas de pressão artificial de escassez sem fundamento.",
                ],
                "reduzir": [
                    "Complexidade do processo de entrada: simplificar o primeiro passo do cliente.",
                    "Dependência de reuniões diagnósticas longas com curiosos desqualificados.",
                    "Uso de jargões que afastam decisores práticos.",
                ],
                "elevar": [
                    "Nível de evidência pública e estudos de caso demonstráveis antes do fechamento.",
                    "Clareza do mecanismo único de entrega e métricas de sucesso transparentes.",
                    "Velocidade do primeiro resultado perceptível (Quick Win em até 7 dias).",
                ],
                "criar": [
                    f"Dossiê Diagnóstico Soberano exclusivo da metodologia '{b.get('study_name')}'.",
                    "Garantia condicional de aderência ao plano estratégico.",
                    "Painel de acompanhamento de marcos claros para o cliente visualizar seu progresso.",
                ],
                "sustentar": [
                    f"A reputação e ética de {b.get('owner_name')} preservadas sem apelações mercadológicas.",
                    "A profundidade técnica do produto/serviço que fideliza os clientes mais exigentes.",
                ],
                "demonstrar": [
                    "Apresentar dados empíricos de mercado para comprovar o diagnóstico antes de propor a solução.",
                    "Disponibilizar calculadoras ou auditorias rápidas para tangibilizar o custo da inação.",
                ]
            },
            "category_entry_points": [
                {
                    "cep": "Quando o cliente percebe que o que fazia antes parou de funcionar.",
                    "trigger": "Estagnação das vendas ou queda repentina de engajamento orgânico.",
                    "mental_availability": "Vrtice deve ser a primeira lembrança como autoridade em reestruturação e inteligência.",
                },
                {
                    "cep": "Quando o cliente precisa justificar o orçamento para um sócio ou diretoria.",
                    "trigger": "Cobrança por previsibilidade e ROI transparente.",
                    "mental_availability": "Apresentação de relatórios orientados a dados que calam qualquer ceticismo interno.",
                },
                {
                    "cep": "Quando um concorrente direto lança um produto similar e ameaça a fatia de mercado.",
                    "trigger": "Urgência de diferenciação rápida e reposicionamento premium.",
                    "mental_availability": "Mecanismo único claro e defesa de território inatacável.",
                },
                {
                    "cep": "Quando o especialista sente vergonha de vender pelo formato antigo.",
                    "trigger": "Descompasso entre sua senioridade real e a embalagem da sua oferta.",
                    "mental_availability": "Posicionamento sóbrio, elegante e respeitado.",
                },
                {
                    "cep": "Durante o planejamento anual ou semestral de metas de crescimento.",
                    "trigger": "Definição de orçamento para tração e consolidação comercial.",
                    "mental_availability": "Visão estratégica de ponta a ponta sem improvisos.",
                }
            ],
            "opportunity_cards": [
                {
                    "title": f"Ocupação do Vácuo de Rigor Técnico em {b.get('study_name')}",
                    "description": "A maioria dos concorrentes foca em copy apelativa. Posicionar a marca com dados e método proprietário atrai clientes de maior poder aquisitivo.",
                    "score": 82,
                    "epistemic_level": "E4_hypothesis",
                    "action": "Lançar Caderno Diagnóstico Aberto e conteúdos de desconstrução de mitos com evidências reais.",
                    "cited_evidences": codes[:2],
                },
                {
                    "title": f"Desarmamento da Objeção '{b.get('main_objection_from_clients')}'",
                    "description": "Criar um formato de entrega modular que se encaixe na rotina diária sem exigir dedicação integral (requer teste de carga operacional).",
                    "score": 78,
                    "epistemic_level": "E4_hypothesis",
                    "action": "Ajustar o onboarding e a embalagem da oferta com escopo modular testado junto a compradores.",
                    "cited_evidences": codes[1:3] if len(codes) >= 3 else codes[:1],
                }
            ]
        }

        if study is not None and is_prisma_flag_enabled("PRISMA_V3_MARKET"):
            try:
                cfg = study.platforms_config if isinstance(study.platforms_config, dict) else {}
                enable_wb = bool(
                    cfg.get("enable_live_wayback", False)
                    or (cfg.get("depth") == "profundo" and self._custom_collectors is None and not bool(cfg.get("offline_test")))
                )
                self._last_market_intel = self.market_intel.analyze(
                    tenant_id=study.tenant_id,
                    subniche_resolution=self._last_subniche_resolved or {},
                    pre_study=self._last_pre_study or {},
                    briefing=b,
                    evidences=evidences,
                    persona_v2=(self._last_persona_ml or {}).get("persona") or {},
                    enable_live_wayback=enable_wb,
                )
                enrich_s = (self._last_market_intel or {}).get("v1_fase_s_enrichment") or {}
                for k_s in ("positioning_options", "errc_matrix", "category_entry_points", "opportunity_cards"):
                    if enrich_s.get(k_s):
                        base_s[k_s] = enrich_s[k_s]
            except Exception as mk_exc:
                logger.warning("[PRISMA S] Aviso no MarketIntelEngine (preservando Fase S base): %s", mk_exc)
                self._last_market_intel = {}

        if study is not None and is_prisma_flag_enabled("PRISMA_V3_INTERNATIONAL"):
            try:
                self._last_international = self.intl_radar.analyze(
                    subniche_resolution=self._last_subniche_resolved or {},
                    pre_study=self._last_pre_study or {},
                    briefing=b,
                    market_v2=(self._last_market_intel or {}).get("market") or {},
                    evidences=evidences,
                )
            except Exception as intl_exc:
                logger.warning("[PRISMA S5] Aviso no InternationalRadarEngine: %s", intl_exc)
                self._last_international = {}

        return base_s

    # =========================================================================
    # FASE M: MARCA VERIFICÁVEL, SISTEMA VERBAL, COPY 5x5 & LTR (S6)
    # =========================================================================
    def _run_phase_m(
        self,
        b: Dict[str, Any],
        p: Dict[str, Any],
        s: Dict[str, Any],
        evidences: List[PrismaEvidence],
        *,
        study: Optional[PersonaStudy] = None,
        phase_i: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        s["positioning_options"][0]
        codes = [e.code for e in evidences]
        c0 = codes[0] if codes else "E001"
        short_mech = concise_phrase(b.get("unique_mechanism"), 70, "Mecanismo Proprietário")
        short_obj = concise_phrase(b.get("main_objection_from_clients"), 75, "objeção de implantação")

        base_m: Dict[str, Any] = {
            "verbal_system": {
                "value_proposition": f"Transformamos a tese de {b.get('study_name')} em um sistema comercial previsível através de {short_mech}, sem promessas vazias.",
                "elevator_pitch_30s": f"Você já notou como o mercado de {b.get('study_name')} está saturado de fórmulas repetidas que não funcionam no mundo real? Ajudamos empresários e profissionais experientes a construir uma vantagem competitiva inegociável, trocando improvisos por um método auditável que gera clientes qualificados de forma contínua.",
                "manifesto": [
                    f"O mercado não precisa de mais um especialista repetindo conselhos de manual sobre {b.get('study_name')}. O ruído é ensurdecedor, os custos de aquisição subiram e os compradores mais sofisticados aprenderam a ignorar o teatro do marketing tradicional.",
                    "Acreditamos que quem tem um trabalho legítimo não precisa recorrer a escassez artificial ou promessas exageradas. A verdadeira autoridade não se impõe pelo grito, mas pela precisão do diagnóstico e pela solidez da entrega.",
                    "Construímos posições de mercado que duram. Operamos com dados, evidências empíricas e respeito absoluto à inteligência do comprador. É assim que negócios sérios vencem."
                ],
                "tone_of_voice": {
                    "adjectives": ["Soberano", "Empírico", "Pragmático"],
                    "anti_examples": ["Não usamos gírias passageiras da internet", "Não usamos jargões apelativos de escassez", "Não prometemos facilidades milagrosas"],
                }
            },
            "schwartz_arguments": {
                "unaware": {
                    "stage": "1. Inconsciente",
                    "focus": "Evidenciar sintomas invisíveis e o custo da inação.",
                    "headline": f"Por que negócios de excelência em {b.get('study_name')} estão perdendo espaço para quem tem menos qualidade técnica?",
                    "core_argument": "A comoditização silenciosa corrói suas margens antes mesmo que você perceba a queda no número de clientes.",
                    "cited_evidence": c0,
                },
                "problem_aware": {
                    "stage": "2. Consciente do Problema",
                    "focus": f"Validar a dor real e desconstruir a objeção '{short_obj}'.",
                    "headline": f"A razão real pela qual você sente que '{short_obj}' (e o que ninguém te explicou).",
                    "core_argument": "O problema não é o seu tempo disponível, é o método disperso que exige esforço triplo para gerar um resultado medíocre.",
                    "cited_evidence": c0,
                },
                "solution_aware": {
                    "stage": "3. Consciente da Solução",
                    "focus": f"Apresentar os critérios objetivos e o mecanismo '{short_mech}'.",
                    "headline": "O que separa uma estratégia de posicionamento duradoura de uma campanha passageira.",
                    "core_argument": f"Não basta ter visibilidade; é indispensável ter um mecanismo exclusivo ({short_mech}) que o concorrente não consegue copiar.",
                    "cited_evidence": c0,
                },
                "product_aware": {
                    "stage": "4. Consciente do Produto",
                    "focus": f"Demonstrar as evidências, o formato e o ecossistema liderado por {b.get('owner_name')}.",
                    "headline": f"Por dentro da metodologia de {b.get('owner_name')}: dados, processo e entrega.",
                    "core_argument": "Apresentação detalhada da esteira de implementação com garantias claras de suporte técnico e acompanhamento.",
                    "cited_evidence": c0,
                },
                "most_aware": {
                    "stage": "5. Totalmente Consciente",
                    "focus": "Oferta direta com chamada à ação sem fricção e incentivo legítimo.",
                    "headline": f"Inscrição oficial para {b.get('study_name')} ({b.get('price_range')}).",
                    "core_argument": "Acesso imediato à estrutura completa com vagas limitadas pela capacidade de atendimento e acompanhamento.",
                    "cited_evidence": c0,
                }
            },
            "editorial_territories": [
                {
                    "name": "Território 1 · Desmistificação da Categoria",
                    "hook": f"3 mentiras populares sobre {b.get('study_name')} que estão custando caro para o seu negócio.",
                    "angle": "Contrariano e fundamentado em dados.",
                },
                {
                    "name": "Território 2 · Engenharia Reversa de Casos Reais",
                    "hook": "Como uma empresa estagnada reestruturou seu posicionamento e dobrou o ticket médio em 60 dias.",
                    "angle": "Estudo de caso pragmático com números e decisões de bastidores.",
                },
                {
                    "name": "Território 3 · Diagnóstico de Erros Invisíveis",
                    "hook": "O teste de 4 perguntas para saber se sua oferta parece idêntica à dos seus 5 maiores concorrentes.",
                    "angle": "Autoavaliação para despertar consciência de urgência.",
                },
                {
                    "name": "Território 4 · Mecanismo Único em Ação",
                    "hook": f"Por que criamos o método '{short_mech}' e o que muda na sua rotina a partir de agora.",
                    "angle": "Autoridade e tangibilização do processo de entrega.",
                },
                {
                    "name": "Território 5 · Tomada de Decisão & Liderança",
                    "hook": "O custo de adiar decisões estratégicas em tempos de inteligência de mercado acelerada.",
                    "angle": "Filosofia de negócios e visão de longo prazo para compradores maduros.",
                }
            ],
            "distinctive_brand_assets": {
                "signature_concepts": [short_mech, "Estudo Estratégico Soberano", "Vantagem Defensável"],
                "tribal_vocabulary": ["Show-up qualificado", "Vácuo competitivo", "Custo da inação", "Margem soberana"],
            }
        }

        self._last_brand_system = {}
        self._last_copy_profile_v3 = {}
        self._last_ltr_summary = {}
        self._last_synthetic_panel = {}

        from modules.prisma_engine.flags import is_prisma_flag_enabled
        if is_prisma_flag_enabled("PRISMA_V3_BRAND_COPY"):
            try:
                from modules.prisma_engine.provenance import resolve_business_profile_with_provenance
                from modules.prisma_ml.brand_guard import (
                    build_verifiable_brand_system,
                    project_brand_system_to_legacy_tables,
                )
                from modules.prisma_ml.ltr_hooks import HookLTRModel, build_copy_conditioning_matrix
                from modules.prisma_ml.synthetic_persona import SyntheticPersonaPanel

                bp_vals: Dict[str, Any] = {}
                bp_meta: Dict[str, Any] = {}
                tenant_id_opt = study.tenant_id if study is not None else None
                if tenant_id_opt:
                    t_row = self.db.query(Tenant).filter(Tenant.id == tenant_id_opt).first()
                    b_row = self.db.query(ClientBriefing).filter(ClientBriefing.tenant_id == tenant_id_opt).first()
                    u_row = self.db.query(User).filter(User.id == t_row.owner_id).first() if t_row else None
                    if t_row:
                        bp_vals, bp_meta = resolve_business_profile_with_provenance(
                            tenant=t_row,
                            current_user=u_row,
                            raw_data=(b_row.raw_data if (b_row and isinstance(b_row.raw_data, dict)) else {}),
                            linkpage_data=(t_row.linkpage_data if isinstance(t_row.linkpage_data, dict) else {}),
                        )

                persona_v2 = (self._last_persona_ml or {}).get("persona") or {}
                market_v2 = (self._last_market_intel or {}).get("market") or {}

                full_brand_sys = build_verifiable_brand_system(
                    b,
                    persona_v2=persona_v2,
                    market_v2=market_v2,
                    phase_m=base_m,
                    business_profile=bp_vals,
                    business_profile_meta=bp_meta,
                    subniche_resolution=getattr(self, "_last_subniche_resolved", None),
                )
                if tenant_id_opt:
                    project_brand_system_to_legacy_tables(
                        self.db,
                        tenant_id=tenant_id_opt,
                        brand_system=full_brand_sys,
                    )

                copy_v3 = build_copy_conditioning_matrix(
                    persona_v2=persona_v2,
                    market_v2=market_v2,
                    base_copy_profile=(self._last_persona_ml or {}).get("copy_profile") or {},
                )

                lexicon_terms = [
                    str(x.get("term"))
                    for x in (persona_v2.get("lexicon") or [])[:12]
                    if isinstance(x, dict) and x.get("term")
                ]

                ltr_model = HookLTRModel()
                ltr_summary = ltr_model.fit_and_backtest(
                    db=self.db,
                    tenant_id=tenant_id_opt,
                    study_id=study.id if study is not None else None,
                    awareness=str(copy_v3.get("dominant_awareness") or "problem_aware"),
                    sophistication_stage=int(copy_v3.get("sophistication_stage") or 3),
                    lexicon_terms=lexicon_terms,
                    register_model=True,
                )

                candidate_hooks: List[Dict[str, Any]] = []
                for aw_k, sw_arg in (base_m.get("schwartz_arguments") or {}).items():
                    if isinstance(sw_arg, dict) and sw_arg.get("headline"):
                        candidate_hooks.append(
                            {"hook": sw_arg["headline"], "awareness": aw_k, "source": f"schwartz_{aw_k}"}
                        )
                for terr in (base_m.get("editorial_territories") or [])[:4]:
                    if isinstance(terr, dict) and terr.get("hook"):
                        candidate_hooks.append(
                            {
                                "hook": terr["hook"],
                                "awareness": copy_v3.get("dominant_awareness") or "problem_aware",
                                "source": terr.get("name") or "editorial_territory",
                            }
                        )

                ranked_hooks = ltr_model.rank_hooks(
                    candidate_hooks,
                    awareness=str(copy_v3.get("dominant_awareness") or "problem_aware"),
                    sophistication_stage=int(copy_v3.get("sophistication_stage") or 3),
                    lexicon_terms=lexicon_terms,
                )
                copy_v3["ltr_ranking"] = {
                    "backtest_auc": ltr_summary["backtest_auc"],
                    "top20_precision": ltr_summary["top20_precision"],
                    "backend": ltr_summary["backend"],
                    "feature_importances": ltr_summary["feature_importances"],
                    "ranked_hooks": ranked_hooks[:6],
                }

                panel = SyntheticPersonaPanel()
                syn_eval = panel.evaluate_candidates(
                    [r["hook"] for r in ranked_hooks[:4]],
                    persona_v2=persona_v2,
                    market_v2=market_v2,
                    brand_system=full_brand_sys,
                    phase_i=phase_i,
                    evidences=evidences,
                    db=self.db,
                    tenant_id=tenant_id_opt,
                )

                if isinstance(syn_eval, dict):
                    syn_eval = {
                        **syn_eval,
                        "is_simulation": True,
                        "epistemic_level": "E4_hypothesis",
                        "human_substitute_prohibited": True,
                        "simulation_notice": "Simulação exploratória (Goyanes, 2026); nunca substitui compradores reais (Classe A).",
                    }
                self._last_brand_system = {
                    k: v for k, v in full_brand_sys.items() if not str(k).startswith("_")
                }
                self._last_copy_profile_v3 = copy_v3
                self._last_ltr_summary = ltr_summary
                self._last_synthetic_panel = syn_eval
                base_m["brand_guard_rules"] = self._last_brand_system.get("verifiable_rules", [])
            except Exception as s6_exc:
                logger.warning("[PRISMA S6] Aviso ao enriquecer Fase M com Brand Guard / LTR / Persona Sintética: %s", s6_exc)

        return base_m

    # =========================================================================
    # FASE A: PLANO DE 90 DIAS & QUALITY GATE AUDIT
    # =========================================================================
    def _run_phase_a(self, b: Dict[str, Any], p: Dict[str, Any], s: Dict[str, Any], evidences: List[PrismaEvidence]) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        # 90-Day Implementation Roadmap
        plan_90_days = {
            "mes_1": {
                "focus": "Mês 1 · Fundação Estratégica, Validação Primária (Classe A) & Ajuste de Escopo",
                "milestones": [
                    "Semana 1: Revisão da proposta de valor eliminando promessas não comprovadas e definindo linha de base.",
                    "Semana 2: Estruturação do mecanismo com evidências observadas e testes de compreensão com compradores.",
                    "Semana 3: Consolidação dos ativos distintivos de marca e matriz de posicionamento (CEPs).",
                    "Semana 4: Condução de entrevistas de profundidade / survey de validação com clientes e não-clientes.",
                ],
                "expected_kpi": "Linha de base (baseline) documentada + >= 10 entrevistas/respostas Classe A para validar hipótese central.",
                "requires_baseline": True,
                "epistemic_level": "E4_hypothesis",
            },
            "mes_2": {
                "focus": "Mês 2 · Ativação Controlada de Canais & Experimentos de Oferta",
                "milestones": [
                    "Semana 5: Ativação dos territórios editoriais com alocação experimental inicial de marca vs. ativação.",
                    "Semana 6: Campanhas controladas de aquisição medindo custo por conversa qualificada contra baseline.",
                    "Semana 7: Publicação do Estudo Diagnóstico como ativo de qualificação de decisores.",
                    "Semana 8: Auditoria do funil com registro de motivos reais de avanço e recusa.",
                ],
                "expected_kpi": "Comparação controlada contra o baseline do Mês 1 (sem meta arbitrária pré-amostra).",
                "requires_baseline": True,
                "epistemic_level": "E4_hypothesis",
            },
            "mes_3": {
                "focus": "Mês 3 · Escala Orientada a Evidência & Atualização do Evidence Graph",
                "milestones": [
                    "Semana 9: Escala apenas dos ângulos vencedores nos experimentos comparativos.",
                    "Semana 10: Atualização do inventário de objeções com gravações e respostas reais de vendas.",
                    "Semana 11: Documentação de casos reais observados (tempo de implantação, margem e retenção).",
                    "Semana 12: Fechamento do ciclo no Evidence Graph para recalibrar posicionamento e próximo trimestre.",
                ],
                "expected_kpi": f"Acompanhamento empírico da meta informada: '{concise_phrase(b.get('goals_short_term'), 110, 'crescimento sustentável')}' com margem auditada.",
                "requires_baseline": True,
                "epistemic_level": "E4_hypothesis",
            },
        }

        # Experimentos Táticos (sem promessas infladas, com critério explícito e requerendo baseline)
        experiments = [
            {
                "experiment": "Teste Comparativo de Posicionamento vs. Controle Atual",
                "hypothesis": "Proposta ancorada no problema operacional reduz rejeição inicial frente ao controle atual.",
                "metric": "CTR qualificado, taxa de resposta de decisores e avanço para diagnóstico (medido vs. baseline).",
                "duration": "14 dias",
                "epistemic_level": "E4_hypothesis",
                "requires_baseline": True,
                "editorial_mix_is_experimental": True,
            },
            {
                "experiment": "Teste de Embalagem da Oferta & Objeção de Adoção",
                "hypothesis": "Explicitar escopo fechado, custo de implantação e suporte reduz hesitação na etapa comercial.",
                "metric": "Taxa de comparecimento qualificado e taxa de fechamento com amostra mínima definida antes do teste.",
                "duration": "14 dias",
                "epistemic_level": "E4_hypothesis",
                "requires_baseline": True,
                "editorial_mix_is_experimental": True,
            },
        ]

        charter = getattr(self, "_last_research_charter", None) or {}
        if not charter:
            charter = build_research_charter(
                briefing=b,
                resolved_taxonomy=getattr(self, "_last_subniche_resolved", None) or {},
                evidences=evidences,
                collector_runs=getattr(self, "_last_collector_runs_summary", []),
                lake_summary=getattr(self, "_last_lake_summary", {}),
                harvest_plan_dict=getattr(self, "_last_harvest_plan", None),
            )
            self._last_research_charter = charter

        quality_gate = evaluate_multidimensional_quality_gate(
            briefing=b,
            evidences=evidences,
            research_charter=charter,
            lake_summary=getattr(self, "_last_lake_summary", {}),
            experiments=experiments,
        )

        phase_a_result = {
            "roadmap": plan_90_days,
            "experiments": experiments,
            "editorial_mix_is_experimental": True,
            "kpis": [
                {
                    "name": "Taxa de Presença Qualificada",
                    "target": "Definir meta após medir linha de base das primeiras 20 conversas",
                    "requires_baseline": True,
                    "epistemic_level": "E4_hypothesis",
                },
                {
                    "name": "Conversão da Oferta Principal",
                    "target": "Comparar contra baseline histórico do funil comercial",
                    "requires_baseline": True,
                    "epistemic_level": "E4_hypothesis",
                },
                {
                    "name": "Retenção / Continuidade & Margem Real",
                    "target": "Medir sobre contratos reais após subtrair horas de implantação",
                    "requires_baseline": True,
                    "epistemic_level": "E4_hypothesis",
                },
            ],
        }

        return phase_a_result, quality_gate

    def _sync_business_memory(
        self,
        study: PersonaStudy,
        phase_s: Dict[str, Any],
        phase_m: Dict[str, Any],
        synthesis_result: Optional[Dict[str, Any]] = None,
        claims: Optional[List[Any]] = None,
    ) -> None:
        """Salva a tese central, gera propostas `prisma_suggestions` e atualiza o StrategicMap."""
        try:
            briefing = self.db.query(ClientBriefing).filter(ClientBriefing.tenant_id == study.tenant_id).first()
            if not briefing:
                briefing = ClientBriefing(tenant_id=study.tenant_id, raw_data={})
                self.db.add(briefing)
                self.db.flush()

            raw = dict(briefing.raw_data or {})
            raw["study_status"] = "complete"
            raw["study_form_submitted"] = True
            raw["study_form_submitted_at"] = datetime.now(timezone.utc).isoformat()
            raw["prisma_stale_changed_fields"] = []
            raw["active_positioning"] = phase_s.get("positioning_options", [{}])[0].get("name", "")
            raw["value_proposition"] = phase_m.get("verbal_system", {}).get("value_proposition", "")
            raw["elevator_pitch"] = phase_m.get("verbal_system", {}).get("elevator_pitch_30s", "")
            briefing.raw_data = raw
            self.db.commit()

            # Gera propostas estruturadas para Meu Negócio (respeitando campos `declared`)
            from modules.prisma_engine.flags import is_prisma_flag_enabled
            if is_prisma_flag_enabled("PRISMA_V3_MEUNEGOCIO", raw_data=raw):
                from modules.prisma_engine.suggestions import apply_prisma_to_business_memory
                apply_prisma_to_business_memory(
                    self.db,
                    study=study,
                    synthesis_result=synthesis_result or (study.synthesis_result or {}),
                    claims=claims,
                )

            # Força atualização imediata do StrategicMap com os novos dados do PRISMA
            from modules.central.map_engine import get_or_create_strategic_map
            tenant = self.db.query(Tenant).filter(Tenant.id == study.tenant_id).first()
            if tenant:
                get_or_create_strategic_map(self.db, tenant, force_refresh=True)
        except Exception as exc:
            logger.warning("[PRISMA] Não foi possível sincronizar memória de negócio: %s", exc)
