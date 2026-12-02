"""
MARCO ZERO — Ponto Único de Leitura e Projeção de Dossiês PRISMA (`dossier_store`).

Resolve:
- B1: Divergência de status (`"complete"` vs `"completed"`) e coluna (`synthesis_result` vs `result_Json` inexistente).
- B2: Consultas duplicadas e divergentes de "último estudo" espalhadas em múltiplos motores.
- Compatibilidade v1 <-> v2: Congela o contrato `v1` (`fase_p..fase_a`) esperado por
  `map_engine`, `editorial_blueprint`, `plan_engine`, `dossier_engine`, `partner_hub` e `triangulation`,
  permitindo evolução segura para `schema_version=2` em shadow mode.
"""
from __future__ import annotations

from typing import Any, Dict, Optional, Tuple

from sqlalchemy import desc
from sqlalchemy.orm import Session

from database.models import ClientBriefing, PersonaStudy
from modules.prisma_engine.flags import V1_COMPAT_RETENTION_RELEASES, is_prisma_flag_enabled

COMPLETED_STATUSES: Tuple[str, ...] = ("complete", "completed")


def is_prisma_study(study: Optional[PersonaStudy]) -> bool:
    """Identifica se um registro `PersonaStudy` pertence ao pipeline PRISMA."""
    if study is None:
        return False
    cfg = study.platforms_config if isinstance(study.platforms_config, dict) else {}
    if cfg.get("method") == "PRISMA":
        return True
    res = study.synthesis_result if isinstance(study.synthesis_result, dict) else {}
    return any(k in res for k in ("fase_p", "fase_r", "fase_i", "fase_s", "fase_m", "fase_a"))


def extract_synthesis_dict(study: Optional[PersonaStudy]) -> Dict[str, Any]:
    """Extrai com segurança o dicionário consolidado do estudo (`synthesis_result`)."""
    if study is None:
        return {}
    if isinstance(study.synthesis_result, dict):
        return study.synthesis_result
    # Fallback defensivo caso algum mock legado tenha injetado atributo dinâmico
    legacy = getattr(study, "result_Json", None)
    if isinstance(legacy, dict):
        return legacy
    return {}


def project_to_v1(raw_result: Dict[str, Any]) -> Dict[str, Any]:
    """
    Garante que qualquer payload (v1 ou futuro v2) exponha as chaves canônicas v1:
    `briefing_summary`, `stats`, `fase_p`, `fase_r`, `fase_i`, `fase_s`, `fase_m`, `fase_a`.
    """
    if not isinstance(raw_result, dict) or not raw_result:
        return {}

    projected = dict(raw_result)
    projected.setdefault("schema_version", raw_result.get("schema_version", 1))
    projected.setdefault("briefing_summary", raw_result.get("briefing_summary") or {})
    projected.setdefault("stats", raw_result.get("stats") or {})

    # Se for um payload v2 puro sem alguma chave fase_*, projeta de persona/market/brand_system/copy_profile
    persona_v2 = raw_result.get("persona") if isinstance(raw_result.get("persona"), dict) else {}
    market_v2 = raw_result.get("market") if isinstance(raw_result.get("market"), dict) else {}
    brand_v2 = raw_result.get("brand_system") if isinstance(raw_result.get("brand_system"), dict) else {}
    copy_v2 = raw_result.get("copy_profile") if isinstance(raw_result.get("copy_profile"), dict) else {}

    fase_p = dict(raw_result.get("fase_p") or {})
    if not fase_p and market_v2:
        fase_p["commercial_bottleneck"] = market_v2.get("commercial_bottleneck") or ""
    projected["fase_p"] = fase_p

    fase_r = dict(raw_result.get("fase_r") or {})
    if not fase_r and persona_v2.get("voice_bank"):
        fase_r["sample_highlights"] = [
            {"code": f"V{idx + 1:03d}", "excerpt": q if isinstance(q, str) else q.get("excerpt", "")}
            for idx, q in enumerate(persona_v2.get("voice_bank")[:8])
        ]
    projected["fase_r"] = fase_r

    fase_i = dict(raw_result.get("fase_i") or {})
    if not fase_i and persona_v2:
        if persona_v2.get("subpersonas"):
            fase_i["segments"] = persona_v2["subpersonas"]
        if persona_v2.get("odi_outcomes"):
            fase_i["odi_outcomes"] = persona_v2["odi_outcomes"]
    projected["fase_i"] = fase_i

    fase_s = dict(raw_result.get("fase_s") or {})
    if not fase_s and (market_v2 or brand_v2):
        if brand_v2.get("positioning_options"):
            fase_s["positioning_options"] = brand_v2["positioning_options"]
        if market_v2.get("errc"):
            fase_s["errc_matrix"] = market_v2["errc"]
        if market_v2.get("category_entry_points"):
            fase_s["category_entry_points"] = market_v2["category_entry_points"]
    projected["fase_s"] = fase_s

    fase_m = dict(raw_result.get("fase_m") or {})
    if not fase_m and (brand_v2 or copy_v2):
        if brand_v2.get("verbal_system"):
            fase_m["verbal_system"] = brand_v2["verbal_system"]
        if copy_v2.get("editorial_territories"):
            fase_m["editorial_territories"] = copy_v2["editorial_territories"]
        if copy_v2.get("schwartz_arguments"):
            fase_m["schwartz_arguments"] = copy_v2["schwartz_arguments"]
    projected["fase_m"] = fase_m

    projected["fase_a"] = dict(raw_result.get("fase_a") or {})
    return projected


