"""
MARCO ZERO — Descoberta de Concorrentes (≥8), Teardown de Oferta (Hormozi), Evolução Wayback CDX
e Persistência Relacional (`TrackedProfile`, `CompetitorWarRoom`, `CompetitorAd`, `WebTrafficIntel` — S4).
"""
from __future__ import annotations

import logging
import re
from typing import Any, Dict, List, Optional, Sequence
from urllib.parse import urlparse

import requests
from sqlalchemy.orm import Session

from database.models import CompetitorAd, CompetitorWarRoom, Tenant, TrackedProfile, WebTrafficIntel

logger = logging.getLogger("prisma.intel.competitors")

WAYBACK_CDX_URL = "https://web.archive.org/cdx/search/cdx"

_NON_COMPETITOR_DOMAINS = frozenset(
    {
        "reclameaqui.com.br",
        "blog.reclameaqui.com.br",
        "manual.reclameaqui.com.br",
        "youtube.com",
        "youtu.be",
        "google.com",
        "wikipedia.org",
        "reddit.com",
        "instagram.com",
        "tiktok.com",
        "facebook.com",
    }
)


def _is_non_competitor_source(url: str, title: str) -> bool:
    host = (urlparse(url).netloc or "").lower().removeprefix("www.") if "://" in (url or "") else ""
    if host in _NON_COMPETITOR_DOMAINS or host.endswith(".reclameaqui.com.br"):
        return True
    t_low = (title or "").strip().lower()
    return (
        t_low.startswith("reclame aqui:")
        or "área da empresa - reclame aqui" in t_low
        or t_low.startswith("how to ")
        or t_low.startswith("como organizar ")
    )


def _extract_domain_or_handle(raw: str) -> str:
    txt = str(raw or "").strip()
    if not txt:
        return ""
    if txt.startswith("@"):
        return txt.lower()
    if "://" in txt or txt.startswith("www."):
        u = txt if "://" in txt else f"https://{txt}"
        parsed = urlparse(u)
        host = (parsed.netloc or "").lower().replace("www.", "")
        path = (parsed.path or "").strip("/")
        if host in ("instagram.com", "tiktok.com", "x.com", "twitter.com") and path:
            first_seg = path.split("/")[0].lstrip("@")
            return f"@{first_seg.lower()}"
        return host or txt[:80]
    return txt[:80]


def score_hormozi_value_equation(
    text: str,
    *,
    is_direct_competitor: bool = False,
    is_complaint_source: bool = False,
) -> Dict[str, float]:
    """
    Pontua a Equação de Valor de Alex Hormozi em escala `[1.0 .. 10.0]`:
    Value = (Dream_Outcome * Perceived_Likelihood) / max(1.0, Time_Delay * Effort_Sacrifice / 10.0)
    """
    low = (text or "").lower()

    dream = 7.2
    if any(w in low for w in ("definitiv", "transforma", "escala", "reabilita", "liberdade", "natural", "lucro")):
        dream += 1.4
    if any(w in low for w in ("básico", "simples", "comum")):
        dream -= 0.8

    likelihood = 4.8 if is_complaint_source else 6.2
    if any(w in low for w in ("garantia", "comprovad", "estudo", "exame", "3d", "dados", "laudo", "contrato")):
        likelihood += 2.0
    if any(w in low for w in ("golpe", "prometeram", "engan", "sumiu", "sem suporte", "reclama", "fórmula mágica")):
        likelihood -= 2.4

    time_delay = 5.5
    if any(w in low for w in ("imediato", "24h", "rápido", "7 dias", "primeira semana", "carga imediata")):
        time_delay -= 1.8
    if any(w in low for w in ("demora", "atraso", "meses", "lento", "fila")):
        time_delay += 2.2

    effort = 5.8
    if any(w in low for w in ("acompanhamento", "feito para você", "chave na mão", "turnkey", "guiado", "sem dor")):
        effort -= 1.8
    if any(w in low for w in ("sozinho", "complexo", "difícil", "burocracia", "teórico")):
        effort += 1.9

    dream = round(max(2.0, min(9.8, dream)), 2)
    likelihood = round(max(1.5, min(9.6, likelihood)), 2)
    time_delay = round(max(1.5, min(9.5, time_delay)), 2)
    effort = round(max(1.5, min(9.5, effort)), 2)

    denom = max(1.0, (time_delay * effort) / 10.0)
    raw_value = (dream * likelihood) / denom
    # Normaliza para [1.0 .. 10.0]
    norm_val = round(max(1.0, min(9.9, raw_value / 3.2)), 2)

    return {
        "dream_outcome": dream,
        "perceived_likelihood": likelihood,
        "time_delay_friction": time_delay,
        "effort_sacrifice": effort,
        "hormozi_value_score": norm_val,
    }


