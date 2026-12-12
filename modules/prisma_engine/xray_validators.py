"""MARCO ZERO — Validadores Regulatórios e Guarda 50/50 do Raio-X (`xray_validators.py`).

Aplica trava regulatória nos 4 pilares para nichos regulados (CFO, CFM, CONAR, OAB, CVM)
e impede copy inventada em 1ª pessoa dentro de `[SEU TOQUE AUTORAL: ...]` e `[SUA PROVA REAL: ...]`.
"""
from __future__ import annotations

import json
import re
import unicodedata
from typing import Any, Dict, List, Tuple

REGULATED_ROOTS = (
    "odontolog",
    "medic",
    "saude",
    "estetic",
    "clinic",
    "direito",
    "advoc",
    "financ",
    "invest",
    "psicol",
    "nutri",
    "dermat",
    "fisioterap",
    "veterin",
)

REGULATORY_PROMISE_PATTERNS = (
    re.compile(r"\bgarant(?:e|imos|indo|ida|ido|idas|idos|ir|ir[aá]|ir[aã]o)\b", re.IGNORECASE),
    re.compile(r"\bassegur(?:a|amos|ando|ado|ada)\b", re.IGNORECASE),
    re.compile(r"\b100%\s*garantid[oa]\b", re.IGNORECASE),
    re.compile(r"\bresultado\s+garantido\b", re.IGNORECASE),
    re.compile(r"\bcura\s+definitiva\b", re.IGNORECASE),
    re.compile(r"\bsem\s+risco\s+algum\b", re.IGNORECASE),
)

_FIRST_PERSON_IN_SLOT_RE = re.compile(
    r"\b("
    r"eu\s+atendi|eu\s+fiz|eu\s+recebi|eu\s+acompanhei|"
    r"minha\s+cl[ií]nica|nossa\s+cl[ií]nica\s+atendeu|"
    r"na\s+semana\s+passada\s+(?:atendi|recebemos|fizemos)|"
    r"meu\s+paciente|nossos\s+pacientes|"
    r"realizei|conseguimos\s+fazer|atendemos\s+um|aqui\s+na\s+cl[ií]nica\s+j[aá]"
    r")\b",
    re.IGNORECASE,
)

_AUTORAL_BRACKET_RE = re.compile(r"\[(SEU TOQUE AUTORAL|SUA PROVA REAL)\s*:([^\]]*)\]", re.IGNORECASE)

DEFAULT_AUTORAL_SLOT = "[SEU TOQUE AUTORAL: insira aqui um caso real, bastidor ou critério prático da sua equipe.]"
DEFAULT_PROVA_SLOT = "[SUA PROVA REAL: substitua este trecho por 1 caso real, exame ou bastidor autorizado.]"


def _strip_accents_lower(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", text or "")
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch)).lower()


def is_regulated_niche(segment: str, macro_slug: str = "") -> bool:
    """Identifica se o segmento/macro-nicho exige trava regulatória contra promessas absolutas."""
    norm = _strip_accents_lower(f"{segment} {macro_slug}")
    return any(root in norm for root in REGULATED_ROOTS)


def _strip_quoted_competitor_fields(payload: Any) -> Any:
    copy = json.loads(json.dumps(payload, ensure_ascii=False))
    if not isinstance(copy, dict):
        return copy
    if isinstance(copy.get("positioning_opportunity"), dict):
        copy["positioning_opportunity"].pop("saturated_promises_to_avoid", None)
        copy["positioning_opportunity"].pop("common_enemy", None)
    if isinstance(copy.get("errc_action_plan"), dict):
        copy["errc_action_plan"].pop("eliminar", None)
    if isinstance(copy.get("deep_objections"), list):
        for obj in copy["deep_objections"]:
            if isinstance(obj, dict):
                obj.pop("verbatim_anchor", None)
    return copy


def find_regulatory_violations(data: Any, *, regulated: bool) -> List[str]:
    """Retorna termos de promessa absoluta encontrados na voz autoral de um pilar."""
    if not regulated or data is None:
        return []
    cleaned = _strip_quoted_competitor_fields(data)
    serialized = json.dumps(cleaned, ensure_ascii=False)
    found: List[str] = []
    seen: set[str] = set()
    for pat in REGULATORY_PROMISE_PATTERNS:
        for m in pat.finditer(serialized):
            tok = m.group(0).strip().lower()
            if tok not in seen:
                seen.add(tok)
                found.append(tok)
    return found


def _sanitize_text_slots(text: str, *, default_tag: str, violations: List[str]) -> str:
    def _repl(match: re.Match[str]) -> str:
        tag = match.group(1).upper()
        inner = (match.group(2) or "").strip()
        if _FIRST_PERSON_IN_SLOT_RE.search(inner):
            violations.append(f"slot_primeira_pessoa:{tag}")
            return DEFAULT_PROVA_SLOT if tag == "SUA PROVA REAL" else DEFAULT_AUTORAL_SLOT
        return f"[{tag}: {inner}]" if inner else (DEFAULT_PROVA_SLOT if tag == "SUA PROVA REAL" else DEFAULT_AUTORAL_SLOT)

    updated = _AUTORAL_BRACKET_RE.sub(_repl, text or "")
    if default_tag == "SEU TOQUE AUTORAL" and "[SEU TOQUE AUTORAL" not in updated.upper():
        updated = f"{updated}\n\n{DEFAULT_AUTORAL_SLOT}".strip()
    if default_tag == "SUA PROVA REAL" and "[SUA PROVA REAL" not in updated.upper() and "[SEU TOQUE AUTORAL" not in updated.upper():
        updated = f"{updated}\n{DEFAULT_PROVA_SLOT}".strip()
    return updated


def sanitize_and_validate_authorial_slots(data: Dict[str, Any]) -> Tuple[List[str], Dict[str, Any]]:
    """
    Audita e sanitiza slots `[SEU TOQUE AUTORAL: ...]` e `[SUA PROVA REAL: ...]` no Pilar 4.
    Retorna `(violacoes_detectadas, data_sanitizado)`.
    """
    violations: List[str] = []
    if not isinstance(data, dict):
        return violations, data
    cleaned = json.loads(json.dumps(data, ensure_ascii=False))

    cap = cleaned.get("caption_blueprint")
    if isinstance(cap, dict):
        cap["body"] = _sanitize_text_slots(
            str(cap.get("body") or ""),
            default_tag="SEU TOQUE AUTORAL",
            violations=violations,
        )

    blocks = cleaned.get("reels_50_50_blocks")
    if isinstance(blocks, list):
        for b in blocks:
            if isinstance(b, dict) and b.get("role") == "identity_50":
                b["spoken_copy"] = _sanitize_text_slots(
                    str(b.get("spoken_copy") or ""),
                    default_tag="SUA PROVA REAL",
                    violations=violations,
                )

    return violations, cleaned
