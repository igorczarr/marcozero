"""
PRISMA 2.3 · GovernanceFactsRegistry v2 — fonte única da verdade para números de governança.

A LLM sintetizadora NÃO tem autoridade sobre alpha, gate, tamanho amostral, % por plataforma
ou status de validação:
(a) recebe os fatos como bloco read-only + placeholders `{{gov:*}}`;
(b) `enforce_governance_in_markdown` resolve placeholders, reescreve números/gates divergentes
    e rebaixa declarações de validação sem evidência primária Classe A/B;
(c) `find_governance_violations` é o backstop usado pelo coherence_auditor (ERROR).
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
import re
from typing import Any, Dict, List, Optional, Tuple

ALPHA_THRESHOLD = 0.667
ALPHA_TOLERANCE = 0.005
PLATFORM_SHARE_TOLERANCE = 1.0
PRIMARY_CLASS_A_TYPES = frozenset({"interview", "primary_interview", "survey", "focus_group", "maxdiff", "conjoint"})
PRIMARY_CLASS_B_TYPES = frozenset({"pilot", "paid_pilot", "crm_record", "sales_record", "experiment_result"})
PRIMARY_SOURCE_TYPES = PRIMARY_CLASS_A_TYPES | PRIMARY_CLASS_B_TYPES
UNBACKED_VALIDATED_LABEL = "Hipótese (E5 · pendente de piloto)"

PLATFORM_ALIASES: Dict[str, Tuple[str, ...]] = {
    "google_play": ("google_play", "google play", "play store"), "youtube": ("youtube",),
    "reclame_aqui": ("reclame_aqui", "reclame aqui"), "sebrae": ("sebrae",), "ibge": ("ibge",),
    "google_business": ("google_business", "google business", "google maps", "google meu negocio", "google meu negócio"),
    "openalex": ("openalex",), "reddit": ("reddit",), "amazon": ("amazon",),
    "site_concorrente": ("site_concorrente", "site concorrente", "sites concorrentes"),
}

_ALPHA_CTX = re.compile(r"(alpha|alfa|α|krippendorff)", re.IGNORECASE)
_ALPHA_NUM = re.compile(r"(?<![\d.])(0[.,]\d{2,3}|1[.,]0{1,3})(?![\d])")
_VALIDATED = re.compile(r"(?<![Nn]ão )(?<![Nn]ao )\bValidad(o|a|os|as)\b(?:\s*\((?:Operacional|T[ée]cnico|Comercial|Estrat[ée]gico|Financeiro)\))?")
_REDUNDANT_PILOT_SUFFIX = re.compile(r"Hipótese \(E5 · pendente de piloto\)\s*\((?:Operacional|T[ée]cnico|Comercial|Estrat[ée]gico|Financeiro)\)")
_LEXICAL_VALIDATED = re.compile(
    r"\b(?:comprovad[oa]s?\s+em\s+campo|validad[oa]s?\s+em\s+campo|validad[oa]s?\s+comercialmente|j[áa]\s+validad[oa]s?|validad[oa]s?\s+com\s+clientes)\b",
    re.IGNORECASE,
)
_NEG_PREFIX = ("não", "nao", "sem", "ainda não", "ainda nao", "pendente", "falta", "precisa ser", "nunca")
_GATE_CLAIM_A = re.compile(r"\b(G[23](?:_[A-Z_]+)?)\s+(?:atingid[oa]|alcan[çc]ad[oa]|aprovad[oa]|validad[oa]|conquistad[oa]|liberado)\b", re.IGNORECASE)
_GATE_CLAIM_B = re.compile(r"\b(?:promovid[oa]|elevad[oa]|aprovad[oa]|atingiu|alcan[çc]ou|validou)\s+(?:a|ao|para|no\s+gate|em)?\s*(G[23](?:_[A-Z_]+)?)\b", re.IGNORECASE)
_GATE_NEG_CTX = (
    "não", "nao", "sem ", "impede", "bloquead", "para ", "antes de", "rumo a", "condicionad",
    "exige", "requer", "somente", "apenas", "meta", "objetivo", "pendente", "caso ", "se ", "até ", "ate ", "longe de", "ainda ",
)
_SAMPLE_N_RE = re.compile(r"(?<![a-zA-Z0-9_])n\s*=\s*(\d{2,6})\b", re.IGNORECASE)
_SAMPLE_PHRASE_RE = re.compile(r"\b(?:amostra\s+(?:ativa|final|selecionada|estratificada|do\s+estudo|total)|bundle\s+ativo)\s*(?:de|:|=|com)?\s*(\d{2,6})\b", re.IGNORECASE)
_PROTOCOL_CTX = ("entrevista", "piloto", "experimento", "survey", "maxdiff", "braço", "braco", "arm", "respondente", "power", "poder", "exp-", "pilot-", "obs-", "recrutamento", "meta", "mínima", "minima")
_PCT_RE = re.compile(r"(\d{1,3}(?:[.,]\d{1,2})?)\s*%")
_PCT_SKIP_CTX = ("teto", "limite", "máximo", "maximo", "<=", "≤", "acima de", "superior a", "inferior a", "menor que", "mix", "60/40", "50/50", "80/20", "aquisição", "aquisicao", "educação", "educacao", "marca", "ativação", "ativacao", "redução", "reducao", "crescimento", "cagr", "margem")
_PLACEHOLDER = re.compile(r"\{\{gov:([a-z_]+)\}\}")


@dataclass(frozen=True)
class GovernanceFacts:
    krippendorff_alpha: Optional[float]
    alpha_threshold: float
    gate_level: str
    has_primary_evidence: bool
    raw_total: Optional[int] = None
    sample_size: int = 0
    direct_count: int = 0
    adjacent_count: int = 0
    class_a_count: int = 0
    class_b_count: int = 0
    sources_count: int = 0
    platform_counts: Tuple[Tuple[str, int], ...] = ()
    platform_shares_pct: Tuple[Tuple[str, float], ...] = ()
    raw_platform_shares_pct: Tuple[Tuple[str, float], ...] = ()
    max_platform_share_pct: Optional[float] = None
    dominant_platform: Optional[str] = None

    @property
    def alpha_passed(self) -> bool:
        return self.krippendorff_alpha is not None and self.krippendorff_alpha >= self.alpha_threshold

    @property
    def gate_rank(self) -> int:
        g = (self.gate_level or "").upper()
        return next((idx for idx, p in enumerate(("G0", "G1", "G2", "G3")) if g.startswith(p)), 1)

    @property
    def platform_counts_map(self) -> Dict[str, int]:
        return dict(self.platform_counts)
    @property
    def platform_shares_map(self) -> Dict[str, float]:
        return dict(self.platform_shares_pct)
    @property
    def raw_platform_shares_map(self) -> Dict[str, float]:
        return dict(self.raw_platform_shares_pct)

    def placeholders(self) -> Dict[str, str]:
        alpha_txt = "não medido" if self.krippendorff_alpha is None else f"{self.krippendorff_alpha:.3f}"
        shares_txt = ", ".join(f"{k}={v:.1f}%" for k, v in self.platform_shares_pct) or "não medido"
        return {
            "alpha": alpha_txt, "alpha_threshold": f"{self.alpha_threshold:.3f}",
            "alpha_status": "APROVADO" if self.alpha_passed else "REPROVADO", "gate": self.gate_level,
            "primary_evidence": "Sim" if self.has_primary_evidence else "Não (sem Classe A/B)",
            "raw_total": str(self.raw_total) if self.raw_total is not None else "não medido",
            "sample_size": str(self.sample_size), "direct_count": str(self.direct_count),
            "adjacent_count": str(self.adjacent_count), "class_a_count": str(self.class_a_count),
            "class_b_count": str(self.class_b_count), "sources_count": str(self.sources_count),
            "max_platform_share": f"{self.max_platform_share_pct:.1f}%" if self.max_platform_share_pct is not None else "0.0%",
            "dominant_platform": self.dominant_platform or "nenhuma", "platform_shares_summary": shares_txt,
        }


def _extract_alpha(quality_gate: Dict[str, Any], bundle: Dict[str, Any]) -> Optional[float]:
    texts = [str(d.get("detail") or "") for d in (quality_gate.get("dimensions") or []) if isinstance(d, dict) and str(d.get("dimension")) == "consistencia"]
    texts.extend(str(x) for x in (quality_gate.get("blocking_conditions") or []))
    texts.extend(str(x) for x in ((bundle.get("quality_gate_report") or {}).get("blocking_issues") or []))
    for t in texts:
        m = re.search(r"alpha=([01](?:\.\d+)?)", t)
        if m:
            return float(m.group(1))
    return None


def build_governance_facts(
    quality_gate: Optional[Dict[str, Any]],
    bundle: Optional[Dict[str, Any]],
    corpus_manifest: Optional[Dict[str, Any]] = None,
) -> GovernanceFacts:
    qg, bd = quality_gate or {}, bundle or {}
    cm = corpus_manifest or bd.get("corpus_manifest") or {}
    gate = str(qg.get("gate") or qg.get("gate_level") or (bd.get("quality_gate_report") or {}).get("gate") or "G1_EXPLORATORY")
    ev_records = [e for e in (bd.get("evidence_records") or []) if isinstance(e, dict)]

    plat_counter: Counter[str] = Counter()
    direct_cnt = adj_cnt = class_a_cnt = class_b_cnt = 0
    for e in ev_records:
        plat = str(e.get("source_name") or e.get("platform") or "web").strip().lower()
        plat_counter[plat] += 1
        rel = str(e.get("relevance_to_study") or "").upper()
        direct_cnt += int(rel == "DIRECT")
        adj_cnt += int(rel == "ADJACENT")
        stype, scls = str(e.get("source_type") or "").lower(), str(e.get("source_class") or "").upper()
        if stype in PRIMARY_CLASS_A_TYPES or scls.startswith("A"):
            class_a_cnt += 1
        elif stype in PRIMARY_CLASS_B_TYPES or scls.startswith("B"):
            class_b_cnt += 1

    if not plat_counter and isinstance(cm.get("selected_by_platform"), dict):
        for k, v in cm["selected_by_platform"].items():
            plat_counter[str(k).strip().lower()] += int(v or 0)

    raw_val = cm.get("total_raw_records") or cm.get("raw_record_count") or cm.get("raw_total")
    raw_total = int(raw_val) if raw_val else None
    sample_size = len(ev_records) if ev_records else int(cm.get("selected_sample_count") or cm.get("eligible_record_count") or sum(plat_counter.values()) or 0)
    if not ev_records and adj_cnt == 0:
        adj_cnt = int(cm.get("adjacent_sample_count") or 0)

    total_sel = sum(plat_counter.values()) or sample_size
    plat_counts = tuple(sorted(plat_counter.items()))
    shares = tuple((k, round((v / total_sel) * 100.0, 1)) for k, v in plat_counts) if total_sel > 0 else ()
    raw_map = cm.get("by_platform_raw") if isinstance(cm.get("by_platform_raw"), dict) else {}
    raw_denom = raw_total or sum(int(v or 0) for v in raw_map.values())
    raw_shares = tuple((str(k).strip().lower(), round((int(v or 0) / raw_denom) * 100.0, 1)) for k, v in sorted(raw_map.items())) if raw_denom else ()
    dom_plat, max_share = max(shares, key=lambda x: x[1]) if shares else (None, None)

    return GovernanceFacts(
        krippendorff_alpha=_extract_alpha(qg, bd), alpha_threshold=ALPHA_THRESHOLD, gate_level=gate,
        has_primary_evidence=(class_a_cnt + class_b_cnt) > 0, raw_total=raw_total, sample_size=sample_size,
        direct_count=direct_cnt, adjacent_count=adj_cnt, class_a_count=class_a_cnt, class_b_count=class_b_cnt,
        sources_count=len(plat_counter), platform_counts=plat_counts, platform_shares_pct=shares,
        raw_platform_shares_pct=raw_shares, max_platform_share_pct=max_share, dominant_platform=dom_plat,
    )


def governance_prompt_block(facts: GovernanceFacts) -> str:
    """Bloco read-only injetado no prompt da síntese."""
    keys = ", ".join(f"`{{{{gov:{k}}}}}`={v}" for k, v in facts.placeholders().items())
    return (
        "GOVERNANCE_FACTS (read-only, calculados deterministicamente; você NÃO tem autoridade sobre eles):\n"
        f"- {keys}\n"
        "- NUNCA invente alpha/Krippendorff, gate, tamanho amostral (`n=`), % por plataforma ou status de aprovação: use `{{gov:*}}`.\n"
        "- NUNCA declare `G2`/`G3` atingido sem que `{{gov:gate}}` seja G2/G3.\n"
        "- NUNCA rotule custos, personas ou afirmações como `Validado` ou `comprovado em campo` sem evidência Classe A/B; use `Hipótese (E5)`.\n"
    )


def _is_allowed_alpha(val: float, facts: GovernanceFacts) -> bool:
    allowed = [facts.alpha_threshold] + ([facts.krippendorff_alpha] if facts.krippendorff_alpha is not None else [])
    return any(abs(val - a) <= ALPHA_TOLERANCE for a in allowed)

def _gate_rank_of(gate_str: str) -> int:
    return next((idx for idx, p in enumerate(("G0", "G1", "G2", "G3")) if gate_str.upper().startswith(p)), 1)

def _find_platform_mentions(ln: str, shares_map: Dict[str, float]) -> List[Tuple[str, int, int]]:
    low = ln.lower()
    found = [(p, m.start(), m.end()) for p in shares_map for a in PLATFORM_ALIASES.get(p, (p,)) for m in re.finditer(rf"(?<![a-z0-9_]){re.escape(a)}(?![a-z0-9_])", low)]
    found.sort(key=lambda x: x[1])
    return found


def _iter_sample_mismatches(ln: str, facts: GovernanceFacts) -> List[Tuple[re.Match, str]]:
    if facts.sample_size <= 0:
        return []
    allowed = {facts.sample_size} | {v for _, v in facts.platform_counts if v > 0} | {x for x in (facts.raw_total, facts.direct_count, facts.adjacent_count) if x and x > 0}
    out: List[Tuple[re.Match, str]] = []
    low = ln.lower()
    for pat in (_SAMPLE_N_RE, _SAMPLE_PHRASE_RE):
        for m in pat.finditer(ln):
            if int(m.group(1)) in allowed:
                continue
            win = low[max(0, m.start() - 65) : min(len(low), m.end() + 65)]
            if any(k in win for k in _PROTOCOL_CTX) or (m.end() < len(ln) and ln[m.end()] == "-"):
                continue
            out.append((m, m.group(0)[: m.start(1) - m.start()] + str(facts.sample_size)))
    return out


def _iter_share_mismatches(ln: str, facts: GovernanceFacts) -> List[Tuple[re.Match, str, str, float]]:
    shares_map = facts.platform_shares_map
    mentions = _find_platform_mentions(ln, shares_map) if shares_map else []
    if not mentions:
        return []
    low, raw_map = ln.lower(), facts.raw_platform_shares_map
    is_raw_ctx = any(k in low for k in ("bruto", "brutos", "raw", "coletado", "coletados"))
    single_plat = mentions[0][0] if len({p for p, _, _ in mentions}) == 1 else None
    out: List[Tuple[re.Match, str, str, float]] = []
    for pm in _PCT_RE.finditer(ln):
        if any(k in low[max(0, pm.start() - 40) : min(len(low), pm.end() + 40)] for k in _PCT_SKIP_CTX):
            continue
        plat = single_plat or next((m[0] for m in reversed(mentions) if m[2] <= pm.start() and pm.start() - m[2] <= 60), None)
        if not plat:
            continue
        val, expected = float(pm.group(1).replace(",", ".")), shares_map[plat]
        if abs(val - expected) <= PLATFORM_SHARE_TOLERANCE or (is_raw_ctx and plat in raw_map and abs(val - raw_map[plat]) <= PLATFORM_SHARE_TOLERANCE):
            continue
        out.append((pm, plat, f"{expected:.1f}%", val))
    return out


def _iter_gate_claims(ln: str, facts: GovernanceFacts) -> List[Tuple[re.Match, str]]:
    low = ln.lower()
    return [(m, m.group(1).upper()) for pat in (_GATE_CLAIM_A, _GATE_CLAIM_B) for m in pat.finditer(ln) if _gate_rank_of(m.group(1)) > facts.gate_rank and not any(k in low[max(0, m.start() - 55) : m.start()] for k in _GATE_NEG_CTX)]

def _has_unnegated_lexical_validated(md: str) -> bool:
    low = md.lower()
    return any(not any(neg in low[max(0, m.start() - 28) : m.start()] for neg in _NEG_PREFIX) for m in _LEXICAL_VALIDATED.finditer(md))


def enforce_governance_in_markdown(md: str, facts: GovernanceFacts) -> Tuple[str, int]:
    """Resolve placeholders, corrige alpha/amostra/share/gate e rebaixa `Validado` sem Classe A/B."""
    fixes, ph = 0, facts.placeholders()
    md = _PLACEHOLDER.sub(lambda m: ph.get(m.group(1), m.group(0)), md)
    lines = md.split("\n")
    for i, ln in enumerate(lines):
        new_ln = ln
        if _ALPHA_CTX.search(new_ln):
            if facts.krippendorff_alpha is not None:
                new_ln = _ALPHA_NUM.sub(lambda m: m.group(1) if _is_allowed_alpha(float(m.group(1).replace(",", ".")), facts) else f"{facts.krippendorff_alpha:.3f}", new_ln)
            if not facts.alpha_passed:
                new_ln = re.sub(r"\|\s*(\*\*)?Sim(\*\*)?\s*\|", "| Não |", re.sub(r"\bAPROVADO\b", "REPROVADO", new_ln))
        for m, claimed in reversed(_iter_gate_claims(new_ln, facts)):
            new_ln = new_ln[: m.start()] + f"mantido em {facts.gate_level} (sem promoção a {claimed})" + new_ln[m.end() :]
        for m, rep in reversed(_iter_sample_mismatches(new_ln, facts)):
            new_ln = new_ln[: m.start()] + rep + new_ln[m.end() :]
        for pm, _plat, rep, _val in reversed(_iter_share_mismatches(new_ln, facts)):
            new_ln = new_ln[: pm.start()] + rep + new_ln[pm.end() :]
        if new_ln != ln:
            lines[i], fixes = new_ln, fixes + 1
    md = "\n".join(lines)
    if not facts.has_primary_evidence:
        md, n1 = _VALIDATED.subn(UNBACKED_VALIDATED_LABEL, md)
        md, n2 = _REDUNDANT_PILOT_SUFFIX.subn(UNBACKED_VALIDATED_LABEL, md)
        md_lex = _LEXICAL_VALIDATED.sub(lambda m: m.group(0) if any(neg in md[max(0, m.start() - 28) : m.start()].lower() for neg in _NEG_PREFIX) else UNBACKED_VALIDATED_LABEL, md)
        fixes += n1 + n2 + int(md_lex != md)
        md = md_lex
    return md, fixes


def find_governance_violations(md: str, facts: GovernanceFacts) -> List[Tuple[str, str]]:
    """Backstop determinístico: lista (code, mensagem) de violações remanescentes."""
    issues: List[Tuple[str, str]] = [("UNRESOLVED_GOV_PLACEHOLDER", "Placeholder `{{gov:*}}` não resolvido no texto final.")] if _PLACEHOLDER.search(md) else []
    for ln in md.split("\n"):
        if _ALPHA_CTX.search(ln):
            for m in _ALPHA_NUM.finditer(ln):
                val = float(m.group(1).replace(",", "."))
                if facts.krippendorff_alpha is not None and not _is_allowed_alpha(val, facts):
                    issues.append(("GOVERNANCE_NUMBER_DIVERGENCE", f"alpha={val} no texto diverge do Quality Gate ({facts.krippendorff_alpha:.3f})."))
            if not facts.alpha_passed and re.search(r"\bAPROVADO\b", ln):
                issues.append(("GOVERNANCE_STATUS_DIVERGENCE", "Texto declara alpha APROVADO, mas o Quality Gate reprovou a consistência."))
        for _m, claimed in _iter_gate_claims(ln, facts):
            issues.append(("GOVERNANCE_GATE_CLAIM_DIVERGENCE", f"Texto declara promoção/alcance de {claimed}, mas o gate real é {facts.gate_level}."))
        for m, _rep in _iter_sample_mismatches(ln, facts):
            issues.append(("GOVERNANCE_SAMPLE_SIZE_DIVERGENCE", f"Tamanho amostral '{m.group(0)}' diverge do registrado ({facts.sample_size})."))
        for _pm, plat, expected, val in _iter_share_mismatches(ln, facts):
            issues.append(("GOVERNANCE_PLATFORM_SHARE_DIVERGENCE", f"Share {val:.1f}% para '{plat}' diverge do corpus ({expected})."))
    if not facts.has_primary_evidence and (_VALIDATED.search(md) or _has_unnegated_lexical_validated(md)):
        issues.append(("VALIDATED_WITHOUT_PRIMARY_EVIDENCE", "Rótulo/afirmação de validação sem evidência primária Classe A/B."))
    return issues
