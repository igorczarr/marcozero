"""
MARCO ZERO — Camada Unificada de Coleta Pública do Motor PRISMA v3 (`collectors/`).
"""
from .apify_budget import ApifyQuotaController, BudgetAllocation
from .base import GLOBAL_CIRCUIT_BREAKER, CircuitBreaker, Collector, CollectorResult, RawSignal
from .sources import (
    AmazonCollector,
    GoogleAutocompleteCollector,
    GoogleBusinessCollector,
    InstagramPublicCollector,
    ReclameAquiCollector,
    RedditCollector,
    TikTokPublicCollector,
    XPublicCollector,
    YoutubeCollector,
    build_default_collectors,
)

__all__ = [
    "AmazonCollector",
    "ApifyQuotaController",
    "BudgetAllocation",
    "CircuitBreaker",
    "Collector",
    "CollectorResult",
    "GLOBAL_CIRCUIT_BREAKER",
    "GoogleAutocompleteCollector",
    "GoogleBusinessCollector",
    "InstagramPublicCollector",
    "RawSignal",
    "ReclameAquiCollector",
    "RedditCollector",
    "TikTokPublicCollector",
    "XPublicCollector",
    "YoutubeCollector",
    "build_default_collectors",
]