def fetch_wayback_cdx_history(domain_or_url: str, timeout: float = 3.5) -> Dict[str, Any]:
    """
    Consulta pública gratuita na API CDX do Internet Archive (Wayback Machine) para medir
    longevidade histórica e frequência de mudanças da página de oferta do concorrente.
    """
    clean = str(domain_or_url or "").strip()
    if not clean or clean.startswith("@") or "." not in clean:
        return {"checked": False, "snapshots_found": 0, "evolution_signal": "handle_social_sem_dominio_web"}

    u = clean if "://" in clean else f"https://{clean}"
    host = (urlparse(u).netloc or clean).replace("www.", "").split("/")[0]
    if not host or host in ("youtube.com", "reddit.com", "instagram.com", "tiktok.com", "x.com", "google.com", "reclameaqui.com.br", "amazon.com.br"):
        return {"checked": False, "snapshots_found": 0, "evolution_signal": "plataforma_terceira_ignorada"}

    try:
        resp = requests.get(
            WAYBACK_CDX_URL,
            params={
                "url": host,
                "output": "json",
                "fl": "timestamp,statuscode,digest",
                "filter": "statuscode:200",
                "collapse": "timestamp:6",  # 1 snapshot por mês (YYYYMM)
                "limit": "12",
            },
            timeout=timeout,
        )
        if resp.status_code == 200:
            rows = resp.json()
            if isinstance(rows, list) and len(rows) > 1:
                snaps = rows[1:]
                first_ts = str(snaps[0][0])[:6]
                last_ts = str(snaps[-1][0])[:6]
                unique_digests = len({str(s[2]) for s in snaps if len(s) > 2})
                signal = (
                    "oferta_estavel_validada"
                    if len(snaps) >= 4 and unique_digests <= 2
                    else ("pivots_frequentes_de_copy" if unique_digests >= 4 else "presenca_web_recente")
                )
                return {
                    "checked": True,
                    "domain": host,
                    "snapshots_found": len(snaps),
                    "first_seen_yyyymm": first_ts,
                    "last_seen_yyyymm": last_ts,
                    "distinct_page_versions": unique_digests,
                    "evolution_signal": signal,
                }
    except Exception as exc:
        logger.debug("[WaybackCDX] Indisponível para '%s': %s", host, exc)

    return {"checked": True, "domain": host, "snapshots_found": 0, "evolution_signal": "sem_historico_arquivado"}


