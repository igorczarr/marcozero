"""MARCO ZERO — Olavo Studio Service (Copywriter Sênior Embutido no Estúdio).

Responsável por:
1. Gerar peças/roteiros em silêncio na esteira do Estúdio cruzando o esqueleto do debriefing
   (`StudioPlanItem`), o Módulo de Saída do PRISMA (`olavo_config_pack`), resultados regressos
   e a `StyleMemoryStore`.
2. Preservar a fórmula original do Olavo (`olavo_formula_snapshot`) imutável.
3. Detectar divergências quando o cliente edita a peça e fornecer refino contextual via chat.
"""
from __future__ import annotations

import json
import logging
import os
import re
from datetime import datetime, timezone
from typing import Any, Callable, Dict, List, Optional

from sqlalchemy.orm import Session

from database.marco_zero_models import ContentAsset
from database.models import Tenant, User
from database.studio_v3_models import StudioPlan, StudioPlanItem
from modules.copywriter_agent.context_assembler import assemble_client_context
from modules.copywriter_agent.guardrails import audit_and_sanitize_copy
from modules.copywriter_agent.retrieval import retrieve_supporting_signals
from modules.prisma_engine.xray_validators import DEFAULT_AUTORAL_SLOT, DEFAULT_PROVA_SLOT
from modules.triangulation.style_memory import StyleMemoryStore

logger = logging.getLogger("marco_zero.olavo.studio")


def _extract_debriefing_skeleton(
    item: StudioPlanItem,
    plan: Optional[StudioPlan],
    swipe_override: Optional[Dict[str, Any]],
) -> Dict[str, Any]:
    swipe_title = (
        (swipe_override or {}).get("title")
        or item.swipe_study_label
        or "Estrutura Validada Swipe File"
    )
    return {
        "plan_item_id": item.id,
        "plan_id": plan.id if plan else item.plan_id,
        "title": item.title,
        "format": (item.format or "reels").lower(),
        "pillar_name": item.pillar_name or "Posicionamento",
        "role_family": item.role_family or "brand",
        "content_tier": item.content_tier or "hero",
        "cep_code": item.cep_code or "",
        "cep_trigger": item.cep_trigger or "",
        "target_kpi": item.target_kpi or "Engajamento Qualificado",
        "strategic_rationale": item.strategic_rationale or "",
        "swipe_letter": swipe_title,
        "why_swipe": (swipe_override or {}).get("why_selected") or "",
        "schwartz_stage": getattr(item, "schwartz_stage", None) or "",
    }


def _build_offline_olavo_piece(
    tenant: Tenant,
    skeleton: Dict[str, Any],
    ctx_summary: Dict[str, Any],
    signals: Dict[str, Any],
) -> Dict[str, Any]:
    evs = signals.get("evidences") or []
    first_ev = evs[0] if evs else None
    ev_codes = [first_ev["code"]] if first_ev else []
    ev_note = f"[{first_ev['code']}] {first_ev['excerpt'][:130]}" if first_ev else "Dores reais do mercado."
    prisma = ctx_summary.get("prisma") or {}
    big_idea = prisma.get("big_idea") or f"Critério técnico e posicionamento próprio de {tenant.name}"
    cep_line = skeleton.get("cep_trigger") or skeleton.get("pillar_name") or "decisão de compra"

    return {
        "title": skeleton["title"],
        "format": skeleton["format"],
        "hook": f"{skeleton['title']} — o critério real sobre {cep_line}.",
        "blocks_50_50": [
            {
                "label": f"1. Abertura & Tensão ({skeleton['swipe_letter'][:28]})",
                "type": "estrutura",
                "text": f"Conecte com a dor real da audiência ({ev_note}) sem rodeios.",
            },
            {
                "label": "2. Espaço Autoral 50/50 (Sua Prova Real)",
                "type": "autoral",
                "text": DEFAULT_AUTORAL_SLOT,
            },
            {
                "label": "3. Mecanismo & Virada Estratégica",
                "type": "estrutura",
                "text": f"Apresente a tese central de {tenant.name}: {big_idea}. Meta: {skeleton['target_kpi']}.",
            },
        ],
        "caption": f"{big_idea}\n\n{DEFAULT_PROVA_SLOT}",
        "cta": f"Envie 'CRITÉRIO' no Direct de {ctx_summary.get('instagram', {}).get('handle') or tenant.name}.",
        "strategic_rationale": skeleton.get("strategic_rationale") or f"Ancorado em {ev_codes or ['contexto PRISMA']}.",
        "cited_evidences": ev_codes,
    }


