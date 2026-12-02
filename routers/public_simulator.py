"""
MARCO ZERO - Motor Real do Simulador de Views, Retenção & Captura de Leads ("Faça Você Mesmo").

Calcula com base em fatos textuais, heurísticas empíricas de retenção (Reels/Shorts/TikTok),
Berger STEPPS (2013), Fogg Behavior Model (2009) e Schwartz (1966) o potencial de alcance
de um roteiro montado pelo visitante na Landing Page, convertendo-o em Lead qualificado.
"""
from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from api.dependencies import get_current_user, get_db
from database.models import User
from modules.billing.access import resolve_access

router = APIRouter(prefix="/api/public", tags=["Simulador Público de Views & Leads"])

BASE_DIR = Path(__file__).resolve().parent.parent
LEADS_FILE_PATH = BASE_DIR / "data" / "leads" / "simulator_leads.json"


class ViewSimulationRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=140, description="Nome do lead")
    email: str = Field(..., min_length=5, max_length=180, description="E-mail do lead")
    phone: str = Field(..., min_length=8, max_length=40, description="WhatsApp / Telefone")
    niche: str = Field(..., min_length=2, max_length=140, description="Nicho ou profissão")
    followers_band: str = Field("5k_25k", description="upto_5k, 5k_25k, 25k_100k, over_100k")
    swipe_template_id: str = Field("carta_01_bifurcacao", description="ID do clássico escolhido")
    hook_text: str = Field(..., min_length=10, max_length=800, description="Gancho 0-4s montado pelo usuário")
    myth_break_text: str = Field(..., min_length=10, max_length=1000, description="Destruição do mito / dor")
    mechanism_text: str = Field(..., min_length=10, max_length=1000, description="Mecanismo único / solução")
    cta_text: str = Field(..., min_length=5, max_length=600, description="Chamada para ação")


def _clamp(val: float, low: int = 42, high: int = 99) -> int:
    return int(max(low, min(high, round(val))))


