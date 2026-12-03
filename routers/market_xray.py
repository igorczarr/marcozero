"""
MARCO ZERO — Motor de Aquisição Gratuita: "Raio-X de Mercado" (P1.1).

Entrega valor estratégico imediato sem fricção de login, alimentado pela memória
canônica de 148 subnichos brasileiros do PRISMA + sinais públicos:
1. Oportunidade de posicionamento pouco explorada
2. Top 3 dores/objeções recorrentes da audiência
3. Ponto cego competitivo do segmento
4. Pauta comercial pronta para testar na semana
5. Link compartilhável (`/r/[token]`) com rastreio de indicação Partner
"""
from __future__ import annotations

import secrets
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from api.dependencies import get_db
from database.growth_models import MarketXRaySession, PublicSharedReport
from modules.scale.partner_program import track_referral_event
from modules.telemetry.cost_ledger import record_usage

router = APIRouter(prefix="/api/public/market-xray", tags=["Raio-X de Mercado (Aquisição PLG)"])


class MarketXRayRequest(BaseModel):
    segment: str = Field(..., min_length=2, max_length=160, description="Segmento ou especialidade")
    business_name: str = Field(..., min_length=2, max_length=160, description="Nome do negócio ou profissional")
    city_or_scope: Optional[str] = Field("Brasil", max_length=120)
    handle_or_url: Optional[str] = Field("", max_length=240)
    contact_email: Optional[str] = Field(None, max_length=180)
    contact_whatsapp: Optional[str] = Field(None, max_length=40)
    referral_code: Optional[str] = Field(None, max_length=40)


def _extract_subniche_intelligence(db: Session, segment: str) -> Dict[str, Any]:
    """Consulta a taxonomia canônica e a memória pré-calculada do subnicho sem custo de LLM."""
    macro_slug = "servicos"
    subniche_slug = segment.lower().replace(" ", "-")[:80]
    pre_study: Dict[str, Any] = {}

    try:
        from modules.prisma_engine.taxonomy import resolve_or_register_subniche
        from modules.prisma_engine.subniche_memory import load_subniche_pre_study

        resolved = resolve_or_register_subniche(db, raw_label=segment, tenant_id=None)
        if isinstance(resolved, dict):
            macro_slug = str(resolved.get("macro_slug") or macro_slug)
            subniche_slug = str(resolved.get("subniche_slug") or subniche_slug)
        loaded = load_subniche_pre_study(db, subniche_slug=subniche_slug)
        if isinstance(loaded, dict):
            pre_study = loaded
    except Exception:
        pre_study = {}

    return {
        "macro_slug": macro_slug,
        "subniche_slug": subniche_slug,
        "pre_study": pre_study,
    }


def _build_diagnostic_payload(
    req: MarketXRayRequest,
    intel: Dict[str, Any],
) -> Dict[str, Any]:
    pre = intel.get("pre_study") or {}
    seg = req.segment.strip()
    biz = req.business_name.strip()
    scope = (req.city_or_scope or "Brasil").strip()

    saturated = pre.get("saturated_promises") or pre.get("promessas_saturadas") or []
    ceps = pre.get("category_entry_points") or pre.get("ceps") or []
    swot = pre.get("swot") or {}
    absa = pre.get("absa_prior") or {}

    # 1. Oportunidade de Posicionamento
    sat_example = (
        str(saturated[0])
        if saturated
        else f"promessas genéricas de qualidade ou preço em {seg}"
    )
    positioning_opportunity = {
        "title": f"Saia do lugar-comum em {seg} ({scope})",
        "summary": (
            f"A maioria dos concorrentes em {seg} repete {sat_example}. "
            f"Para {biz}, o espaço aberto está em ancorar a comunicação em critérios verificáveis de decisão, "
            "processo transparente e redução de risco percebido antes do primeiro contato."
        ),
        "saturated_promises_to_avoid": [str(x) for x in saturated[:3]] or [
            "Atendimento personalizado sem explicar o método",
            "Discurso técnico difícil que não conecta com a dor prática",
            "Competição implícita por preço ou desconto",
        ],
    }

    # 2. Top 3 Dores / Objeções Reais
    pains: List[Dict[str, str]] = []
    if isinstance(ceps, list) and ceps:
        for idx, c in enumerate(ceps[:3]):
            label = c.get("situation") or c.get("label") or str(c) if isinstance(c, dict) else str(c)
            pains.append({
                "rank": str(idx + 1),
                "pain": label[:180],
                "commercial_impact": "Momento de gatilho em que o cliente decide buscar ou adiar a contratação.",
            })
    if len(pains) < 3:
        defaults = [
            (
                f"Insegurança sobre contratar {seg} e não ver retorno concreto ou previsível",
                "Gera adiamento da decisão e pedidos de desconto no WhatsApp.",
            ),
            (
                "Dificuldade em diferenciar quem realmente domina o método de quem só faz promessas nas redes",
                "Faz o cliente comparar apenas por preço.",
            ),
            (
                "Falta de clareza sobre como funciona a primeira etapa, prazos e o que esperar do atendimento",
                "Trava cliques e conversas comerciais mesmo quando há interesse.",
            ),
        ]
        for idx in range(len(pains), 3):
            p, imp = defaults[idx]
            pains.append({"rank": str(idx + 1), "pain": p, "commercial_impact": imp})

    # 3. Ponto Cego Competitivo
    weak_aspect = None
    if isinstance(absa, dict) and absa:
        weak_aspect = next(iter(absa.keys()), None)
    blindspot_text = (
        f"Os concorrentes em {seg} negligenciam o critério '{weak_aspect}' na comunicação pública."
        if weak_aspect
        else (
            f"Concorrentes em {seg} falam muito sobre si mesmos e pouco sobre as objeções reais que travam "
            f"o cliente em {scope} antes de mandar uma mensagem no WhatsApp."
        )
    )
    competitor_blindspot = {
        "title": "Ponto cego competitivo identificado",
        "summary": blindspot_text,
        "strategic_warning": (
            str((swot.get("threats") or [None])[0])
            if isinstance(swot, dict) and swot.get("threats")
            else "Evite replicar formatos genéricos de IA: eles aumentam ruído e derrubam percepção de autoridade."
        ),
    }

    # 4. Pauta Comercial Pronta para a Semana
    weekly_commercial_angle = {
        "title": f"O que observar antes de contratar {seg} (e como evitar o erro mais caro)",
        "hook": (
            f"Antes de escolher um profissional de {seg} em {scope}, faça estas 3 perguntas — "
            "a segunda elimina 80% das escolhas erradas."
        ),
        "structure": [
            "Abertura (0–4s): Nomeie a dúvida real que trava o cliente antes de contratar.",
            "Desenvolvimento: Explique os 3 critérios objetivos que separam um bom serviço do improviso.",
            "Prova: Mostre um bastidor ou critério prático do método da sua marca.",
            f"CTA WhatsApp: Convide quem está avaliando {seg} a enviar uma palavra-chave no WhatsApp para receber um diagnóstico rápido.",
        ],
    }

    return {
        "business_name": biz,
        "segment": seg,
        "city_or_scope": scope,
        "resolved_subniche": intel.get("subniche_slug"),
        "positioning_opportunity": positioning_opportunity,
        "top_audience_pains": pains,
        "competitor_blindspot": competitor_blindspot,
        "weekly_commercial_angle": weekly_commercial_angle,
        "sample_transparency": {
            "mode": "pre_study_snapshot",
            "note": (
                "Este Raio-X gratuito combina a base de inteligência de subnichos brasileiros do Marco Zero. "
                "Na plataforma completa, o diagnóstico analisa seus concorrentes diretos, evidências públicas clicáveis "
                "e acompanha a evolução do seu mercado mês a mês."
            ),
        },
    }


