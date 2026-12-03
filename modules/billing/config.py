"""Configuracao financeira lida do ambiente em tempo de chamada (nunca hardcoded)."""
import os


def _get(name: str, default: str = "") -> str:
    return (os.getenv(name) or default).strip()


def asaas_api_key() -> str:
    return _get("ASAAS_API_KEY")


def asaas_api_url() -> str:
    return _get("ASAAS_API_URL", "https://api.asaas.com/v3").rstrip("/")


def asaas_webhook_token() -> str:
    return _get("ASAAS_WEBHOOK_TOKEN")


def grace_days() -> int:
    """Dias de carencia apos o vencimento antes de suspender (padrao Marco Zero: 15 dias)."""
    try:
        return max(0, int(_get("BILLING_GRACE_DAYS", "15")))
    except ValueError:
        return 15


def enforce() -> bool:
    """False = modo sombra: suspensao financeira so e registrada em log, nao bloqueia."""
    return _get("BILLING_ENFORCE", "false").lower() in {"1", "true", "yes", "on"}


def trial_days() -> int:
    try:
        return max(1, int(_get("TRIAL_DAYS", "7")))
    except ValueError:
        return 7


def trial_library_samples() -> int:
    """Quantas cartas/itens do acervo global o trial consegue ler por completo."""
    try:
        return max(0, int(_get("TRIAL_LIBRARY_SAMPLES", "2")))
    except ValueError:
        return 2


def annual_min_value() -> float:
    """Valor minimo de cobranca avulsa para considerar plano anual (0 = desligado)."""
    try:
        return float(_get("ASAAS_ANNUAL_MIN_VALUE", "0"))
    except ValueError:
        return 0.0


def reconcile_interval_hours() -> float:
    try:
        return float(_get("BILLING_RECONCILE_HOURS", "6"))
    except ValueError:
        return 6.0


def checkout_url(plan_id: str, cycle: str = "annual") -> str:
    """
    Lê a URL de checkout hospedado do Asaas para um plano/ciclo específico.
    Variáveis suportadas:
      ASAAS_CHECKOUT_PRO_MONTHLY / ASAAS_CHECKOUT_PRO_ANNUAL
      ASAAS_CHECKOUT_GROWTH_MONTHLY / ASAAS_CHECKOUT_GROWTH_ANNUAL
      ASAAS_CHECKOUT_PARTNER_MONTHLY / ASAAS_CHECKOUT_PARTNER_ANNUAL
      ASAAS_CHECKOUT_CONSULTORIA_AVULSA / ASAAS_CHECKOUT_CONSULTORIA_ANNUAL / ASAAS_CHECKOUT_STUDIO_ANNUAL
    """
    pid = (plan_id or "").strip().upper()
    if pid in {"CONSULTORIA_ANUAL", "CONSULTORIA", "CONSULTORIA_AVULSA", "STUDIO"}:
        direct = _get("ASAAS_CHECKOUT_CONSULTORIA_AVULSA")
        if direct:
            return direct
        pid = "STUDIO"
    cyc = "ANNUAL" if (cycle or "").strip().lower() in {"annual", "yearly", "anual"} else "MONTHLY"
    if pid not in {"PRO", "GROWTH", "STUDIO", "PARTNER"}:
        return ""
    val = _get(f"ASAAS_CHECKOUT_{pid}_{cyc}")
    if not val and pid == "STUDIO":
        val = _get(f"ASAAS_CHECKOUT_CONSULTORIA_{cyc}")
    return val


def all_checkout_urls() -> dict:
    return {
        pid: {
            "monthly": checkout_url(pid, "monthly"),
            "annual": checkout_url(pid, "annual"),
        }
        for pid in ("pro", "growth", "partner", "consultoria_avulsa")
    }