def _call_olavo_llm(
    messages: List[Dict[str, str]],
    tenant: Tenant,
    skeleton: Dict[str, Any],
    ctx_summary: Dict[str, Any],
    signals: Dict[str, Any],
    llm_fn: Optional[Callable[[List[Dict[str, str]]], str]] = None,
) -> Dict[str, Any]:
    if llm_fn is not None:
        raw = llm_fn(messages)
    elif os.getenv("PYTEST_CURRENT_TEST") or not os.getenv("OPENAI_API_KEY"):
        return _build_offline_olavo_piece(tenant, skeleton, ctx_summary, signals)
    else:
        from openai import OpenAI

        client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        resp = client.chat.completions.create(
            model="gpt-4o",
            messages=messages,
            response_format={"type": "json_object"},
            temperature=0.5,
            max_tokens=1600,
        )
        raw = resp.choices[0].message.content or "{}"

    cleaned = raw.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`").lstrip("json").strip()
    try:
        parsed = json.loads(cleaned)
        if isinstance(parsed, dict):
            return parsed
    except (json.JSONDecodeError, TypeError, ValueError):
        pass
    return _build_offline_olavo_piece(tenant, skeleton, ctx_summary, signals)


def _blocks_to_studio_format(blocks_50_50: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    out: List[Dict[str, Any]] = []
    for idx, b in enumerate(blocks_50_50 or []):
        role = "identity_50" if str(b.get("type") or "").lower() == "autoral" else "swipe_50"
        out.append({
            "id": f"olavo_blk_{idx + 1}",
            "tag": str(b.get("label") or f"Bloco {idx + 1}"),
            "role": role,
            "template_pattern": "Olavo 50/50",
            "content": str(b.get("text") or "").strip(),
        })
    return out


def draft_piece_with_olavo(
    db: Session,
    *,
    tenant: Tenant,
    item: StudioPlanItem,
    plan: Optional[StudioPlan],
    swipe_override: Optional[Dict[str, Any]] = None,
    user: Optional[User] = None,
    style_store: Optional[StyleMemoryStore] = None,
    llm_fn: Optional[Callable[[List[Dict[str, str]]], str]] = None,
) -> Dict[str, Any]:
    """Gera em silêncio o roteiro e legenda da peça cruzando Debriefing + PRISMA + Resultados Regressos."""
    skeleton = _extract_debriefing_skeleton(item, plan, swipe_override)
    ctx = assemble_client_context(db, tenant, user=user, style_store=style_store)
    ctx_summary = ctx["context_summary"]
    study_id = (ctx_summary.get("prisma") or {}).get("study_id")
    signals = retrieve_supporting_signals(
        db, tenant, query=f"{skeleton['title']} {skeleton['cep_trigger']}", format_focus=skeleton["format"], study_id=study_id
    )

    user_prompt = (
        "Gere a peça completa para o Estúdio respeitando rigorosamente o ESQUELETO DO DEBRIEFING:\n"
        f"ESQUELETO: {json.dumps(skeleton, ensure_ascii=False)}\n"
        f"EVIDÊNCIAS [E0xx] DISPONÍVEIS: {json.dumps(signals['evidences'], ensure_ascii=False)}\n"
        f"REFERÊNCIAS SWIPE FILE: {json.dumps(signals['swipe_refs'], ensure_ascii=False)}"
    )
    messages = [
        {"role": "system", "content": ctx["system_prompt_prefix"]},
        {"role": "user", "content": user_prompt},
    ]

    is_regulated = bool((ctx_summary.get("regulatory") or {}).get("is_regulated", False))
    valid_codes = list(ctx_summary.get("valid_evidence_codes") or [])

    raw_piece = _call_olavo_llm(messages, tenant, skeleton, ctx_summary, signals, llm_fn=llm_fn)
    sanitized, report = audit_and_sanitize_copy(
        raw_piece, is_regulated=is_regulated, valid_evidence_codes=valid_codes
    )
    if report["needs_retry"]:
        retry_msgs = messages + [
            {"role": "assistant", "content": json.dumps(raw_piece, ensure_ascii=False)[:1200]},
            {
                "role": "user",
                "content": (
                    f"CORRIJA AS VIOLAÇÕES: regulatório={report['regulatory_violations']}, "
                    f"clichês={report['cliche_violations']}, slots={report['authorial_violations']}. "
                    "Mantenha o esqueleto e retorne JSON válido."
                ),
            },
        ]
        raw_retry = _call_olavo_llm(retry_msgs, tenant, skeleton, ctx_summary, signals, llm_fn=llm_fn)
        sanitized, report = audit_and_sanitize_copy(
            raw_retry, is_regulated=is_regulated, valid_evidence_codes=valid_codes
        )

    studio_blocks = _blocks_to_studio_format(sanitized.get("blocks_50_50") or [])
    assembled_script = "\n\n".join(
        f"[{idx + 1}. {b['tag']}]\n{b['content']}" for idx, b in enumerate(studio_blocks)
    )
    cap_hook = str(sanitized.get("hook") or skeleton["title"]).strip()
    cap_body = str(sanitized.get("caption") or "").strip()
    cap_cta = str(sanitized.get("cta") or "").strip()
    assembled_caption = "\n\n".join(p for p in [cap_hook, cap_body, cap_cta] if p)

    formula_snapshot = {
        "formula_version": "olavo_v1",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "context_hash": ctx["context_hash"],
        "debriefing_skeleton": skeleton,
        "prisma_thesis": (ctx_summary.get("prisma") or {}).get("big_idea") or "",
        "cited_evidences": sanitized.get("cited_evidences") or [],
        "original_hook": cap_hook,
        "original_blocks": studio_blocks,
        "original_assembled_script": assembled_script,
        "original_caption_body": cap_body,
        "original_cta": cap_cta,
        "guardrail_report": report,
    }

    return {
        "script_blocks": studio_blocks,
        "assembled_script": assembled_script,
        "caption_hook": cap_hook,
        "caption_body": cap_body,
        "caption_cta": cap_cta,
        "assembled_caption": assembled_caption,
        "cited_evidences": sanitized.get("cited_evidences") or [],
        "olavo_formula_snapshot": formula_snapshot,
    }


def detect_formula_divergence(
    *,
    formula_snapshot: Dict[str, Any],
    edited_blocks: List[Dict[str, Any]],
    edited_hook: str,
    edited_caption_body: str,
    edited_cta: str,
    is_regulated: bool = False,
) -> Dict[str, Any]:
    """Compara a edição atual do cliente contra a fórmula original do Olavo e emite avisos objetivos."""
    warnings: List[str] = []
    orig_blocks = formula_snapshot.get("original_blocks") or []
    orig_tags = [str(b.get("tag") or "").strip() for b in orig_blocks]
    new_tags = [str(b.get("tag") or "").strip() for b in (edited_blocks or [])]

    structural_change = False
    if orig_blocks and (len(edited_blocks or []) != len(orig_blocks) or orig_tags != new_tags):
        structural_change = True
        warnings.append(
            "Você alterou a estrutura/esqueleto original do debriefing (quantidade ou ordem dos blocos)."
        )

    orig_codes = [str(c) for c in (formula_snapshot.get("cited_evidences") or []) if c]
    full_edited_text = "\n".join(
        [edited_hook or "", edited_caption_body or "", edited_cta or ""]
        + [str(b.get("content") or "") for b in (edited_blocks or [])]
    )
    missing_codes = [c for c in orig_codes if c not in full_edited_text]
    if missing_codes:
        warnings.append(
            f"As evidências reais {missing_codes} da fórmula original foram removidas do texto."
        )

    orig_script = str(formula_snapshot.get("original_assembled_script") or "")
    has_orig_slot = bool(re.search(r"\[(?:SEU TOQUE AUTORAL|SUA PROVA REAL)", orig_script))
    still_has_slot = bool(re.search(r"\[(?:SEU TOQUE AUTORAL|SUA PROVA REAL)", full_edited_text))
    if has_orig_slot and not still_has_slot and len(full_edited_text.strip()) < len(orig_script.strip()) * 0.7:
        warnings.append("O espaço autoral 50/50 foi removido sem substituição equivalente de prova real.")

    _, audit_rep = audit_and_sanitize_copy(
        {
            "hook": edited_hook,
            "blocks_50_50": [{"label": b.get("tag", "Bloco"), "type": "estrutura", "text": b.get("content", "")} for b in (edited_blocks or [])],
            "caption": edited_caption_body,
            "cta": edited_cta,
        },
        is_regulated=is_regulated,
        valid_evidence_codes=orig_codes,
    )
    if audit_rep.get("regulatory_violations"):
        warnings.append(
            f"Risco regulatório detectado na sua edição: {', '.join(audit_rep['regulatory_violations'])}."
        )
    if audit_rep.get("cliche_violations"):
        warnings.append(
            f"Clichês de IA detectados na edição: {', '.join(audit_rep['cliche_violations'])}."
        )

    severity = "critical" if audit_rep.get("regulatory_violations") else ("warning" if warnings else "none")
    return {
        "diverged": len(warnings) > 0,
        "severity": severity,
        "warnings": warnings,
        "details": {
            "structural_change": structural_change,
            "missing_evidence_codes": missing_codes,
            "regulatory_violations": audit_rep.get("regulatory_violations") or [],
            "cliche_violations": audit_rep.get("cliche_violations") or [],
        },
    }


def refine_piece_with_olavo(
    db: Session,
    *,
    tenant: Tenant,
    item: StudioPlanItem,
    asset: Optional[ContentAsset],
    instruction: str,
    current_blocks: List[Dict[str, Any]],
    current_hook: str,
    current_caption_body: str,
    current_cta: str,
    user: Optional[User] = None,
    style_store: Optional[StyleMemoryStore] = None,
    llm_fn: Optional[Callable[[List[Dict[str, str]]], str]] = None,
) -> Dict[str, Any]:
    """Assistente contextual do Olavo: refina a peça selecionada sem mutar `olavo_formula_snapshot`."""
    ctx = assemble_client_context(db, tenant, user=user, style_store=style_store)
    ctx_summary = ctx["context_summary"]
    study_id = (ctx_summary.get("prisma") or {}).get("study_id")
    signals = retrieve_supporting_signals(
        db, tenant, query=f"{item.title} {instruction}", format_focus=(item.format or "reels").lower(), study_id=study_id
    )

    meta = asset.sources_cited[0] if (asset and isinstance(asset.sources_cited, list) and asset.sources_cited and isinstance(asset.sources_cited[0], dict)) else {}
    formula_snapshot = meta.get("olavo_formula_snapshot") or {}

    if llm_fn is None and (os.getenv("PYTEST_CURRENT_TEST") or not os.getenv("OPENAI_API_KEY")):
        refined_blocks = list(current_blocks or [])
        if refined_blocks:
            refined_blocks[0] = {
                **refined_blocks[0],
                "content": f"{refined_blocks[0].get('content', '').strip()} (Calibrado pelo Olavo: {instruction.strip()[:100]})",
            }
        return {
            "suggested_hook": current_hook or item.title,
            "suggested_blocks": refined_blocks,
            "suggested_caption_body": current_caption_body,
            "suggested_cta": current_cta,
            "olavo_note": f"Ajuste aplicado mantendo a fórmula original e o esqueleto do debriefing ({item.cep_code or item.pillar_name}).",
            "formula_preserved": bool(formula_snapshot),
            "guardrail_report": {"passed": True, "regulatory_violations": [], "cliche_violations": []},
        }

    prompt = (
        f"INSTRUÇÃO DO CLIENTE SOBRE A PEÇA '{item.title}' ({item.format}): {instruction.strip()}\n"
        f"FÓRMULA ORIGINAL (NÃO QUEBRAR ESQUELETO): {json.dumps(formula_snapshot.get('debriefing_skeleton') or {}, ensure_ascii=False)}\n"
        f"VERSÃO ATUAL EDITADA:\nGancho: {current_hook}\nBlocos: {json.dumps(current_blocks, ensure_ascii=False)}\n"
        f"Legenda: {current_caption_body}\nCTA: {current_cta}\n"
        "Retorne JSON válido com as chaves: hook, blocks_50_50, caption, cta, strategic_rationale, cited_evidences."
    )
    messages = [
        {"role": "system", "content": ctx["system_prompt_prefix"]},
        {"role": "user", "content": prompt},
    ]
    skeleton = _extract_debriefing_skeleton(item, None, None)
    raw = _call_olavo_llm(messages, tenant, skeleton, ctx_summary, signals, llm_fn=llm_fn)
    is_regulated = bool((ctx_summary.get("regulatory") or {}).get("is_regulated", False))
    valid_codes = list(ctx_summary.get("valid_evidence_codes") or [])
    sanitized, report = audit_and_sanitize_copy(raw, is_regulated=is_regulated, valid_evidence_codes=valid_codes)

    return {
        "suggested_hook": str(sanitized.get("hook") or current_hook),
        "suggested_blocks": _blocks_to_studio_format(sanitized.get("blocks_50_50") or []) or current_blocks,
        "suggested_caption_body": str(sanitized.get("caption") or current_caption_body),
        "suggested_cta": str(sanitized.get("cta") or current_cta),
        "olavo_note": str(sanitized.get("strategic_rationale") or "Refino calibrado com o Contexto Vivo e resultados regressos."),
        "formula_preserved": bool(formula_snapshot),
        "guardrail_report": report,
    }