@router.get("/segments")
def list_popular_segments():
    """Retorna segmentos populares da taxonomia canônica para facilitar o preenchimento do Raio-X."""
    try:
        from modules.prisma_engine.taxonomy import CANONICAL_TAXONOMY

        items = []
        for macro_slug, macro_data in CANONICAL_TAXONOMY.items():
            subs = macro_data.get("subniches") or []
            items.append({
                "macro_slug": macro_slug,
                "macro_label": macro_data.get("label") or macro_slug,
                "subniches": [
                    {"slug": s.get("slug"), "label": s.get("label")}
                    for s in subs[:12]
                    if isinstance(s, dict)
                ],
            })
        return {"segments": items}
    except Exception:
        return {
            "segments": [
                {
                    "macro_slug": "servicos",
                    "macro_label": "Serviços Especializados",
                    "subniches": [
                        {"slug": "odontologia-estetica", "label": "Odontologia Estética"},
                        {"slug": "advocacia-empresarial", "label": "Advocacia & Consultoria Jurídica"},
                        {"slug": "contabilidade-consultiva", "label": "Contabilidade Consultiva"},
                        {"slug": "agencia-marketing", "label": "Agência de Marketing & Estratégia"},
                    ],
                }
            ]
        }


@router.post("")
def generate_market_xray(req: MarketXRayRequest, db: Session = Depends(get_db)):
    """Gera o diagnóstico gratuito 'Raio-X de Mercado' e cria automaticamente um link compartilhável."""
    intel = _extract_subniche_intelligence(db, req.segment)
    payload = _build_diagnostic_payload(req, intel)

    share_token = f"rx_{secrets.token_urlsafe(12)}"
    ref_code = (req.referral_code or "").strip().upper() or None

    session_row = MarketXRaySession(
        share_token=share_token,
        segment_input=req.segment.strip(),
        resolved_macro_slug=intel.get("macro_slug"),
        resolved_subniche_slug=intel.get("subniche_slug"),
        business_name=req.business_name.strip(),
        city_or_scope=(req.city_or_scope or "Brasil").strip(),
        handle_or_url=(req.handle_or_url or "").strip() or None,
        contact_email=req.contact_email,
        contact_whatsapp=req.contact_whatsapp,
        referral_code=ref_code,
        diagnostic_payload=payload,
    )
    db.add(session_row)

    shared_report = PublicSharedReport(
        share_token=share_token,
        tenant_id=None,
        created_by_user_id=None,
        report_type="market_xray",
        title=f"Raio-X de Mercado · {req.business_name.strip()}",
        subtitle=f"{req.segment.strip()} · {(req.city_or_scope or 'Brasil').strip()}",
        payload_json=payload,
        partner_ref_code=ref_code,
        hide_platform_branding=False,
    )
    db.add(shared_report)
    db.commit()

    if ref_code:
        track_referral_event(db, ref_code, event_type="xray_lead")

    record_usage(
        db,
        tenant_id=None,
        operation_type="market_xray",
        provider="subniche_memory",
        metadata={"segment": req.segment.strip(), "subniche": intel.get("subniche_slug")},
    )

    return {
        "share_token": share_token,
        "share_path": f"/r/{share_token}",
        "diagnostic": payload,
    }
