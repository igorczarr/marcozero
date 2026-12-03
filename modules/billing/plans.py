"""
MARCO ZERO - Catálogo Canônico de Planos Comerciais v3.0 (SaaS Recorrente vs. Consultoria Avulsa).

Fonte única da verdade para API, Billing Asaas, Landing Page e Upgrade in-app:
- Pro (R$ 49/mês · R$ 490/ano) — Software Self-Service de Entrada (1 workspace, escopo limitado e sustentável)
- Crescimento (R$ 147/mês · R$ 1.470/ano) — Inteligência Contínua e Execução Comercial (até 2 workspaces)
- Partner / Agências (R$ 297/mês · 3 marcas inclusas + R$ 59/mês por marca adicional, até 15 workspaces) — White-Label e Portal de Colaboração
- Consultoria Estratégica Avulsa (R$ 1.000 pagamento único) — Serviço High-Ticket separado do SaaS (4 Dossiês PDF + Slides + Reunião Individual)
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from modules.billing import config

# Piso público verificado e protegido por governança (nunca excede fontes indexadas no ChromaDB)
SWIPE_VERIFIED_FLOOR_LABEL = "230+"

PLANS_CATALOG: List[Dict[str, Any]] = [
    {
        "id": "pro",
        "name": "Marco Zero · Pro",
        "product_type": "subscription",
        "billing_model": "recurring_saas",
        "is_consulting": False,
        "annual_only": False,
        "featured": False,
        "badge": "Entrada · Self-Service",
        "tagline": "Transforme sinais reais do seu mercado em posicionamento claro e plano de execução mensal.",
        "monthly_brl": 49.0,
        "annual_monthly_brl": 40.83,
        "annual_total_brl": 490.0,
        "max_workspaces": 1,
        "included_workspaces": 1,
        "extra_workspace_monthly_brl": None,
        "white_label": False,
        "payment_methods": ["PIX_RECORRENTE", "CREDIT_CARD"],
        "subscription_limitations": [
            "Não inclui reunião individual com estrategista (contratável à parte na Consultoria Avulsa)",
            "Não inclui os 4 Dossiês curados manualmente em PDF",
            "Limite de 1 workspace e 1 diagnóstico essencial por mês com 20 estruturas essenciais",
        ],
        "highlights": [
            "1 workspace completo com Memória Estratégica do negócio",
            "Diagnóstico de público e posicionamento baseado em evidências reais",
            "Central de Decisões com 3 oportunidades prioritárias acionáveis",
            "Radar de Mercado semanal com fontes verificáveis",
            "Estúdio guiado com 20 estruturas clássicas essenciais",
        ],
    },
    {
        "id": "growth",
        "aliases": ["crescimento", "especialista"],
        "name": "Marco Zero · Crescimento",
        "product_type": "subscription",
        "billing_model": "recurring_saas",
        "is_consulting": False,
        "annual_only": False,
        "featured": True,
        "badge": "Mais Recomendado · Especialistas",
        "tagline": "Inteligência de mercado contínua, atribuição comercial no WhatsApp e biblioteca integral.",
        "monthly_brl": 147.0,
        "annual_monthly_brl": 122.50,
        "annual_total_brl": 1470.0,
        "max_workspaces": 2,
        "included_workspaces": 2,
        "extra_workspace_monthly_brl": 59.0,
        "white_label": False,
        "payment_methods": ["PIX_RECORRENTE", "CREDIT_CARD"],
        "subscription_limitations": [
            "Não inclui reunião humana individual (contratável à parte na Consultoria Avulsa)",
            "Sem exportação White-Label para terceiros",
        ],
        "highlights": [
            "Até 2 workspaces com atualização mensal contínua de mercado (Estudo Delta)",
            "Radar Vivo diário 24h com sinais públicos verificáveis e alertas de lacuna competitiva",
            "Acesso integral ao acervo verificado de " + SWIPE_VERIFIED_FLOOR_LABEL + " estruturas clássicas",
            "Atribuição comercial com links rastreáveis para WhatsApp e funil de conversão",
            "Guardião de Marca e conformidade regulatória (CFM, CFO, OAB, CRP, CFC, CONAR)",
        ],
    },
    {
        "id": "partner",
        "name": "Marco Zero · Partner (Agências)",
        "product_type": "subscription",
        "billing_model": "recurring_per_workspace",
        "is_consulting": False,
        "annual_only": False,
        "featured": True,
        "badge": "Agências & Estrategistas · Base + Marca",
        "tagline": "Escale diagnósticos de mercado, aprovação com clientes e entregas White-Label com margem saudável por conta.",
        "monthly_brl": 297.0,
        "annual_monthly_brl": 247.50,
        "annual_total_brl": 2970.0,
        "max_workspaces": 15,
        "included_workspaces": 3,
        "extra_workspace_monthly_brl": 59.0,
        "white_label": True,
        "payment_methods": ["PIX_RECORRENTE", "CREDIT_CARD", "BOLETO"],
        "subscription_limitations": [
            "Inclui 3 workspaces ativos na assinatura base; marcas adicionais cobradas a R$ 59/mês cada (até 15)",
            "Reuniões humanas de consultoria com a equipe Marco Zero são contratadas separadamente",
        ],
        "highlights": [
            "3 workspaces de clientes inclusos (+ R$ 59/mês por marca adicional, até 15 contas)",
            "Portal de Colaboração e Aprovação externa por link sem senha para clientes",
            "Exportação White-Label de diagnósticos e planos com a identidade da sua agência",
            "Acesso integral ao acervo verificado de " + SWIPE_VERIFIED_FLOOR_LABEL + " estruturas clássicas",
            "Programa de Parceiros com indicação rastreável e benchmarks anonimizados por nicho",
        ],
    },
    {
        "id": "consultoria_avulsa",
        "legacy_id": "consultoria_anual",
        "aliases": ["consultoria_anual", "consultoria", "studio"],
        "name": "Consultoria Estratégica Avulsa",
        "product_type": "consulting",
        "billing_model": "one_time_service",
        "is_consulting": True,
        "annual_only": True,
        "featured": True,
        "badge": "Serviço High-Ticket · Pagamento Único",
        "tagline": "Entrega estratégica completa conduzida por especialista: 4 Dossiês em PDF, apresentação em slides e reunião individual de alinhamento.",
        "one_time_brl": 1000.0,
        "monthly_brl": 1000.0,
        "annual_monthly_brl": 1000.0,
        "annual_total_brl": 1000.0,
        "max_workspaces": 1,
        "included_workspaces": 1,
        "extra_workspace_monthly_brl": None,
        "white_label": False,
        "payment_methods": ["PIX", "CREDIT_CARD"],
        "consulting_deliverables": [
            "Reunião individual de Alinhamento Estratégico com consultor sênior (escopo fechado)",
            "Apresentação executiva dos estudos em formato de Slides Interativos",
            "Dossiê em PDF 1: Estudo de Público com Evidências Reais (Dores, Objeções e Linguagem)",
            "Dossiê em PDF 2: Posicionamento & Marca (Diferenciação, Category POV e Governança)",
            "Dossiê em PDF 3: Linha Editorial & Plano de Execução Comercial",
            "Dossiê em PDF 4: Arquitetura de Mensagem e Roteiros Estruturados (" + SWIPE_VERIFIED_FLOOR_LABEL + " referências)",
        ],
        "highlights": [
            "Pagamento único de R$ 1.000 — desacoplado da assinatura recorrente de software",
            "Curadoria humana e validação estratégica dos 4 dossiês em PDF",
            "Apresentação executiva em Slides + reunião individual agendada",
            "Ideal para estruturar o posicionamento da marca antes de escalar no software",
        ],
    },
]

WORKSPACE_LIMITS_BY_TIER: Dict[str, int] = {
    "trial": 1,
    "recurring": 1,
    "pro": 1,
    "growth": 2,
    "annual": 3,
    "studio": 3,
    "consultoria": 3,
    "consultoria_anual": 3,
    "consultoria_avulsa": 1,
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
    is_one_time = plan.get("billing_model") == "one_time_service"
    charge_brl = (
        plan.get("one_time_brl", plan["annual_total_brl"])
        if is_one_time
        else (plan["annual_total_brl"] if cyc == "annual" else plan["monthly_brl"])
    )
    return {
        "plan_id": pid,
        "plan_name": plan["name"],
        "billing_model": plan.get("billing_model", "recurring_saas"),
        "cycle": "one_time" if is_one_time else cyc,
        "charge_brl": charge_brl,
        "monthly_equivalent_brl": plan["annual_monthly_brl"] if cyc == "annual" else plan["monthly_brl"],
        "external_reference": get_external_reference(pid, "one_time" if is_one_time else cyc),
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