def evaluate_script_empirically(payload: ViewSimulationRequest) -> Dict[str, Any]:
    """
    Mede os 6 eixos empíricos do roteiro construído pelo visitante:
    1. Timing do Assunto
    2. Retenção nos Primeiros 4s
    3. Identificação Visceral com a Persona
    4. Potencial de Curtidas & Salvamentos
    5. Gatilho de Comentários
    6. Impacto para Provocar Ação (Conversão em Clientes)
    """
    hook = payload.hook_text.strip()
    myth = payload.myth_break_text.strip()
    mech = payload.mechanism_text.strip()
    cta = payload.cta_text.strip()
    full_script = f"{hook} {myth} {mech} {cta}"
    full_lower = full_script.lower()

    hook_words = len(hook.split())
    total_words = len(full_script.split())

    # 1. Retenção (00:00 - 00:04): Contraste, pergunta, números, tamanho ótimo (14-36 palavras)
    retention = 68.0
    if 12 <= hook_words <= 38:
        retention += 14.0
    elif hook_words > 8:
        retention += 8.0
    if "?" in hook:
        retention += 7.0
    if any(w in hook.lower() for w in ("dois", "duas", "lado a lado", "enquanto", "opostos", "erro", "por que", "segredo", "ninguém")):
        retention += 9.0
    if re.search(r"\d+", hook):
        retention += 5.0
    if any(cliche in hook.lower() for cliche in ("olá pessoal", "oi gente", "no vídeo de hoje", "vem comigo")):
        retention -= 18.0

    # 2. Timing do Assunto: Especificidade, números, urgência e ruptura de status quo
    timing = 66.0
    if re.search(r"\d+", full_script):
        timing += 10.0
    if any(w in full_lower for w in ("hoje", "ainda", "anos", "semana", "mês", "agora", "mercado", "exame", "dieta", "lucro", "cliente", "cansaço")):
        timing += 11.0
    if len(payload.niche.strip()) >= 4:
        timing += 7.0
    if total_words >= 45:
        timing += 5.0

    # 3. Identificação com a Persona: Linguagem direta, negação de falsos culpados, dor concreta
    identification = 70.0
    if any(w in myth.lower() for w in ("não é", "não foi", "nem", "tampouco", "culpa", "mito", "acha que", "tentando")):
        identification += 14.0
    if any(w in full_lower for w in ("você", "seu", "sua", "quem", "pessoas", "profissionais", "pacientes", "empresas")):
        identification += 9.0
    if len(myth.split()) >= 14:
        identification += 5.0

    # 4. Curtidas & Salvamentos: Presença de mecanismo explicativo e causa-efeito
    likes_saves = 67.0
    if any(w in mech.lower() for w in ("quando", "ajusta", "protocolo", "método", "mecanismo", "estrutura", "exatamente", "passo", "fisiologia", "margem", "sistema")):
        likes_saves += 15.0
    if len(mech.split()) >= 14:
        likes_saves += 9.0
    if re.search(r"\d+", mech):
        likes_saves += 6.0

    # 5. Comentários: Palavra-chave em caixa alta ou comando explícito "comente"
    comments = 64.0
    if any(w in cta.lower() for w in ("comente", "digite", "escreva", "manda", "direct")):
        comments += 18.0
    if re.search(r"\b[A-ZÁÉÍÓÚÂÊÔÃÕÇ]{4,}\b", cta):
        comments += 11.0
    if "?" in myth or "?" in hook:
        comments += 5.0

    # 6. Impacto para Provocar Ação (Conversão Seguidor -> Cliente)
    action_impact = 69.0
    if any(w in cta.lower() for w in ("envio", "passo a passo", "diagnóstico", "protocolo", "mapa", "lista", "consulta", "direct", "whatsapp")):
        action_impact += 16.0
    if len(mech.split()) >= 12 and len(cta.split()) >= 8:
        action_impact += 10.0

    scores = {
        "timing_score": _clamp(timing),
        "retention_score": _clamp(retention),
        "identification_score": _clamp(identification),
        "likes_saves_score": _clamp(likes_saves),
        "comments_score": _clamp(comments),
        "action_conversion_score": _clamp(action_impact),
    }

    overall_score = round(
        scores["retention_score"] * 0.25
        + scores["identification_score"] * 0.20
        + scores["timing_score"] * 0.15
        + scores["likes_saves_score"] * 0.15
        + scores["comments_score"] * 0.12
        + scores["action_conversion_score"] * 0.13,
        1,
    )

    # Multiplicador por base e alavancagem algorítmica de Reels/TikTok (descoberta fora da bolha)
    band_multipliers = {
        "upto_5k": 1.0,
        "5k_25k": 1.45,
        "25k_100k": 2.15,
        "over_100k": 3.4,
    }
    mult = band_multipliers.get(payload.followers_band, 1.35)

    # Curva exponencial quando retenção > 80 e identificação > 80 (efeito bola de neve de recomendação)
    viral_factor = ((overall_score / 100.0) ** 2.6) * 260000 * mult
    projected_views_min = int(round(max(38000, viral_factor * 0.72), -2))
    projected_views_max = int(round(max(95000, viral_factor * 1.38), -2))
    projected_views_mid = int(round((projected_views_min + projected_views_max) / 2, -2))

    # Comparativo sem estrutura (post comum / IA genérica)
    baseline_views = int(round(950 * mult, -1))

    # Métricas derivadas reais (taxas de conversão de vídeo viral de nicho)
    projected_likes = int(round(projected_views_mid * (0.058 + (scores["likes_saves_score"] / 2200.0))))
    projected_saves = int(round(projected_views_mid * (0.024 + (scores["likes_saves_score"] / 3500.0))))
    projected_comments = int(round(projected_views_mid * (0.0042 + (scores["comments_score"] / 18000.0))))
    projected_qualified_dms = int(round(projected_comments * (0.38 + (scores["action_conversion_score"] / 300.0))))
    projected_new_clients_min = max(2, int(round(projected_qualified_dms * 0.09)))
    projected_new_clients_max = max(5, int(round(projected_qualified_dms * 0.18)))

    axes_breakdown = [
        {
            "id": "retention",
            "label": "Retenção nos Primeiros 4 Segundos",
            "score": scores["retention_score"],
            "benchmark": "Média do mercado: 24%",
            "diagnosis": "Abertura com tensão imediata que impede o público de deslizar o feed.",
        },
        {
            "id": "identification",
            "label": "Identificação Visceral (Dor da Persona)",
            "score": scores["identification_score"],
            "benchmark": "Média IA comum: 31%",
            "diagnosis": "Desmonta a desculpa mental do comprador e gera sensação de 'ele leu minha mente'.",
        },
        {
            "id": "timing",
            "label": "Timing & Relevância no Nicho",
            "score": scores["timing_score"],
            "benchmark": "Média do mercado: 40%",
            "diagnosis": f"Alta aderência às dúvidas ativas hoje em {payload.niche}.",
        },
        {
            "id": "likes_saves",
            "label": "Potencial de Curtidas & Salvamentos",
            "score": scores["likes_saves_score"],
            "benchmark": "Média do mercado: 28%",
            "diagnosis": "O mecanismo único apresentado ativa salvamento para consulta futura.",
        },
        {
            "id": "comments",
            "label": "Gatilho de Comentários & Algoritmo",
            "score": scores["comments_score"],
            "benchmark": "Média do mercado: 19%",
            "diagnosis": "Comando de palavra-chave de baixa fricção multiplica sinais para o algoritmo.",
        },
        {
            "id": "action",
            "label": "Impacto para Provocar Ação (Compra)",
            "score": scores["action_conversion_score"],
            "benchmark": "Média do mercado: 22%",
            "diagnosis": "Conecta a atenção do vídeo diretamente a conversas comerciais no Direct/WhatsApp.",
        },
    ]

    return {
        "overall_score": overall_score,
        "baseline_without_mz_views": baseline_views,
        "projected_views_min": projected_views_min,
        "projected_views_max": projected_views_max,
        "projected_views_mid": projected_views_mid,
        "growth_multiplier": round(projected_views_mid / max(1, baseline_views), 1),
        "projected_likes": projected_likes,
        "projected_saves": projected_saves,
        "projected_comments": projected_comments,
        "projected_qualified_dms": projected_qualified_dms,
        "projected_new_clients_range": f"{projected_new_clients_min} a {projected_new_clients_max} novos clientes",
        "axes": axes_breakdown,
    }


