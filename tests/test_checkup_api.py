import uuid
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from main import app
from database.connection import SessionLocal
from modules.checkup.seed import seed_checkup_questionnaire_v1
from routers.funnel import router as legacy_funnel_router

client = TestClient(app)


@pytest.fixture(autouse=True, scope="module")
def _seed_checkup_questionnaire():
    db = SessionLocal()
    try:
        seed_checkup_questionnaire_v1(db)
    finally:
        db.close()


def test_legacy_funnel_endpoints_return_410_gone():
    """Valida D1 §5.5 e Critério 13: router legado desativado na app (404) e retorna 410 Gone quando montado."""
    assert client.post("/api/funnel/diagnostic", json={}).status_code == 404

    funnel_app = FastAPI()
    funnel_app.include_router(legacy_funnel_router)
    funnel_client = TestClient(funnel_app)

    res1 = funnel_client.post("/api/funnel/diagnostic", json={})
    assert res1.status_code == 410

    res2 = funnel_client.post("/api/funnel/track-action", json={})
    assert res2.status_code == 410

    res3 = funnel_client.get("/api/funnel/diagnostic/any-uuid")
    assert res3.status_code == 410

    res4 = funnel_client.get("/api/funnel/admin/leads")
    assert res4.status_code == 410


def test_get_active_questionnaire_no_leaks():
    """
    Valida D1 §6: GET /questionnaire é público e NÃO vaza weights, values nem is_unknown.
    """
    res = client.get("/api/checkup/questionnaire")
    assert res.status_code == 200
    data = res.json()

    assert data["version"] == 1
    assert "title" in data
    assert len(data["dimensions"]) == 7
    for d in data["dimensions"]:
        assert "weight" not in d
        assert "mission_code" not in d
        assert "code" in d
        assert "name" in d

    assert len(data["questions"]) == 9  # 2 profile + 7 scored
    for q in data["questions"]:
        assert "code" in q
        assert "kind" in q
        for opt in q["options"]:
            assert "value" not in opt
            assert "is_unknown" not in opt
            assert "code" in opt
            assert "label" in opt


def test_admin_endpoints_require_admin():
    """Valida Critério 8: /api/checkup/admin/* retorna 401/403 sem admin."""
    res1 = client.get("/api/checkup/admin/leads")
    assert res1.status_code in (401, 403)

    res2 = client.get("/api/checkup/admin/stats")
    assert res2.status_code in (401, 403)


def test_full_checkup_session_flow():
    """
    Testa o fluxo completo de ponta a ponta:
    1. Criar sessão
    2. Enviar respostas (perfil + 7 pontuadas)
    3. Concluir e obter pontuação calculada no servidor
    4. Consultar resultado público via token
    5. Submeter contato e consentimento
    6. Registrar evento analítico
    """
    # 1. Criar Sessão
    session_res = client.post("/api/checkup/sessions", json={
        "utm_source": "test",
        "landing_path": "/checkup"
    })
    assert session_res.status_code == 200
    session_data = session_res.json()
    session_id = session_data["session_id"]
    token = session_data["public_token"]
    headers = {"X-Checkup-Token": token}

    # 2. Tentar concluir sem responder -> 422
    fail_complete = client.post(f"/api/checkup/sessions/{session_id}/complete", headers=headers)
    assert fail_complete.status_code == 422

    # 3. Responder todas as 9 perguntas (Caso C: 3,2,1,0,2,0,1 nas pontuadas)
    # Profile
    client.put(f"/api/checkup/sessions/{session_id}/answers/P1", json={"option_code": "b"}, headers=headers)
    client.put(f"/api/checkup/sessions/{session_id}/answers/P2", json={"option_code": "a"}, headers=headers)
    # Scored
    client.put(f"/api/checkup/sessions/{session_id}/answers/S1", json={"option_code": "d"}, headers=headers)  # val 3
    client.put(f"/api/checkup/sessions/{session_id}/answers/S2", json={"option_code": "c"}, headers=headers)  # val 2
    client.put(f"/api/checkup/sessions/{session_id}/answers/S3", json={"option_code": "b"}, headers=headers)  # val 1
    client.put(f"/api/checkup/sessions/{session_id}/answers/S4", json={"option_code": "a"}, headers=headers)  # val 0
    client.put(f"/api/checkup/sessions/{session_id}/answers/S5", json={"option_code": "c"}, headers=headers)  # val 2
    client.put(f"/api/checkup/sessions/{session_id}/answers/S6", json={"option_code": "a"}, headers=headers)  # val 0 (unknown)
    client.put(f"/api/checkup/sessions/{session_id}/answers/S7", json={"option_code": "b"}, headers=headers)  # val 1

    # 4. Concluir check-up
    complete_res = client.post(f"/api/checkup/sessions/{session_id}/complete", headers=headers)
    assert complete_res.status_code == 200
    res_data = complete_res.json()

    # Validações exatas do Caso C
    assert res_data["score"] == 45
    assert res_data["score_raw"] == 45.0
    assert res_data["band"]["code"] == "building"
    assert res_data["strength"]["dimension"] == "DEST"
    gap_dims = [g["dimension"] for g in res_data["gaps"]]
    assert gap_dims == ["PROV", "PASS", "MEDI"]
    assert res_data["unknown_count"] == 1
    assert res_data["profile"]["segment"] == "specialist"
    assert res_data["profile"]["primary_goal"] == "contact_whatsapp"

    # 5. Consultar resultado público via token
    pub_res = client.get(f"/api/checkup/results/{token}")
    assert pub_res.status_code == 200
    pub_data = pub_res.json()
    assert pub_data["score"] == 45
    assert "email" not in pub_data
    assert "whatsapp" not in pub_data

    # 6. Submeter contato e consentimento (Critério 6)
    unique_suffix = uuid.uuid4().hex[:6]
    contact_res = client.post(f"/api/checkup/sessions/{session_id}/contact", json={
        "email": f"dr.joao_{unique_suffix}@example.com",
        "whatsapp": f"119{unique_suffix[:7]}",
        "name": "Dr. João",
        "consents": [
            {
                "purpose": "report_delivery",
                "granted": True,
                "shown_text": "Quero receber este resultado por e-mail.",
                "text_version": "1.0",
                "policy_version": "1.0"
            },
            {
                "purpose": "marketing_email",
                "granted": False,
                "shown_text": "Quero receber novidades e conteúdos.",
                "text_version": "1.0",
                "policy_version": "1.0"
            }
        ]
    }, headers=headers)
    assert contact_res.status_code == 200

    # 7. Submeter evento analítico
    evt_res = client.post(f"/api/checkup/sessions/{session_id}/events", json={
        "event_name": "checkup_cta_clicked",
        "params": {"band": "building", "focus_dimension": "PROV", "email": "leaked@test.com"}
    }, headers=headers)
    assert evt_res.status_code == 200