def get_latest_dossier(
    db: Session,
    tenant_id: int,
    *,
    only_completed: bool = True,
    prisma_only: bool = False,
    require_synthesis: bool = False,
) -> Optional[PersonaStudy]:
    """
    Retorna o estudo mais recente do `tenant_id` segundo critérios padronizados.
    Ordena por `id DESC` (monotônico e determinístico mesmo em inserções no mesmo segundo).
    """
    try:
        from modules.prisma_engine.schema_init import ensure_prisma_v3_s1_schema
        if db.bind is not None:
            ensure_prisma_v3_s1_schema(db.bind)
    except Exception:
        pass

    query = db.query(PersonaStudy).filter(PersonaStudy.tenant_id == tenant_id)
    if only_completed:
        query = query.filter(PersonaStudy.status.in_(COMPLETED_STATUSES))

    candidates = query.order_by(desc(PersonaStudy.id)).limit(15).all()
    for study in candidates:
        if prisma_only and not is_prisma_study(study):
            continue
        if require_synthesis and not extract_synthesis_dict(study):
            continue
        return study
    return None


def get_latest_study_attempt(
    db: Session,
    tenant_id: int,
    *,
    prisma_only: bool = False,
) -> Optional[PersonaStudy]:
    """Retorna a tentativa mais recente de estudo (qualquer status: queued, extracting, complete, error)."""
    return get_latest_dossier(
        db,
        tenant_id,
        only_completed=False,
        prisma_only=prisma_only,
        require_synthesis=False,
    )


def has_any_study(db: Session, tenant_id: int) -> bool:
    """Indica se o tenant possui qualquer estudo iniciado ou concluído."""
    return (
        db.query(PersonaStudy.id)
        .filter(PersonaStudy.tenant_id == tenant_id)
        .limit(1)
        .first()
        is not None
    )


def count_tenant_studies(
    db: Session,
    tenant_id: int,
    *,
    only_completed: bool = False,
) -> int:
    """Conta estudos do tenant de forma consistente (usado em Partner Hub e diagnósticos)."""
    q = db.query(PersonaStudy).filter(PersonaStudy.tenant_id == tenant_id)
    if only_completed:
        q = q.filter(PersonaStudy.status.in_(COMPLETED_STATUSES))
    return q.count()


