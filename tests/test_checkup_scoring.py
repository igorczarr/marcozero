import pytest
from decimal import Decimal
from modules.checkup.scoring import (
    calculate_checkup_score,
    round_half_up,
    validate_questionnaire_for_publishing,
)


# Configuração das 7 dimensões conforme D1 §4.2
DIMENSIONS = [
    {"code": "DEST", "name": "Destino do link", "weight": Decimal("0.15"), "position": 1},
    {"code": "OFER", "name": "Clareza da oferta", "weight": Decimal("0.20"), "position": 2},
    {"code": "PASS", "name": "Próximo passo", "weight": Decimal("0.20"), "position": 3},
    {"code": "PROV", "name": "Provas", "weight": Decimal("0.15"), "position": 4},
    {"code": "IDEN", "name": "Identidade", "weight": Decimal("0.10"), "position": 5},
    {"code": "MEDI", "name": "Medição", "weight": Decimal("0.10"), "position": 6},
    {"code": "CONT", "name": "Conteúdo com intenção", "weight": Decimal("0.10"), "position": 7},
]


def test_vector_a_all_maximum():
    """
    Caso A — tudo máximo (3,3,3,3,3,3,3)
    Total esperado: 100,00
    Ponto forte: OFER (empate geral resolvido por maior peso e position)
    3 maiores ganhos: nenhum (todos com ganho = 0)
    """
    answers = [
        {"dimension_code": "DEST", "value": 3, "is_unknown": False},
        {"dimension_code": "OFER", "value": 3, "is_unknown": False},
        {"dimension_code": "PASS", "value": 3, "is_unknown": False},
        {"dimension_code": "PROV", "value": 3, "is_unknown": False},
        {"dimension_code": "IDEN", "value": 3, "is_unknown": False},
        {"dimension_code": "MEDI", "value": 3, "is_unknown": False},
        {"dimension_code": "CONT", "value": 3, "is_unknown": False},
    ]

    res = calculate_checkup_score(DIMENSIONS, answers)

    assert res["score_total"] == Decimal("100.00")
    assert res["score_display"] == 100
    assert res["strength"] == "OFER"
    assert res["top_gaps"] == []
    assert res["unknown_count"] == 0


def test_vector_b_all_minimum():
    """
    Caso B — tudo mínimo (0,0,0,0,0,0,0)
    Total esperado: 0,00
    Ponto forte: OFER (empate geral resolvido por maior peso e position)
    3 maiores ganhos: OFER, PASS, DEST (pesos 0,20 / 0,20 / 0,15; empate OFERxPASS por position)
    """
    answers = [
        {"dimension_code": "DEST", "value": 0, "is_unknown": False},
        {"dimension_code": "OFER", "value": 0, "is_unknown": False},
        {"dimension_code": "PASS", "value": 0, "is_unknown": False},
        {"dimension_code": "PROV", "value": 0, "is_unknown": False},
        {"dimension_code": "IDEN", "value": 0, "is_unknown": False},
        {"dimension_code": "MEDI", "value": 0, "is_unknown": False},
        {"dimension_code": "CONT", "value": 0, "is_unknown": False},
    ]

    res = calculate_checkup_score(DIMENSIONS, answers)

    assert res["score_total"] == Decimal("0.00")
    assert res["score_display"] == 0
    assert res["strength"] == "OFER"
    gap_codes = [g["dimension"] for g in res["top_gaps"]]
    assert gap_codes == ["OFER", "PASS", "DEST"]
    assert res["top_gaps"][0]["gap"] == 0.20
    assert res["top_gaps"][1]["gap"] == 0.20
    assert res["top_gaps"][2]["gap"] == 0.15


def test_vector_c_mixed():
    """
    Caso C — misto (3,2,1,0,2,0,1)
    Total esperado: 45,00
    Ponto forte: DEST
    3 maiores ganhos: PROV (0,150), PASS (0,133), MEDI (0,100)
    """
    answers = [
        {"dimension_code": "DEST", "value": 3, "is_unknown": False},
        {"dimension_code": "OFER", "value": 2, "is_unknown": False},
        {"dimension_code": "PASS", "value": 1, "is_unknown": False},
        {"dimension_code": "PROV", "value": 0, "is_unknown": False},
        {"dimension_code": "IDEN", "value": 2, "is_unknown": False},
        {"dimension_code": "MEDI", "value": 0, "is_unknown": True},
        {"dimension_code": "CONT", "value": 1, "is_unknown": False},
    ]

    res = calculate_checkup_score(DIMENSIONS, answers)

    assert res["score_total"] == Decimal("45.00")
    assert res["score_display"] == 45
    assert res["strength"] == "DEST"
    assert res["unknown_count"] == 1

    gap_codes = [g["dimension"] for g in res["top_gaps"]]
    assert gap_codes == ["PROV", "PASS", "MEDI"]
    assert res["top_gaps"][0]["gap"] == pytest.approx(0.150, abs=0.001)
    assert res["top_gaps"][1]["gap"] == pytest.approx(0.1333, abs=0.001)
    assert res["top_gaps"][2]["gap"] == pytest.approx(0.100, abs=0.001)


def test_round_half_up():
    assert round_half_up(44.4) == 44
    assert round_half_up(44.5) == 45
    assert round_half_up(44.9) == 45
    assert round_half_up(0) == 0
    assert round_half_up(100) == 100


def test_validation_rules_for_publishing():
    # Valid setup
    dims = DIMENSIONS
    questions = [
        {
            "code": "P1",
            "kind": "profile",
            "dimension_code": None,
            "options": [{"code": "a", "value": None, "tag": "local"}],
        },
        {
            "code": "S1",
            "kind": "scored",
            "dimension_code": "DEST",
            "options": [
                {"code": "a", "value": 0, "tag": None},
                {"code": "b", "value": 1, "tag": None},
                {"code": "c", "value": 2, "tag": None},
                {"code": "d", "value": 3, "tag": None},
            ],
        },
    ]
    bands = [
        {"code": "base", "min_score": 0, "max_score": 39},
        {"code": "building", "min_score": 40, "max_score": 64},
        {"code": "solid", "min_score": 65, "max_score": 84},
        {"code": "mature", "min_score": 85, "max_score": 100},
    ]
    findings = []
    for d in dims:
        for lvl in ("low", "mid", "high"):
            findings.append({"dimension_code": d["code"], "level": lvl})

    errors = validate_questionnaire_for_publishing(dims, questions, bands, findings)
    assert errors == []

    # Invalid weight sum
    bad_dims = [{"code": "A", "weight": Decimal("0.80"), "position": 1}]
    errors = validate_questionnaire_for_publishing(bad_dims, questions, bands, findings)
    assert any("soma dos pesos" in e for e in errors)


def test_questionnaire_v1_seed_passes_validation():
    from modules.checkup.seed_data import QUESTIONNAIRE_V1_DATA
    errors = validate_questionnaire_for_publishing(
        QUESTIONNAIRE_V1_DATA["dimensions"],
        QUESTIONNAIRE_V1_DATA["questions"],
        QUESTIONNAIRE_V1_DATA["bands"],
        QUESTIONNAIRE_V1_DATA["findings"],
    )
    assert errors == []
