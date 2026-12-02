"""
MARCO ZERO - Persistência Operacional da Coorte Piloto (Frente 3 · 10 Primeiros Clientes).

Acompanha a cadência oficial de 14 dias por piloto:
- D+0: Reunião de Consultoria (60 min) + Slides + 4 PDFs entregues
- D+1: 1ª peça autoral publicada
- D+4: Radar Vivo + Style Memory validados na 2ª peça
- D+7: Resultados reais + Relatório Semanal registrados
- D+14: Termômetro PMF Sean Ellis respondido
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

BASE_DIR = Path(__file__).resolve().parent.parent.parent
DEFAULT_COHORT_PATH = BASE_DIR / "data" / "consultoria_cohort" / "cohort_piloto.json"

MILESTONE_KEYS = (
    "d0_meeting_delivered",
    "d1_first_piece_published",
    "d4_style_memory_active",
    "d7_weekly_report_done",
    "d14_pmf_answered",
)


class CohortStore:
    """Armazena em disco os membros e marcos da Coorte Piloto (Frente 3)."""

    def __init__(self, file_path: Optional[Path] = None, target_size: int = 10):
        self.file_path = file_path or DEFAULT_COHORT_PATH
        self.target_size = target_size
        self.file_path.parent.mkdir(parents=True, exist_ok=True)

    def _read_all(self) -> List[Dict[str, Any]]:
        if not self.file_path.exists():
            return []
        try:
            data = json.loads(self.file_path.read_text(encoding="utf-8"))
            return data if isinstance(data, list) else []
        except Exception:
            return []

    def _write_all(self, entries: List[Dict[str, Any]]) -> None:
        self.file_path.write_text(
            json.dumps(entries, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def list_members(self) -> List[Dict[str, Any]]:
        return self._read_all()

    def enroll_member(
        self,
        *,
        tenant_id: int,
        user_id: int,
        client_name: str,
        business_name: str,
        email: str,
        niche: str,
        plan_tier: str,
        social_handle: str = "",
        notes: str = "",
    ) -> Dict[str, Any]:
        entries = self._read_all()
        now_iso = datetime.now(timezone.utc).isoformat()

        existing = next((e for e in entries if e.get("tenant_id") == tenant_id), None)
        if existing:
            existing["client_name"] = client_name or existing.get("client_name", "")
            existing["business_name"] = business_name or existing.get("business_name", "")
            existing["email"] = email or existing.get("email", "")
            existing["niche"] = niche or existing.get("niche", "")
            existing["plan_tier"] = plan_tier or existing.get("plan_tier", "consultoria_anual")
            if social_handle:
                existing["social_handle"] = social_handle
            if notes:
                existing["notes"] = notes
            existing["updated_at"] = now_iso
            self._write_all(entries)
            return existing

        record: Dict[str, Any] = {
            "tenant_id": tenant_id,
            "user_id": user_id,
            "client_name": client_name,
            "business_name": business_name,
            "email": email,
            "niche": niche or "Marketing & Gestão",
            "social_handle": social_handle,
            "plan_tier": plan_tier,
            "enrolled_at": now_iso,
            "updated_at": now_iso,
            "notes": notes,
            "milestones": {key: False for key in MILESTONE_KEYS},
        }
        entries.insert(0, record)
        self._write_all(entries)
        return record

    def update_milestones(
        self,
        tenant_id: int,
        milestones_patch: Dict[str, bool],
        notes: Optional[str] = None,
    ) -> Optional[Dict[str, Any]]:
        entries = self._read_all()
        target = next((e for e in entries if e.get("tenant_id") == tenant_id), None)
        if not target:
            return None

        ms = dict(target.get("milestones") or {k: False for k in MILESTONE_KEYS})
        for key in MILESTONE_KEYS:
            if key in milestones_patch and milestones_patch[key] is not None:
                ms[key] = bool(milestones_patch[key])

        target["milestones"] = ms
        if notes is not None:
            target["notes"] = notes
        target["updated_at"] = datetime.now(timezone.utc).isoformat()
        self._write_all(entries)
        return target

    def compute_summary(self, pmf_summary: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        members = self._read_all()
        enrolled = len(members)
        d0_done = sum(1 for m in members if (m.get("milestones") or {}).get("d0_meeting_delivered"))
        d7_done = sum(1 for m in members if (m.get("milestones") or {}).get("d7_weekly_report_done"))
        d14_done = sum(1 for m in members if (m.get("milestones") or {}).get("d14_pmf_answered"))

        d0_rate = round((d0_done / enrolled) * 100, 1) if enrolled > 0 else 0.0
        d7_rate = round((d7_done / enrolled) * 100, 1) if enrolled > 0 else 0.0
        pmf_pct = float((pmf_summary or {}).get("very_disappointed_pct") or 0.0)
        pmf_total = int((pmf_summary or {}).get("total_responses") or 0)

        return {
            "target_size": self.target_size,
            "enrolled_count": enrolled,
            "remaining_slots": max(0, self.target_size - enrolled),
            "d0_delivered_count": d0_done,
            "d0_delivered_rate": d0_rate,
            "d0_gate_target": 90.0,
            "d7_activated_count": d7_done,
            "d7_activation_rate": d7_rate,
            "d7_gate_target": 70.0,
            "d14_pmf_answered_count": d14_done,
            "pmf_very_disappointed_pct": pmf_pct,
            "pmf_total_responses": pmf_total,
            "pmf_gate_target": 40.0,
            "gate_ready_to_scale": (
                enrolled >= self.target_size
                and d0_rate >= 90.0
                and d7_rate >= 70.0
                and pmf_pct >= 40.0
            ),
            "members": members,
        }
