"""MARCO ZERO — Guardrails Regulatórios, Anti-Clichê e Guarda 50/50 do Copywriter (`guardrails.py`)."""
from __future__ import annotations

import json
import re
import unicodedata
from typing import Any, Dict, List, Tuple

from modules.prisma_engine.xray_prompts import BANNED_AI_TERMS
from modules.prisma_engine.xray_validators import (
    _AUTORAL_BRACKET_RE,
    _FIRST_PERSON_IN_SLOT_RE,
    DEFAULT_AUTORAL_SLOT,
    DEFAULT_PROVA_SLOT,
    find_regulatory_violations,
)


def _strip_accents_lower(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", text or "")
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch)).lower()


def _find_cliche_violations(piece: Dict[str, Any]) -> List[str]:
    norm_text = _strip_accents_lower(json.dumps(piece, ensure_ascii=False))
    extra_terms = ("dossie", "dossiê")
    found: List[str] = []
    for term in (*BANNED_AI_TERMS, *extra_terms):
        norm_term = _strip_accents_lower(term)
        if norm_term and re.search(rf"\b{re.escape(norm_term)}\b", norm_text):
            if term not in found:
                found.append(term)
    return found


def _sanitize_brackets_in_text(text: str, authorial_violations: List[str]) -> str:
    def _repl(match: re.Match[str]) -> str:
        tag = match.group(1).upper()
        inner = (match.group(2) or "").strip()
        if _FIRST_PERSON_IN_SLOT_RE.search(inner):
            marker = f"slot_primeira_pessoa:{tag}"
            if marker not in authorial_violations:
                authorial_violations.append(marker)
            return DEFAULT_PROVA_SLOT if tag == "SUA PROVA REAL" else DEFAULT_AUTORAL_SLOT
        if not inner:
            return DEFAULT_PROVA_SLOT if tag == "SUA PROVA REAL" else DEFAULT_AUTORAL_SLOT
        return f"[{tag}: {inner}]"

    return _AUTORAL_BRACKET_RE.sub(_repl, text or "")


def audit_and_sanitize_copy(
    piece: Dict[str, Any],
    *,
    is_regulated: bool,
    valid_evidence_codes: List[str],
) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """Audita promessas regulatórias, clichês de IA, citações [E0xx] e blocos 50/50."""
    sanitized: Dict[str, Any] = json.loads(json.dumps(piece or {}, ensure_ascii=False))

    reg_violations = find_regulatory_violations(sanitized, regulated=is_regulated)
    cliche_violations = _find_cliche_violations(sanitized)
    authorial_violations: List[str] = []

    for field in ("hook", "caption", "cta", "strategic_rationale", "title"):
        if isinstance(sanitized.get(field), str):
            sanitized[field] = _sanitize_brackets_in_text(sanitized[field], authorial_violations)

    blocks = sanitized.get("blocks_50_50")
    if not isinstance(blocks, list):
        blocks = []
    cleaned_blocks: List[Dict[str, str]] = []
    has_50_50_slot = False
    for idx, blk in enumerate(blocks, start=1):
        if not isinstance(blk, dict):
            continue
        label = str(blk.get("label") or f"Bloco {idx}")
        b_type = "autoral" if str(blk.get("type") or "").lower() == "autoral" else "estrutura"
        txt = _sanitize_brackets_in_text(str(blk.get("text") or ""), authorial_violations)
        if "[SEU TOQUE AUTORAL" in txt.upper() or "[SUA PROVA REAL" in txt.upper():
            has_50_50_slot = True
            b_type = "autoral"
        elif b_type == "autoral":
            txt = f"{txt}\n{DEFAULT_AUTORAL_SLOT}".strip()
            has_50_50_slot = True
        cleaned_blocks.append({"label": label, "type": b_type, "text": txt})

    caption_str = str(sanitized.get("caption") or "")
    if "[SEU TOQUE AUTORAL" in caption_str.upper() or "[SUA PROVA REAL" in caption_str.upper():
        has_50_50_slot = True

    injected_50_50_slot = False
    if not has_50_50_slot:
        cleaned_blocks.append({
            "label": "Espaço Autoral 50/50 (Preenchimento Real)",
            "type": "autoral",
            "text": DEFAULT_PROVA_SLOT,
        })
        injected_50_50_slot = True
    sanitized["blocks_50_50"] = cleaned_blocks

    raw_cited = sanitized.get("cited_evidences")
    cited_list = [str(c).strip().upper() for c in raw_cited] if isinstance(raw_cited, list) else []
    valid_set = {c.upper() for c in valid_evidence_codes}
    if valid_set:
        valid_citations = [c for c in cited_list if c in valid_set]
        dropped_citations = [c for c in cited_list if c not in valid_set]
    else:
        valid_citations = cited_list
        dropped_citations = []
    sanitized["cited_evidences"] = valid_citations

    needs_retry = bool(reg_violations or cliche_violations or authorial_violations)
    passed = not reg_violations and not cliche_violations

    report = {
        "passed": passed,
        "needs_retry": needs_retry,
        "is_regulated": is_regulated,
        "regulatory_violations": reg_violations,
        "cliche_violations": cliche_violations,
        "authorial_violations": authorial_violations,
        "valid_citations": valid_citations,
        "dropped_citations": dropped_citations,
        "injected_50_50_slot": injected_50_50_slot,
    }
    return sanitized, report
