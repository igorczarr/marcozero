"""
Verificacao da Fase 0 + 1 pela API (sem subir o servidor).
Uso (raiz do projeto):  python scripts/verify_central.py
"""
import json
import os
import re
import sys
import warnings

warnings.filterwarnings("ignore")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding="utf-8")

from fastapi import FastAPI
from fastapi.testclient import TestClient

from api.dependencies import get_current_user
from database.connection import SessionLocal
from database.mission_models import ClientPlan, MissionEvent
from database.models import Tenant, User
from modules.central import plan_engine
from routers import central, client_portal

app = FastAPI()
app.include_router(central.router)
app.include_router(client_portal.router)
client = TestClient(app)

db = SessionLocal()
owner = db.query(User).filter(User.email == "test_2310ecf3@orion.com").one()
stranger = db.query(User).filter(User.email == "teste@admin.com").one()
tenant = db.query(Tenant).filter(Tenant.owner_id == owner.id).one()
db.expunge_all()


def act_as(user):
    app.dependency_overrides[get_current_user] = lambda: user


passed, failed = 0, []


def check(label, condition, detail=""):
    global passed
    if condition:
        passed += 1
        print(f"  OK   {label}")
    else:
        failed.append(label)
        print(f"  FALHA {label} {detail}")


# Comeca de um estado limpo
db2 = SessionLocal()
db2.query(ClientPlan).filter(ClientPlan.tenant_id == tenant.id).delete()
db2.commit()
t2 = db2.query(Tenant).filter(Tenant.id == tenant.id).one()
plan_engine.generate_plan(db2, t2, db2.query(User).get(owner.id))
db2.close()

act_as(owner)
print("\n== Tela inicial ==")
r = client.get("/api/central/today")
today = r.json()
check("GET /today responde 200", r.status_code == 200, r.text[:200])
check("saudação usa o primeiro nome da especialista", today["greeting"]["nome"] == "Camila", today["greeting"])
check("há uma missão em foco", bool(today["current"]))
cur = today["current"]
check("a primeira missão é a primeira vitória (25 min)", cur["code"] == "m01.m1_1" and cur["estimated_minutes"] == 25)
check("conteúdo personalizado com a marca", "Studio Camila Ferraz" in cur["title"])
check("não restou nenhum marcador {…} sem preencher",
      re.search(r"\{[a-z_]+\}", json.dumps(cur, ensure_ascii=False)) is None)
check("indicador oculto enquanto não há analytics", cur["indicator"] is None)
check("progresso inicial 0%", today["progress"]["percent"] == 0)
check("marcos retornados (5)", len(today["milestones"]) == 5)

print("\n== Ciclo de vida ==")
mid = cur["id"]
check("iniciar missão", client.post(f"/api/central/missions/{mid}/start").json()["status"] == "IN_PROGRESS")
helped = client.post(f"/api/central/missions/{mid}/help").json()
check("ajuda contextual traz exemplo e dicas", "example" in helped and helped.get("tips"))
check("bloqueio com motivo inválido é recusado (400)",
      client.post(f"/api/central/missions/{mid}/block", json={"code": "xyz"}).status_code == 400)
check("'não se aplica' sem justificativa é recusado (400)",
      client.post(f"/api/central/missions/{mid}/not-applicable", json={"reason": "  "}).status_code == 400)
done = client.post(f"/api/central/missions/{mid}/complete", json={"note": "Tudo conferido"}).json()
check("concluir avança para a próxima missão", done["current"]["code"] == "fundacao.acao_principal", done["current"]["code"])
check("progresso aumentou", done["progress"]["done"] == 1)
check("marco 'Base publicada' é o atual", done["milestones"][0]["state"] == "current")
check("concluir de novo a mesma missão é recusado",
      client.post(f"/api/central/missions/{mid}/complete", json={}).status_code == 400)

second = done["current"]["id"]
snoozed = client.post(f"/api/central/missions/{second}/snooze", json={"days": 3}).json()
check("adiar coloca a missão em 'adiadas' e avança", len(snoozed["snoozed"]) == 1 and snoozed["current"]["id"] != second)

third = snoozed["current"]["id"]
blocked = client.post(f"/api/central/missions/{third}/block", json={"code": "nao_entendi", "note": "Não sei o que é CTA"}).json()
check("bloqueio vai para 'precisa de atenção' e a jornada segue",
      len(blocked["attention"]) == 1 and blocked["current"]["id"] != third)

fourth = blocked["current"]["id"]
na = client.post(f"/api/central/missions/{fourth}/not-applicable", json={"reason": "Já tenho isso resolvido"}).json()
check("'não se aplica' registra a justificativa e avança", na["current"]["id"] != fourth)

reopened = client.post(f"/api/central/missions/{third}/reopen").json()
check("reabrir traz a missão bloqueada de volta ao foco", reopened["current"]["id"] == third)

print("\n== Plano ==")
plan = client.get("/api/central/plan").json()
check("plano com 4 semanas", len(plan["weeks"]) == 4)
check("total de missões coerente (16)", sum(w["total"] for w in plan["weeks"]) == 16, sum(w["total"] for w in plan["weeks"]))
check("diagnóstico exposto", "poor_differentiation" in plan["signals"])

print("\n== Segurança ==")
act_as(stranger)
check("outro cliente não vê a missão alheia (404)", client.get(f"/api/central/missions/{mid}").status_code == 404)
check("outro cliente não baixa o PDF alheio (403)",
      client.get(f"/api/client-portal/download/{tenant.id}/vol1_persona.pdf").status_code == 403)
act_as(owner)
check("nome de arquivo malicioso é recusado (400)",
      client.get(f"/api/client-portal/download/{tenant.id}/..%2F..%2F.env").status_code in (400, 404))
pdf = client.get(f"/api/client-portal/download/{tenant.id}/vol1_persona.pdf")
check("o dono baixa o PDF real", pdf.status_code == 200 and pdf.content[:4] == b"%PDF", pdf.status_code)
check("status do portal responde com o tenant", client.get("/api/client-portal/status").json().get("tenant_id") == tenant.id)

print("\n== Eventos registrados ==")
db3 = SessionLocal()
kinds = sorted({e.event_type for e in db3.query(MissionEvent).filter(MissionEvent.tenant_id == tenant.id)})
check("linha do tempo captura os eventos", {"presented", "started", "help_opened", "completed", "snoozed", "blocked", "not_applicable", "reopened"} <= set(kinds), kinds)
db3.close()

# Deixa o usuario de teste com o plano novo, sem progresso
db4 = SessionLocal()
db4.query(ClientPlan).filter(ClientPlan.tenant_id == tenant.id).delete()
db4.commit()
plan_engine.generate_plan(db4, db4.query(Tenant).get(tenant.id), db4.query(User).get(owner.id))
db4.close()

print(f"\nResultado: {passed} verificações aprovadas, {len(failed)} falhas.")
if failed:
    print("Falhas:", failed)
    sys.exit(1)