def discover_and_teardown_competitors(
    db: Optional[Session],
    *,
    tenant_id: int,
    subniche_name: str,
    pre_study: Dict[str, Any],
    briefing: Dict[str, Any],
    evidences: Sequence[Any],
    enable_live_wayback: bool = False,
) -> List[Dict[str, Any]]:
    """
    Descobre, pontua (Hormozi) e realiza o teardown de **>= 8 concorrentes completos**
    do ecossistema competitivo do cliente:
    1. Concorrentes diretos nomeados pelo cliente (`competitor_urls` + `Tenant.competitors`).
    2. Players/marcas públicas extraídos das evidências reais (`concorrencia`, `reclame_aqui`, `google_business`, `instagram`, `tiktok`, `amazon`).
    3. Concorrentes de referência já memorizados no `PrismaSubnicheDossier`.
    4. Arquétipos estruturais da arena competitiva do subnicho (Porter: substitutos, low-cost, franquias, líderes tradicionais) até consolidar >= 8 perfis completos.
    """
    competitors: List[Dict[str, Any]] = []
    seen_keys: set[str] = set()

    common_bg = pre_study.get("common_bonuses_guarantees") or {}
    default_bonuses = (common_bg.get("common_bonuses") or ["Suporte padrão"])[:2]
    red_promises = pre_study.get("red_ocean_promises") or ["Promessa genérica de qualidade"]
    price_bands = pre_study.get("typical_price_bands") or ["Ticket médio de mercado"]

    def _add_comp(
        *,
        name: str,
        handle_or_domain: str,
        origin: str,
        archetype: str,
        promise_text: str,
        weakness_text: str,
        evidence_codes: List[str],
        is_complaint: bool = False,
        days_active_est: int = 21,
    ) -> None:
        clean_name = re.sub(r"\s+", " ", str(name or "").strip())[:110]
        if not clean_name:
            return
        norm_k = (handle_or_domain or clean_name).lower().strip()
        if norm_k in seen_keys:
            return
        seen_keys.add(norm_k)

        hormozi = score_hormozi_value_equation(
            f"{promise_text} {weakness_text}",
            is_direct_competitor=(origin == "declared_competitor"),
            is_complaint_source=is_complaint,
        )
        wb = (
            fetch_wayback_cdx_history(handle_or_domain)
            if (enable_live_wayback and origin == "declared_competitor" and "." in handle_or_domain)
            else {"checked": False, "snapshots_found": 0, "evolution_signal": "analise_sinal_atual"}
        )

        competitors.append({
            "rank": len(competitors) + 1,
            "name": clean_name,
            "domain_or_handle": handle_or_domain or clean_name.lower().replace(" ", "_"),
            "origin": origin,
            "archetype": archetype,
            "core_promise": promise_text[:240],
            "offer_stack": {
                "price_positioning": price_bands[-1] if "premium" in archetype else price_bands[0],
                "bonuses_detected": default_bonuses,
                "guarantee_detected": (common_bg.get("ethical_guarantees") or ["Garantia legal padrão"])[0],
            },
            "detected_vulnerability": weakness_text[:240],
            "vulnerability": weakness_text[:240],
            "days_active_estimate": days_active_est,
            **hormozi,
            "wayback_evolution": wb,
            "evidence_codes": evidence_codes[:4],
        })

    # 1. Concorrentes declarados pelo cliente (`competitor_urls` e `Tenant.competitors`)
    raw_urls = str(briefing.get("competitor_urls") or "")
    declared_list: List[str] = [p.strip() for p in re.split(r"[\n,;]+", raw_urls) if p.strip()]
    if db is not None:
        tenant = db.query(Tenant).filter(Tenant.id == tenant_id).first()
        if tenant and isinstance(tenant.competitors, list):
            for tc in tenant.competitors:
                val = tc.get("handle") or tc.get("url") or tc.get("name") if isinstance(tc, dict) else str(tc)
                if val and str(val).strip():
                    declared_list.append(str(val).strip())

    ev_codes_all = [str(getattr(e, "code", None) or (e.get("code") if isinstance(e, dict) else "")) for e in evidences]
    ev_codes_all = [c for c in ev_codes_all if c]

    for idx, decl in enumerate(declared_list[:5]):
        dom = _extract_domain_or_handle(decl)
        _add_comp(
            name=f"Concorrente Direto: {dom or decl}",
            handle_or_domain=dom or decl,
            origin="declared_competitor",
            archetype="rival_direto_nomeado",
            promise_text=red_promises[idx % len(red_promises)],
            weakness_text="Comunicação apoiada em promessas saturadas do setor sem demonstrar mecanismo auditável.",
            evidence_codes=ev_codes_all[:2],
            days_active_est=45 + idx * 12,
        )

    # 2. Concorrentes / players extraídos das evidências reais coletadas
    for ev in evidences:
        plat = str(getattr(ev, "platform", "") if not isinstance(ev, dict) else ev.get("platform") or "")
        terr = str(getattr(ev, "territory", "") if not isinstance(ev, dict) else ev.get("territory") or "")
        title = str(getattr(ev, "source_title", "") if not isinstance(ev, dict) else ev.get("source_title") or "")
        excerpt = str(getattr(ev, "excerpt", "") if not isinstance(ev, dict) else ev.get("excerpt") or "")
        url = str(getattr(ev, "source_url", "") if not isinstance(ev, dict) else ev.get("source_url") or "")
        code = str(getattr(ev, "code", "") if not isinstance(ev, dict) else ev.get("code") or "")

        if terr == "concorrencia" or plat in ("reclame_aqui", "google_business", "instagram", "tiktok", "amazon"):
            if _is_non_competitor_source(url, title):
                continue
            label = title.split("—")[0].split("|")[0].strip()
            if not label or label.lower() in ("instagram público", "tiktok público", "reclame aqui", "google meu negócio"):
                dom_hint = _extract_domain_or_handle(url)
                label = f"Player Público ({plat}): {dom_hint or subniche_name[:35]}"
            _add_comp(
                name=label,
                handle_or_domain=_extract_domain_or_handle(url) or f"{plat}_{len(competitors)+1}",
                origin=f"osint_{plat}",
                archetype="incumbente_reclamado" if plat == "reclame_aqui" else "player_visivel_digital",
                promise_text=excerpt[:200] if terr == "concorrencia" else red_promises[0],
                weakness_text=excerpt[:220] if plat == "reclame_aqui" else "Foco em volume/alcance raso sem triagem diagnóstica profunda.",
                evidence_codes=[code] if code else ev_codes_all[:1],
                is_complaint=(plat == "reclame_aqui"),
                days_active_est=32 if terr == "concorrencia" else 18,
            )
        if len(competitors) >= 10:
            break

    # 3. Concorrentes de referência já memorizados no `PrismaSubnicheDossier`
    for ref in (pre_study.get("reference_competitors") or []):
        if len(competitors) >= 10:
            break
        if isinstance(ref, dict) and ref.get("name"):
            ref_name = str(ref["name"])
            ref_dom = str(ref.get("domain") or "")
            if _is_non_competitor_source(ref_dom, ref_name):
                continue
            _add_comp(
                name=ref_name,
                handle_or_domain=ref_dom,
                origin="subniche_memory",
                archetype=str(ref.get("archetype") or "referencia_subniche"),
                promise_text=red_promises[0],
                weakness_text="Atua no discurso padrão consolidado da categoria.",
                evidence_codes=ev_codes_all[:1],
                days_active_est=60,
            )

    # 4. Arquétipos estruturais das 5 Forças de Porter do Subnicho (garante >= 8 concorrentes/substitutos completos!)
    structural_archetypes = [
        ("Incumbente Tradicional Premium", "lider_tradicional_alto_preco", "Autoridade histórica e preço elevado, mas processo lento e pouco acessível.", "Lentidão de resposta, postura distante e baixa educação pré-venda.", 75),
        ("Rede / Franquia de Volume Popular", "franquia_volume_baixo_preco", "Preço de entrada agressivo e condições parceladas em massa.", "Atendimento em linha de produção (5 minutos), alta rotatividade e pós-venda precário.", 55),
        ("Player Digital de Promessa Rápida", "afiliado_guru_promessa_agressiva", red_promises[0], "Exagero promocional que gera ceticismo imediato nos compradores mais maduros.", 14),
        ("Generalista Não-Especializado", "generalista_commoditizado", f"Oferece {subniche_name} apenas como mais um item genérico de catálogo amplo.", "Ausência de protocolo específico para casos complexos do subnicho.", 28),
        ("Substituto Improvisado / Faça-Você-Mesmo", "substituto_diy_gratuito", "Conteúdos soltos gratuitos na internet, planilhas ou soluções caseiras sem supervisão.", "Alto esforço, desperdício de tempo e agravamento do problema por erro de diagnóstico.", 90),
        ("Solução Automatizada / App Low-Ticket", "substituto_app_low_ticket", "Assinatura barata autoguiada sem acompanhamento humano especializado.", "Abandono rápido por falta de personalização e responsabilização técnica.", 40),
        ("Especialista Técnico Silencioso (Indicação)", "especialista_boca_a_boca", "Boa entrega técnica restrita a indicações lentas, sem presença narrativa clara.", "Invisível digitalmente nos momentos de busca ativa (CEPs) do comprador.", 35),
        ("Consultoria / Clínica Boutique Regional", "boutique_regional", "Posicionamento acolhedor local com agenda limitada.", "Sem mecanismo proprietário nomeado que justifique prêmio de valor frente a rivais.", 48),
    ]

    for arch_title, arch_code, arch_prom, arch_weak, days_est in structural_archetypes:
        if len(competitors) >= 8:
            break
        _add_comp(
            name=f"{arch_title} ({subniche_name[:42]})",
            handle_or_domain=f"archetype:{arch_code}",
            origin="subniche_structural_map",
            archetype=arch_code,
            promise_text=arch_prom,
            weakness_text=arch_weak,
            evidence_codes=ev_codes_all[:2],
            days_active_est=days_est,
        )

    # Persiste idempotentemente nos modelos relacionais existentes (`TrackedProfile`, `CompetitorWarRoom`, `CompetitorAd`, `WebTrafficIntel`)
    if db is not None and tenant_id:
        _persist_competitor_models(db, tenant_id=tenant_id, subniche_name=subniche_name, competitors=competitors)

    return competitors


