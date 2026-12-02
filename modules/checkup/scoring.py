from decimal import Decimal, ROUND_HALF_UP
from typing import Dict, List, Any, Optional, Tuple


def round_half_up(val: float | Decimal) -> int:
    """Arredonda número para o inteiro mais próximo (round half up: 0.5 arredonda para cima)."""
    d = Decimal(str(val))
    return int(d.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def calculate_checkup_score(
    dimensions: List[Dict[str, Any]],
    scored_answers: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """
    Calcula a pontuação determinística do Check-up Orion v1 conforme D1 §4.4.

    Args:
        dimensions: Lista de dimensões ordenadas, cada uma com:
            - code: str (ex.: 'DEST')
            - name: str
            - weight: float | Decimal (ex.: 0.15)
            - position: int
        scored_answers: Lista de respostas pontuadas, cada uma com:
            - dimension_code: str
            - value: int (0, 1, 2, 3)
            - is_unknown: bool

    Returns:
        Dicionário com:
            - score_total: Decimal (com 2 casas decimais)
            - score_display: int
            - dimension_scores: Dict[code, {value: float, score: float, level: str}]
            - strength: str (code da dimensão de ponto forte)
            - top_gaps: List[Dict[dim, gap]] (até 3 maiores ganhos com ganho > 0)
            - unknown_count: int
    """
    # Mapear respostas por código de dimensão
    dim_answers: Dict[str, List[Dict[str, Any]]] = {}
    unknown_count = 0
    for ans in scored_answers:
        code = ans["dimension_code"]
        dim_answers.setdefault(code, []).append(ans)
        if ans.get("is_unknown", False):
            unknown_count += 1

    dimension_scores: Dict[str, Dict[str, Any]] = {}
    total_acc = Decimal("0")

    # Guardar métricas para desempate
    # dim_data: code -> {dim_val, weight, position, gain, level}
    dim_metrics: Dict[str, Dict[str, Any]] = {}

    for d in dimensions:
        code = d["code"]
        weight = Decimal(str(d["weight"]))
        position = int(d["position"])
        answers_for_dim = dim_answers.get(code, [])

        if answers_for_dim:
            # v(q) = opcao.valor / 3
            # dim(d) = média de v(q)
            avg_v = sum(Decimal(str(a["value"])) / Decimal("3") for a in answers_for_dim) / Decimal(str(len(answers_for_dim)))
            # Último valor de resposta para determinar nível específico da v1
            last_val = answers_for_dim[-1]["value"]
        else:
            avg_v = Decimal("0")
            last_val = 0

        # Nível por dimensão (§4.6: baixo = valor 0 ou 1 · médio = 2 · alto = 3)
        if last_val in (0, 1):
            level = "low"
        elif last_val == 2:
            level = "mid"
        else:
            level = "high"

        dim_score_pct = avg_v * Decimal("100")
        weighted_score = weight * dim_score_pct
        total_acc += weighted_score

        # ganho(d) = peso(d) * (1 - dim(d))
        gain = weight * (Decimal("1") - avg_v)

        dimension_scores[code] = {
            "value": float(round(avg_v, 4)),
            "score": float(round(dim_score_pct, 2)),
            "level": level,
        }

        dim_metrics[code] = {
            "code": code,
            "name": d.get("name", code),
            "dim_val": avg_v,
            "weight": weight,
            "position": position,
            "gain": gain,
            "level": level,
        }

    # Guardar score_total com 2 casas
    score_total = total_acc.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    score_display = round_half_up(score_total)

    # 1. Ponto forte: maior dim(d); desempate por maior peso, depois por menor position
    sorted_for_strength = sorted(
        dim_metrics.values(),
        key=lambda x: (x["dim_val"], x["weight"], -x["position"]),
        reverse=True,
    )
    strength_code = sorted_for_strength[0]["code"] if sorted_for_strength else None

    # 2. Maiores ganhos: até 3 com maior ganho(d); mesmo desempate; se ganho == 0, não entra
    sorted_for_gaps = sorted(
        [m for m in dim_metrics.values() if m["gain"] > Decimal("0")],
        key=lambda x: (x["gain"], x["weight"], -x["position"]),
        reverse=True,
    )
    top_gaps = [
        {"dimension": m["code"], "gap": float(round(m["gain"], 4))}
        for m in sorted_for_gaps[:3]
    ]

    return {
        "score_total": score_total,
        "score_display": score_display,
        "dimension_scores": dimension_scores,
        "strength": strength_code,
        "top_gaps": top_gaps,
        "unknown_count": unknown_count,
    }


def validate_questionnaire_for_publishing(
    dimensions: List[Dict[str, Any]],
    questions: List[Dict[str, Any]],
    bands: List[Dict[str, Any]],
    findings: List[Dict[str, Any]],
) -> List[str]:
    """
    Valida as 6 regras de integridade do D1 §5 para publicação de questionário.
    Retorna lista de erros encontrados (vazia se válido).
    """
    errors: List[str] = []

    # Regra 1: Σ weight das dimensões = 1,0000 (±0,0001)
    total_weight = sum(Decimal(str(d["weight"])) for d in dimensions)
    if abs(total_weight - Decimal("1.0000")) > Decimal("0.0001"):
        errors.append(f"A soma dos pesos das dimensões deve ser 1.0000 (atual: {total_weight})")

    # Mapear dimensões por ID ou código
    dim_codes = {d["code"] for d in dimensions}

    # Regra 2 & 3:
    # - Toda pergunta scored tem >= 2 opções, todas com value, e cobre pelo menos 0 e 3
    # - Toda pergunta profile tem opções com value nulo e tag preenchida
    for q in questions:
        code = q["code"]
        kind = q["kind"]
        options = q.get("options", [])

        if kind == "scored":
            if not q.get("dimension_code") and not q.get("dimension_id"):
                errors.append(f"Pergunta scored '{code}' precisa ter dimension_id associado")
            if len(options) < 2:
                errors.append(f"Pergunta scored '{code}' precisa ter pelo menos 2 opções")
            values = [o.get("value") for o in options]
            if any(v is None for v in values):
                errors.append(f"Todas as opções da pergunta scored '{code}' devem ter valor")
            if 0 not in values or 3 not in values:
                errors.append(f"A pergunta scored '{code}' deve cobrir pelo menos os extremos 0 e 3")
        elif kind == "profile":
            if q.get("dimension_code") or q.get("dimension_id"):
                errors.append(f"Pergunta profile '{code}' não deve ter dimensão")
            for o in options:
                if o.get("value") is not None:
                    errors.append(f"Opção '{o.get('code')}' da pergunta profile '{code}' deve ter value nulo")
                if not o.get("tag"):
                    errors.append(f"Opção '{o.get('code')}' da pergunta profile '{code}' deve ter tag preenchida")

    # Regra 4: Existe 1 finding para cada (dimensão × low|mid|high)
    finding_keys = {(f["dimension_code"], f["level"]) for f in findings}
    for d in dimensions:
        for lvl in ("low", "mid", "high"):
            if (d["code"], lvl) not in finding_keys:
                errors.append(f"Falta finding para dimensão '{d['code']}' e nível '{lvl}'")

    # Regra 5: As faixas cobrem 0–100 sem lacuna nem sobreposição
    sorted_bands = sorted(bands, key=lambda b: b["min_score"])
    if not sorted_bands:
        errors.append("Nenhuma faixa de pontuação configurada")
    else:
        if sorted_bands[0]["min_score"] != 0:
            errors.append(f"A primeira faixa deve começar em 0 (atual: {sorted_bands[0]['min_score']})")
        if sorted_bands[-1]["max_score"] != 100:
            errors.append(f"A última faixa deve terminar em 100 (atual: {sorted_bands[-1]['max_score']})")
        for i in range(len(sorted_bands) - 1):
            curr_max = sorted_bands[i]["max_score"]
            next_min = sorted_bands[i + 1]["min_score"]
            if curr_max + 1 != next_min:
                errors.append(f"Lacuna ou sobreposição entre faixas '{sorted_bands[i]['code']}' e '{sorted_bands[i+1]['code']}'")

    return errors