def build_four_tabs_view(raw_result: Dict[str, Any]) -> Dict[str, Any]:
    """
    Organiza os blocos do Dossiê PRISMA v3 na arquitetura canônica de 4 Abas do Sprint S8
    (`persona`, `mercado`, `marca`, `estrategia`) com códigos de evidência clicáveis preservados.
    """
    if not isinstance(raw_result, dict) or not raw_result:
        return {}
    v1 = project_to_v1(raw_result)
    claims = list(raw_result.get("claims") or [])

    def _claims_for(pillars: Tuple[str, ...]) -> list:
        return [
            c
            for c in claims
            if isinstance(c, dict) and str(c.get("pillar") or "persona").lower() in pillars
        ]

    return {
        "persona": {
            "persona_ml": raw_result.get("persona") or {},
            "segments": (v1.get("fase_i") or {}).get("segments") or [],
            "odi_outcomes": (v1.get("fase_i") or {}).get("odi_outcomes") or [],
            "forces_of_progress": (v1.get("fase_i") or {}).get("forces_of_progress") or {},
            "sample_highlights": (v1.get("fase_r") or {}).get("sample_highlights") or [],
            "claims": _claims_for(("persona",)),
        },
        "mercado": {
            "market_intel": raw_result.get("market") or {},
            "international_radar": raw_result.get("international") or {},
            "seasonality": raw_result.get("seasonality") or {},
            "errc_matrix": (v1.get("fase_s") or {}).get("errc_matrix") or {},
            "category_entry_points": (v1.get("fase_s") or {}).get("category_entry_points") or [],
            "commercial_bottleneck": (v1.get("fase_p") or {}).get("commercial_bottleneck") or "",
            "claims": _claims_for(("mercado", "market")),
        },
        "marca": {
            "brand_system": raw_result.get("brand_system") or {},
            "copy_profile": raw_result.get("copy_profile") or {},
            "positioning_options": (v1.get("fase_s") or {}).get("positioning_options") or [],
            "verbal_system": (v1.get("fase_m") or {}).get("verbal_system") or {},
            "claims": _claims_for(("branding", "marca")),
        },
        "estrategia": {
            "levers": (v1.get("fase_p") or {}).get("levers") or [],
            "schwartz_arguments": (v1.get("fase_m") or {}).get("schwartz_arguments") or {},
            "editorial_territories": (v1.get("fase_m") or {}).get("editorial_territories") or [],
            "roadmap_90d": (v1.get("fase_a") or {}).get("roadmap") or (v1.get("fase_a") or {}).get("ninety_day_plan") or {},
            "annex_h": raw_result.get("annex_h") or {},
            "confidence_report": raw_result.get("confidence_report") or {},
            "claims": _claims_for(("estrategia", "strategy", "copy")),
        },
    }


def get_dossier_view(
    study: Optional[PersonaStudy],
    *,
    version: str = "v1",
) -> Dict[str, Any]:
    """
    Retorna a visão normalizada do dossiê de um `PersonaStudy`.
    - `version="v1"`: garante exclusivamente o contrato v1 congelado (`fase_p..fase_a`), mantido por 2 releases.
    - `version="v2"` / `"v3"`: retorna o dicionário integral v3 + `four_tabs` + projeção `project_to_v1` garantida.
    """
    raw = extract_synthesis_dict(study)
    if not raw:
        return {}
    v1 = project_to_v1(raw)
    if version == "v1":
        v1_compat = dict(v1)
        v1_compat["active_contract"] = "v1"
        v1_compat["v1_compat_retained_releases"] = V1_COMPAT_RETENTION_RELEASES
        return v1_compat

    if version == "v1_strict":
        v1_only: Dict[str, Any] = {
            k: v1.get(k)
            for k in ("schema_version", "briefing_summary", "stats", "fase_p", "fase_r", "fase_i", "fase_s", "fase_m", "fase_a")
        }
        v1_only["schema_version"] = 1
        v1_only["active_contract"] = "v1"
        v1_only["v1_compat_retained_releases"] = V1_COMPAT_RETENTION_RELEASES
        if "version" in raw:
            v1_only["version"] = raw["version"]
        if "audit" in raw:
            v1_only["audit"] = raw["audit"]
        return v1_only

    merged = dict(raw)
    for k in ("schema_version", "briefing_summary", "stats", "fase_p", "fase_r", "fase_i", "fase_s", "fase_m", "fase_a"):
        merged[k] = v1.get(k)
    merged["four_tabs"] = build_four_tabs_view(merged)
    merged["active_contract"] = "v3"
    merged["v1_compat_retained_releases"] = V1_COMPAT_RETENTION_RELEASES
    return merged


