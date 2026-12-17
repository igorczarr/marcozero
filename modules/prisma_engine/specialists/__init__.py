"""
PRISMA 2.0 Stage-Gated Specialists Package — Domínios I a V (D01–D15).
Cada especialista aplica verificação epistemológica E1–E5 e Stage-Gate Check
antes de liberar conclusões para o domínio seguinte.
"""

from .contracts import (
    DomainsItoIIIBundle,
    DomainsIVtoVBundle,
    SpecialistOutput,
    StageGateCheck,
    evaluate_specialist_stage_gate,
)
from .domain1_market import run_domain1_market_specialist
from .domain2_human import run_domain2_human_specialist
from .domain3_brand import run_domain3_brand_specialist
from .domain4_strategy import run_domain4_strategy_specialist
from .domain5_growth import run_domain5_growth_specialist
from .orchestrator import (
    run_all_five_domains_pipeline,
    run_domains_i_to_iii_pipeline,
    run_domains_iv_to_v_pipeline,
)

__all__ = [
    "StageGateCheck",
    "SpecialistOutput",
    "DomainsItoIIIBundle",
    "DomainsIVtoVBundle",
    "evaluate_specialist_stage_gate",
    "run_domain1_market_specialist",
    "run_domain2_human_specialist",
    "run_domain3_brand_specialist",
    "run_domain4_strategy_specialist",
    "run_domain5_growth_specialist",
    "run_domains_i_to_iii_pipeline",
    "run_domains_iv_to_v_pipeline",
    "run_all_five_domains_pipeline",
]
