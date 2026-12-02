"""
Fase C: Sincronização total Missões <-> Kanban (Briefing §2.1, §5.2, §5.3, AC-03, AC-04).
"""
import pytest
from database.mission_models import ClientMission, Asset
from test_fase3_flow import client, create_fase3_tenant, db_session  # noqa: F401


def test_kanban_has_5_canonical_columns_and_lists_missions(client, db_session):
    user, tenant, headers = create_fase3_tenant(db_session, "kanban_a")
    res = client.get("/api/projects/tasks?view=kanban", headers=headers)
    assert res.status_code == 200
    body = res.json()
    assert body["view"] == "kanban"
    assert "columns" in body
    cols = body["columns"]
    for col_key in ("inbox", "ready", "in_progress", "waiting", "completed"):
        assert col_key in cols, f"Coluna {col_key} deve existir"

    total_tasks = sum(len(cols[k]) for k in cols)
    assert total_tasks >= 20, "Todas as missões do plano e jornada devem estar presentes no quadro"


def test_kanban_task_state_update_and_checklist(client, db_session):
    user, tenant, headers = create_fase3_tenant(db_session, "kanban_b")
    # pega as tarefas
    tasks_res = client.get("/api/projects/tasks?view=list", headers=headers).json()
    tasks = tasks_res["tasks"]
    assert len(tasks) > 0
    first_task = tasks[0]

    # Atualiza checklist interativo
    patch_res = client.patch(
        f"/api/projects/tasks/{first_task['id']}",
        headers=headers,
        json={"checklist_state": [0, 1], "status": "in_progress"}
    )
    assert patch_res.status_code == 200

    # Verifica persistência
    mission = db_session.query(ClientMission).filter(ClientMission.id == first_task["id"]).one()
    assert mission.checklist_state == [0, 1]
    assert mission.status == "IN_PROGRESS"
    assert mission.started_at is not None


def test_kanban_complete_generates_asset_and_syncs_central(client, db_session):
    user, tenant, headers = create_fase3_tenant(db_session, "kanban_c")
    tasks_res = client.get("/api/projects/tasks?view=list", headers=headers).json()
    task_id = tasks_res["tasks"][0]["id"]

    # Conclui no Kanban
    complete_res = client.post(
        f"/api/projects/tasks/{task_id}/complete",
        headers=headers,
        json={"completion_note": "Evidência validada pelo quadro Kanban", "evidence_url": "https://instagram.com/post/123"}
    )
    assert complete_res.status_code == 200

    # Confirma que a missão ficou DONE
    mission = db_session.query(ClientMission).filter(ClientMission.id == task_id).one()
    assert mission.status == "DONE"
    assert mission.completed_at is not None

    # Confirma criação de Asset durável (Briefing §5.2, §7, AC-03)
    asset = db_session.query(Asset).filter(Asset.mission_id == task_id).first()
    assert asset is not None, "A conclusão da missão no Kanban deve gerar ativo permanente"

    # Confirma que o Hoje reflete a conclusão
    today_res = client.get("/api/central/today", headers=headers).json()
    assert today_res["progress"]["done"] >= 1


def test_create_custom_task_integrated_in_kanban(client, db_session):
    user, tenant, headers = create_fase3_tenant(db_session, "kanban_d")
    create_res = client.post(
        "/api/projects/tasks",
        headers=headers,
        json={
            "title": "Entrevistar 3 clientes potenciais",
            "why_it_matters": "Descobrir as situações de compra reais para o Mês 2",
            "priority": "high",
            "estimated_minutes": 45,
            "status": "inbox",
            "instructions": ["Ligar para 3 clientes", "Anotar frases literais"]
        }
    )
    assert create_res.status_code == 200
    task_id = create_res.json()["task_id"]

    # Deve aparecer na coluna de inbox
    kanban = client.get("/api/projects/tasks?view=kanban", headers=headers).json()
    inbox_tasks = kanban["columns"]["inbox"]
    matching = [t for t in inbox_tasks if t["id"] == task_id]
    assert len(matching) == 1
    assert matching[0]["title"] == "Entrevistar 3 clientes potenciais"
    assert matching[0]["status"] == "inbox"
