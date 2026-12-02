"""
MARCO ZERO - Gestão de Reuniões de Consultoria Estratégica.
Armazena data/hora, link de videoconferência, consultor responsável e status da reunião por tenant.
"""
from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional

MEETINGS_DIR = Path("data/consultoria_meetings")


class MeetingStore:
    def __init__(self, base_dir: Optional[Path] = None):
        self.base_dir = base_dir or MEETINGS_DIR
        self.base_dir.mkdir(parents=True, exist_ok=True)

    def _get_path(self, tenant_id: int) -> Path:
        return self.base_dir / f"tenant_{tenant_id}.json"

    def get_meeting(self, tenant_id: int, tenant_name: str = "", founder_name: str = "") -> Dict[str, Any]:
        path = self._get_path(tenant_id)
        if path.exists():
            try:
                with open(path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass

        # Estado inicial padrão elegante para o cliente
        default_meeting: Dict[str, Any] = {
            "tenant_id": tenant_id,
            "status": "agendada",  # agendada | em_preparacao | concluida | aguardando_agendamento
            "status_label": "Reunião Estratégica Confirmada",
            "scheduled_at": "2026-11-27T15:00:00-03:00",
            "scheduled_date_formatted": "Quinta-feira, 27 de Novembro de 2026 às 15:00 (Horário de Brasília)",
            "meet_url": "https://meet.google.com/mz-estrategia-marcozero",
            "strategist_name": "Igor Czarr",
            "strategist_role": "Consultor & Estrategista Chefe Marco Zero",
            "duration_minutes": 60,
            "meeting_type": "Consultoria Individual de Alinhamento dos 4 Dossiês",
            "agenda": [
                "1. Apresentação do Raio-X de Persona VoC e Dores Viscerais Mineradas",
                "2. Validação do Posicionamento de Marca, Category POV e Inimigo Comum",
                "3. Definição da Linha Editorial 60/40 e Esteira de Publicação",
                "4. Entrega da Big Idea, Ganchos Magnéticos e Estrutura de Carta de Vendas",
                "5. Plano Tático de Execução para os Próximos 90 Dias",
            ],
            "reschedule_url": "https://cal.com/marcozero/consultoria-estrategica",
            "updated_at": datetime.now(timezone.utc).isoformat(),
        }
        self.save_meeting(tenant_id, default_meeting)
        return default_meeting

    def save_meeting(self, tenant_id: int, data: Dict[str, Any]) -> Dict[str, Any]:
        path = self._get_path(tenant_id)
        data["updated_at"] = datetime.now(timezone.utc).isoformat()
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return data

    def update_meeting(
        self,
        tenant_id: int,
        scheduled_at: Optional[str] = None,
        meet_url: Optional[str] = None,
        strategist_name: Optional[str] = None,
        status: Optional[str] = None,
        notes: Optional[str] = None,
    ) -> Dict[str, Any]:
        current = self.get_meeting(tenant_id)
        if scheduled_at:
            current["scheduled_at"] = scheduled_at
            current["scheduled_date_formatted"] = scheduled_at
        if meet_url:
            current["meet_url"] = meet_url
        if strategist_name:
            current["strategist_name"] = strategist_name
        if status:
            current["status"] = status
            labels = {
                "agendada": "Reunião Estratégica Confirmada",
                "em_preparacao": "Dossiês em Preparação pela Equipe",
                "concluida": "Consultoria Realizada com Sucesso",
                "aguardando_agendamento": "Aguardando Escolha de Data pelo Cliente",
            }
            current["status_label"] = labels.get(status, "Status da Reunião Atualizado")
        if notes is not None:
            current["notes"] = notes

        return self.save_meeting(tenant_id, current)
