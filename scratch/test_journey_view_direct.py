from database.connection import SessionLocal
from database.models import Tenant, User
from modules.central.plan_engine import journey_view

db = SessionLocal()
try:
    user = db.query(User).first()
    tenant = db.query(Tenant).filter(Tenant.id == user.current_tenant_id).first() if getattr(user, 'current_tenant_id', None) else db.query(Tenant).first()

    data = journey_view(db, tenant, user)
    print("journey_view call succeeded!")
    print("current_month:", data["current_month"])
    print("total_months:", data["total_months"])
    print("Phase 1 Name:", data["phases"][0]["name"])
    print("Total missions in Phase 1:", data["phases"][0]["total"])
    print("First 3 missions:")
    for m in data["phases"][0]["missions"][:3]:
        print(f" - {m['code']} (wk={m['week']}): {m['title']}")
finally:
    db.close()
