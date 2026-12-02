"""
MARCO ZERO - Motor de Conversão Pragmática & Loop de Aprendizado (Fase 3).

Módulos:
- proof_vault.py: Cofre de Prova Social por Objeção com controle de consentimento LGPD.
- true_fans.py: Calculadora de Fãs Verdadeiros (Kevin Kelly / Li Jin) + Auditoria Mix 60/40 (Binet & Field).
- attribution_loop.py: Retorno por peça, Ranking de Estruturas Vencedoras do Swipe File,
  Kit Palavra-Mágica (DM/WhatsApp) e Relatório Semanal Assinatura.
"""
from modules.conversion.attribution_loop import (
    OutcomeStore,
    build_conversion_kit,
    build_weekly_signature_report,
    compute_swipe_leaderboard,
    record_piece_outcome,
)
from modules.conversion.proof_vault import ProofVaultStore
from modules.conversion.true_fans import compute_editorial_mix, compute_true_fans_plan

__all__ = [
    "ProofVaultStore",
    "OutcomeStore",
    "compute_true_fans_plan",
    "compute_editorial_mix",
    "build_conversion_kit",
    "record_piece_outcome",
    "compute_swipe_leaderboard",
    "build_weekly_signature_report",
]
