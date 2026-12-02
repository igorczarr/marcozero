"""Cliente da API Asaas v3 (consulta clientes/assinaturas/cobrancas e provisionamento de Payment Links)."""
from typing import Any, Dict, Optional

import httpx

from modules.billing import config


class AsaasError(Exception):
    pass


def _headers() -> Dict[str, str]:
    key = config.asaas_api_key()
    if not key:
        raise AsaasError("ASAAS_API_KEY nao configurada no ambiente.")
    return {"access_token": key, "Content-Type": "application/json", "User-Agent": "MarcoZero/2.1"}


def _get(path: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    try:
        with httpx.Client(timeout=15.0) as client:
            resp = client.get(f"{config.asaas_api_url()}{path}", headers=_headers(), params=params)
            resp.raise_for_status()
            return resp.json()
    except AsaasError:
        raise
    except Exception as exc:  # rede, 4xx, 5xx
        raise AsaasError(f"Falha ao consultar Asaas {path}: {exc}") from exc


def _post(path: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    try:
        with httpx.Client(timeout=20.0) as client:
            resp = client.post(f"{config.asaas_api_url()}{path}", headers=_headers(), json=payload)
            resp.raise_for_status()
            return resp.json()
    except AsaasError:
        raise
    except Exception as exc:
        raise AsaasError(f"Falha ao enviar requisicao Asaas {path}: {exc}") from exc


def get_customer(customer_id: str) -> Dict[str, Any]:
    return _get(f"/customers/{customer_id}")


def get_subscription(subscription_id: str) -> Dict[str, Any]:
    return _get(f"/subscriptions/{subscription_id}")


def list_payments(**params: Any) -> Dict[str, Any]:
    return _get("/payments", params)


def list_payment_links(limit: int = 50) -> Dict[str, Any]:
    return _get("/paymentLinks", {"limit": limit})


def create_payment_link(
    *,
    name: str,
    description: str,
    value: float,
    subscription_cycle: str = "MONTHLY",
    billing_type: str = "UNDEFINED",
    external_reference: str = "",
    due_date_limit_days: int = 3,
) -> Dict[str, Any]:
    """
    Cria um Payment Link recorrente no Asaas (suporta Pix Recorrente, Cartao e Boleto via billingType=UNDEFINED).
    """
    payload: Dict[str, Any] = {
        "name": name[:100],
        "description": description[:500],
        "value": round(float(value), 2),
        "billingType": billing_type,
        "chargeType": "RECURRENT",
        "subscriptionCycle": subscription_cycle,
        "dueDateLimitDays": due_date_limit_days,
        "notificationEnabled": True,
    }
    if external_reference:
        payload["externalReference"] = external_reference
    return _post("/paymentLinks", payload)


def update_payment_link(
    link_id: str,
    *,
    name: str,
    description: str,
    value: float,
    subscription_cycle: str = "YEARLY",
    billing_type: str = "UNDEFINED",
    due_date_limit_days: int = 15,
    active: bool = True,
) -> Dict[str, Any]:
    """Atualiza nome, descrição, ciclo e valor de um Payment Link existente no Asaas."""
    payload: Dict[str, Any] = {
        "name": name[:100],
        "description": description[:500],
        "value": round(float(value), 2),
        "billingType": billing_type,
        "chargeType": "RECURRENT",
        "subscriptionCycle": subscription_cycle,
        "dueDateLimitDays": due_date_limit_days,
        "active": active,
    }
    try:
        with httpx.Client(timeout=20.0) as client:
            resp = client.put(f"{config.asaas_api_url()}/paymentLinks/{link_id}", headers=_headers(), json=payload)
            resp.raise_for_status()
            return resp.json()
    except AsaasError:
        raise
    except Exception as exc:
        raise AsaasError(f"Falha ao atualizar Payment Link {link_id} no Asaas: {exc}") from exc


def delete_payment_link(link_id: str) -> Dict[str, Any]:
    """Remove (desativa) um Payment Link obsoleto no Asaas."""
    try:
        with httpx.Client(timeout=20.0) as client:
            resp = client.delete(f"{config.asaas_api_url()}/paymentLinks/{link_id}", headers=_headers())
            resp.raise_for_status()
            return resp.json()
    except AsaasError:
        raise
    except Exception as exc:
        raise AsaasError(f"Falha ao remover Payment Link {link_id} no Asaas: {exc}") from exc
