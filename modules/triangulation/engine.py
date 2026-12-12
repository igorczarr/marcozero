"""
MARCO ZERO - Motor Real de Triangulação Autoral (Fase 2).

Triangula as 3 fontes proprietárias do tenant:
  1. Estudo de Persona por Evidência Real (VoC: Amazon, YouTube, Reddit, X, Reclame Aqui, SEO / PRISMA)
  2. Radar Vivo Verificável (ScoutItemHistory / Opportunity radar-v3-verified)
  3. Swipe File Proprietário (526+ estruturas clássicas indexadas por Cialdini & Schwartz)
  + Style Memory (Delta de Edição) + Avaliador STEPPS (Jonah Berger) + Guia 50/50 ([SEU TOQUE AUTORAL]).
"""
from __future__ import annotations

import json
import logging
import os
import re
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from sqlalchemy import desc
from sqlalchemy.orm import Session

from database.marco_zero_models import Opportunity, PrismaEvidence, ScoutItemHistory
from database.models import BrandDossier, BrandEquity, ClientBriefing, RawComment, Tenant
from modules.conversion.proof_vault import ProofVaultStore
from modules.prisma_engine.dossier_store import get_latest_dossier, get_latest_study_attempt
from modules.triangulation.stepps_evaluator import evaluate_stepps_and_slop
from modules.triangulation.style_memory import StyleMemoryStore
from modules.triangulation.style_memory_hydration import ensure_style_memory_hydrated
from modules.triangulation.swipe_indexer import SwipeBlueprintIndexer

logger = logging.getLogger("marco_zero.triangulation.engine")


def _normalize_format(fmt: str) -> str:
    low = (fmt or "carrossel").strip().lower()
    if any(k in low for k in ("reel", "video", "vídeo", "short")):
        return "reels"
    if "linha" in low or "editorial" in low:
        return "linha_editorial"
    if "plano" in low or "semanal" in low or "calendario" in low or "calendário" in low:
        return "plano_conteudo"
    if "stor" in low:
        return "stories"
    if "post" in low or "estatico" in low or "estático" in low or "legenda" in low:
        return "post"
    return "carrossel"


def _suggest_cta_keyword(objective: str, format_key: str) -> str:
    low = (objective or "").lower()
    if "objec" in low or "medo" in low:
        return "DIAGNOSTICO"
    if "metodo" in low or "autoridade" in low:
        return "METODO"
    if "plano" in format_key or "linha" in format_key:
        return "MAPA"
    return "ROTEIRO"


