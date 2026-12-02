"""
MARCO ZERO - Motor de Survey PMF (Sean Ellis · Benchmark >= 40%) (Fase 4).

Pergunta canônica de Sean Ellis:
"Como você se sentiria se não pudesse mais usar o Marco Zero amanhã?"
- very_disappointed (Muito decepcionado) -> alvo >= 40% para Product-Market Fit validado.
- somewhat_disappointed (Um pouco decepcionado)
- not_disappointed (Não ficaria decepcionado)
"""
from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DEFAULT_PMF_PATH = os.path.join(BASE_DIR, "data", "pmf_surveys", "responses.json")

ALLOWED_ANSWERS = {"very_disappointed", "somewhat_disappointed", "not_disappointed"}


class PMFSurveyStore:
    """Persistência atômica de respostas do Survey Sean Ellis e agregação por nicho."""

    def __init__(self, file_path: Optional[str] = None):
        self.file_path = file_path or DEFAULT_PMF_PATH
        os.makedirs(os.path.dirname(self.file_path), exist_ok=True)

    def _load(self) -> List[Dict[str, Any]]:
        if not os.path.exists(self.file_path):
            return []
        try:
            with open(self.file_path, "r", encoding="utf-8") as fh:
                data = json.load(fh)
            return data if isinstance(data, list) else []
        except Exception:
            return []

    def _save(self, rows: List[Dict[str, Any]]) -> None:
        tmp = f"{self.file_path}.tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(rows, fh, ensure_ascii=False, indent=2)
        os.replace(tmp, self.file_path)

    def record_response(
        self,
        user_id: int,
        tenant_id: int,
        niche: str,
        disappointment_level: str,
        main_benefit: str = "",
        ideal_user_description: str = "",
        improvement_suggestion: str = "",
    ) -> Dict[str, Any]:
        if disappointment_level not in ALLOWED_ANSWERS:
            raise ValueError(
                f"Resposta inválida '{disappointment_level}'. Use uma de: {sorted(ALLOWED_ANSWERS)}"
            )

        rows = self._load()
        entry = {
            "user_id": user_id,
            "tenant_id": tenant_id,
            "niche": (niche or "Geral").strip(),
            "disappointment_level": disappointment_level,
            "main_benefit": main_benefit.strip()[:600],
            "ideal_user_description": ideal_user_description.strip()[:400],
            "improvement_suggestion": improvement_suggestion.strip()[:600],
            "recorded_at": datetime.now(timezone.utc).isoformat(),
        }
        # Atualiza última resposta do mesmo usuário+tenant para evitar duplicata inflada
        rows = [r for r in rows if not (r.get("user_id") == user_id and r.get("tenant_id") == tenant_id)]
        rows.insert(0, entry)
        self._save(rows)
        return entry

    def summary(self) -> Dict[str, Any]:
        rows = self._load()
        total = len(rows)
        if total == 0:
            return {
                "total_responses": 0,
                "sean_ellis_score_pct": 0.0,
                "pmf_threshold_pct": 40.0,
                "pmf_reached": False,
                "status": "sem_respostas",
                "breakdown": {
                    "very_disappointed": 0,
                    "somewhat_disappointed": 0,
                    "not_disappointed": 0,
                },
                "by_niche": [],
            }

        counts = {k: sum(1 for r in rows if r.get("disappointment_level") == k) for k in ALLOWED_ANSWERS}
        score_pct = round((counts["very_disappointed"] / total) * 100.0, 1)

        niche_map: Dict[str, List[Dict[str, Any]]] = {}
        for r in rows:
            n = r.get("niche") or "Geral"
            niche_map.setdefault(n, []).append(r)

        by_niche = []
        for n, n_rows in niche_map.items():
            very = sum(1 for x in n_rows if x.get("disappointment_level") == "very_disappointed")
            by_niche.append({
                "niche": n,
                "responses": len(n_rows),
                "sean_ellis_score_pct": round((very / len(n_rows)) * 100.0, 1),
                "pmf_reached": (very / len(n_rows)) * 100.0 >= 40.0,
            })
        by_niche.sort(key=lambda x: (x["sean_ellis_score_pct"], x["responses"]), reverse=True)

        return {
            "total_responses": total,
            "sean_ellis_score_pct": score_pct,
            "pmf_threshold_pct": 40.0,
            "pmf_reached": score_pct >= 40.0 and total >= 5,
            "status": (
                "pmf_validado"
                if (score_pct >= 40.0 and total >= 5)
                else ("sinal_inicial" if total < 5 else "em_iteracao")
            ),
            "breakdown": counts,
            "by_niche": by_niche,
        }
