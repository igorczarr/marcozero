"""
MARCO ZERO - Catálogo Canônico de Planos Comerciais v2.3 (Consultoria-First).

Fonte única da verdade para API, Billing Asaas, Landing Page e Upgrade in-app:
- Assinatura do Sistema · Pro (R$ 29/mês · R$ 247/ano) — Software Self-Service (Swipe File limitado)
- Consultoria Estratégica Marco Zero · Pacote Anual (R$ 597/ano) — Foco Principal (4 Dossiês PDF + Slides + Reunião + 1 ano Full)
- Consultoria & Partner · Agências (R$ 1.497/ano) — Pacote Anual White-Label (até 15 clientes)
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from modules.billing import config

PLANS_CATALOG: List[Dict[str, Any]] = [
    {
        "id": "pro",
        "name": "Acesso Marco Zero · Sistema Completo (R$ 29/mês)",
        "product_type": "subscription",
        "is_consulting": False,
        "annual_only": False,
        "featured": True,
        "badge": "501 negócios transformados",
        "tagline": "A máquina completa de Persona, Branding, Linha Editorial, Radar Vivo e Moldagem 50/50 trabalhando para você por R$ 29 mensais.",
        "monthly_brl": 29.0,
        "annual_monthly_brl": 20.58,
        "annual_total_brl": 247.0,
        "max_workspaces": 1,
        "white_label": False,
        "payment_methods": ["PIX_RECORRENTE", "CREDIT_CARD"],
        "subscription_limitations": [
            "Não inclui reunião individual com consultor sênior",
            "Não inclui os 4 Dossiês manufaturados manualmente em PDF",
            "Acesso às 20 estruturas essenciais do Swipe File (acervo integral de 526+ na Consultoria Anual)",
        ],
        "highlights": [
            "Estudo de Persona real + Níveis de auxílio para criar conteúdo",
            "Moldagem 50/50 personalizada para o seu nicho, tom de voz e proposta única",
            "Cruzamento automático de Persona, Branding, Linha Editorial e Copy",
            "Radar Vivo de Mercado 24h",
            "20 estruturas clássicas essenciais do Swipe File",
        ],
    },
    {
        "id": "studio",
        "legacy_id": "consultoria_anual",
        "aliases": ["consultoria_anual", "consultoria"],
        "name": "Consultoria Estratégica Marco Zero (Pacote Anual)",
        "product_type": "consulting",
        "is_consulting": True,
        "annual_only": True,
        "tagline": "Nosso foco principal: entrega completa dos 4 Dossiês Estratégicos + Reunião Individual com Estrategista + 1 ano de software irrestrito.",
        "monthly_brl": 59.7,
        "annual_monthly_brl": 49.75,
        "annual_total_brl": 597.0,
        "max_workspaces": 3,
        "white_label": False,
        "featured": True,
        "badge": "Foco Principal · Pacote Anual",
        "payment_methods": ["PIX_RECORRENTE", "CREDIT_CARD"],
        "consulting_deliverables": [
            "Reunião de Alinhamento Estratégico marcada com consultor sênior",
            "Aba exclusiva com Apresentação dos Estudos em formato de Slides Interativos",
            "Dossiê em PDF 1: Estudo de Persona VoC Real (Dores, Falsas Crenças e Gatilhos)",
            "Dossiê em PDF 2: Branding & Posicionamento (Category POV, Semiótica e Inimigo Comum)",
            "Dossiê em PDF 3: Linha Editorial (Mix Binet & Field 60/40 e Calendário de Conteúdo)",
            "Dossiê em PDF 4: Copywriting Completo (Big Idea, Linhas Argumentativas, Ganchos e Carta de Vendas)",
            "1 ano de acesso irrestrito ao software Marco Zero",
            "Acesso liberado a todos os 526+ clássicos do acervo Swipe File",
            "Até 3 workspaces para sua marca e projetos",
        ],
        "highlights": [
            "Reunião de Consultoria Estratégica agendada (dia e horário marcado)",
            "Apresentação dos estudos em formato de Slides para acompanhar na reunião",
            "PDFs de cada eixo: Persona, Branding, Linha Editorial e Copywriting completo",
            "1 ano de software irrestrito com acervo integral de 526+ Swipe Files",
            "Carência estendida de 15 dias e suporte prioritário",
        ],
    },
    {
        "id": "partner",
        "name": "Consultoria & Partner · Agências e Estrategistas",
        "product_type": "consulting",
        "is_consulting": True,
        "annual_only": True,
        "tagline": "Para agências e consultorias gerindo carteiras de clientes com entrega de consultoria white-label (pacote anual).",
        "monthly_brl": 149.7,
        "annual_monthly_brl": 124.75,
        "annual_total_brl": 1497.0,
        "max_workspaces": 15,
        "white_label": True,
        "payment_methods": ["PIX_RECORRENTE", "CREDIT_CARD", "BOLETO"],
        "consulting_deliverables": [
            "Tudo da Consultoria Anual para até 15 workspaces isolados",
            "Exportação White-Label dos 4 Dossiês em PDF com a marca da sua agência",
            "Apresentação de Slides personalizada com sua assinatura de consultoria",
            "Benchmarks anonimizados por nicho (Data Moat pt-BR)",
            "Acesso irrestrito a todos os 526+ clássicos do Swipe File",
        ],
        "highlights": [
            "Até 15 workspaces multi-tenant isolados de clientes",
            "Exportação White-Label de Dossiês (Persona, Branding, Linha Editorial, Copy)",
            "Apresentação de Slides da consultoria com a marca da sua agência",
            "Benchmarks anonimizados por nicho (Data Moat pt-BR)",
            "Controle de acesso com 2FA TOTP obrigatório para equipe",
        ],
    },
]

WORKSPACE_LIMITS_BY_TIER: Dict[str, int] = {
    "trial": 1,
    "recurring": 1,
    "pro": 1,
    "annual": 3,
    "studio": 3,
    "consultoria": 3,
    "consultoria_anual": 3,
    "legacy": 5,
    "partner": 15,
    "staff": 999,
}

DUNNING_POLICY: Dict[str, Any] = {
    "pix_recorrente_enabled": True,
    "card_account_updater_recommended": True,
    "reminder_schedule_days": [-2, 0, 2],
    "grace_period_default_days": 15,
    "policy_note": (
        "Régua anti-churn involuntário via Asaas: aviso prévio D-2, cobrança D0, "
        "retentativa/Pix fallback D+2 e carência de 15 dias antes de qualquer restrição."
    ),
}


def get_workspace_limit(tier: str) -> int:
    return WORKSPACE_LIMITS_BY_TIER.get((tier or "trial").lower(), 1)


def get_plan_by_id(plan_id: str) -> Optional[Dict[str, Any]]:
    pid = (plan_id or "").strip().lower()
    for plan in PLANS_CATALOG:
        if plan["id"] == pid or plan.get("legacy_id") == pid or pid in plan.get("aliases", []):
            return plan
    return None


def get_external_reference(plan_id: str, cycle: str = "annual") -> str:
    pid = (plan_id or "pro").strip().lower()
    cyc = "annual" if (cycle or "").strip().lower() in {"annual", "yearly", "anual"} else "monthly"
    return f"mz_{pid}_{cyc}"


def resolve_plan_checkout_url(plan_id: str, cycle: str = "annual") -> Dict[str, Any]:
    """
    Resolve a URL de checkout Asaas configurada para (plan_id, cycle).
    Quando não houver link Asaas configurado no ambiente, aponta para /trial preservando plano/ciclo.
    """
    pid = (plan_id or "").strip().lower()
    cyc = "annual" if (cycle or "").strip().lower() in {"annual", "yearly", "anual"} else "monthly"
    plan = get_plan_by_id(pid)
    if not plan:
        raise ValueError(f"Plano desconhecido: {plan_id}")

    asaas_url = config.checkout_url(pid, cyc)
    fallback_url = f"/trial?plan={pid}&cycle={cyc}"
    return {
        "plan_id": pid,
        "plan_name": plan["name"],
        "cycle": cyc,
        "charge_brl": plan["annual_total_brl"] if cyc == "annual" else plan["monthly_brl"],
        "monthly_equivalent_brl": plan["annual_monthly_brl"] if cyc == "annual" else plan["monthly_brl"],
        "external_reference": get_external_reference(pid, cyc),
        "checkout_url": asaas_url or fallback_url,
        "is_asaas_direct": bool(asaas_url),
        "fallback_trial_url": fallback_url,
    }


def get_plans_catalog_with_checkout() -> List[Dict[str, Any]]:
    """Retorna cópia do catálogo enriquecida com URLs Asaas e externalReferences."""
    enriched: List[Dict[str, Any]] = []
    for plan in PLANS_CATALOG:
        pid = plan["id"]
        monthly_url = config.checkout_url(pid, "monthly")
        annual_url = config.checkout_url(pid, "annual")
        enriched.append({
            **plan,
            "external_references": {
                "monthly": get_external_reference(pid, "monthly"),
                "annual": get_external_reference(pid, "annual"),
            },
            "checkout_urls": {
                "monthly": monthly_url or None,
                "annual": annual_url or None,
            },
            "checkout_configured": bool(monthly_url or annual_url),
        })
    return enriched
