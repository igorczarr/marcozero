"""
MARCO ZERO — Controlador de Orçamento do Apify Free Tier com Priorização por Concorrente (`apify_budget.py`).

Regras (S2):
- Controla a cota mensal gratuita do Apify (padrão US$ 5.00/mês) e o teto por estudo (padrão US$ 0.35/estudo).
- Prioriza estritamente alvos de concorrentes diretos (`is_competitor=True`) antes de termos genéricos.
- Quando `APIFY_TOKEN` está ausente ou a cota foi atingida, nega a alocação com `reason` explícito para
  que o coletor degrade suavemente para busca indexada pública e declare a limitação no `confidence_report`.
"""
from __future__ import annotations

import json
import os
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

BASE_DIR = Path(__file__).resolve().parents[3]
DEFAULT_BUDGET_FILE = BASE_DIR / "storage" / "lake" / "_meta" / "apify_budget.json"


@dataclass
class BudgetAllocation:
    granted: bool
    reason: str
    allocated_usd: float
    remaining_monthly_usd: float
    remaining_study_usd: float


class ApifyQuotaController:
    def __init__(
        self,
        *,
        budget_file: Optional[Path] = None,
        monthly_cap_usd: Optional[float] = None,
        per_study_cap_usd: Optional[float] = None,
        apify_token: Optional[str] = None,
    ):
        self.budget_file = Path(budget_file) if budget_file else DEFAULT_BUDGET_FILE
        self.monthly_cap_usd = (
            float(monthly_cap_usd)
            if monthly_cap_usd is not None
            else float(os.getenv("APIFY_MONTHLY_BUDGET_USD", "5.00"))
        )
        self.per_study_cap_usd = (
            float(per_study_cap_usd)
            if per_study_cap_usd is not None
            else float(os.getenv("APIFY_PER_STUDY_CAP_USD", "0.35"))
        )
        self.apify_token = (
            apify_token
            if apify_token is not None
            else os.getenv("APIFY_TOKEN", "").strip()
        )
        os.makedirs(self.budget_file.parent, exist_ok=True)

    def _current_month_key(self) -> str:
        return datetime.now(timezone.utc).strftime("%Y-%m")

    def _load_ledger(self) -> Dict[str, Any]:
        month_key = self._current_month_key()
        if self.budget_file.exists():
            try:
                data = json.loads(self.budget_file.read_text(encoding="utf-8"))
                if data.get("month") == month_key:
                    return data
            except Exception:
                pass
        return {
            "month": month_key,
            "monthly_spent_usd": 0.0,
            "studies": {},
            "events": [],
        }

    def _save_ledger(self, data: Dict[str, Any]) -> None:
        tmp = self.budget_file.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(tmp, self.budget_file)

    @staticmethod
    def prioritize_targets(
        competitor_targets: List[str],
        keyword_targets: List[str],
        max_total: int = 4,
    ) -> List[Tuple[str, bool]]:
        """
        Ordena alvos priorizando concorrentes diretos (`(target, True)`) antes de keywords (`(target, False)`).
        """
        ordered: List[Tuple[str, bool]] = []
        seen: set[str] = set()
        for ct in competitor_targets:
            clean = str(ct or "").strip()
            if clean and clean.lower() not in seen:
                seen.add(clean.lower())
                ordered.append((clean, True))
        for kt in keyword_targets:
            clean = str(kt or "").strip()
            if clean and clean.lower() not in seen:
                seen.add(clean.lower())
                ordered.append((clean, False))
        return ordered[: max(1, max_total)]

    def request_allocation(
        self,
        *,
        source: str,
        target: str,
        study_id: Optional[int] = None,
        estimated_cost_usd: float = 0.05,
        is_competitor: bool = False,
    ) -> BudgetAllocation:
        ledger = self._load_ledger()
        monthly_spent = float(ledger.get("monthly_spent_usd") or 0.0)
        study_key = str(study_id or "adhoc")
        study_spent = float((ledger.get("studies") or {}).get(study_key) or 0.0)

        rem_month = round(max(0.0, self.monthly_cap_usd - monthly_spent), 4)
        rem_study = round(max(0.0, self.per_study_cap_usd - study_spent), 4)

        if not self.apify_token:
            return BudgetAllocation(
                granted=False,
                reason="apify_token_missing_public_search_fallback",
                allocated_usd=0.0,
                remaining_monthly_usd=rem_month,
                remaining_study_usd=rem_study,
            )

        # Reserva os últimos 20% da cota mensal exclusivamente para concorrentes diretos!
        if not is_competitor and rem_month < (self.monthly_cap_usd * 0.20):
            return BudgetAllocation(
                granted=False,
                reason="apify_reserved_for_direct_competitors",
                allocated_usd=0.0,
                remaining_monthly_usd=rem_month,
                remaining_study_usd=rem_study,
            )

        if monthly_spent + estimated_cost_usd > self.monthly_cap_usd:
            return BudgetAllocation(
                granted=False,
                reason="apify_monthly_free_quota_exhausted",
                allocated_usd=0.0,
                remaining_monthly_usd=rem_month,
                remaining_study_usd=rem_study,
            )

        if study_spent + estimated_cost_usd > self.per_study_cap_usd:
            return BudgetAllocation(
                granted=False,
                reason="apify_study_budget_cap_reached",
                allocated_usd=0.0,
                remaining_monthly_usd=rem_month,
                remaining_study_usd=rem_study,
            )

        new_month = round(monthly_spent + estimated_cost_usd, 4)
        new_study = round(study_spent + estimated_cost_usd, 4)
        ledger["monthly_spent_usd"] = new_month
        ledger.setdefault("studies", {})[study_key] = new_study
        events = ledger.setdefault("events", [])
        events.append({
            "at": datetime.now(timezone.utc).isoformat(),
            "source": source,
            "target": target[:120],
            "study_id": study_id,
            "is_competitor": is_competitor,
            "cost_usd": estimated_cost_usd,
        })
        ledger["events"] = events[-200:]
        self._save_ledger(ledger)

        return BudgetAllocation(
            granted=True,
            reason="allocated",
            allocated_usd=estimated_cost_usd,
            remaining_monthly_usd=round(max(0.0, self.monthly_cap_usd - new_month), 4),
            remaining_study_usd=round(max(0.0, self.per_study_cap_usd - new_study), 4),
        )

    def status_summary(self, study_id: Optional[int] = None) -> Dict[str, Any]:
        ledger = self._load_ledger()
        monthly_spent = float(ledger.get("monthly_spent_usd") or 0.0)
        study_spent = float((ledger.get("studies") or {}).get(str(study_id or "adhoc")) or 0.0)
        return {
            "month": ledger.get("month"),
            "apify_configured": bool(self.apify_token),
            "monthly_cap_usd": self.monthly_cap_usd,
            "monthly_spent_usd": round(monthly_spent, 4),
            "remaining_monthly_usd": round(max(0.0, self.monthly_cap_usd - monthly_spent), 4),
            "per_study_cap_usd": self.per_study_cap_usd,
            "study_spent_usd": round(study_spent, 4),
        }