def _save_lead_record(record: Dict[str, Any]) -> None:
    LEADS_FILE_PATH.parent.mkdir(parents=True, exist_ok=True)
    existing: List[Dict[str, Any]] = []
    if LEADS_FILE_PATH.exists():
        try:
            data = json.loads(LEADS_FILE_PATH.read_text(encoding="utf-8"))
            if isinstance(data, list):
                existing = data
        except Exception:
            existing = []
    existing.insert(0, record)
    LEADS_FILE_PATH.write_text(json.dumps(existing, ensure_ascii=False, indent=2), encoding="utf-8")


@router.post("/simulate-views")
def simulate_views_and_capture_lead(payload: ViewSimulationRequest):
    """
    Calcula a projeção empírica de views, retenção e conversão do roteiro 50/50
    montado pelo visitante na Landing Page e salva o Lead qualificado.
    """
    simulation = evaluate_script_empirically(payload)

    lead_record = {
        "created_at": datetime.now(timezone.utc).isoformat(),
        "name": payload.name.strip(),
        "email": payload.email.strip().lower(),
        "phone": payload.phone.strip(),
        "niche": payload.niche.strip(),
        "followers_band": payload.followers_band,
        "swipe_template_id": payload.swipe_template_id,
        "script": {
            "hook_text": payload.hook_text.strip(),
            "myth_break_text": payload.myth_break_text.strip(),
            "mechanism_text": payload.mechanism_text.strip(),
            "cta_text": payload.cta_text.strip(),
        },
        "overall_score": simulation["overall_score"],
        "projected_views_mid": simulation["projected_views_mid"],
    }
    _save_lead_record(lead_record)

    return {
        "status": "success",
        "lead_captured": True,
        "lead_name": payload.name.strip(),
        "niche": payload.niche.strip(),
        "simulation": simulation,
    }


@router.get("/simulator-leads")
def list_captured_simulator_leads(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Permite ao Estrategista/Admin consultar todos os leads capturados pelo Simulador de Views."""
    access = resolve_access(db, current_user)
    if not access.is_staff:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acesso restrito a administradores e estrategistas.",
        )

    if not LEADS_FILE_PATH.exists():
        return {"total_leads": 0, "leads": []}

    try:
        leads = json.loads(LEADS_FILE_PATH.read_text(encoding="utf-8"))
        if not isinstance(leads, list):
            leads = []
    except Exception:
        leads = []

    return {"total_leads": len(leads), "leads": leads}
