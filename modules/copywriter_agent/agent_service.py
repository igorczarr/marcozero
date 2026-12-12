"""MARCO ZERO — Orquestrador do Agente Copywriter por Cliente (`agent_service.py`)."""
from __future__ import annotations

import json
import logging
import os
from datetime import date, datetime, time, timezone
from typing import Any, Callable, Dict, List, Optional

from sqlalchemy.orm import Session

from database.copywriter_models import (
    CopywriterFeedback,
    CopywriterMessage,
    CopywriterThread,
)
from database.marco_zero_models import ContentAsset
from database.models import Tenant, User
from database.studio_v3_models import StudioPlan, StudioPlanItem
from modules.copywriter_agent.context_assembler import (
    assemble_client_context,
    ensure_style_memory_hydrated,
)
from modules.copywriter_agent.guardrails import audit_and_sanitize_copy
from modules.copywriter_agent.retrieval import retrieve_supporting_signals
from modules.prisma_engine.xray_validators import DEFAULT_AUTORAL_SLOT, DEFAULT_PROVA_SLOT
from modules.triangulation.style_memory import StyleMemoryStore

logger = logging.getLogger("marco_zero.copywriter.service")

_FORMAT_ASSET_MAP = {
    "reels": "video_curto",
    "carrossel": "carrossel",
    "stories": "stories",
    "anuncio": "anuncio",
    "email": "email",
    "pagina_vendas": "pagina_vendas",
}

_FORMAT_CHANNEL_MAP = {
    "email": "email",
    "pagina_vendas": "site",
}


def _render_piece_markdown(piece: Dict[str, Any]) -> str:
    parts = [
        f"### {piece.get('title') or 'Peça Estratégica 50/50'}",
        f"**Gancho ({piece.get('format') or 'reels'}):** {piece.get('hook') or ''}",
    ]
    for blk in piece.get("blocks_50_50") or []:
        parts.append(f"**{blk.get('label') or 'Bloco'}:**\n{blk.get('text') or ''}")
    if piece.get("caption"):
        parts.append(f"**Legenda:**\n{piece['caption']}")
    if piece.get("cta"):
        parts.append(f"**CTA:** {piece['cta']}")
    return "\n\n".join(p for p in parts if p.strip())