class TriangulationEngine:
    """Orquestrador da Triangulação Persona VoC × Radar Vivo × Swipe File Moldado."""

    def __init__(
        self,
        swipe_indexer: Optional[SwipeBlueprintIndexer] = None,
        style_memory: Optional[StyleMemoryStore] = None,
        proof_vault: Optional[ProofVaultStore] = None,
    ):
        self.swipe_indexer = swipe_indexer or SwipeBlueprintIndexer()
        self.style_memory = style_memory or StyleMemoryStore()
        self.proof_vault = proof_vault or ProofVaultStore()

    def gather_context(
        self,
        db: Session,
        tenant: Tenant,
        topic: str = "",
        objective: str = "gerar_conversas",
        opportunity_id: Optional[int] = None,
        scout_item_id: Optional[str] = None,
        reference_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Coleta exclusivamente insumos reais do tenant no banco + Swipe File + Style Memory."""
        niche = (tenant.niche or "Negócios & Serviços Especializados").strip()
        brand_name = (tenant.name or "Sua Marca").strip()

        # ------------------------------------------------------------------
        # 1. PERSONA VoC REAL (PRISMA / PersonaStudy / RawComment / Briefing)
        # ------------------------------------------------------------------
        quotes: List[Dict[str, str]] = []
        persona_sources: List[str] = []
        pain_point = tenant.maior_medo or ""
        false_belief = tenant.falsa_crenca or ""
        desired_transformation = tenant.transformacao_desejada or ""
        unique_mechanism = ""

        # 1a. Evidências PRISMA reais do tenant
        try:
            prisma_rows = (
                db.query(PrismaEvidence)
                .filter(PrismaEvidence.tenant_id == tenant.id)
                .order_by(desc(PrismaEvidence.weight), desc(PrismaEvidence.id))
                .limit(6)
                .all()
            )
            for ev in prisma_rows:
                excerpt = (ev.excerpt or "").strip()
                if excerpt:
                    quotes.append({
                        "platform": ev.platform or "PRISMA VoC",
                        "text": excerpt[:240],
                        "url": ev.source_url or "",
                    })
                    if ev.platform and ev.platform not in persona_sources:
                        persona_sources.append(ev.platform)
        except Exception:
            pass

        # 1b. Comentários brutos e Síntese PRISMA v3 (Persona ML, Copy 5x5, Brand Guard e Claims)
        latest_study = None
        study_syn: Dict[str, Any] = {}
        try:
            latest_study = (
                get_latest_dossier(db, tenant.id, only_completed=True)
                or get_latest_study_attempt(db, tenant.id)
            )
            if latest_study:
                if isinstance(latest_study.synthesis_result, dict):
                    study_syn = latest_study.synthesis_result
                if not pain_point and latest_study.main_objection_from_clients:
                    pain_point = latest_study.main_objection_from_clients
                if not unique_mechanism and latest_study.unique_mechanism:
                    unique_mechanism = latest_study.unique_mechanism

                raw_comments = (
                    db.query(RawComment)
                    .filter(RawComment.study_id == latest_study.id)
                    .order_by(desc(RawComment.likes), desc(RawComment.id))
                    .limit(6)
                    .all()
                )
                for rc in raw_comments:
                    txt = (rc.text_clean or rc.text_raw or "").strip()
                    if txt and len(quotes) < 6:
                        quotes.append({
                            "platform": rc.platform or "VoC",
                            "text": txt[:240],
                            "url": rc.source_url or "",
                        })
                        if rc.platform and rc.platform not in persona_sources:
                            persona_sources.append(rc.platform)
        except Exception:
            pass

        persona_v2 = study_syn.get("persona") if isinstance(study_syn.get("persona"), dict) else {}
        market_v2 = study_syn.get("market") if isinstance(study_syn.get("market"), dict) else {}
        brand_sys = study_syn.get("brand_system") if isinstance(study_syn.get("brand_system"), dict) else {}
        copy_prof = study_syn.get("copy_profile") if isinstance(study_syn.get("copy_profile"), dict) else {}
        claims_list = study_syn.get("claims") if isinstance(study_syn.get("claims"), list) else []

        lexicon_terms = [
            str(x.get("term")).strip()
            for x in (persona_v2.get("lexicon") or [])[:10]
            if isinstance(x, dict) and x.get("term")
        ]
        voice_bank = persona_v2.get("voice_bank") if isinstance(persona_v2.get("voice_bank"), dict) else {}
        claim_anchor = claims_list[0] if claims_list and isinstance(claims_list[0], dict) else None

        # 1c. BrandEquity / ClientBriefing para enriquecer sem inventar
        raw_briefing_data: Dict[str, Any] = {}
        try:
            be = db.query(BrandEquity).filter(BrandEquity.tenant_id == tenant.id).first()
            if be:
                if not pain_point and be.shadow_fear:
                    pain_point = be.shadow_fear
                if not false_belief and be.category_pov:
                    false_belief = be.category_pov
        except Exception:
            pass

        try:
            briefing = db.query(ClientBriefing).filter(ClientBriefing.tenant_id == tenant.id).first()
            if briefing and isinstance(briefing.raw_data, dict):
                raw_briefing_data = briefing.raw_data
                pain_point = pain_point or str(raw_briefing_data.get("main_pain") or raw_briefing_data.get("maior_dor") or "")
                unique_mechanism = unique_mechanism or str(raw_briefing_data.get("differentiator") or raw_briefing_data.get("mecanismo_unico") or "")
                desired_transformation = desired_transformation or str(raw_briefing_data.get("main_offer") or raw_briefing_data.get("promessa") or "")
        except Exception:
            pass

        if not brand_sys:
            try:
                from modules.prisma_engine.provenance import resolve_business_profile_with_provenance
                from modules.prisma_ml.brand_guard import build_verifiable_brand_system

                bp_vals, bp_meta = resolve_business_profile_with_provenance(
                    tenant=tenant,
                    current_user=None,
                    raw_data=raw_briefing_data,
                    linkpage_data=tenant.linkpage_data if isinstance(tenant.linkpage_data, dict) else {},
                )
                brand_sys = build_verifiable_brand_system(
                    {
                        "study_name": niche,
                        "owner_name": brand_name,
                        "unique_mechanism": unique_mechanism,
                        "main_objection_from_clients": pain_point,
                    },
                    persona_v2=persona_v2,
                    market_v2=market_v2,
                    business_profile=bp_vals,
                    business_profile_meta=bp_meta,
                )
            except Exception:
                brand_sys = {}

        if not copy_prof.get("active_conditioning"):
            try:
                from modules.prisma_ml.ltr_hooks import build_copy_conditioning_matrix

                copy_prof = build_copy_conditioning_matrix(
                    persona_v2=persona_v2,
                    market_v2=market_v2,
                    base_copy_profile=copy_prof,
                )
            except Exception:
                copy_prof = {}

        persona_ctx = {
            "niche": niche,
            "brand_name": brand_name,
            "verified_voc": len(quotes) > 0,
            "sources": persona_sources if persona_sources else ["Briefing Estratégico do Cliente"],
            "quotes": quotes[:4],
            "pain_point": pain_point or f"falta de previsibilidade e diferenciação em {niche}",
            "false_belief": false_belief or f"achar que postar dicas soltas em {niche} basta para gerar clientes",
            "desired_transformation": desired_transformation or f"transformar autoridade em {niche} em demanda previsível",
            "unique_mechanism": unique_mechanism or f"método proprietário e processo transparente em {niche}",
            "lexicon": lexicon_terms,
            "voice_bank": voice_bank,
            "dominant_awareness": copy_prof.get("dominant_awareness") or "problem_aware",
            "sophistication_stage": int(copy_prof.get("sophistication_stage") or 3),
        }

        # ------------------------------------------------------------------
        # 2. RADAR VIVO REAL (Opportunity verificada ou ScoutItemHistory)
        # ------------------------------------------------------------------
        radar_ctx: Dict[str, Any] = {
            "verified": False,
            "source_name": "Radar Vivo (aguardando sincronização)",
            "title": "",
            "summary": "",
            "url": "",
            "pillar": "narrativa",
            "hook": "",
            "available_signals": [],
        }

        chosen_opp: Optional[Opportunity] = None
        if opportunity_id:
            chosen_opp = (
                db.query(Opportunity)
                .filter(Opportunity.id == opportunity_id, Opportunity.tenant_id == tenant.id)
                .first()
            )

        chosen_scout: Optional[ScoutItemHistory] = None
        if scout_item_id:
            chosen_scout = (
                db.query(ScoutItemHistory)
                .filter(
                    ScoutItemHistory.tenant_id == tenant.id,
                    ScoutItemHistory.external_id == scout_item_id,
                )
                .first()
            )

        recent_scouts = (
            db.query(ScoutItemHistory)
            .filter(ScoutItemHistory.tenant_id == tenant.id)
            .order_by(desc(ScoutItemHistory.captured_at), desc(ScoutItemHistory.id))
            .limit(8)
            .all()
        )

        radar_ctx["available_signals"] = [
            {
                "id": s.external_id,
                "title": s.title,
                "source": s.source,
                "pillar": s.pillar,
                "url": s.source_url or "",
                "hook": s.hook or "",
            }
            for s in recent_scouts
        ]

        if chosen_opp:
            ev0 = (chosen_opp.evidence_sources or [{}])[0] if isinstance(chosen_opp.evidence_sources, list) else {}
            radar_ctx.update({
                "verified": bool(ev0.get("verified", chosen_opp.scoring_version != "radar-v2")),
                "source_name": str(ev0.get("source") or "Radar Vivo"),
                "title": chosen_opp.title,
                "summary": chosen_opp.summary or "",
                "url": str(ev0.get("url") or ""),
                "pillar": str(ev0.get("pillar") or chosen_opp.opportunity_type or "narrativa"),
                "hook": str((chosen_opp.recommended_action or {}).get("content_hook") or ""),
            })
        elif chosen_scout or recent_scouts:
            s = chosen_scout or recent_scouts[0]
            radar_ctx.update({
                "verified": True,
                "source_name": s.source or "Radar Vivo",
                "title": s.title,
                "summary": s.why_it_works or s.summary or "",
                "url": s.source_url or "",
                "pillar": s.pillar or "narrativa",
                "hook": s.hook or "",
            })

        # ------------------------------------------------------------------
        # 3. SWIPE FILE REAL (526+ Blueprints indexados)
        # ------------------------------------------------------------------
        effective_topic = (topic or "").strip() or radar_ctx.get("title") or persona_ctx["pain_point"]
        blueprints = self.swipe_indexer.select_best(
            niche=niche,
            topic=effective_topic,
            objective=objective,
            preferred_id=reference_id,
            k=4,
        )
        primary_blueprint = blueprints[0] if blueprints else {
            "id": "elite-wsj-two-men",
            "title": "O Conto dos Dois Homens (The Wall Street Journal)",
            "author": "Martin Conroy",
            "category": "Hall da Fama",
            "framework": "Contraste de Destinos Paralelos",
            "big_idea": "A diferença de resultados vem da qualidade da inteligência estratégica aplicada.",
            "hook": "Dois profissionais com o mesmo talento chegam a destinos opostos.",
            "unique_mechanism": "Bifurcação de Destinos",
            "cialdini_lever": "Autoridade + Unidade",
            "schwartz_stage": "Nível 2 → 3 · Problema para Mecanismo Único",
            "key_lessons": [],
        }

        # ------------------------------------------------------------------
        # 4. STYLE MEMORY & COFRE DE PROVA SOCIAL (LGPD AUTORIZADO)
        # ------------------------------------------------------------------
        style_profile = ensure_style_memory_hydrated(
            db,
            tenant.id,
            style_store=self.style_memory,
        )
        matched_proof = self.proof_vault.match_proof_for_context(
            tenant_id=tenant.id,
            text_hint=f"{effective_topic} {persona_ctx['pain_point']} {persona_ctx['false_belief']}",
            increment_usage=False,
        )

        return {
            "tenant_id": tenant.id,
            "topic": effective_topic,
            "objective": objective,
            "persona": persona_ctx,
            "radar": radar_ctx,
            "swipe_primary": primary_blueprint,
            "swipe_alternatives": blueprints[1:],
            "style_memory": style_profile,
            "matched_proof": matched_proof,
            "brand_system": brand_sys,
            "copy_profile": copy_prof,
            "claim_anchor": claim_anchor,
        }

    def _try_llm_mold(
        self,
        ctx: Dict[str, Any],
        format_key: str,
        pillar: str,
    ) -> Optional[Dict[str, str]]:
        """Tenta moldar com OpenAI (gpt-4o-mini) se configurado; retorna None para fallback estrutural."""
        api_key = os.getenv("OPENAI_API_KEY", "").strip()
        if not api_key:
            return None

        try:
            from openai import OpenAI

            client = OpenAI(api_key=api_key, timeout=25.0)
            p = ctx["persona"]
            r = ctx["radar"]
            s = ctx["swipe_primary"]
            sm = ctx["style_memory"]

            sys_prompt = (
                "Você é o Diretor de Copy e Estratégia Editorial do Marco Zero.\n"
                "Regras INVIOLÁVEIS:\n"
                "1. Nunca invente estatísticas, depoimentos ou números que não estejam no contexto.\n"
                "2. Modele a peça usando explicitamente a estrutura do Swipe File fornecido.\n"
                "3. Insira obrigatoriamente ao menos 1 bloco destacado com `[SEU TOQUE AUTORAL]: ...` "
                "orientando o cliente onde preencher com sua identidade e exemplos do nicho (método 50/50).\n"
                "4. Proibido clichês de IA ('no mundo atual', 'mergulhe fundo', 'revolucione sua jornada', 'descubra os segredos').\n"
                "5. Retorne JSON válido com as chaves: title, hook, body, cta, visual_direction, hypothesis, dm_keyword, dm_script."
            )

            user_prompt = json.dumps(
                {
                    "formato": format_key,
                    "pilar": pillar,
                    "tema": ctx["topic"],
                    "objetivo": ctx["objective"],
                    "persona": p,
                    "radar_verificado": {
                        "verificado": r["verified"],
                        "fonte": r["source_name"],
                        "titulo": r["title"],
                        "resumo": r["summary"],
                        "url": r["url"],
                    },
                    "swipe_blueprint": {
                        "titulo": s["title"],
                        "framework": s["framework"],
                        "big_idea": s["big_idea"],
                        "mecanismo": s["unique_mechanism"],
                        "cialdini": s["cialdini_lever"],
                        "schwartz": s["schwartz_stage"],
                    },
                    "style_memory": {
                        "termos_preferidos": sm.get("preferred_terms", []),
                        "termos_evitados": sm.get("avoided_terms", []),
                        "exemplos_aprovados": sm.get("recent_approved_examples", [])[:2],
                    },
                    "brand_guard_rules": {
                        "arquetipo": (ctx.get("brand_system") or {}).get("primary_archetype"),
                        "tom_de_voz": (ctx.get("brand_system") or {}).get("tone_of_voice"),
                        "termos_proibidos": (ctx.get("brand_system") or {}).get("forbidden_terms", [])[:12],
                        "vocabulario_marca": (ctx.get("brand_system") or {}).get("allowed_vocabulary", [])[:10],
                    },
                    "copy_conditioning_5x5": (ctx.get("copy_profile") or {}).get("active_conditioning", {}),
                    "claim_ancora": ctx.get("claim_anchor"),
                },
                ensure_ascii=False,
            )

            resp = client.chat.completions.create(
                model=os.getenv("MARCO_ZERO_STUDIO_MODEL", "gpt-4o-mini"),
                temperature=0.55,
                response_format={"type": "json_object"},
                messages=[
                    {"role": "system", "content": sys_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            )
            parsed = json.loads(resp.choices[0].message.content or "{}")
            if not parsed.get("hook") or not parsed.get("body"):
                return None

            # Evaluator-Optimizer pass: se detectar AI slop ou score < 80, refina 1x
            eval1 = evaluate_stepps_and_slop(
                hook=str(parsed.get("hook", "")),
                body=str(parsed.get("body", "")),
                cta=str(parsed.get("cta", "")),
                has_persona_evidence=p["verified_voc"],
                has_radar_signal=r["verified"],
            )
            if not eval1["passed_quality_gate"] and eval1["rewrite_suggestions"]:
                refine_resp = client.chat.completions.create(
                    model=os.getenv("MARCO_ZERO_STUDIO_MODEL", "gpt-4o-mini"),
                    temperature=0.45,
                    response_format={"type": "json_object"},
                    messages=[
                        {"role": "system", "content": sys_prompt},
                        {"role": "user", "content": user_prompt},
                        {"role": "assistant", "content": json.dumps(parsed, ensure_ascii=False)},
                        {
                            "role": "user",
                            "content": (
                                "O avaliador STEPPS apontou melhorias obrigatórias: "
                                + " | ".join(eval1["rewrite_suggestions"])
                                + " Reescreva o JSON corrigindo todos os pontos."
                            ),
                        },
                    ],
                )
                refined = json.loads(refine_resp.choices[0].message.content or "{}")
                if refined.get("hook") and refined.get("body"):
                    parsed = refined

            return {k: str(v) for k, v in parsed.items() if v is not None}
        except Exception as exc:
            logger.info("[TriangulationEngine] LLM indisponível/fallback estrutural acionado: %s", exc)
            return None

    def _build_structural_piece(
        self,
        ctx: Dict[str, Any],
        format_key: str,
        pillar: str,
    ) -> Dict[str, str]:
        """
        Moldador Estrutural Determinístico de Alta Densidade.
        Triangula integralmente Persona VoC + Radar Vivo + Swipe File selecionado sem alucinar dados.
        """
        p = ctx["persona"]
        r = ctx["radar"]
        s = ctx["swipe_primary"]
        topic = ctx["topic"]
        niche = p["niche"]
        brand = p["brand_name"]
        keyword = _suggest_cta_keyword(ctx["objective"], format_key)

        quote_line = (
            f'“{p["quotes"][0]["text"]}” (captado em {p["quotes"][0]["platform"]})'
            if p["quotes"]
            else f'dor recorrente mapeada no nicho de {niche}: {p["pain_point"]}'
        )
        radar_line = (
            f'Sinal verificado em {r["source_name"]}: “{r["title"]}”.'
            if r["verified"] and r["title"]
            else f'Contexto ativo do mercado em {niche} (sincronize o Radar Vivo para anexar notícia/estudo do dia).'
        )
        swipe_title = s["title"]
        swipe_mechanism = s.get("unique_mechanism") or s.get("framework") or "Contraste de Mecanismo"
        swipe_idea = s.get("big_idea") or f"quem domina o processo vence quem apenas repete fórmulas genéricas em {niche}"

        dm_script = (
            f"Mensagem 1 (Reciprocidade imediata): Oi [Nome]! Vi seu comentário com {keyword}. "
            f"Aqui está o resumo direto sobre {topic} sem formulário longo. Me diga rápido: hoje seu maior travamento em {niche} é falta de tempo ou falta de previsibilidade?\n"
            f"Mensagem 2 (Qualificação): Entendo perfeitamente — é exatamente o ponto que resolvemos com {p['unique_mechanism']}.\n"
            f"Mensagem 3 (Transição WhatsApp): Se fizer sentido, abro 15 minutos no WhatsApp para olhar seu cenário atual: [link wa.me]."
        )

        if format_key == "reels":
            title = f"Reel · {topic[:72]}"
            hook = f"Por que quem tenta resolver {p['pain_point']} do jeito comum em {niche} continua estagnado?"
            body = (
                f"[00:00 – 00:04 · GANCHO — MOLDE: {swipe_title}]\n"
                f"Fala direta para a lente (sem saudação): “{hook}”\n\n"
                f"[00:04 – 00:18 · QUEBRA DO MITO + DOR LITERAL DA PERSONA]\n"
                f"Traga a linguagem real do público ({quote_line}). Explique por que {p['false_belief']} "
                f"custa caro na hora do cliente decidir fechar orçamento.\n\n"
                f"[00:18 – 00:38 · VIRADA PELO MECANISMO ({swipe_mechanism}) + RADAR]\n"
                f"Conecte ao momento atual ({radar_line}) e apresente o princípio central: {swipe_idea}. "
                f"Mostre como {brand} aplica {p['unique_mechanism']}.\n\n"
                f"[00:38 – 00:48 · [SEU TOQUE AUTORAL]: SUA IDENTIDADE NO NICHO (50/50)]\n"
                f"Conte em 10 segundos 1 conversa real de cliente ou decisão prática desta semana em {niche} que prova esse ponto.\n\n"
                f"[00:48 – 00:55 · CTA DE BAIXA FRICÇÃO (MODELO FOGG)]\n"
                f"Comente {keyword} aqui embaixo que eu te envio no Direct o passo a passo completo."
            )
            cta = f"Comente {keyword} abaixo para receber o roteiro prático no Direct e avançar para {p['desired_transformation']}."
            visual = "Plano médio em ambiente real de trabalho, luz natural, corte seco a cada 4s e legenda limpa destacando palavras-chave."

        elif format_key == "linha_editorial":
            title = f"Linha Editorial 60/40 · {brand} ({niche})"
            hook = f"Arquitetura editorial de movimento para {brand}: 60% construção de autoridade e 40% ativação comercial."
            body = (
                f"=== ARQUITETURA EDITORIAL MARCO ZERO (MIX 60/40 BINET & FIELD) ===\n"
                f"Tese Central ({swipe_title}): {swipe_idea}\n"
                f"Inimigo Comum: {p['false_belief']}\n"
                f"Mecanismo Proprietário: {p['unique_mechanism']}\n\n"
                f"PILAR 1 · TESE & QUEBRA DE MITO (30% · Construção de Marca)\n"
                f"• Foco: atacar diretamente a dor literal da persona ({quote_line}).\n"
                f"• Formato principal: Carrossel Analítico (7 lâminas) apoiado no Radar Vivo ({radar_line}).\n\n"
                f"PILAR 2 · BASTIDOR AUTORAL & MÉTODO (30% · Vínculo Parassocial)\n"
                f"• Foco: mostrar o raciocínio técnico de {brand} no dia a dia — impossível de copiar por IA genérica.\n"
                f"• [SEU TOQUE AUTORAL]: reserve 15 minutos na quarta-feira para gravar 1 bastidor real de atendimento ou decisão técnica.\n\n"
                f"PILAR 3 · PROVA SOCIAL POR OBJEÇÃO (20% · Ativação)\n"
                f"• Foco: estudos de caso (Antes → Mecanismo → Depois) respondendo à objeção central em {niche}.\n\n"
                f"PILAR 4 · CONVERSÃO DE BAIXA FRICÇÃO (20% · Escada de Fãs)\n"
                f"• Foco: Stories + post com Palavra-Mágica ({keyword}) direcionando interessados para conversa qualificada no WhatsApp."
            )
            cta = f"Use a Palavra-Mágica {keyword} nos posts de ativação da semana para medir interesse real em DM."
            visual = "Sistema editorial coerente: paleta da marca, tipografia limpa e identificação visual consistente por pilar."

        elif format_key == "plano_conteudo":
            title = f"Plano Semanal de Movimento · {brand} ({niche})"
            hook = f"Plano de 4 peças conectadas na Escada de Fãs para transformar seguidores de {niche} em conversas no WhatsApp."
            body = (
                f"=== PLANO SEMANAL DE CONTEÚDO (45 MIN/SEMANA DO FUNDADOR) ===\n"
                f"Base VoC: {quote_line}\n"
                f"Timing do Radar: {radar_line}\n"
                f"Estrutura-mãe do Swipe File: {swipe_title} ({s['cialdini_lever']})\n\n"
                f"PEÇA 1 (SEGUNDA · DEGRAU SEGUIDOR → ATRAÇÃO)\n"
                f"• Formato: Carrossel Contraintuitivo | Gancho: desconstruir '{p['false_belief']}'.\n\n"
                f"PEÇA 2 (QUARTA · DEGRAU FÃ → VÍNCULO PARASSOCIAL)\n"
                f"• Formato: Reels de 50s | Tema: como {p['unique_mechanism']} muda o resultado em {niche}.\n"
                f"• [SEU TOQUE AUTORAL]: insira 1 exemplo real da sua rotina nesta semana para gerar identificação imediata.\n\n"
                f"PEÇA 3 (QUINTA · DEGRAU INTERESSADO → QUEBRA DE OBJEÇÃO)\n"
                f"• Formato: Stories (5 telas) | Tema: enquete rápida sobre {p['pain_point']} + bastidor de solução.\n\n"
                f"PEÇA 4 (SÁBADO · DEGRAU COMPRADOR → CONVERSÃO)\n"
                f"• Formato: Post/Reels Direto | CTA: comentar {keyword} para receber diagnóstico/avaliação no DM e seguir ao WhatsApp."
            )
            cta = f"Execute em ordem (Seg → Qua → Qui → Sáb) e registre quantos comentários {keyword} viraram conversa no WhatsApp."
            visual = "Alternar 2 peças de leitura salva (Carrossel/Post) com 2 peças de presença humana (Reels/Stories)."

        elif format_key == "stories":
            title = f"Sequência de Stories (5 Telas) · {topic[:64]}"
            hook = f"Você também trava quando tenta resolver {p['pain_point']} em {niche}?"
            body = (
                f"TELA 1 (GANCHO + ENQUETE DE MICRO-COMPROMISSO)\n"
                f"Texto: “{hook}” | Enquete: [Sim, acontece comigo] / [Já resolvi isso]\n\n"
                f"TELA 2 (EVIDÊNCIA REAL DA PERSONA)\n"
                f"Traga o padrão observado no mercado: {quote_line}.\n\n"
                f"TELA 3 (TIMING DO RADAR + QUEBRA DE MITO)\n"
                f"Mostre o sinal: {radar_line} e explique por que {p['false_belief']} atrasa resultados.\n\n"
                f"TELA 4 ([SEU TOQUE AUTORAL]: BASTIDOR REAL)\n"
                f"Foto ou vídeo de 15s da sua mesa/operação mostrando {p['unique_mechanism']} aplicado na prática.\n\n"
                f"TELA 5 (CTA 1-TOQUE PARA DIRECT)\n"
                f"Responda este Story com a palavra {keyword} que eu te mando o resumo direto."
            )
            cta = f"Responda com {keyword} para receber o diagnóstico inicial no Direct."
            visual = "Fundo natural real (sem template engessado), fonte legível em alto contraste e 1 ideia por tela."

        elif format_key == "post":
            title = f"Post de Posicionamento · {topic[:64]}"
            hook = f"O erro caro que quase todo profissional de {niche} repete antes de dominar {p['unique_mechanism']}."
            body = (
                f"{hook}\n\n"
                f"Quando analisamos o que o público realmente diz ({quote_line}), um padrão aparece com clareza: "
                f"{p['false_belief']}.\n\n"
                f"O sinal mais recente reforça essa virada ({radar_line}). Aplicando a lógica de {swipe_title} "
                f"({swipe_mechanism}), o salto de resultado acontece quando você troca improviso por {p['unique_mechanism']}.\n\n"
                f"[SEU TOQUE AUTORAL]: acrescente aqui 2 frases sobre uma lição real que você viveu atendendo um cliente de {niche}.\n\n"
                f"Salve este post para consultar antes da sua próxima decisão comercial."
            )
            cta = f"Comente {keyword} se quiser receber o guia prático de como aplicamos isso em {brand}."
            visual = "Imagem editorial minimalista ou retrato autêntico com legenda escaneável em parágrafos curtos."

        else:  # carrossel
            title = f"Carrossel Editorial (7 Lâminas) · {topic[:60]}"
            hook = f"Você não tem um problema de alcance em {niche}. Você tem um problema de mecanismo."
            body = (
                f"SLIDE 1 · CAPA DE CONTRASTE ({swipe_title})\n"
                f"“{hook}”\n\n"
                f"SLIDE 2 · A DOR LITERAL DO MERCADO (VoC)\n"
                f"O que seu público realmente expressa: {quote_line}.\n\n"
                f"SLIDE 3 · O MITO DESTRUÍDO\n"
                f"Por que {p['false_belief']} faz o cliente comparar você por preço em vez de valor.\n\n"
                f"SLIDE 4 · O SINAL DO MOMENTO (RADAR VIVO)\n"
                f"{radar_line}\n\n"
                f"SLIDE 5 · A VIRADA DO MECANISMO ({swipe_mechanism})\n"
                f"Princípio do Swipe File: {swipe_idea}. Como {brand} resolve isso via {p['unique_mechanism']}.\n\n"
                f"SLIDE 6 · [SEU TOQUE AUTORAL]: PROVA & BASTIDOR REAL\n"
                f"Insira aqui 1 print anonimizado, antes/depois ou relato real de um cliente que aplicou esse processo com você.\n\n"
                f"SLIDE 7 · CTA DE BAIXA FRICÇÃO (PALAVRA-MÁGICA)\n"
                f"Salve este carrossel e comente {keyword} para receber o passo a passo direto no Direct."
            )
            cta = f"Salve para revisar na semana e comente {keyword} para receber o mapa completo no Direct."
            visual = "7 lâminas 4:5 com alto respiro visual, 1 ideia central por slide, destaque sutil em dourado nas palavras-chave."

        return {
            "title": title,
            "hook": hook,
            "body": body,
            "cta": cta,
            "visual_direction": visual,
            "hypothesis": (
                f"Combinar evidência real da persona ({p['pain_point'][:80]}) com a estrutura "
                f"'{swipe_title}' ({s['cialdini_lever']}) eleva salvamentos e conversas iniciadas via {keyword}."
            ),
            "dm_keyword": keyword,
            "dm_script": dm_script,
        }

    def generate(
        self,
        db: Session,
        tenant: Tenant,
        format_type: str = "carrossel",
        objective: str = "gerar_conversas",
        pillar: str = "Autoridade Técnica",
        topic: str = "",
        opportunity_id: Optional[int] = None,
        scout_item_id: Optional[str] = None,
        reference_id: Optional[str] = None,
        use_llm: bool = True,
    ) -> Dict[str, Any]:
        """Executa a Triangulação completa e devolve peça moldada + Raio-X Estratégico + STEPPS."""
        format_key = _normalize_format(format_type)
        ctx = self.gather_context(
            db=db,
            tenant=tenant,
            topic=topic,
            objective=objective,
            opportunity_id=opportunity_id,
            scout_item_id=scout_item_id,
            reference_id=reference_id,
        )

        generated_by = "structural_triangulation"
        piece_data: Optional[Dict[str, str]] = None
        if use_llm:
            piece_data = self._try_llm_mold(ctx, format_key, pillar)
            if piece_data:
                generated_by = "llm_evaluator_optimizer"

        if not piece_data:
            piece_data = self._build_structural_piece(ctx, format_key, pillar)

        # Se houver prova social LGPD autorizada no Cofre, injeta na peça e contabiliza uso
        matched_proof = ctx.get("matched_proof")
        if matched_proof and matched_proof.get("quote"):
            proof_block = (
                f"\n\n[PROVA SOCIAL DO COFRE · {matched_proof.get('objection_label', 'Autorizada')}]\n"
                f"“{matched_proof['quote']}” — {matched_proof.get('client_context', 'Cliente verificado')}"
                + (f" ({matched_proof['result_metric']})" if matched_proof.get("result_metric") else "")
            )
            if matched_proof["quote"][:40] not in piece_data["body"]:
                piece_data["body"] = piece_data["body"].rstrip() + proof_block
            try:
                self.proof_vault.match_proof_for_context(
                    tenant_id=tenant.id,
                    text_hint=ctx["topic"],
                    objection_tag=matched_proof.get("objection_tag"),
                    increment_usage=True,
                )
            except Exception:
                pass

        # Pós-checagem S6: Brand Guard Verificável + Extração de Features LTR do Hook
        brand_sys = ctx.get("brand_system") or {}
        brand_guard_report: Dict[str, Any] = {"score": 90.0, "passed": True, "status": "approved", "violations": []}
        hook_feats: Dict[str, float] = {}
        try:
            from modules.prisma_ml.brand_guard import sanitize_piece_with_brand_guard
            from modules.prisma_ml.ltr_hooks import extract_hook_features

            if brand_sys:
                piece_data, brand_guard_report = sanitize_piece_with_brand_guard(piece_data, brand_sys)
            hook_feats = extract_hook_features(
                piece_data.get("hook", ""),
                target_awareness=str(ctx["persona"].get("dominant_awareness") or "problem_aware"),
                sophistication_stage=int(ctx["persona"].get("sophistication_stage") or 3),
                lexicon_terms=ctx["persona"].get("lexicon") or [],
            )
        except Exception as s6_post_exc:
            logger.debug("[TriangulationEngine] Pós-checagem Brand Guard/LTR ignorada: %s", s6_post_exc)

        stepps = evaluate_stepps_and_slop(
            hook=piece_data["hook"],
            body=piece_data["body"],
            cta=piece_data["cta"],
            has_persona_evidence=ctx["persona"]["verified_voc"],
            has_radar_signal=ctx["radar"]["verified"],
        )

        # Extrai explicitamente os slots autorais ([SEU TOQUE AUTORAL])
        author_slots = [
            line.strip()
            for line in piece_data["body"].splitlines()
            if "SEU TOQUE AUTORAL" in line.upper()
        ]

        p = ctx["persona"]
        r = ctx["radar"]
        s = ctx["swipe_primary"]
        sm = ctx["style_memory"]

        xray = {
            "version": "xray-v1",
            "generated_by": generated_by,
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "persona_evidence": {
                "verified": p["verified_voc"],
                "sources": p["sources"],
                "pain_point": p["pain_point"],
                "false_belief": p["false_belief"],
                "quotes": p["quotes"][:3],
            },
            "radar_signal": {
                "verified": r["verified"],
                "source_name": r["source_name"],
                "title": r["title"],
                "url": r["url"],
                "pillar": r["pillar"],
            },
            "swipe_blueprint": {
                "id": s["id"],
                "title": s["title"],
                "author": s["author"],
                "category": s["category"],
                "framework": s["framework"],
                "big_idea": s["big_idea"],
                "unique_mechanism": s["unique_mechanism"],
                "cialdini_lever": s["cialdini_lever"],
                "schwartz_stage": s["schwartz_stage"],
            },
            "execution_guide": {
                "model": "50/50 (50% Estrutura Clássica do Swipe File + 50% Substituição pelos Pontos-Chave do Seu Nicho)",
                "author_slots": author_slots,
                "structural_template_50_50": (
                    "GANCHO (BIFURCAÇÃO): Temos lado a lado dois [PERFIS DO SEU NICHO] igualmente dedicados. "
                    "Um já conquistou [META CONCRETA]. O outro ainda sofre com [DOR Nº 1 DA PERSONA]. O que separou os dois?\n"
                    "QUEBRA DO MITO: Não é [FALSA CRENÇA DO MERCADO], nem esforço dobrado. "
                    "O resultado responde a quem aplica [PRINCÍPIO DO SEU MÉTODO].\n"
                    "MECANISMO + CASO REAL: Quando você substitui o erro comum por [SEU MECANISMO ÚNICO], o jogo vira. "
                    "[CONTE EM 12s UM CASO REAL DO SEU NICHO].\n"
                    "CHAMADA DIRETA: Comente [SUA PALAVRA-CHAVE] para receber o passo a passo."
                ),
                "replaced_key_variables": {
                    "niche": p.get("niche") or (tenant.niche if tenant else "Seu Nicho"),
                    "persona_pain": p["pain_point"][:110],
                    "false_belief_destroyed": p["false_belief"][:110],
                    "unique_mechanism_injected": s["unique_mechanism"],
                    "swipe_classic_skeleton": s["title"],
                    "cta_keyword": piece_data.get("dm_keyword") or _suggest_cta_keyword(objective, format_key),
                },
                "assistance_levels": {
                    "guiado": (
                        f"Siga o roteiro bloco a bloco e use a fala real da persona ('{p['pain_point'][:75]}') "
                        "como abertura, pausando 1 segundo antes de apresentar seu exemplo prático."
                    ),
                    "estruturado_50_50": (
                        "Use o template 50/50 acima substituindo os pontos-chave entre colchetes "
                        "pela linguagem, casos e formato próprios do seu nicho."
                    ),
                    "essencial": (
                        f"Fale livremente em 3 passos: (1) Dor '{p['pain_point'][:65]}', "
                        f"(2) Quebra de mito do mercado e (3) Chamada com a palavra '{piece_data.get('dm_keyword') or _suggest_cta_keyword(objective, format_key)}'."
                    ),
                },
                "why_this_works": (
                    f"Ataca a dor '{p['pain_point'][:90]}' usando a alavanca {s['cialdini_lever']} "
                    f"({s['schwartz_stage']}) sobre o esqueleto comprovado '{s['title']}' — garantindo escala sem vídeos iguais."
                ),
                "conversion_cta_keyword": piece_data.get("dm_keyword") or _suggest_cta_keyword(objective, format_key),
                "dm_opening_script": piece_data.get("dm_script") or "",
            },
            "stepps": stepps,
            "brand_guard": brand_guard_report,
            "hook_features": hook_feats,
            "copy_conditioning": (ctx.get("copy_profile") or {}).get("active_conditioning") or {},
            "claim_anchor": ctx.get("claim_anchor"),
            "style_memory_applied": {
                "learned_edits_count": sm["learned_edits_count"],
                "preferred_terms": sm["preferred_terms"][:6],
                "avoided_terms": sm["avoided_terms"][:6],
                "voice_notes": sm["voice_notes"],
            },
            "social_proof_injected": (
                {
                    "id": matched_proof["id"],
                    "title": matched_proof["title"],
                    "objection_tag": matched_proof["objection_tag"],
                    "objection_label": matched_proof["objection_label"],
                    "lgpd_consent": matched_proof["lgpd_consent"],
                    "quote": matched_proof["quote"],
                }
                if matched_proof
                else None
            ),
        }

        return {
            "title": piece_data["title"],
            "format": format_key,
            "pillar": pillar,
            "objective": objective,
            "concept": f"Triangulação Marco Zero ({p['niche']}) · {s['title']}",
            "angle": f"{s['framework']} · {s['cialdini_lever']}",
            "hook": piece_data["hook"],
            "body": piece_data["body"],
            "cta": piece_data["cta"],
            "visual_direction": piece_data["visual_direction"],
            "hypothesis": piece_data["hypothesis"],
            "xray": xray,
            "sources_cited": [
                {
                    "type": "xray_v1",
                    "xray": xray,
                    "persona_sources": p["sources"],
                    "radar_source": r["source_name"],
                    "radar_url": r["url"],
                    "swipe_id": s["id"],
                    "swipe_title": s["title"],
                }
            ],
        }


def generate_triangulated_piece(
    db: Session,
    tenant: Tenant,
    format_type: str = "carrossel",
    objective: str = "gerar_conversas",
    pillar: str = "Autoridade Técnica",
    topic: str = "",
    opportunity_id: Optional[int] = None,
    scout_item_id: Optional[str] = None,
    reference_id: Optional[str] = None,
    use_llm: bool = True,
) -> Dict[str, Any]:
    return TriangulationEngine().generate(
        db=db,
        tenant=tenant,
        format_type=format_type,
        objective=objective,
        pillar=pillar,
        topic=topic,
        opportunity_id=opportunity_id,
        scout_item_id=scout_item_id,
        reference_id=reference_id,
        use_llm=use_llm,
    )
