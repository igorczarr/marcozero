from database.connection import SessionLocal
from database.models import Tenant, User
from modules.central.plan_engine import generate_plan, journey_view

db = SessionLocal()
try:
    user = db.query(User).first()
    tenant = db.query(Tenant).filter(Tenant.id == user.current_tenant_id).first() if getattr(user, 'current_tenant_id', None) else db.query(Tenant).first()

    # Regenerate plan with force=True
    plan = generate_plan(db, tenant, user, force=True)
    db.commit()

    data = journey_view(db, tenant, user)
    print("journey_view after force=True:")
    p1 = data["phases"][0]
    print("Total missions in Phase 1:", p1["total"])
    print("Missions in Phase 1:")
    for m in p1["missions"]:
        print(f" - {m['code']} (wk={m['week']}): {m['title']}")
finally:
    db.close()
