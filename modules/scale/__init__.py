"""
MARCO ZERO - Motor de Escala, Modo Partner (B2B2C Agências), PMF Sean Ellis & Benchmarks Anonimizados (Fase 4).
"""
from modules.scale.niche_benchmarks import compute_niche_benchmarks
from modules.scale.partner_hub import (
    create_partner_client_workspace,
    export_white_label_dossier_markdown,
    list_partner_workspaces,
)
from modules.scale.pmf_survey import PMFSurveyStore

__all__ = [
    "list_partner_workspaces",
    "create_partner_client_workspace",
    "export_white_label_dossier_markdown",
    "PMFSurveyStore",
    "compute_niche_benchmarks",
]
