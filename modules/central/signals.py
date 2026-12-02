"""
CENTRAL ORION - Sinais.

Um sinal mede uma lacuna do negocio em uma escala de 0 a 1
(0 = sem lacuna, 1 = lacuna total). Eles saem das respostas do formulario
de 10 blocos e da Linkpage. Na Fase 4 passam a incluir dados reais de acesso.

Regras de ativacao (campo `trigger` das missoes):
    {"always": true}                              -> sempre entra
    {"signal": "offer_vague", "gte": 0.5}         -> sinal acima do limite
    {"signal": "no_proof", "lt": 0.3}             -> sinal abaixo do limite
    {"any": [regra, regra]}                       -> qualquer uma
    {"all": [regra, regra]}                       -> todas
"""
from typing import Any, Dict, Optional

GENERIC_WORDS = (
    "qualidade", "excelência", "excelencia", "atendimento", "preço justo",
    "preco justo", "melhor", "compromisso", "confiança", "confianca", "tradição",
    "tradicao", "profissionalismo",
)
NEGATIVES = ("nao", "não", "nunca", "raramente", "nenhum", "nenhuma", "sem ", "-")


def _txt(value: Any) -> str:
    return str(value).strip() if value is not None else ""


def _short_gap(text: str, ideal: int) -> float:
    """Quanto menor o texto em relacao ao ideal, maior a lacuna."""
    size = len(text)
    if size == 0:
        return 1.0
    if size >= ideal:
        return 0.0
    return round(1.0 - (size / ideal), 2)


def _is_negative(text: str) -> bool:
    t = text.lower().strip()
    return t == "" or any(t == n.strip() or t.startswith(n) for n in NEGATIVES)


def compute_signals(form: Optional[Dict[str, Any]], linkpage: Optional[Dict[str, Any]],
                    analytics: Optional[Dict[str, Any]] = None) -> Dict[str, float]:
    form = form or {}
    link = (linkpage or {}).get("data", linkpage or {}) or {}
    analytics = analytics or {}

    offer = _txt(form.get("offer_description"))
    problem = _txt(form.get("problem_solved"))
    diff = _txt(form.get("differentiation"))
    feedbacks = _txt(form.get("voice_feedbacks"))
    objections = _txt(form.get("voice_objections"))
    frequency = _txt(form.get("post_frequency"))
    engaging = _txt(form.get("engaging_content"))
    has_id = _txt(form.get("has_visual_id"))
    tone = _txt(form.get("current_tone"))
    want = _txt(form.get("adjectives_want"))
    comp1 = _txt(form.get("competitor_1"))
    buyer = " ".join(_txt(form.get(k)) for k in ("buyer_age", "buyer_occupation", "buyer_class"))
    colors = (form.get("assets") or {}).get("colors") or []

    # Diferenciais genericos ("qualidade e bom atendimento") valem pouco.
    generic_hits = sum(1 for w in GENERIC_WORDS if w in diff.lower())
    diff_gap = max(_short_gap(diff, 90), min(1.0, generic_hits * 0.35))

    has_website = bool(_txt(link.get("website")) or _txt(form.get("website")))
    has_whatsapp = bool(_txt(link.get("whatsapp")))

    signals = {
        "offer_vague": max(_short_gap(offer, 140), _short_gap(problem, 70) * 0.8),
        "poor_differentiation": diff_gap,
        "no_proof": 1.0 if _is_negative(feedbacks) else _short_gap(feedbacks, 80) * 0.6,
        "objections_unmapped": 1.0 if _is_negative(objections) else 0.0,
        "objections_mapped": 0.0 if _is_negative(objections) else 1.0,
        "audience_unknown": 1.0 if len(buyer.strip()) < 6 else 0.0,
        "no_primary_cta": 0.0 if (has_website or has_whatsapp) else 1.0,
        "no_whatsapp_cta": 0.0 if has_whatsapp else 1.0,
        "content_disconnected": max(
            1.0 if _is_negative(frequency) else 0.0,
            1.0 if _is_negative(engaging) else 0.0,
            0.0,
        ),
        "identity_inconsistent": 1.0 if (_is_negative(has_id) or has_id.lower().startswith(("parc", "em constr")) or not colors) else 0.0,
        "tone_undefined": 1.0 if (not tone and not want) else (0.5 if not want else 0.0),
        "competitor_unmapped": 1.0 if not comp1 else 0.0,
        # Enquanto nao houver rastreio funcionando, a medicao e uma lacuna.
        "tracking_inactive": 0.0 if analytics.get("tracking_active") else 1.0,
    }
    return {k: round(float(v), 2) for k, v in signals.items()}


def evaluate_trigger(trigger: Optional[Dict[str, Any]], signals: Dict[str, float]) -> bool:
    if not trigger:
        return False
    if trigger.get("always"):
        return True
    if "any" in trigger:
        return any(evaluate_trigger(t, signals) for t in trigger["any"])
    if "all" in trigger:
        return all(evaluate_trigger(t, signals) for t in trigger["all"])
    name = trigger.get("signal")
    if name is None or name not in signals:
        return False
    value = signals[name]
    if "gte" in trigger and not value >= trigger["gte"]:
        return False
    if "lt" in trigger and not value < trigger["lt"]:
        return False
    return "gte" in trigger or "lt" in trigger


def matched_signals(trigger: Optional[Dict[str, Any]], signals: Dict[str, float]) -> Dict[str, float]:
    """Quais sinais explicam a escolha da missao (para auditoria e para o 'por que')."""
    found: Dict[str, float] = {}

    def walk(t):
        if not t or t.get("always"):
            return
        if "any" in t or "all" in t:
            for sub in t.get("any", []) + t.get("all", []):
                walk(sub)
            return
        name = t.get("signal")
        if name in signals and evaluate_trigger(t, signals):
            found[name] = signals[name]

    walk(trigger)
    return found