def get_tenant_active_dossier_view(
    db: Session,
    tenant_id: int,
    study: Optional[PersonaStudy] = None,
) -> Dict[str, Any]:
    """
    Resolve automaticamente `v3` (padrão S8) ou `v1` (rollback instantâneo por tenant via `PRISMA_V3_DEFAULT=False`),
    preservando `project_to_v1` em ambos os modos por 2 releases.
    """
    target_study = study or get_latest_dossier(db, tenant_id, only_completed=True)
    if not target_study:
        return {}
    briefing = db.query(ClientBriefing).filter(ClientBriefing.tenant_id == tenant_id).first()
    raw_cfg = (briefing.raw_data or {}) if briefing and isinstance(briefing.raw_data, dict) else {}
    v3_default = is_prisma_flag_enabled("PRISMA_V3_DEFAULT", raw_data=raw_cfg)
    return get_dossier_view(target_study, version="v3" if v3_default else "v1_strict")


def build_prisma_plan_summary(db: Session, tenant_id: int) -> Optional[Dict[str, Any]]:
    """
    Constrói o resumo canônico do estudo PRISMA para o Motor de Plano (`central/plan_engine.py`).
    Corrige B1 (`status == 'complete'` + `synthesis_result` + chaves reais `fase_*` e compatibilidade legada).
    """
    study = get_latest_dossier(db, tenant_id, only_completed=True, require_synthesis=False)
    if not study:
        return None

    result = get_dossier_view(study, version="v2")
    fp = result.get("fase_p") or {}
    fi = result.get("fase_i") or {}
    fs = result.get("fase_s") or {}
    fm = result.get("fase_m") or {}
    stats = result.get("stats") or {}

    pos_opts = fs.get("positioning_options") or []
    first_pos = pos_opts[0] if isinstance(pos_opts, list) and pos_opts and isinstance(pos_opts[0], dict) else {}

    completed_dt = study.completed_at or study.created_at
    has_persona = bool(
        fi.get("segments")
        or fi.get("odi_outcomes")
        or result.get("persona")
        or result.get("volume_2_buyer_psychology")
    )
    has_competitors = bool(
        fs.get("errc_matrix")
        or fp.get("commercial_bottleneck")
        or result.get("market")
        or result.get("competitors")
        or result.get("volume_1_positioning")
    )
    has_positioning = bool(
        fs.get("positioning_options")
        or result.get("brand_system")
        or result.get("positioning")
        or result.get("volume_1_positioning")
    )
    has_editorial = bool(
        fm.get("editorial_territories")
        or fm.get("verbal_system")
        or result.get("copy_profile")
        or result.get("editorial")
        or result.get("volume_3_editorial_architecture")
    )

    return {
        "id": study.id,
        "status": study.status,
        "schema_version": result.get("schema_version", 1),
        "completed_at": completed_dt.isoformat() if completed_dt else None,
        "has_persona": has_persona,
        "has_competitors": has_competitors,
        "has_positioning": has_positioning,
        "has_editorial": has_editorial,
        "active_positioning": first_pos.get("name") or "",
        "positioning_thesis": first_pos.get("thesis") or "",
        "commercial_bottleneck": fp.get("commercial_bottleneck") or "",
        "total_evidences": int(stats.get("total_evidences") or 0),
    }