def _parse_json_response(raw_text: str, fmt: str) -> Dict[str, Any]:
    cleaned = (raw_text or "").strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`").lstrip("json").strip()
    try:
        parsed = json.loads(cleaned)
        if isinstance(parsed, dict):
            parsed.setdefault("format", fmt)
            return parsed
    except (json.JSONDecodeError, TypeError, ValueError) as exc:
        logger.warning("Resposta do Copywriter não veio em JSON puro (%s); aplicando envelope 50/50.", exc)
    return {
        "title": "Peça Autoral 50/50",
        "format": fmt,
        "hook": cleaned.splitlines()[0][:180] if cleaned else "Abertura direta para a audiência certa",
        "blocks_50_50": [
            {"label": "Desenvolvimento", "type": "estrutura", "text": cleaned or "Conteúdo estratégico direto."},
            {"label": "Espaço Autoral 50/50", "type": "autoral", "text": DEFAULT_AUTORAL_SLOT},
        ],
        "caption": DEFAULT_PROVA_SLOT,
        "cta": "Responda nos comentários ou envie mensagem direta.",
        "strategic_rationale": "Estrutura gerada a partir do contexto vivo do cliente.",
        "cited_evidences": [],
        "swipe_reference_used": "",
    }


def _build_offline_piece(
    tenant: Tenant,
    ctx_summary: Dict[str, Any],
    signals: Dict[str, Any],
    prompt_text: str,
    fmt: str,
) -> str:
    prisma = ctx_summary.get("prisma") or {}
    evs = signals.get("evidences") or []
    swipes = signals.get("swipe_refs") or []
    first_ev = evs[0] if evs else None
    ev_codes = [first_ev["code"]] if first_ev else []
    ev_note = f"[{first_ev['code']}] {first_ev['excerpt'][:140]}" if first_ev else "Dores reais do mercado."
    big_idea = prisma.get("big_idea") or f"Critério claro e posicionamento próprio de {tenant.name}"
    swipe_title = swipes[0]["title"] if swipes else ""

    payload = {
        "title": f"{fmt.upper()} · {prompt_text[:52]}",
        "format": fmt,
        "hook": f"O erro silencioso que trava a decisão de quem procura {tenant.niche or tenant.name}.",
        "blocks_50_50": [
            {"label": "1. Quebra de Objeção com Base Real", "type": "estrutura", "text": f"A audiência relata atrito real ({ev_note}). Tese central: {big_idea}."},
            {"label": "2. Espaço Autoral 50/50", "type": "autoral", "text": DEFAULT_AUTORAL_SLOT},
            {"label": "3. Critério Prático de Decisão", "type": "estrutura", "text": f"Mostre o passo a passo transparente que diferencia {tenant.name} antes do orçamento."},
        ],
        "caption": f"{big_idea}\n\n{DEFAULT_PROVA_SLOT}",
        "cta": f"Envie 'CRITÉRIO' no Direct de {ctx_summary.get('instagram', {}).get('handle') or tenant.name} para receber orientação.",
        "strategic_rationale": f"Peça ancorada em {ev_codes or ['contexto comercial']} com guarda 50/50 ativa.",
        "cited_evidences": ev_codes,
        "swipe_reference_used": swipe_title,
    }
    return json.dumps(payload, ensure_ascii=False)


class CopywriterAgentService:
    """Serviço principal do Copywriter Dedicado por Cliente."""

    def __init__(
        self,
        style_store: Optional[StyleMemoryStore] = None,
        llm_fn: Optional[Callable[[List[Dict[str, str]]], str]] = None,
    ) -> None:
        self.style_store = style_store or StyleMemoryStore()
        self.llm_fn = llm_fn

    def _call_llm(
        self,
        messages: List[Dict[str, str]],
        tenant: Tenant,
        ctx_summary: Dict[str, Any],
        signals: Dict[str, Any],
        prompt_text: str,
        fmt: str,
    ) -> str:
        if self.llm_fn is not None:
            return self.llm_fn(messages)
        api_key = os.getenv("OPENAI_API_KEY")
        if os.getenv("PYTEST_CURRENT_TEST") or not api_key:
            return _build_offline_piece(tenant, ctx_summary, signals, prompt_text, fmt)

        from openai import OpenAI

        client = OpenAI(api_key=api_key)
        request_payload: Dict[str, Any] = {
            "model": "gpt-4o",
            "messages": messages,
            "response_format": {"type": "json_object"},
            "temperature": 0.55,
            "max_tokens": 1600,
        }
        resp = client.chat.completions.create(**request_payload)
        return resp.choices[0].message.content or "{}"

    def send_message(
        self,
        db: Session,
        tenant: Tenant,
        thread: CopywriterThread,
        user: User,
        content: str,
        format_override: Optional[str] = None,
    ) -> Dict[str, Any]:
        effective_format = (format_override or thread.format_focus or "reels").strip().lower()
        user_msg = CopywriterMessage(
            thread_id=thread.id,
            role="user",
            content=content.strip(),
            format_requested=effective_format,
        )
        db.add(user_msg)
        db.flush()

        ctx = assemble_client_context(db, tenant, user=user, style_store=self.style_store)
        ctx_summary = ctx["context_summary"]
        study_id = (ctx_summary.get("prisma") or {}).get("study_id")
        signals = retrieve_supporting_signals(
            db, tenant, query=content, format_focus=effective_format, study_id=study_id
        )

        history = (
            db.query(CopywriterMessage)
            .filter(CopywriterMessage.thread_id == thread.id, CopywriterMessage.id < user_msg.id)
            .order_by(CopywriterMessage.id.desc())
            .limit(8)
            .all()
        )
        history_msgs = [
            {"role": m.role, "content": m.content[:1200]}
            for m in reversed(history)
            if m.role in {"user", "assistant"}
        ]
        rag_note = (
            f"FORMATO ALVO: {effective_format}\n"
            f"EVIDÊNCIAS [E0xx] RECUPERADAS: {json.dumps(signals['evidences'], ensure_ascii=False)}\n"
            f"REFERÊNCIAS SWIPE FILE: {json.dumps(signals['swipe_refs'], ensure_ascii=False)}\n"
            f"PEDIDO DO CLIENTE: {content.strip()}"
        )
        llm_messages = [
            {"role": "system", "content": ctx["system_prompt_prefix"]},
            *history_msgs,
            {"role": "user", "content": rag_note},
        ]

        is_regulated = bool((ctx_summary.get("regulatory") or {}).get("is_regulated", False))
        valid_codes = list(ctx_summary.get("valid_evidence_codes") or [])

        raw_out = self._call_llm(llm_messages, tenant, ctx_summary, signals, content, effective_format)
        piece = _parse_json_response(raw_out, effective_format)
        sanitized_piece, report = audit_and_sanitize_copy(
            piece, is_regulated=is_regulated, valid_evidence_codes=valid_codes
        )

        retry_executed = False
        if report["needs_retry"]:
            retry_executed = True
            fix_prompt = (
                "CORREÇÃO OBRIGATÓRIA NOS GUARDRAILS: sua resposta anterior violou regras editoriais: "
                f"regulatório={report['regulatory_violations']}, clichês={report['cliche_violations']}, "
                f"slots_1a_pessoa={report['authorial_violations']}. "
                "Reescreva o JSON mantendo a tese e preenchendo `[SEU TOQUE AUTORAL: ...]` apenas como instrução neutra."
            )
            retry_messages = llm_messages + [
                {"role": "assistant", "content": raw_out[:1200]},
                {"role": "user", "content": fix_prompt},
            ]
            raw_retry = self._call_llm(retry_messages, tenant, ctx_summary, signals, content, effective_format)
            piece_retry = _parse_json_response(raw_retry, effective_format)
            sanitized_piece, report = audit_and_sanitize_copy(
                piece_retry, is_regulated=is_regulated, valid_evidence_codes=valid_codes
            )
        report["retry_executed"] = retry_executed

        assistant_msg = CopywriterMessage(
            thread_id=thread.id,
            role="assistant",
            content=_render_piece_markdown(sanitized_piece),
            format_requested=effective_format,
            structured_piece_json=sanitized_piece,
            cited_evidence_ids=sanitized_piece.get("cited_evidences") or [],
            swipe_refs_json=signals["swipe_refs"],
            guardrail_report_json=report,
        )
        db.add(assistant_msg)
        thread.context_snapshot_hash = ctx["context_hash"]
        thread.updated_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(user_msg)
        db.refresh(assistant_msg)

        return {
            "user_message": user_msg,
            "assistant_message": assistant_msg,
            "context_hash": ctx["context_hash"],
        }

    def record_feedback(
        self,
        db: Session,
        tenant: Tenant,
        message: CopywriterMessage,
        user: User,
        verdict: str,
        user_diff_notes: str = "",
        edited_copy: str = "",
    ) -> Dict[str, Any]:
        clean_verdict = (verdict or "").strip().lower()
        if clean_verdict not in {"approved", "edited", "rejected"}:
            raise ValueError("Veredito inválido: use approved, edited ou rejected.")

        # Garante re-hidratação do histórico prévio antes de gravar o novo delta
        ensure_style_memory_hydrated(db, tenant.id, style_store=self.style_store)

        fb = CopywriterFeedback(
            tenant_id=tenant.id,
            message_id=message.id,
            user_id=user.id,
            verdict=clean_verdict,
            user_diff_notes=(user_diff_notes or "").strip() or None,
            edited_copy=(edited_copy or "").strip() or None,
        )
        db.add(fb)
        db.commit()
        db.refresh(fb)

        if clean_verdict in {"approved", "edited"}:
            hook_final = ""
            if isinstance(message.structured_piece_json, dict):
                hook_final = str(message.structured_piece_json.get("hook") or "")
            final_text = (edited_copy or "").strip() or (
                f"{message.content}\n{user_diff_notes}".strip() if user_diff_notes else message.content
            )
            style_profile = self.style_store.record_edit_delta(
                tenant_id=tenant.id,
                piece_id=f"cw_msg_{message.id}",
                format_type=message.format_requested or "reels",
                ai_draft=message.content,
                client_final=final_text,
                hook_final=hook_final,
            )
        else:
            style_profile = self.style_store.get_profile(tenant.id)

        return {"feedback": fb, "style_memory": style_profile}

    def save_message_to_calendar(
        self,
        db: Session,
        tenant: Tenant,
        message: CopywriterMessage,
        scheduled_date: Optional[date] = None,
        channel: Optional[str] = None,
        title_override: Optional[str] = None,
    ) -> Dict[str, Any]:
        piece = message.structured_piece_json if isinstance(message.structured_piece_json, dict) else {}
        raw_fmt = str(piece.get("format") or message.format_requested or "reels").lower()
        target_date = scheduled_date or date.today()
        resolved_channel = (channel or _FORMAT_CHANNEL_MAP.get(raw_fmt, "instagram")).strip().lower()
        resolved_title = (title_override or piece.get("title") or f"Peça Copywriter #{message.id}")[:250]

        plan = (
            db.query(StudioPlan)
            .filter(StudioPlan.tenant_id == tenant.id)
            .order_by(StudioPlan.id.desc())
            .first()
        )
        plan_item: Optional[StudioPlanItem] = None
        if plan is not None:
            plan_item = StudioPlanItem(
                plan_id=plan.id,
                tenant_id=tenant.id,
                scheduled_date=target_date,
                channel=resolved_channel,
                format=raw_fmt,
                title=resolved_title,
                strategic_rationale=str(piece.get("strategic_rationale") or "")[:1000] or None,
                status="drafted",
                metadata_json={"source": "copywriter_agent", "message_id": message.id},
            )
            db.add(plan_item)
            db.flush()

        asset = ContentAsset(
            tenant_id=tenant.id,
            title=resolved_title,
            channel=resolved_channel,
            format=_FORMAT_ASSET_MAP.get(raw_fmt, "carrossel"),
            status="draft",
            hook=str(piece.get("hook") or ""),
            body=message.content,
            cta=str(piece.get("cta") or ""),
            sources_cited=list(message.cited_evidence_ids or []),
            plan_item_id=plan_item.id if plan_item is not None else None,
            scheduled_at=datetime.combine(target_date, time(10, 0), tzinfo=timezone.utc),
        )
        db.add(asset)
        db.flush()

        message.saved_content_asset_id = asset.id
        message.saved_plan_item_id = plan_item.id if plan_item is not None else None
        db.commit()

        return {
            "content_asset_id": asset.id,
            "plan_item_id": plan_item.id if plan_item is not None else None,
            "scheduled_date": target_date.isoformat(),
            "linked_to_plan": plan_item is not None,
        }
