"""
PRISMA 2.3 · GovernanceFactsRegistry — fonte única da verdade para números de governança.

A LLM sintetizadora NÃO tem autoridade sobre alpha, gate ou status de validação:
(a) recebe os fatos como bloco read-only + placeholders `{{gov:*}}`;
(b) `enforce_governance_in_markdown` resolve placeholders, reescreve números divergentes
    e rebaixa `Validado` sem evidência primária Classe A/B;
(c) `find_governance_violations` é o backstop usado pelo coherence_auditor (ERROR).
"""
from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Any, Dict, List, Optional, Tuple

ALPHA_THRESHOLD = 0.667
ALPHA_TOLERANCE = 0.005
PRIMARY_SOURCE_TYPES = frozenset(
    {"interview", "primary_interview", "survey", "pilot", "paid_pilot", "crm_record", "sales_record", "experiment_result"}
)
UNBACKED_VALIDATED_LABEL = "Hipótese (E5 · pendente de piloto)"

_ALPHA_CTX = re.compile(r"(alpha|alfa|α|krippendorff)", re.IGNORECASE)
_ALPHA_NUM = re.compile(r"(?<![\d.])(0[.,]\d{2,3}|1[.,]0{1,3})(?![\d])")
_VALIDATED = re.compile(r"(?<![Nn]ão )(?<![Nn]ao )\bValidad(o|a|os|as)\b")
_PLACEHOLDER = re.compile(r"\{\{gov:([a-z_]+)\}\}")


@dataclass(frozen=True)
class GovernanceFacts:
    krippendorff_alpha: Optional[float]
    alpha_threshold: float
    gate_level: str
    has_primary_evidence: bool

    @property
    def alpha_passed(self) -> bool:
        return self.krippendorff_alpha is not None and self.krippendorff_alpha >= self.alpha_threshold

    def placeholders(self) -> Dict[str, str]:
        alpha_txt = "não medido" if self.krippendorff_alpha is None else f"{self.krippendorff_alpha:.3f}"
        return {
            "alpha": alpha_txt,
            "alpha_threshold": f"{self.alpha_threshold:.3f}",
            "alpha_status": "APROVADO" if self.alpha_passed else "REPROVADO",
            "gate": self.gate_level,
            "primary_evidence": "Sim" if self.has_primary_evidence else "Não (sem Classe A/B)",
        }


def _extract_alpha(quality_gate: Dict[str, Any], bundle: Dict[str, Any]) -> Optional[float]:
    texts: List[str] = []
    for d in quality_gate.get("dimensions") or []:
        if isinstance(d, dict) and str(d.get("dimension")) == "consistencia":
            texts.append(str(d.get("detail") or ""))
    texts.extend(str(x) for x in (quality_gate.get("blocking_conditions") or []))
    texts.extend(str(x) for x in ((bundle.get("quality_gate_report") or {}).get("blocking_issues") or []))
    for t in texts:
        m = re.search(r"alpha=([01](?:\.\d+)?)", t)
        if m:
            return float(m.group(1))
    return None


def build_governance_facts(quality_gate: Optional[Dict[str, Any]], bundle: Optional[Dict[str, Any]]) -> GovernanceFacts:
    qg, bd = quality_gate or {}, bundle or {}
    gate = str(qg.get("gate") or qg.get("gate_level") or (bd.get("quality_gate_report") or {}).get("gate") or "G1_EXPLORATORY")
    has_primary = any(
        str(e.get("source_type") or "").lower() in PRIMARY_SOURCE_TYPES
        for e in (bd.get("evidence_records") or [])
        if isinstance(e, dict)
    )
    return GovernanceFacts(_extract_alpha(qg, bd), ALPHA_THRESHOLD, gate, has_primary)