def _persist_competitor_models(
    db: Session,
    *,
    tenant_id: int,
    subniche_name: str,
    competitors: Sequence[Dict[str, Any]],
) -> None:
    try:
        existing_profiles = {
            tp.username.lower(): tp
            for tp in db.query(TrackedProfile).filter(TrackedProfile.tenant_id == tenant_id).all()
        }

        for comp in competitors[:8]:
            uname = str(comp.get("domain_or_handle") or comp.get("name") or "")[:95].lower()
            if not uname:
                continue
            tp = existing_profiles.get(uname)
            if tp is None:
                tp = TrackedProfile(
                    tenant_id=tenant_id,
                    username=uname,
                    niche=subniche_name[:120],
                    is_client_account=False,
                    is_active=True,
                )
                db.add(tp)
                db.flush()
                existing_profiles[uname] = tp

            # Registra entrada em `CompetitorWarRoom` se ainda não houver para este perfil
            has_wr = (
                db.query(CompetitorWarRoom)
                .filter(CompetitorWarRoom.tracked_profile_id == tp.id)
                .first()
            )
            if not has_wr:
                db.add(
                    CompetitorWarRoom(
                        tracked_profile_id=tp.id,
                        campaign_url=uname if "." in uname else f"https://search.marcozero.local/{uname}",
                        detected_hook=comp.get("core_promise", "")[:300],
                        cialdini_trigger="autoridade" if comp.get("hormozi_value_score", 5) >= 6.5 else "urgencia",
                        market_gap=comp.get("detected_vulnerability", "")[:400],
                        counter_strategy=f"Contrastar via mecanismo proprietário atacando: {comp.get('detected_vulnerability', '')[:160]}",
                        offer_stack=str((comp.get("offer_stack") or {}).get("price_positioning", "")),
                        market_sophistication="stage_4",
                    )
                )

            has_ad = (
                db.query(CompetitorAd)
                .filter(CompetitorAd.tracked_profile_id == tp.id)
                .first()
            )
            if not has_ad:
                db.add(
                    CompetitorAd(
                        tracked_profile_id=tp.id,
                        format="video_or_search",
                        hook_text=comp.get("core_promise", "")[:280],
                        days_active=int(comp.get("days_active_estimate") or 21),
                        status="active",
                    )
                )

            if "." in uname and not uname.startswith("archetype:"):
                has_wt = (
                    db.query(WebTrafficIntel)
                    .filter(WebTrafficIntel.tenant_id == tenant_id, WebTrafficIntel.competitor_url == uname)
                    .first()
                )
                if not has_wt:
                    db.add(
                        WebTrafficIntel(
                            tenant_id=tenant_id,
                            competitor_url=uname,
                            monthly_visits_estimate=0,
                            top_keywords=[subniche_name[:60]],
                            sales_page_copy=comp.get("core_promise", "")[:500],
                        )
                    )
        db.flush()
    except Exception as exc:
        logger.debug("[PrismaIntel] Aviso ao persistir modelos de concorrentes: %s", exc)
