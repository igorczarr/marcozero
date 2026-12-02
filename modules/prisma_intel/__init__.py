"""
MARCO ZERO — Pacote de Inteligência Competitiva Quantitativa, Oceano Azul e Swipe Vivo (`modules/prisma_intel/` — S4).
"""
from .absa_and_survival import (
    compute_competitor_absa,
    compute_kaplan_meier_ad_survival,
    detect_outliers_and_sync_live_swipe,
)
from .competitors_and_teardowns import (
    discover_and_teardown_competitors,
    fetch_wayback_cdx_history,
    score_hormozi_value_equation,
)
from .engine import MARKET_INTEL_VERSION, MarketIntelEngine
from .gap_field import compute_demand_supply_gap_field, quantify_swot_and_errc
from .international_arbitrage import (
    compute_cross_lingual_novelty_in_br,
    estimate_diffusion_lag_months,
    generate_international_opportunity_briefs,
)
from .international_engine import INTERNATIONAL_RADAR_VERSION, InternationalRadarEngine
from .seasonality_trends import (
    compute_predictive_seasonality_and_bursts,
    detect_signal_bursts,
    mann_kendall_trend_test,
)

__all__ = [
    "INTERNATIONAL_RADAR_VERSION",
    "InternationalRadarEngine",
    "MARKET_INTEL_VERSION",
    "MarketIntelEngine",
    "compute_competitor_absa",
    "compute_cross_lingual_novelty_in_br",
    "compute_demand_supply_gap_field",
    "compute_kaplan_meier_ad_survival",
    "compute_predictive_seasonality_and_bursts",
    "detect_outliers_and_sync_live_swipe",
    "detect_signal_bursts",
    "discover_and_teardown_competitors",
    "estimate_diffusion_lag_months",
    "fetch_wayback_cdx_history",
    "generate_international_opportunity_briefs",
    "mann_kendall_trend_test",
    "quantify_swot_and_errc",
    "score_hormozi_value_equation",
]