def governance_prompt_block(facts: GovernanceFacts) -> str:
    """Bloco read-only injetado no prompt da síntese."""
    keys = ", ".join(f"`{{{{gov:{k}}}}}`={v}" for k, v in facts.placeholders().items())
    return (
        "GOVERNANCE_FACTS (read-only, calculados deterministicamente; você NÃO tem autoridade sobre eles):\n"
        f"- {keys}\n"
        "- NUNCA escreva valores de alpha/Krippendorff, gate ou status de aprovação: use os placeholders `{{gov:*}}`.\n"
        "- NUNCA rotule custos, personas ou componentes como `Validado` sem evidência primária Classe A/B; "
        "use `Hipótese (E5)` até haver piloto pago ou entrevista.\n"
    )


def _is_allowed_alpha(val: float, facts: GovernanceFacts) -> bool:
    allowed = [facts.alpha_threshold] + ([facts.krippendorff_alpha] if facts.krippendorff_alpha is not None else [])
    return any(abs(val - a) <= ALPHA_TOLERANCE for a in allowed)


def _alpha_lines(md: str) -> List[Tuple[int, str]]:
    return [(i, ln) for i, ln in enumerate(md.split("\n")) if _ALPHA_CTX.search(ln)]


def enforce_governance_in_markdown(md: str, facts: GovernanceFacts) -> Tuple[str, int]:
    """Resolve placeholders, corrige alpha divergente e rebaixa `Validado` sem Classe A/B. Retorna (texto, nº de correções)."""
    fixes = 0
    ph = facts.placeholders()
    md = _PLACEHOLDER.sub(lambda m: ph.get(m.group(1), m.group(0)), md)
    lines = md.split("\n")
    for i, ln in _alpha_lines(md):
        new_ln = ln
        if facts.krippendorff_alpha is not None:
            def _fix(m: re.Match) -> str:
                val = float(m.group(1).replace(",", "."))
                return m.group(1) if _is_allowed_alpha(val, facts) else f"{facts.krippendorff_alpha:.3f}"
            new_ln = _ALPHA_NUM.sub(_fix, new_ln)
        if not facts.alpha_passed:
            new_ln = re.sub(r"\bAPROVADO\b", "REPROVADO", new_ln)
            new_ln = re.sub(r"\|\s*(\*\*)?Sim(\*\*)?\s*\|", "| Não |", new_ln)
        if new_ln != ln:
            lines[i], fixes = new_ln, fixes + 1
    md = "\n".join(lines)
    if not facts.has_primary_evidence:
        md, n = _VALIDATED.subn(UNBACKED_VALIDATED_LABEL, md)
        fixes += n
    return md, fixes


def find_governance_violations(md: str, facts: GovernanceFacts) -> List[Tuple[str, str]]:
    """Backstop determinístico: lista (code, mensagem) de violações remanescentes."""
    issues: List[Tuple[str, str]] = []
    if _PLACEHOLDER.search(md):
        issues.append(("UNRESOLVED_GOV_PLACEHOLDER", "Placeholder `{{gov:*}}` não resolvido no texto final."))
    for _, ln in _alpha_lines(md):
        for m in _ALPHA_NUM.finditer(ln):
            val = float(m.group(1).replace(",", "."))
            if facts.krippendorff_alpha is not None and not _is_allowed_alpha(val, facts):
                issues.append(("GOVERNANCE_NUMBER_DIVERGENCE", f"alpha={val} no texto diverge do Quality Gate ({facts.krippendorff_alpha:.3f})."))
        if not facts.alpha_passed and re.search(r"\bAPROVADO\b", ln):
            issues.append(("GOVERNANCE_STATUS_DIVERGENCE", "Texto declara alpha APROVADO, mas o Quality Gate reprovou a consistência."))
    if not facts.has_primary_evidence and _VALIDATED.search(md):
        issues.append(("VALIDATED_WITHOUT_PRIMARY_EVIDENCE", "Rótulo `Validado` sem evidência primária Classe A/B no bundle."))
    return issues
